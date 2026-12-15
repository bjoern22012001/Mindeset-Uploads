from stage import *
import bisect, random
m = Z.build(); s = stage(); nobump()
TIPZ = Z.TIP[1]; HZ = m.hole[2]; HX = m.hole[0]
VOL = [0.]
for a, b, la, lb in zip(m.fuelpath, m.fuelpath[1:], m.FL, m.FL[1:]): VOL.append(VOL[-1]+(lb-la)*max(.10, ((a[2]+b[2])/2)**2))
TOT = VOL[-1]
def s_of_vol(v):
    i = max(0, min(len(VOL)-2, bisect.bisect_right(VOL, v)-1)); return m.FL[i]+(m.FL[i+1]-m.FL[i])*(v-VOL[i])/max(1e-9, VOL[i+1]-VOL[i])
A1 = Z.arclen(Z.AIR1); A2 = Z.arclen(Z.AIR2)
def hide(o, h): o.hide_render = bool(h)
random.seed(9); foam = []
for i in range(150):
    r = random.uniform(.05,.15); foam.append((Z.sphere(f"foam{i}", r, m.air if i%3 else m.fuelp), random.uniform(-.85,.85), random.random(), random.uniform(-.25,.45), r))
for o, *_ in foam: hide(o, True)
def st(t, lid=1., vo=1., lift=.06, level=-6.3, fph=None, aph=None, flow=1., air=1., fueldn=True, stream=None, bub=None, glow=.8, ringk=1., fo=0., w=2*math.pi/3):
    """fph: Anteil TOT, aph: Teilchenabstaende"""
    if lid >= 1: [hide(o, True) for o in m.lid.children]
    else: [hide(o, False) for o in m.lid.children]
    vx = .34*vo-.13; m.valve.location.x = vx; Z.set_spring(m, vx); Z.diaph(m, lift, vo); m.pivot.rotation_euler = (0, math.radians(-13*vo), 0)
    hide(m.fuelup, False); hide(m.fueldn, not fueldn)
    for o, u, ww in m.fp:
        v = (u*TOT + (fph or 0)*TOT) % TOT; q = s_of_vol(v); x, z, r = Z.at(m.fuelpath, m.FL, q); x2, z2, _ = Z.at(m.fuelpath, m.FL, q+.02)
        tx, tz = x2-x, z2-z; L = math.hypot(tx, tz) or 1; nx, nz = -tz/L, tx/L
        if x < -1.2: ww = -.25+(ww+.8)*.62
        o.location = (x+nx*r*ww, -.005, z+nz*r*ww); k = 1+min(5., flow/max(.1, r*r)*.32); o.scale = (k,.6,1); o.rotation_euler = (0, -math.atan2(tz, tx), 0); hide(o, x < .9 and not fueldn)
    n1 = len(m.ap); n2 = len(m.ap2)
    for P, AP, AL, n in ((m.ap, Z.AIR1, A1, n1), (m.ap2, Z.AIR2, A2, n2)):
        for i, (o, u) in enumerate(P):
            q = ((i+(aph or 0)) % n)/n*AL[-1]; x, z, _ = Z.at(AP, AL, q); o.location = (x, -.03, z); hide(o, air <= 0); o.scale = (air,)*3 if air > 0 else (1,1,1)
    m.pool.location = (0,0,level); m.pool.scale = (1,1,6)
    stream = (fueldn and level < TIPZ-.05) if stream is None else stream; hide(m.stream, not stream)
    if stream: Z.set_stream(m, Z.TIP[0]+.06, TIPZ+.12, max(level-.1, -8.), round(22/w)*w/22*t if w else t)
    bub = fueldn if bub is None else bub
    for o, x, u in m.bub:
        p = (u+t*w/(2*math.pi)*3) % 1; o.location = (Z.FILL_X+x*(.4+p*.8), 0., min(level-.05, level-1.0*(1-p))); hide(o, not bub or level < -6.2)
    for o, x, u, dz, r in foam:
        if fo <= 0: hide(o, True); continue
        p = (u+t*w/(2*math.pi)) % 1; k = math.sin(math.pi*p); hide(o, k < .1); o.scale = (k,)*3; o.location = (Z.FILL_X+x, -.04-.05*u, level+dz*fo+.05*math.sin(p*6.28+x*9))
    m.glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = glow; m.ring.scale = (ringk,)*3
def pulse(t, p=1.): return .5+.5*math.sin(2*math.pi*t/p)
TIPC = (-5.55,0,-2.95)
shots = {}; stills = {}
def n1(t):  # aussen, Fahrt am Hebel
    st(t, lid=0, vo=0, fueldn=False, air=0, bub=False); m.lid.location = (0,0,0); m.lid.rotation_euler = (0,0,0); camlerp(s, ((3.2,0,-.5),10.5,-30,4), ((1.2,0,-.2),11.5,-12,9), t/4.)
shots["n1"] = (n1, 4.)
def n2(t):  # Uebersicht, laeuft, Schleife
    st(t, fph=t/4, aph=6*t/4*2, w=2*math.pi/4); look(s, (.3,0,-.6), 19.0, -4, 5)
shots["n2"] = (n2, 4.)
def n3(t):  # Hebel ziehen, Ventil auf, wieder zu
    vo = ss(.7,1.5,t)*(1-ss(3.0,3.12,t)); st(t, vo=vo, fueldn=False, air=0, bub=False, fph=.12*(ss(.7,1.5,t)-0), flow=.3*vo, lift=.0); camlerp(s, ((1.7,0,-.1),9.4,10,4), ((1.6,0,0),8.8,4,4), t/4)
shots["n3"] = (n3, 4.)
def n4(t):  # Spitze, Luft wird angesaugt, Schleife
    st(t, fph=t/3, aph=12*t/3, glow=.8+.8*pulse(t,1.5)); look(s, (-5.2,0,-2.35), 7.4, -9, 3)
shots["n4"] = (n4, 3.)
def n5(t):  # Engstelle nah, Schleife
    st(t, fph=t/3, aph=12*t/3); look(s, (-.75,0,.62), 5.6, 2, 3)
shots["n5"] = (n5, 3.)
def n6(t):  # Pegel steigt bis ueber das Loch
    lv = lerp(-5.6, HZ+.14, ss(-1.5, 5.6, t)); a = 1-ss(5.2, 5.7, t); st(t, level=lv, fph=t/3.2, aph=3.6*t if t < 5.7 else 3.6*5.7, air=a, glow=.8+1.4*ss(5.2,5.8,t)*(.6+.4*pulse(t,.7))); camlerp(s, (TIPC,8.4,-10,5), (TIPC,6.0,-7,2), ss(0,7,t))
shots["n6"] = (n6, 8.)
def n8a(t):  # Membran hebt sich
    e = ss(.6,4.4,t); st(t, level=HZ+.14, air=0, fph=t/3.5, lift=lerp(.06,.55,e)); camlerp(s, ((1.95,0,1.55),5.4,14,9), ((1.95,0,1.5),4.8,6,5), t/5)
shots["n8a"] = (n8a, 5.)
def n8b(t):  # Stift raus, Ventil schnappt, Superzeitlupe
    e = ss(0,3.6,t); lf = lerp(.10,1.,e); z0 = 4.2; x = max(0,(t-z0)/.9); vo = 1. if t < z0 else max(0.,1-x*x)
    if x >= 1: vo = abs(math.sin((x-1)*9))*.07*math.exp(-(x-1)*5)
    ff = t/6 if t < z0+.9 else (z0+.9)/6; st(t, level=HZ+.14, air=0, fph=ff, flow=vo, lift=lf, vo=vo); camlerp(s, ((1.95,0,.85),4.6,10,5), ((1.45,0,.55),4.9,3,3), ss(2.8,5.2,t))
shots["n8b"] = (n8b, 7.)
def n9(t):  # Schaum
    st(t, level=-3.75, fph=t/4, aph=12*t/4, fo=1.7, w=2*math.pi/4, air=1.); look(s, (-5.4,0,-2.9), 6.8, -8, 4)
shots["n9"] = (n9, 4.)
def s1(): st(1., vo=0, fueldn=False, air=0, bub=False, lift=0.); look(s, (.5,0,-.6), 18.6, -5, 6)
def s2(): st(1., vo=0, fueldn=False, air=0, bub=False, lift=0., glow=2., ringk=1.15); look(s, (-5.2,0,-2.4), 6.6, -14, 4)
def s3(): st(1.2, fph=.3, aph=.5); look(s, (1.9,0,1.0), 6.2, 10, 6)
def s4(): st(1., lid=0, vo=0, fueldn=False, air=0, bub=False); m.lid.location=(0,0,0); m.lid.rotation_euler=(0,0,0); look(s, (-5.0,0,-2.2), 7.2, -32, -2)
def s5(): st(.5, level=HZ+.14, air=0, fph=.4, glow=2.4, ringk=1.1); look(s, (-5.4,0,-2.9), 5.2, -7, 2)
PIV = None
def n10(t):  # Pistole kippt im Stutzen, Stutzen bleibt stehen
    global PIV
    st(1., vo=0, fueldn=False, air=0, bub=False, lift=0., glow=1.4)
    if PIV is None:
        PIV = bpy.data.objects.new("piv", None); bpy.context.collection.objects.link(PIV); PIV.location = (Z.FILL_X, 0, -2.45); bpy.context.view_layer.update()
        keep = {"einfuell", "pegel", "strahl"}
        for o in list(bpy.data.objects):
            if o.parent is None and o.type in ("MESH","CURVE","EMPTY") and o is not PIV and o.name not in keep and not o.name.startswith(("Plane","b","foam")) or o.name in ("back","bolzen","buegel"):
                mw = o.matrix_world.copy(); o.parent = PIV; o.matrix_parent_inverse = PIV.matrix_world.inverted()
    PIV.rotation_euler = (0, math.radians(8.5*math.sin(2*math.pi*t/4)), 0); look(s, (-4.9,0,-2.0), 8.6, -12, 4)
shots["n10"] = (n10, 4.)
stills.update(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5)
if __name__ == "__main__": print("TOT", TOT); run(s, shots, stills)
