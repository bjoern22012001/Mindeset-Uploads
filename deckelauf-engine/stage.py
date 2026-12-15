import sys, os, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import model as Z
FPS = 24
def ss(a, b, x):
    if b <= a: return float(x >= a)
    x = max(0., min(1., (x-a)/(b-a))); return x*x*x*(x*(6*x-15)+10)
def lerp(a, b, t): return a+(b-a)*t
def area(loc, tgt, size, power, col, glossy=True):
    l = bpy.data.lights.new("a","AREA"); l.energy = power; l.color = col; l.shape = "RECTANGLE"; l.size = size[0]; l.size_y = size[1]
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); o.visible_glossy = glossy; return o
class St: pass
def stage(scale=1., wall_y=5.5, halo=(1.5,.3)):
    s = St(); S = bpy.context.scene; s.S = S
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, wall_y, 0), rotation=(math.pi/2,0,0)); bpy.context.object.data.materials.append(Z.mat("wand", (.020,.027,.036), .85))
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.05,.065,.085,1); bg.inputs[1].default_value = .55
    k = scale; k2 = k*k
    area((-6*k,-9*k,8*k),(0,0,0),(5*k,5*k),1500*k2,(1.,.80,.60)); area((9*k,-7*k,3*k),(1,0,0),(2*k,7*k),620*k2,(.62,.80,1.)); area((0,-3*k,9*k),(0,1,0),(12*k,2*k),700*k2,(1.,.93,.85))
    area((-5*k,-8*k,-7*k),(-5*k,0,-4*k),(4*k,3*k),330*k2,(.8,.9,1.),False)
    if halo: area((halo[0],1.6,halo[1]),(halo[0],wall_y,halo[1]+.3),(3.5*k,1.5*k),330*k,(1.,.55,.28))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("c")); bpy.context.collection.objects.link(cam); S.camera = cam; cam.data.lens = 46; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = .9; s.cam = cam
    S.render.engine = "CYCLES"; c = S.cycles; c.use_adaptive_sampling = False; c.use_light_tree = False; c.sampling_pattern = "BLUE_NOISE"; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = "FAST"; c.denoising_prefilter = "FAST"
    c.max_bounces = 2; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3.; S.render.use_persistent_data = True
    S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 95
    S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .55
    return s
def nobump():
    for mm in bpy.data.materials:
        if not mm.node_tree: continue
        for n in list(mm.node_tree.nodes):
            if n.type in ("BUMP","TEX_NOISE"): mm.node_tree.nodes.remove(n)
def look(s, tg, d, az, el):
    az, el = math.radians(az), math.radians(el); tg = Vector(tg)
    p = tg+Vector((d*math.sin(az)*math.cos(el), -d*math.cos(az)*math.cos(el), d*math.sin(el))); s.cam.location = p
    s.cam.rotation_euler = (tg-p).to_track_quat("-Z","Y").to_euler(); s.cam.data.dof.focus_distance = d
def camlerp(s, a, b, e): look(s, [lerp(a[0][i], b[0][i], e) for i in range(3)], *[lerp(a[i], b[i], e) for i in (1,2,3)])
def run(s, shots, stills):
    """argv: prev | shot NAME.. | still NAME.."""
    import numpy as np
    from bpy_extras.object_utils import world_to_camera_view as w2c
    S = s.S; mode = sys.argv[1]; names = sys.argv[2:]
    def rend(path, w, h, spp):
        S.render.resolution_x, S.render.resolution_y = w, h; S.cycles.samples = spp; S.render.filepath = path; bpy.ops.render.render(write_still=True)
    if mode == "prev":
        for n in (names or list(shots)+list(stills)):
            if n in shots:
                f, D = shots[n]
                for q in (.03, .5, .97): f(D*q); rend(f"prev/{n}_{int(q*100):02d}.jpg", 640, 360, 6)
            else: stills[n](); rend(f"prev/{n}_00.jpg", 640, 360, 6)
    elif mode == "shot":
        for n in names:
            f, D = shots[n]; N = round(D*FPS); d = f"r/{n}"; os.makedirs(d, exist_ok=True); t0 = time.time()
            for i in range(N):
                p = f"{d}/{i:04d}.jpg"
                if os.path.exists(p): continue
                f(i/FPS); rend(d+"/tmp.jpg", 1280, 720, 5); os.rename(d+"/tmp.jpg", p)
            print("SHOT", n, N, round(time.time()-t0), flush=True)
    elif mode == "still":
        for n in names: stills[n](); rend(f"r/{n}.jpg", 2304, 1296, 8); print("STILL", n, flush=True)
