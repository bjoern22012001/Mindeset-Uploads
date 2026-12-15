from stage import *
import random
SET = os.environ["SET"]
bpy.ops.wm.read_factory_settings(use_empty=True)
G = dict(
 grey=Z.mat("lack",(.055,.065,.08),.38,.0,coat=.5), cut=Z.mat("schnitt",(.62,.64,.67),.42,.85), inner=Z.mat("innen",(.20,.22,.25),.45,.7), steel=Z.mat("stahl",(.74,.76,.80),.22,1.), alu=Z.mat("alu",(.5,.52,.55),.34,1.),
 orange=Z.mat("orange",(1.,.23,.015),.35,coat=.4), glow=Z.mat("loch",(1.,.23,.015),.35,emis=.8), fuel=Z.mat("sprit",(.0,.30,.36),.2,coat=.3,emis=.12), fuelp=Z.mat("spritp",(.25,.85,.90),.2,emis=.7), air=Z.mat("luft",(.95,.97,1.),.3,emis=1.1),
 rubber=Z.mat("gummi",(.018,.018,.02),.75), coal=Z.mat("kohle",(.012,.012,.014),.55), wet=Z.mat("nass",(.0,.20,.25),.15,coat=1.,emis=.10), wood=Z.mat("holz",(.16,.075,.032),.55), red=Z.mat("rot",(.35,.03,.02),.35,coat=.6), green=Z.mat("gruen",(.02,.16,.07),.35,coat=.6), water=Z.mat("wasser",(.03,.20,.42),.45,emis=.10), white=Z.mat("keramik",(.72,.73,.74),.25,coat=.7), black=Z.mat("schwarz",(.02,.021,.024),.3,coat=.7), vap=Z.mat("dampf",(.80,.92,.95),.4,emis=.8))
shots = {}; stills = {}
def hide(o,h): o.hide_render = bool(h)
def shell(name, pts, a, b, c, n=10, seg=30, smoothp=True, y0=0., side=1): return Z.half_shell(name, Z.catmull(pts,n) if smoothp else Z.linear(pts,n), side, [a,b,c], seg=seg, gap=y0)
def cyl(r, d, loc, rot, mt, bev=.03, v=64):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); o = bpy.context.object; o.data.materials.append(mt)
    b = o.modifiers.new("b","BEVEL"); b.width = bev; b.segments = 3; b.limit_method = "ANGLE"; Z.smooth(o)
    e = o.modifiers.new("e","WEIGHTED_NORMAL") ; return o
def lathe(prof, mt, loc=(0,0,0), n=72, rot=(0,0,0)):
    V=[];F=[]
    for r,z in prof:
        for k in range(n): a=2*math.pi*k/n; V.append((r*math.cos(a), r*math.sin(a), z))
    for i in range(len(prof)-1):
        for k in range(n): F.append((i*n+k, i*n+(k+1)%n, (i+1)*n+(k+1)%n, (i+1)*n+k))
    o = Z.obj("lathe", V, F, [mt]); Z.smooth(o); o.location = loc; o.rotation_euler = rot; return o
def along(path, L, u): return Z.at(path, L, max(0,min(1,u))*L[-1])[:2]

if SET == "tank":
    s = stage(1.25, 6.5, (1.5,.6)); TX0, TX1, TZ, TR = -4.4, 2.6, -2.25, 1.62
    prof = []
    for k in range(13):
        a = math.pi/2*k/12; prof.append((TX0-.0+(-.9)*math.cos(a), .72+.90*math.sin(a)))
    body = [(x, TZ, r+.10, max(.002, r)) for x, r in prof] + [(x, TZ, r+.10, max(.002, r)) for x, r in [(TX1+.9*math.cos(math.pi/2*(12-k)/12), .72+.90*math.sin(math.pi/2*(12-k)/12)) for k in range(13)]]
    body = [(body[0][0]-.1, TZ, .72, .002)]+[(body[0][0]-.001,TZ,.82,.002)]+body+[(body[-1][0]+.001,TZ,.82,.002),(body[-1][0]+.1,TZ,.72,.002)]
    Z.half_shell("tank", body, 1, [G["grey"],G["cut"],G["inner"]], seg=44)
    inner = [(p[0], p[3]) for p in body if p[3] > .01]
    # Sprit im Tank: Fuellstand verformbar
    K = 26; V=[(0,0,0)]*(len(inner)*(K+2)); F=[]; R=K+2
    for i in range(len(inner)-1):
        for k in range(K+1): F.append((i*R+k,(i+1)*R+k,(i+1)*R+k+1,i*R+k+1))
        F.append((i*R+K+1,(i+1)*R+K+1,(i+1)*R,i*R))
    F += [tuple(range(R)), tuple((len(inner)-1)*R+k for k in range(R))]
    me = bpy.data.meshes.new("tsprit"); me.from_pydata([(i*.01,k*.01,(i+k)*.01) for i in range(len(inner)) for k in range(R)], [], F); me.materials.append(G["fuel"]); tf = bpy.data.objects.new("tsprit", me); bpy.context.collection.objects.link(tf)
    def tanklevel(lv):
        co = []
        for x, r in inner:
            r -= .004; am = math.asin(max(-1, min(1, (lv-TZ)/r)))
            for k in range(K+1): a = -math.pi/2+(am+math.pi/2)*k/K; co += [x, .012+r*math.cos(a), TZ+r*math.sin(a)]
            co += [x, .012, TZ+r*math.sin(am)]
        me.vertices.foreach_set("co", co); me.update()
    # Einfuellrohr
    fp = [(-3.7,-1.0,.52,.42),(-4.1,-.1,.52,.42),(-5.0,1.2,.52,.42),(-5.9,2.2,.52,.42),(-6.4,2.7,.60,.48),(-6.75,3.05,.85,.70)]; shell("rohr", fp, G["rubber"], G["cut"], G["inner"], y0=-.004)
    FP = Z.catmull(fp, 10); FL = Z.arclen(FP)
    # Spruetzrohr der Zapfpistole steckt drin
    shell("spitze", [(-5.75,2.0,.28,.21),(-6.2,2.5,.28,.21),(-6.75,3.1,.28,.21),(-7.4,3.6,.28,.21),(-8.4,4.0,.28,.21),(-9.6,4.1,.5,.21)], G["alu"], G["cut"], G["inner"], y0=-.010)
    spf = Z.half_solid("spf", Z.catmull([(-5.75,2.0,.205),(-6.2,2.5,.205),(-6.75,3.1,.205),(-7.4,3.6,.205),(-8.4,4.0,.205),(-9.6,4.1,.205)],10), G["fuel"], y0=-.008)
    # Entlueftung zum Filter
    vp = [(1.3,-.70,.24,.13),(1.3,.0,.24,.13),(1.5,.75,.24,.13),(2.3,1.25,.24,.13),(3.3,1.35,.24,.13),(3.75,1.35,.24,.13)]; shell("vent", vp, G["alu"], G["cut"], G["inner"], y0=-.004); VP = Z.catmull(vp,10); VL = Z.arclen(VP)
    ventfuel = []
    for i in range(0,len(VP)-1):
        ventfuel.append(Z.half_solid(f"vf{i}", [VP[i][:2]+(.126,), VP[i+1][:2]+(.126,)], G["fuel"], seg=10, y0=-.002))
    # Filterbehaelter
    CXF, CZF, CRF = 4.75, 1.55, 1.05
    can = Z.linear([(CXF,.18,.75,.002),(CXF,.28,CRF+.02,.002),(CXF,.36,CRF+.12,.002),(CXF,.365,CRF+.12,CRF),(CXF,2.72,CRF+.12,CRF),(CXF,2.725,CRF+.12,.16),(CXF,2.86,CRF+.02,.16),(CXF,2.95,.5,.16),(CXF,3.2,.28,.16)],2)
    Z.half_shell("filter", can, 1, [G["orange"],G["orange"],G["inner"]], seg=40, gap=-.002)
    random.seed(3); coal = []
    z = .50
    row = 0
    while z < 2.45:
        x = -CRF+.15+(row%2)*.12
        while x < CRF-.12:
            coal.append((x+random.uniform(-.03,.03), random.uniform(.0,.12), z+random.uniform(-.03,.03))); coal.append((x+random.uniform(-.05,.05), random.uniform(.2,.34), z+random.uniform(-.05,.05))); x += .235
        z += .20; row += 1
    cm = bpy.data.meshes.new("k"); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.135); bm.to_mesh(cm); bm.free(); cm.materials.append(G["coal"]); cm2 = cm.copy(); cm2.materials[0] = G["wet"]
    for mm in (cm,cm2):
        for p in mm.polygons: p.use_smooth = True
    cob = []
    for x,y,z in coal:
        if x*x+y*y > (CRF-.1)**2: continue
        o = bpy.data.objects.new("k", cm); bpy.context.collection.objects.link(o); o.location = (CXF+x,y,z); o.scale = (random.uniform(.8,1.1),)*3; cob.append((o,x,z))
    # Leitung zum Motor
    pp = [(CXF,3.05,.22,.12),(CXF,3.55,.22,.12),(5.6,4.0,.22,.12),(7.2,4.0,.22,.12),(8.0,3.5,.22,.12),(8.15,2.6,.22,.12)]; shell("spuel", pp, G["alu"], G["cut"], G["inner"], y0=-.006); PP = Z.catmull(pp,10); PL = Z.arclen(PP)
    Z.box("motor",(2.7,1.6,1.7),(8.4,.6,.55),G["grey"],.15); Z.box("kopf",(2.5,1.4,.55),(8.4,.6,1.7),G["alu"],.12); Z.box("deckel",(2.2,1.1,.35),(8.4,.6,2.1),G["red"],.14); Z.box("wanne",(2.2,1.3,.5),(8.4,.6,-.5),G["black"],.15)
    cyl(.42,.16,(7.75,-.28,.3),(math.pi/2,0,0),G["steel"]); cyl(.28,.16,(8.9,-.28,.75),(math.pi/2,0,0),G["steel"]); cyl(.10,.2,(7.75,-.34,.3),(math.pi/2,0,0),G["rubber"])
    vd = [(Z.sphere(f"v{i}", random.uniform(.05,.085), G["vap"]), random.random(), random.uniform(-1,1), random.random()) for i in range(90)]
    pd = [(Z.sphere(f"p{i}", .07, G["vap"]), i/16) for i in range(16)]
    cv = [(Z.sphere(f"c{i}", .055, G["vap"]), random.choice(cob)) for i in range(60)]
    FULL = TZ+.78; nobump()
    def T(t, lv=FULL, vap=0., purge=0., vf=0., wet=-1., stuck=0., loop=4., sp=False, rise=0.):
        tanklevel(lv); hide(spf, not sp)
        for o,u,w,u2 in vd:
            if vap <= 0: hide(o,True); continue
            p = (u+t/loop) % 1
            if p < .45: q = p/.45; x0 = -1.2+w*3.4; x = lerp(x0, 1.3, q**2.2); top = TZ+TR-.12; z = lerp(lv+.05, min(top, -.75+.0), q**.8); z = min(z, TZ+TR*.96); o.location = (x, .02+.1*u2, z)
            else: q = (p-.45)/.55; x,z = along(VP,VL,q); o.location = (x,-.02,z)
            hide(o,False); o.scale = (min(1,p*8)*vap,)*3
        for o,u in pd:
            hide(o, purge <= 0); x,z = along(PP,PL,(u+t/loop*2/1)%1 if purge>0 else 0); o.location = (x,-.03,z); o.scale = (max(.01,purge),)*3
        for j,(o,c) in enumerate(cv):
            f = stuck*60-j; hide(o, f <= 0); c0 = c[0]; o.location = (c0.location.x+.06, c0.location.y-.15, c0.location.z+.05); o.scale = (max(.01,min(1,f)),)*3
        for i,o in enumerate(ventfuel): hide(o, i/len(ventfuel) >= vf)
        for o,x,z in cob: o.data = cm2 if z < wet+.12*math.sin(x*5) else cm
    WIDE = ((1.5,0,.55),26.0,-3,6); FILT = ((4.3,0,1.6),8.6,6,5); ENG = ((6.4,0,2.0),12.5,4,6); TNK = ((-1.0,0,-1.6),13.5,-5,6)
    def t1(t): T(t); camlerp(s, ((-2.2,0,.2),19.,-14,8), WIDE, ss(0,4.6,t))
    shots["t1"] = (t1, 5.)
    def t2(t): T(t, vap=1., stuck=.6); camlerp(s, ((1.6,0,.1),15.5,0,6), ((1.6,0,.1),15.5,0,6), 0)
    shots["t2"] = (t2, 4.)
    def t3(t): T(t, purge=1., stuck=.6, loop=3.); look(s, *ENG)
    shots["t3"] = (t3, 3.)
    def t4(t):
        e = ss(0,2.2,t); vf = ss(1.7,3.6,t)*1.02; wet = lerp(.3,2.6,ss(3.3,7.4,t)); T(t, lv=lerp(FULL, TZ+TR*.985, e), vf=vf, wet=wet, sp=t<2.4, stuck=.6*(t<3.4)); camlerp(s, ((.6,0,-.2),17.,-4,6), FILT, ss(1.6,4.6,t))
    shots["t4"] = (t4, 8.)
    def t6(t): T(t, lv=lerp(TZ+.62, TZ+.86, ss(.5,3.4,t))); look(s, *TNK)
    shots["t6"] = (t6, 4.)
    def k1(): T(0, lv=TZ+.62); look(s, *TNK)
    def k2(): T(0, lv=TZ+TR*.985, sp=False); look(s, *TNK)
    def k3(): T(0, stuck=1.); look(s, (4.75,0,1.7), 6.6, 8, 4)
    def k4(): T(0, lv=TZ+TR*.985, vf=1.1, wet=3.); look(s, (4.75,0,1.7), 6.4, -9, 4)
    stills.update(k1=k1,k2=k2,k3=k3,k4=k4)
if SET == "kasten":
    s = stage(1.1, 6., (0,1)); bx = lambda n,sz,l,mt: Z.box(n,sz,l,mt,.06)
    bx("r",(7.4,.2,5.2),(0,1.6,.2),G["white"]); bx("l",(.2,1.7,5.2),(-3.6,.75,.2),G["white"]); bx("re",(.2,1.7,5.2),(3.6,.75,.2),G["white"]); bx("b",(7.4,1.7,.2),(0,.75,-2.4),G["white"]); bx("d",(7.8,1.9,.28),(0,.75,2.95),G["white"]); cyl(.42,.18,(0,.75,3.16),(0,0,0),G["steel"])
    wat = Z.box("wasser",(1,1,1),(0,0,0),G["water"],.0); Z.rod("zulauf",[(-3.9,.75,1.75),(-2.2,.75,1.75)],.16,G["steel"]); bx("ventil",(.7,.6,.7),(-2.35,.6,1.75),G["alu"]); cyl(.22,4.6,(2.2,.8,.0),(0,0,0),G["grey"]); cyl(.5,.35,(2.2,.8,-2.15),(0,0,0),G["rubber"])
    piv = bpy.data.objects.new("p",None); bpy.context.collection.objects.link(piv); piv.location = (-2.1,.15,1.55); Z.rod("arm",[(0,0,0),(3.1,0,0)],.07,G["steel"],parent=piv); fl = Z.sphere("schwimmer",.62,G["orange"],parent=piv); fl.location = (3.5,0,0)
    Z.smooth(fl); jet = cyl(.11,1.,(0,0,0),(0,0,0),G["water"],.0); nobump()
    def H(lv, on=True):
        wat.scale = (6.98,1.35,lv+2.3); wat.location = (0,.8,(lv-2.3)/2); a = math.asin(max(-.95,min(.6,(lv+.05-1.55)/3.5))); piv.rotation_euler = (0,-a,0); hide(jet, not on); z0, z1 = 1.45, lv; jet.scale = (1,1,max(.05,z0-z1)); jet.location = (-2.5,.35,(z0+z1)/2)
    def h2(t): e = ss(-1.5,4.2,t); lv = lerp(-1.75,1.28,e); H(lv, t < 4.1); camlerp(s, ((0,0,.3),15.5,-10,7), ((-.3,0,.5),13.5,-4,6), t/5)
    shots["h2"] = (h2, 5.)
if SET == "rampe":
    s = stage(1.25, 8., (0,2.)); 
    for i in range(9): Z.box(f"b{i}",(1.9,6.,.3),(-8+i*2.0,1.,-2.55),G["wood"],.05)
    Z.box("k",(18.5,.3,.7),(0,-2.1,-2.75),G["steel"],.05)
    def barrel(x,y,mt,open_=True):
        p = [(0,-2.35),(1.0,-2.35),(1.06,-2.28),(1.06,-1.35),(1.12,-1.28),(1.06,-1.2),(1.06,-.35),(1.12,-.28),(1.06,-.2),(1.06,.72),(1.0,.8),(.95,.74),(0,.74)]; lathe(p,mt,(x,y,0)); cyl(.17,.1,(x+.55,y-.2,.78),(0,0,0),G["steel"],.02); return
    cols = [G["red"],G["grey"],G["red"],G["green"],G["red"]]
    for i,x in enumerate((-5.6,-3.0,-.4,2.2,4.8)): barrel(x,.2,cols[i])
    for i,x in enumerate((-4.3,-1.7,.9,3.5)): barrel(x,2.9,G["grey"] if i%2 else G["red"])
    Z.rod("schlauch",[(a,-.0,b) for a,b in [p[:2] for p in Z.catmull([(9.5,3.6),(6.5,2.0),(4.0,2.4),(1.6,3.2),(.45,2.9),(.15,1.7)],10)]],.17,G["rubber"]); Z.rod("rohr",[(.15,0,1.8),(.15,0,.7)],.12,G["steel"]); nobump()
    def h1(): look(s,(-.2,0,.1),17.5,-16,9)
    def h1b(): look(s,(.2,0,1.2),8.0,14,12)
    stills.update(h1=h1,h1b=h1b)
if SET == "rohre":
    s = stage(1.1, 6., (0,.5))
    def tube(x,ro,ri,mt,col):
        Z.half_shell("t",[(x,-3.2,ro,ri),(x,1.6,ro,ri)],1,[mt]*3,seg=40); Z.half_shell("t2",[(x,-3.2,ro,ri),(x,1.6,ro,ri)],-1,[mt]*3,seg=40)
        for sd in (1,-1): Z.half_shell("c",[(x,-3.2,ro+.28,ro-.02),(x,-1.7,ro+.28,ro-.02)],sd,[col]*3,seg=40)
        bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.05,location=(x,-ro-.0,1.15),rotation=(math.pi/2,0,0)); r = bpy.context.object; r.data.materials.append(G["glow"]); Z.smooth(r); cyl(.15,.05,(x,-ro-.0,1.15),(math.pi/2,0,0),G["rubber"],.0)
    tube(-2.1,1.25,1.02,G["alu"],G["black"]); tube(2.1,1.05,.82,G["alu"],G["green"]); nobump()
    def d1(): look(s,(0,0,-.2),12.5,0,24)
    stills.update(d1=d1)
if SET == "regal":
    s = stage(1.1, 2.2, None); Z.box("rw",(15,.3,9),(0,1.9,0),G["wood"],.05)
    for z in (-2.0,1.9): Z.box(f"br{z}",(14,2.1,.28),(0,.7,z),G["wood"],.05)
    for i in range(5): Z.box(f"sch{i}",(1.5,.06,.42),(-5.0+i*2.5,-.38,-2.0),G["white"] if i==0 else G["grey"],.02)
    for i in range(1,5): cyl(.62,.05,(-5.0+i*2.5,.6,-1.84),(0,0,0),G["grey"],.01)
    e = bpy.data.objects.new("teil",None); bpy.context.collection.objects.link(e)
    bpy.ops.mesh.primitive_torus_add(major_radius=.62,minor_radius=.17,major_segments=64,minor_segments=24,rotation=(math.pi/2,0,0)); r = bpy.context.object; r.data.materials.append(G["glow"]); Z.smooth(r); r.parent = e
    so = cyl(.34,.12,(0,0,-.86),(0,0,0),G["steel"]); so.parent = e
    # Wasserkocher als Ausblick
    kx = -2.5; ks = bpy.data.objects.new("kocher",None); bpy.context.collection.objects.link(ks)
    parts = [lathe([(0,-1.85),(.95,-1.85),(1.0,-1.75),(1.0,-1.6),(.96,-1.55)],G["black"]), lathe([(.96,-1.55),(.93,-.9),(.82,-.1),(.72,.45),(.70,.52),(.0,.60)],G["steel"]), lathe([(0,.58),(.66,.56),(.60,.70),(.1,.78),(.1,.86),(.14,.92),(0,.98)],G["black"])]
    hd = Z.rod("griff",[(a,0,b) for a,b in [p[:2] for p in Z.catmull([(.70,.45),(1.25,.45),(1.42,0),(1.35,-.8),(.95,-1.3)],10)]],.12,G["black"]); sp = Z.rod("tuelle",[(-.68,0,.2),(-1.05,0,.48)],.16,G["steel"])
    for o in parts+[hd,sp]: o.parent = ks
    ks.location = (kx+.0,.45,0); nobump(); ks.scale = (.95,.95,.95)
    def r1(t):
        hide_k = True
        for o in ks.children: hide(o, True)
        z0 = -1.86+.92; h = 3.2*max(0,1-(t/.75)**2) if t < .75 else .35*max(0,1-((t-.95)/.2)**2)*(t<1.15); e.location = (-5.0,.5,z0+h); e.rotation_euler = (0,0,math.radians(25)*math.exp(-t*1.2)*math.cos(t*5)); camlerp(s, ((-4.3,0,-.9),6.6,8,5), ((-1.2,0,-.4),12.5,4,7), ss(1.4,4.8,t))
    shots["r1"] = (r1, 5.)
    def r2():
        for o in ks.children: hide(o, False)
        e.location = (-5.0,.5,-.94); e.rotation_euler=(0,0,0); look(s,(-3.3,0,-.75),8.2,6,5)
    stills.update(r2=r2)
if __name__ == "__main__": run(s, shots, stills)
