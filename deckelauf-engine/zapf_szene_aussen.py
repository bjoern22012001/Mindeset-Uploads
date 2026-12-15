"""Animation + Render. Aufruf: scene.py still t1,t2.. | scene.py range a b out"""
import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import model as Z
W, H = int(os.environ.get("RW", 1280)), int(os.environ.get("RH", 720)); SPP = int(os.environ.get("SPP", 24)); FPS = 24
T = json.load(open(os.path.join(os.path.dirname(__file__), "timing.json")))

def ss(a, b, x):
    if b <= a: return float(x >= a)
    x = max(0., min(1., (x-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
def lerp(a, b, t): return a+(b-a)*t

m = Z.build(); S = bpy.context.scene
# ---------- Bühne ----------
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 5.5, 0), rotation=(math.pi/2,0,0)); wall = bpy.context.object
wall.data.materials.append(Z.mat("wand", (.020,.027,.036), .85, 0.))
world = bpy.data.worlds.new("w"); S.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (.05,.065,.085,1); world.node_tree.nodes["Background"].inputs[1].default_value = .55
def area(loc, tgt, size, power, col):
    l = bpy.data.lights.new("a","AREA"); l.energy = power; l.color = col; l.shape = "RECTANGLE"; l.size = size[0]; l.size_y = size[1]
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
area((-6,-9,8),(0,0,0),(5,5),1500,(1.,.80,.60))      # warmes Hauptlicht
area((9,-7,3),(1,0,0),(2,7),620,(.62,.80,1.))         # kuehle Kante
area((0,-3,9),(0,1,0),(12,2),700,(1.,.93,.85))        # Streiflicht oben
area((-5,-8,-7),(-5,0,-4),(4,3),330,(.8,.9,1.)).visible_glossy = False       # Tankstutzen aufhellen
area((1.5,1.6,.3),(1.5,5.5,.6),(3.5,1.5),330,(1.,.55,.28))   # warmer Hof hinter der Pistole
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("c")); bpy.context.collection.objects.link(cam); S.camera = cam
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .9

S.render.engine = "CYCLES"; c = S.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.use_light_tree = False; c.sampling_pattern = 'BLUE_NOISE'
c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = int(os.environ.get("MB",2)); c.diffuse_bounces = 1; c.glossy_bounces = 2; c.denoising_quality = "FAST"; c.denoising_prefilter = "FAST"; c.transmission_bounces = 0
c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3.; S.render.use_persistent_data = True
S.render.threads_mode = "AUTO"; S.render.resolution_x = W; S.render.resolution_y = H
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 95
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .55

for mm in bpy.data.materials:
    nt = mm.node_tree
    for n in list(nt.nodes):
        if n.type in ("BUMP","TEX_NOISE"): nt.nodes.remove(n)
# ---------- Kamera: (t, Ziel, Abstand, azimut, hoehe) ----------
K = [(T["start"],(.4,0,-.55),20.5,-16,9),(T["deckel"]-.1,(.5,0,-.5),18.5,-10,7),(T["deckel"]+1.6,(.2,0,-.5),19.5,-6,6),(T["sensor"]+1.6,(1.3,0,.75),9.6,9,5),
     (T["loch"]-.3,(-1.5,0,.1),11.,4,4),(T["spitze"],(-5.5,0,-2.9),5.6,-14,3),(T["solange"],(-5.2,0,-2.7),6.6,-9,3),(T["saugt"]+.7,(-3.3,0,-.5),10.6,-5,4),(T["luftan"]+.5,(-.6,0,.75),8.6,2,4),
     (T["steigt"]+.5,(-5.5,0,-3.1),7.2,-12,4),(T["keine"]+.5,(-5.3,0,-2.8),6.0,-8,3),(T["unterdruck"]+.3,(1.5,0,1.35),7.2,10,7),(T["ventil"],(1.6,0,.8),6.6,6,4),(T["zu"]+.45,(1.35,0,.7),6.2,2,3),(T["zu"]+1.7,(.2,0,-.6),18.5,-7,6),(T["ende"]+.1,(.2,0,-.6),18.0,-5,6)]
def camera(t):
    k = max(0, min(len(K)-2, sum(1 for q in K if q[0] <= t)-1)); a, b = K[k], K[k+1]; e = ss(a[0], b[0], t)
    tg = [lerp(a[1][i], b[1][i], e) for i in range(3)]; d, az, el = (lerp(a[i], b[i], e) for i in (2,3,4))
    az, el = math.radians(az), math.radians(el)
    p = Vector((tg[0]+d*math.sin(az)*math.cos(el), -d*math.cos(az)*math.cos(el), tg[2]+d*math.sin(el)))
    cam.location = p; cam.rotation_euler = (Vector(tg)-p).to_track_quat("-Z","Y").to_euler()
    cam.data.lens = 46; cam.data.dof.focus_distance = d

# ---------- Zustand ----------
TIPZ = Z.TIP[1]; HZ = m.hole[2]
def valve_open(t):  # 1 offen
    if t < T["fluss"]: return ss(T["fluss"]-.5, T["fluss"], t)
    s = T["zu"]
    if t < s: return 1.
    x = (t-s)/.085; return max(0., 1-x*x) if x < 1 else abs(math.sin((x-1)*1.5))*.06*math.exp(-(x-1)*.9)
def level(t):  # Oberkante Sprit im Einfuellrohr
    lo = -6.3; mid = -4.6
    if t < T["fluss"]: return lo
    if t < T["steigt"]: return lerp(lo, mid, (t-T["fluss"])/(T["steigt"]-T["fluss"]))
    return lerp(mid, HZ+.13, ss(T["steigt"]-.3, T["keine"]-.25, t)) + (.02*math.sin(t*5) if t < T["zu"]+1 else 0)
def lift(t):
    if t < T["fluss"]: return 0.
    flat = .10*math.sin(t*7)*.25+.06
    e = ss(T["unterdruck"]+.35, T["zu"]-.12, t)
    back = 1-ss(T["zu"]+1.2, T["zu"]+2.2, t)*.0
    return lerp(flat, 1., e)*back
# Wegintegral der Stroemung
DT = 1/60; ACC = [0.]
def flow(t): return valve_open(t)
for i in range(int(60*(T["ende"]+2))): ACC.append(ACC[-1]+flow(i*DT)*DT)
def travelled(t): i = max(0, min(len(ACC)-2, int(t/DT))); return ACC[i]+(ACC[i+1]-ACC[i])*(t/DT-i)
AACC = [0.]
def airflow(t): return flow(t)*(1-ss(T["keine"]-.4, T["keine"]+.05, t))
for i in range(int(60*(T["ende"]+2))): AACC.append(AACC[-1]+airflow(i*DT)*DT)
def atrav(t): i = max(0, min(len(AACC)-2, int(t/DT))); return AACC[i]
# Volumen-Parametrisierung: Tempo ~ 1/r^2
import bisect
VOL = [0.]
for a, b, la, lb in zip(m.fuelpath, m.fuelpath[1:], m.FL, m.FL[1:]): VOL.append(VOL[-1]+(lb-la)*max(.10, ((a[2]+b[2])/2)**2))
def s_of_vol(v):
    i = max(0, min(len(VOL)-2, bisect.bisect_right(VOL, v)-1)); return m.FL[i]+(m.FL[i+1]-m.FL[i])*(v-VOL[i])/max(1e-9, VOL[i+1]-VOL[i])
A1 = Z.arclen(Z.AIR1); A2 = Z.arclen(Z.AIR2)
def hide(o, h): o.hide_render = h

def state(t):
    camera(t)
    d = T["deckel"]; e = ss(d, d+1.15, t)
    # Deckel: klappt vor und faehrt nach unten aus dem Bild
    e2 = ss(d+.55, d+1.75, t)
    m.lid.location = (0, -2.6*e-2.2*e2, -9.5*e2*e2 + .25*math.sin(e*math.pi)); m.lid.rotation_euler = (math.radians(38*e+30*e2), 0, 0)
    gone = t > d+1.8
    for o in m.lid.children: hide(o, gone)
    vo = valve_open(t); vx = .34*vo-.13; m.valve.location.x = vx; Z.set_spring(m, vx)
    Z.diaph(m, lift(t), vo); m.pivot.rotation_euler = (0, math.radians(-13*(vo if t < T["zu"] else vo)), 0)
    # Sprit
    started = t > T["fluss"]-.3; hide(m.fuelup, False); hide(m.fueldn, not started or t > T["zu"]+1.1)
    vt = travelled(t); tot = VOL[-1]
    for o, u, w in m.fp:
        v = (u*tot + vt*1.05) % tot; s = s_of_vol(v); x, z, r = Z.at(m.fuelpath, m.FL, s); x2, z2, _ = Z.at(m.fuelpath, m.FL, s+.02)
        tx, tz = x2-x, z2-z; L = math.hypot(tx, tz) or 1; nx, nz = -tz/L, tx/L
        if x < -1.2: w = -.25+(w+.8)*.62
        o.location = (x+nx*r*w, -.005, z+nz*r*w); sp = flow(t)/max(.1, r*r)
        st = 1+min(5., sp*.32); o.scale = (st, .6, 1); o.rotation_euler = (0, -math.atan2(tz, tx), 0)
        hide(o, (x < .9 and not started) or (x < .9 and t > T["zu"]+.5))
    af = airflow(t); av = atrav(t)
    for o, u in m.ap:
        s = (u*A1[-1] + av*3.0) % A1[-1]; x, z, _ = Z.at(Z.AIR1, A1, s); o.location = (x, -.03, z); hide(o, not started or af < .02 and t > T["keine"])
        o.scale = (1,1,1)
    for o, u in m.ap2:
        s = (u*A2[-1] + av*3.0) % A2[-1]; x, z, _ = Z.at(Z.AIR2, A2, s); o.location = (x, -.03, z); hide(o, not started or af < .02 and t > T["keine"])
    lv = level(t); m.pool.location = (0,0,lv)
    # Pfad z 0..-1 -> strecken, damit der Boden im Dunkeln liegt
    m.pool.scale = (1,1,6)
    stream = started and t < T["zu"]+.35 and lv < TIPZ-.05
    hide(m.stream, not stream)
    if stream: Z.set_stream(m, Z.TIP[0]+.06, TIPZ+.12, lv-.1, t)
    for o, x, u in m.bub:
        act = started and t < T["zu"]+.2; p = (u+t*1.3) % 1
        o.location = (Z.FILL_X+x*(.4+p*.8), -.0, min(lv-.05, lv-1.0*(1-p))); hide(o, not act or (stream and lv < -6))
    g = .6+1.6*(ss(T["loch"], T["loch"]+.4, t)*(1-ss(T["saugt"], T["luftan"], t)))*(.6+.4*math.sin(t*6)) + (1.5 if T["keine"]-.3 < t < T["unterdruck"] else 0)
    m.glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = g
    k = 1+.25*ss(T["loch"], T["spitze"], t)*(1-ss(T["saugt"], T["luftan"], t))*(.5+.5*math.sin(t*6)); m.ring.scale = (k,k,k)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        for t in sys.argv[2].split(","):
            t0 = time.time(); state(float(t)); S.render.filepath = f"st_{float(t):05.2f}.jpg"; bpy.ops.render.render(write_still=True); print("STILL", t, round(time.time()-t0,1), flush=True)
    elif mode == "anchors":
        from bpy_extras.object_utils import world_to_camera_view as w2c
        P = {"loch":m.hole,"luft":(Z.AIR1[len(Z.AIR1)//2][0],0,Z.AIR1[len(Z.AIR1)//2][1]),"eng":(-.85,0,.2),"membran":(Z.CX-.62,0,1.95),"ventil":(1.0,0,.0)}
        out = []
        for f in range(int(T["ende"]*FPS)+2):
            tt = f/FPS; P['membran'] = (Z.CX-.36,-.0,1.66-.02+.42*lift(tt)); P['ventil'] = (1.13+.34*valve_open(tt)-.13,-.3,.2)
            camera(tt); bpy.context.view_layer.update(); out.append({k:[round(v,4) for v in w2c(S, cam, Vector(p))[:2]] for k,p in P.items()})
        json.dump(out, open("anchors.json","w")); print("ok", len(out))
    else:
        a, b, step = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); out = sys.argv[5]; os.makedirs(out, exist_ok=True)
        for f in range(a, b, step):
            p = f"{out}/{f:05d}.jpg"
            if os.path.exists(p): continue
            state(f/FPS); S.render.filepath = out+"/tmp_%d.jpg" % a; bpy.ops.render.render(write_still=True); os.rename(S.render.filepath, p)
