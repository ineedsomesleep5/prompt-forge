"""STARRY: worlds/starry/pieces.blend for shared/pieces/starry.py. Collections SNP_<name>_<lod>, one root per collection. Then a test sheet from a clean file through the public API."""
import os, sys, time
if sys.platform == "win32":
    import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, r"D:\Blender Videos\museum\shared"]; sys.dont_write_bytecode = True
import ramgate; ramgate.enter()
import bpy, look, math, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import sn_scene as S, sn_mats as MT, sn_house as HS, sn_plan as PL
from sn_lib import *
T0 = time.time(); OUT = os.path.join(HERE, "pieces.blend"); s = bpy.context.scene; COL = []
def coll(name, lod): c = bpy.data.collections.new("SNP_%s_%d" % (name, lod)); c.use_fake_user = True; COL.append(c); return c
def spin(o, k, ph=0.):
    d = o.driver_add("rotation_euler", 1); d.driver.type = "SCRIPTED"; d.driver.expression = "%.4f-frame*%.4f" % (ph, k)
mats = MT.houses(); wm, nt = mat("SNP_window"); u = xyz(nt, E(nt, node(nt, "ShaderNodeUVMap").outputs[0])); r_ = attr(nt, "rnd"); rn = E(nt, node(nt, "ShaderNodeObjectInfo").outputs["Random"]); fold = ((u[0]*46+r_*30).sin()*.5+.5)*.5+.5; cur = (u[0]-.5).abs().step(.20, .33); surf(nt, emis(nt, mixc(nt, u[1]*.6+r_*.25, (1., .60, .20), (1., .40, .085)), (1-r_.gt(.78)*.9)*((u[1]*-1+1)*.45+.62)*(cur*(fold*.55-1)+1)*5.2)); mats[3] = wm
dims = [(8, 11, 5.4), (9, 12, 5.8), (7.4, 9.4, 4.8), (8.6, 13, 6.4), (7, 10, 6.6), (9.6, 11, 5.2), (8.2, 9.6, 5.9), (7.8, 12.4, 5.0)]
for lod in (0, 1, 2):
    for i, d in enumerate(dims):
        m, _ = HS.house(*d, seed=i+1, lod=lod); v, f, mi, uv, rr = m.arrays(); obj("SNP_house_%d_%d" % (i, lod), mesh("SNP_house_%d_%d" % (i, lod), v, f, mats, mi, uv, {"rnd": ("FACE", rr)}), coll("house_%d" % i, lod))
    m = HS.church(lod); v, f, mi, uv, rr = m.arrays(); obj("SNP_church_%d" % lod, mesh("SNP_church_%d" % lod, v, f, mats, mi, uv, {"rnd": ("FACE", rr)}), coll("church", lod))
fire, core, glow = MT.star(); import bmesh
def ball(name, rad, mt, sub):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=rad); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(mt); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); return me
cm, gm = ball("SNP_core", .17, core, 5), ball("SN_star_glow", 1.15, glow, 4); K_ = {0: (1., 1.), 1: (.5, 1.5), 2: (.16, 3.2)}
for lod, (q, w) in K_.items():
    ih = S.ring_strands("SNP_in_%d" % lod, fire, int(1500*q), [.21, .25, .30, .35, .40, .45], 1, arc=(.5, 1.9), thick=.045, spread=.022, w=(.0009*w, .0034*w), heat=lambda a: 1.02-a*.95); oh = S.ring_strands("SNP_out_%d" % lod, fire, int(4200*q), [.50, .55, .61, .67, .74, .80, .87, .94], 2, w=(.0007*w, .0027*w), thick=.04, spread=.021, arc=(.2, 1.1), heat=lambda a: .90-a*.68); fl = S.ring_strands("SNP_fly_%d" % lod, fire, int(900*q), [.40, .62, .82, 1.0], 3, arc=(.45, 1.3), w=(.0006*w, .0020*w), spread=.04, out=.30, heat=lambda a: .78-a*.30)
    for nm, tint in (("star_l", (1., 1.15, 1.6)), ("star_m", (1.1, 1., .8)), ("star_s", (1.05, .75, .5))):
        c = coll(nm, lod); root = obj("SNP_%s_root_%d" % (nm, lod), None, c)
        for k, d, sp in (("core", cm, .08), ("in", ih, .08), ("out", oh, .05), ("fly", fl, .10), ("glow", gm, 0)):
            o = obj("SNP_%s_%s_%d" % (nm, k, lod), d, c); o.parent = root; o.color = (*tint, 1); o.visible_shadow = o.visible_diffuse = False
            if sp: spin(o, sp)
    c = coll("moon", lod); S.moon(False); root = obj("SNP_moon_root_%d" % lod, None, c); R0 = float(150*PL.K*270); M_ = np.array(S.Z["moon"], float)
    for o in [o for o in s.collection.objects if o.name.startswith("SN_moon")]:
        if o.name.startswith("SN_moon_ring") and lod == 2: bpy.data.objects.remove(o); continue
        o.animation_data_clear(); loc = (np.array(o.location)-M_)/R0; o.location = loc; o.scale = [x/R0 for x in o.scale]; s.collection.objects.unlink(o); c.objects.link(o); o.parent = root; o.name = "SNP_"+o.name[3:]+"_%d" % lod
        if "ring" in o.name: spin(o, .012)
S.cypress_piece(coll, K_)
for c in COL:
    roots = [o for o in c.objects if o.parent is None]
    if len(roots) != 1: print("ROOTS", c.name, [o.name for o in roots])
for o in list(s.collection.objects): bpy.data.objects.remove(o)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("PIECES %d collections, %.0f MB, %.0fs" % (len(COL), os.path.getsize(OUT)/2**20, time.time()-T0), flush=True)
# test sheet through the public API, from a clean file
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; sys.path.append(r"D:\Blender Videos\museum\shared\pieces"); import starry
def put_(n, x, z, k, lod=1, yaw=0., y=0.): e = starry.build(n, lod); e.location = (x, y, z); e.scale = (k,)*3; e.rotation_euler[2] = yaw; return e
for i in range(8): put_("house_%d" % i, -3.6+(i % 4)*2.4, -2.6+(i//4)*1.7, .13, lod=1 if i < 4 else 0, yaw=.5+i*.35)
put_("church", 1.6, .9, .075); put_("church", 3.6, .9, .075, 2, .5); put_("cypress", -3.6, 1., .10); put_("cypress", -2.2, 1., .10, 2); put_("star_l", -1.0, 3.3, .95, 0); put_("star_m", 1.1, 3.3, .8, 1); put_("star_s", 2.9, 3.3, .6, 2); put_("moon", -3.4, 4.9, 1.2, 0); put_("moon", 3.6, 5.1, .9, 2)
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.02, .05, .14, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.
l = bpy.data.lights.new("k", "SUN"); l.energy = 2.; o = bpy.data.objects.new("k", l); s.collection.objects.link(o); o.rotation_euler = (.9, .2, .5); cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam; cam.location = (0, -16, 1.4); cam.rotation_euler = (math.pi/2, 0, 0); cd.lens = 46
look.gpu(s); look.apply(s, "starry"); s.render.resolution_percentage = 60; s.cycles.samples = 24
for f in (90,): s.frame_set(f); s.render.filepath = os.path.join(HERE, "tests", "pieces_%04d.png" % f); t = time.time(); bpy.ops.render.render(write_still=True); print("SHEET %.1fs" % (time.time()-t), flush=True)
