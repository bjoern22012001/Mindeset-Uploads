"""Zapfpistole als Schnittmodell. Schnittebene y=0, hintere Haelfte y>0, Deckel y<0."""
import bpy, math
from mathutils import Vector

# ---------- Materialien ----------
def mat(name, col, rough=.4, metal=0., emis=0., coat=0., bump=0., alpha=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Alpha"].default_value = alpha
    if emis:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emis
    if bump:
        t = nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 60
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump
        nt.links.new(t.outputs["Fac"] if "Fac" in t.outputs else t.outputs[0], bm.inputs["Height"])
        nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def obj(name, verts, faces, mats, idx=None, parent=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    for m in mats: me.materials.append(m)
    if idx:
        for p, i in zip(me.polygons, idx): p.material_index = i
    me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return o

# ---------- Pfade ----------
def catmull(pts, n=16):
    """pts: Liste von Tupeln (x,z,...) -> dichte Liste, alle Kanaele interpoliert"""
    P = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i-1], P[i], P[i+1], P[i+2]
        for k in range(n):
            t = k / n
            out.append(tuple(.5*((2*b[j]) + (-a[j]+c[j])*t + (2*a[j]-5*b[j]+4*c[j]-d[j])*t*t + (-a[j]+3*b[j]-3*c[j]+d[j])*t**3) for j in range(len(b))))
    out.append(tuple(pts[-1])); return out

def linear(pts, n=8):
    out = []
    for a, b in zip(pts, pts[1:]):
        for k in range(n): out.append(tuple(a[j]+(b[j]-a[j])*k/n for j in range(len(a))))
    out.append(tuple(pts[-1])); return out

def frames(path):
    fr = []
    for i, p in enumerate(path):
        a = path[max(i-1, 0)]; b = path[min(i+1, len(path)-1)]
        t = Vector((b[0]-a[0], b[1]-a[1])); t.normalize()
        fr.append((p[0], p[1], -t.y, t.x))  # n steht senkrecht auf t
    return fr

def half_shell(name, path, side, mats, seg=28, parent=None, gap=.0, caps=True):
    """path: (x,z,ro,ri). side=+1 hinten, -1 Deckel. mats=[aussen, schnitt, innen]"""
    fr = frames(path); V = []; F = []; I = []; S = seg + 1
    for (x, z, nx, nz), p in zip(fr, path):
        for r in (p[2], p[3]):
            for k in range(S):
                a = math.pi * k / seg
                V.append((x + nx*r*math.cos(a), side*(r*math.sin(a) + gap), z + nz*r*math.cos(a)))
    N = len(path); o = lambda i, w, k: i*2*S + w*S + k
    for i in range(N-1):
        for k in range(seg):
            F.append((o(i,0,k), o(i+1,0,k), o(i+1,0,k+1), o(i,0,k+1))); I.append(0)
            F.append((o(i,1,k), o(i,1,k+1), o(i+1,1,k+1), o(i+1,1,k))); I.append(2)
        for k in (0, seg):
            F.append((o(i,0,k), o(i,1,k), o(i+1,1,k), o(i+1,0,k))); I.append(1)
    if caps:
        for i in (0, N-1):
            for k in range(seg):
                F.append((o(i,0,k), o(i,0,k+1), o(i,1,k+1), o(i,1,k))); I.append(1)
    ob = obj(name, V, F, mats, I, parent)
    for p in ob.data.polygons: p.use_smooth = p.material_index != 1
    return ob

def half_solid(name, path, m, seg=20, parent=None, y0=0.0):
    """Fluessigkeit: Halbzylinder entlang Pfad (x,z,r), flache Seite bei y0"""
    fr = frames(path); V = []; F = []; S = seg + 1
    for (x, z, nx, nz), p in zip(fr, path):
        for k in range(S):
            a = math.pi*k/seg; V.append((x+nx*p[2]*math.cos(a), y0+p[2]*math.sin(a), z+nz*p[2]*math.cos(a)))
    N = len(path); flat = []
    for i in range(N-1):
        for k in range(seg): F.append((i*S+k, (i+1)*S+k, (i+1)*S+k+1, i*S+k+1)); flat.append(0)
        F.append((i*S, i*S+seg, (i+1)*S+seg, (i+1)*S)); flat.append(1)
    for i in (0, N-1): F.append(tuple(i*S+k for k in range(S))); flat.append(1)
    ob = obj(name, V, F, [m], None, parent)
    return ob

def rod(name, path, r, m, parent=None, res=6):
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True
    s = c.splines.new("POLY"); s.points.add(len(path)-1)
    for q, p in zip(s.points, path): q.co = (*p, 1)
    s.use_smooth = True
    c.materials.append(m); o = bpy.data.objects.new(name, c); bpy.context.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def box(name, size, loc, m, bevel=.08, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 4
    o.data.materials.append(m); smooth(o)
    if parent: o.parent = parent
    return o

def sphere(name, r, m, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r); o = bpy.context.object; o.name = name
    o.data.materials.append(m); smooth(o)
    if parent: o.parent = parent
    return o

# ---------- Masse ----------
# Kanal: (x, z, aussen, innen); Schlauch rechts -> Spitze links unten
TIP = (-5.9, -3.0)
CH = [(7.6,-2.6,.50,.36),(6.6,-1.75,.52,.38),(5.6,-1.0,.62,.40),(4.4,-.35,.70,.42),(3.3,.1,.80,.50),(2.4,.3,.88,.62),(1.5,.36,.88,.62),
      (1.02,.37,.88,.60),(.86,.37,.88,.34),(.66,.37,.86,.34),(.45,.37,.82,.50),(-.1,.36,.72,.44),(-.7,.33,.62,.17),(-1.0,.31,.60,.17),
      (-1.7,.24,.56,.34),(-2.6,.06,.46,.35),(-3.7,-.38,.44,.34),(-4.8,-1.15,.43,.33),(-5.55,-2.1,.42,.32),(TIP[0],TIP[1],.41,.31)]
PATH = catmull(CH, 10)

def arclen(path):
    L = [0.]
    for a, b in zip(path, path[1:]): L.append(L[-1] + math.hypot(a[0]-b[0], a[1]-b[1]))
    return L

def at(path, L, s):
    s = max(0., min(L[-1]-1e-6, s)); lo, hi = 0, len(L)-1
    while hi-lo > 1:
        m = (lo+hi)//2
        if L[m] <= s: lo = m
        else: hi = m
    t = (s-L[lo])/max(1e-9, L[hi]-L[lo]); return tuple(a+(b-a)*t for a, b in zip(path[lo], path[hi]))

# Membrankammer: Achse senkrecht bei x=CX
CX, CZ, CR = 2.15, 1.75, .98
# Luftleitung: Loch an der Spitze -> Kammer -> Engstelle
def offset_line():
    fr = frames(PATH); out = []
    for (x, z, nx, nz), p in zip(fr, PATH):
        if x < -1.9: out.append((x + (-nx)*(p[3]-.085), z + (-nz)*(p[3]-.085)))
    return out[::-1]   # von der Spitze nach rechts
_ol = offset_line()
AIR1 = catmull([(a[0], a[1], .085) for a in _ol[1::6]] + [(-1.55,.72,.085),(-1.0,1.25,.085),(0.,1.9,.085),(.9,2.12,.085),(1.35,2.1,.085)], 8)
AIR2 = catmull([(1.3,1.84,.07),(.5,1.45,.07),(-.35,1.05,.07),(-.8,.72,.07),(-.86,.56,.07),(-.86,.48,.07)], 8)

FILL_X = TIP[0]-.06

class M: pass

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = M()
    m.grey  = mat("lack", (.055,.065,.08), .38, .0, coat=.5, bump=.04)      # Gehaeuse
    m.cut   = mat("schnitt", (.62,.64,.67), .42, .85, bump=.02)             # Schnittflaeche, gefraestes Metall
    m.inner = mat("innen", (.20,.22,.25), .45, .7)
    m.steel = mat("stahl", (.74,.76,.80), .22, 1.)
    m.alu   = mat("alu", (.50,.52,.55), .34, 1.)
    m.orange= mat("orange", (1.,.23,.015), .35, 0., coat=.4)
    m.glow  = mat("loch", (1.,.23,.015), .35, 0., emis=.6)
    m.fuel  = mat("sprit", (.0,.30,.36), .12, 0., coat=1., emis=.12)
    m.fuelp = mat("spritp", (.25,.85,.90), .2, 0., emis=.7)
    m.air   = mat("luft", (.95,.97,1.), .3, 0., emis=1.1)
    m.rubber= mat("gummi", (.018,.018,.02), .75, 0., bump=.05)
    m.body  = mat("auto", (.30,.028,.022), .28, .2, coat=1.)
    m.bench = mat("bank", (.085,.06,.042), .6, 0., bump=.08)

    back = bpy.data.objects.new("back", None); bpy.context.collection.objects.link(back)
    lid = bpy.data.objects.new("lid", None); bpy.context.collection.objects.link(lid)
    m.backE, m.lid = back, lid

    body = [p for p in PATH if p[0] <= 5.2 and p[0] > -1.9]
    spout = [p for p in PATH if p[0] <= -1.75]
    hose = [p for p in PATH if p[0] >= 5.0]
    ms = [m.grey, m.cut, m.inner]; msp = [m.alu, m.cut, m.inner]; mh = [m.rubber, m.rubber, m.inner]
    for side, par in ((1, back), (-1, lid)):
        half_shell(f"body{side}", body, side, ms, parent=par)
        half_shell(f"spout{side}", spout, side, msp, parent=par)
        half_shell(f"hose{side}", hose, side, mh, parent=par)
        # Kragen zwischen Gehaeuse und Rohr
        col = [(p[0], p[1], .70, .352) for p in PATH if -2.15 < p[0] < -1.6]
        half_shell(f"kragen{side}", col, side, [m.steel, m.cut, m.inner], parent=par, gap=-.006)
        col = [(p[0], p[1], .80, .45) for p in PATH if 4.8 < p[0] < 5.35]
        half_shell(f"kragen2{side}", col, side, [m.steel, m.cut, m.inner], parent=par, gap=-.006)
        # Membrankammer (Dose mit Deckel)
        dose = linear([(CX,1.02,.5,.12),(CX,1.16,.62,.12),(CX,1.26,CR+.08,.12),(CX,1.34,CR+.14,.12),(CX,1.345,CR+.14,CR-.02),(CX,2.16,CR+.14,CR-.02),(CX,2.165,CR+.14,.001),(CX,2.28,CR+.12,.001),(CX,2.38,CR-.02,.001)],2)
        half_shell(f"dose{side}", dose, side, ms, seg=40, parent=par, gap=-.010)
        # Huelle der Luftleitungen
        for nme, AP in (("l1", [p for p in AIR1 if p[0] > -1.75]), ("l2", AIR2)):
            half_shell(f"{nme}{side}", [(p[0], p[1], p[2]+.10, .012) for p in AP], side, [m.grey, m.cut, m.orange], seg=14, parent=par, gap=-.014)
    for nme, AP in (("k1", AIR1), ("k2", AIR2)):
        half_solid(nme, AP, m.orange, seg=12, y0=-.018)
    half_shell("k0", [(p[0], p[1], p[2]+.03, p[2]-.01) for p in AIR1 if p[0] <= -1.6], 1, [m.cut]*3, seg=12, gap=-.015)
    # Markierungsring am Loch
    import mathutils
    hx, hz = AIR1[0][0], AIR1[0][1]
    m.hole = (hx, 0, hz)
    bpy.ops.mesh.primitive_torus_add(major_radius=.14, minor_radius=.036, major_segments=40, minor_segments=14, location=(hx+.0, -.02, hz), rotation=(math.pi/2,0,0))
    m.ring = bpy.context.object; smooth(m.ring); m.ring.data.materials.append(m.glow)

    # Abzug und Buegel (voll, bleibt stehen)
    g = catmull([(4.5,-.95),(3.9,-2.0),(2.6,-2.55),(1.0,-2.35),(.1,-1.3),(.0,-.35)], 10)
    m.guard = rod("buegel", [(a,0,b) for a,b in g], .13, m.grey)
    m.pivot = bpy.data.objects.new("pivot", None); bpy.context.collection.objects.link(m.pivot); m.pivot.location = (.62,0,-.66)
    rod("bolzen", [(.62,-.34,-.66),(.62,.34,-.66)], .13, m.steel); rod("lasche", [(.62,.2,-.3),(.62,.2,-.66)], .16, m.grey)
    lv = catmull([(0,0),(.9,-.42),(2.0,-.55),(3.2,-.36)], 10)
    m.lever = rod("hebel", [(a,0,b) for a,b in lv], .15, m.steel, parent=m.pivot); m.lever.scale = (1,1.9,1)

    # Ventil: Teller, Stange mit Kerbe, Feder (fahren entlang x)
    m.valve = bpy.data.objects.new("ventil", None); bpy.context.collection.objects.link(m.valve)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.50, radius2=.26, depth=.26, location=(1.18,0,.37), rotation=(0,-math.pi/2,0)); v = bpy.context.object
    b = v.modifiers.new("b","BEVEL"); b.width=.03; b.segments=3; v.data.materials.append(m.steel); v.parent = m.valve; smooth(v)
    rod("dichtung", [(1.10+.0*i, .43*math.cos(i/24*2*math.pi), .37+.43*math.sin(i/24*2*math.pi)) for i in range(25)], .035, m.rubber, parent=m.valve)
    rod("stange", [(1.3,0,.37),(1.80,0,.36)], .105, m.steel, parent=m.valve)
    rod("stangeK", [(1.78,0,.36),(2.10,0,.355)], .05, m.steel, parent=m.valve)
    rod("stange2", [(2.08,0,.355),(2.78,0,.34)], .105, m.steel, parent=m.valve)
    # Federlager fest
    m.springfix = half_solid("lager", [(3.14,.15,.50),(3.24,.12,.50)], m.alu)
    m.spring = []
    N = 260; turns = 6
    c = bpy.data.curves.new("feder","CURVE"); c.dimensions="3D"; c.bevel_depth=.035; c.bevel_resolution=4; s = c.splines.new("POLY"); s.points.add(N-1); s.use_smooth=True
    c.materials.append(m.steel); m.springc = c; m.springN = N; m.springT = turns
    o = bpy.data.objects.new("feder", c); bpy.context.collection.objects.link(o)

    # Membran + Stift
    R = CR-.03; nr, na = 44, 64; V=[]; F=[]
    for w in (0,1):
        for i in range(nr+1):
            for k in range(na+1):
                r = R*i/nr; a = math.pi*k/na; V.append((CX+r*math.cos(a), r*math.sin(a), 0.))
    S = na+1; W = (nr+1)*S
    for w in (0,1):
        for i in range(nr):
            for k in range(na): F.append(tuple(w*W+q for q in (i*S+k,(i+1)*S+k,(i+1)*S+k+1,i*S+k+1)))
    for i in range(nr):
        for k in (0,na): F.append((i*S+k,(i+1)*S+k,W+(i+1)*S+k,W+i*S+k))
    me = bpy.data.meshes.new("membran"); me.from_pydata(V,[],F); me.materials.append(m.orange); me.update()
    m.mem = bpy.data.objects.new("membran", me); bpy.context.collection.objects.link(m.mem); smooth(m.mem); m.memR=(R,nr,na)
    m.pin = bpy.data.objects.new("stift", None); bpy.context.collection.objects.link(m.pin)
    rod("stiftS", [(CX,0,.46),(CX,0,1.72)], .07, m.orange, parent=m.pin)
    rod("stiftT", [(CX,0,1.66),(CX,0,1.71)], .30, m.steel, parent=m.pin)

    # Sprit im Kanal, Partikel
    m.fuelpath = [(p[0],p[1],p[3]-.004) for p in PATH]; m.FL = arclen(m.fuelpath)
    up = [p for p in m.fuelpath if p[0] >= .86]; dn = [p for p in m.fuelpath if p[0] <= .92]
    m.fuelup = half_solid("spritR", up, m.fuel, y0=.012); m.fueldn = half_solid("spritL", dn, m.fuel, y0=.012)
    import random; random.seed(4)
    m.fp = []
    for i in range(150):
        o = sphere(f"fp{i}", random.uniform(.022,.042), m.fuelp); m.fp.append((o, random.random(), random.uniform(-.8,.8)))
    m.ap = []
    for i in range(46): m.ap.append((sphere(f"ap{i}", .05, m.air), i/46))
    m.ap2 = []
    for i in range(18): m.ap2.append((sphere(f"aq{i}", .042, m.air), i/18))

    # Einfuellrohr des Autos, hintere Haelfte + Blech
    f = linear([(FILL_X,-2.15,1.22,1.02),(FILL_X,-2.3,1.12,.92),(FILL_X,-2.6,1.06,.92),(FILL_X,-5.2,1.06,.92)],6)+catmull([(FILL_X,-5.3,1.06,.92),(FILL_X+.15,-6.2,1.06,.92),(FILL_X+.9,-7.4,1.06,.92),(FILL_X+2.2,-8.3,1.06,.92)],8)
    half_shell("einfuell", f, 1, [m.rubber, m.cut, m.inner], seg=36)
    # Sprit im Rohr: Einheits-Halbzylinder, Oberkante per Skalierung
    m.pool = half_solid("pegel", [(FILL_X,-1.,.915),(FILL_X,-.5,.915),(FILL_X,0.,.915)], m.fuel, seg=36, y0=.01)
    m.stream = half_solid("strahl", [(0,-k/23,.2) for k in range(24)], m.fuel, seg=18, y0=.02); smooth(m.stream)
    m.bub = [(sphere(f"b{i}", random.uniform(.03,.07), m.fuelp), random.uniform(-.6,.6), random.random()) for i in range(26)]
    return m

def diaph(m, lift, latch=0.):
    """lift 0 = unten (Ruhe), 1 = hochgezogen"""
    R, nr, na = m.memR; me = m.mem.data; S = na+1; n = 0; z0 = 1.62; h = -.02 + .42*lift
    co = []
    for w in (0,1):
        for i in range(nr+1):
            r = i/nr; prof = 1 if r < .32 else (1-((r-.32)/.68)**2)**2 if r < 1 else 0
            wav = .035*math.sin(r*22)*(1 if r > .35 else 0)*(1-lift*.6)
            for k in range(S):
                v = me.vertices[n].co; co += [v.x, v.y, z0 + h*prof + wav + (.05 if w else 0)]; n += 1
    me.vertices.foreach_set("co", co); me.update()
    m.pin.location.z = h - .055*latch*(1-min(1,lift*4))

def set_spring(m, xv):
    x0 = 1.34+xv; x1 = 3.12; pts = m.springc.splines[0].points; N = m.springN; co = []
    for i in range(N):
        t = i/(N-1); a = t*m.springT*2*math.pi; x = x0+(x1-x0)*t; z = .37-.05*(x-1.3)/1.8
        co += [x, .30*math.cos(a), z+.30*math.sin(a), 1]
    pts.foreach_set("co", co); m.springc.update_tag()

def set_stream(m, x0, top, bot, t):
    co = []
    for k in range(24):
        d = (top-bot)*(k/23)**1.5; q = 1-math.exp(-d*2.2)
        cx = x0-.17*q; r = .255-.075*q+.008*math.sin(d*7-t*22)*min(1,d*2)
        for a in range(19): co += [cx+r*math.cos(math.pi*a/18), .02+r*math.sin(math.pi*a/18), top-d]
    m.stream.data.vertices.foreach_set("co", co); m.stream.data.update()
