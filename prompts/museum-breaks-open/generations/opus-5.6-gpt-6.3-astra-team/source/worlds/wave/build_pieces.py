"""escape pieces of WAVE -> pieces.blend. geometry first: python wv_geo.py pieces x      then: node shared/b.mjs worlds/wave/build_pieces.py"""
import os, sys, time
if sys.platform == "win32":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"D:\Blender Videos\museum\shared")
import ramgate; ramgate.enter(heavy=False)
import bpy
from wv_lib import *
import wv_lib as WL, wv_mats as M, wv_spray as SP, wv_boat
bpy.ops.wm.read_factory_settings(use_empty=True); C0 = coll("WV_pieces"); M.fog = lambda n, sh, lam=0, mist=0: sh       # no air in the hall
wood = simple("WV_wood", (.42, .27, .13), .6); straw = simple("WV_straw", (.50, .40, .24), .9); face = M.water("PC_waterface", flow=5.); clawm = M.claw("PC_claw"); tornm = M.torn("PC_torn"); spraym = M.spray("PC_spray"); NK = 12
def clocked(o):
    """the play group runs on its own clock WV_CLOCK 0..1 instead of the scene time"""
    g = WL.play_group(0, 1, NK); o.modifiers.new("WV_play", "NODES").node_group = g
    if "WV_CLOCK" not in g.nodes:
        fr = next(x for x in g.nodes if x.bl_idname == "GeometryNodeInputSceneTime"); v = g.nodes.new("ShaderNodeValue"); v.name = "WV_CLOCK"; mu = g.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = NK-1; g.links.new(v.outputs[0], mu.inputs[0]); v.outputs[0].default_value = .5
        for s in [l.to_socket for l in g.links if l.from_node == fr]: g.links.new(mu.outputs[0], s)
def piece(name, src, m):
    d = D(src); K = d["K"]; me = mesh(name, K[len(K)//2], d["F"], [m]); [attr(me, k, v) for k, v in d.items() if k not in ("K", "F")]; o = obj(name, me, C0)
    if len(K) > 1: store_keys(me, K); clocked(o)
    return o
piece("PC_crest_sheet", "pc_sheet", face); CL = piece("PC_crest_claws", "pc_claws", clawm); piece("PC_crest_torn", "pc_claws_sheet", tornm); d = D("pc_fuzz")
for lod, n in ((0, 900000), (1, 260000)): SP.bound("PC_crest_drops%d" % lod, CL, d["vi"][:n], d["off"][:n], d["r"][:n]*(1 if lod == 0 else 1.5), spraym, C0)
obj("PC_boat", wv_boat.boat("PC_boat"), C0)
for i in range(12):
    A, B = D("pc_lump%02d" % i), D("pc_lump%02d_sheet" % i); c = A["K"][0].mean(0); k = np.abs(A["K"][0]-c).max(); V = np.concatenate([A["K"][0], B["K"][0]]); me = mesh("PC_lump%02d" % i, (V-c)/k, [A["F"], B["F"]+len(A["K"][0])], [clawm, tornm], mi=np.repeat([0, 1], [len(A["F"]), len(B["F"])])); attr(me, "fc", np.concatenate([A["fc"], B["fc"]])); attr(me, "s", np.concatenate([A["s"], B["s"]])); obj("PC_lump%02d" % i, me, C0)
for im in bpy.data.images: im.pack()
out = os.path.join(HERE, "pieces.blend"); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print("PIECES", out, "%.0f MB" % (os.path.getsize(out)/1e6), [o.name for o in C0.objects][:8], flush=True)
if "--test" in sys.argv:                    # a look at the pieces from the API itself, in the same queue turn
    import importlib.util, look; bpy.ops.wm.read_factory_settings(use_empty=True); sp = importlib.util.spec_from_file_location("wv_pieces", r"D:\Blender Videos\museum\shared\pieces\wave.py"); WP = importlib.util.module_from_spec(sp); sp.loader.exec_module(WP); S = bpy.context.scene
    r = WP.crest(0, [(1, .0), (2, .5), (3, 1.)]); r.scale = (.09,)*3; b = WP.boat(); b.scale = (.35,)*3; b.location = (7, -7, .5); [setattr(o, "location", (9+(i % 4)*1.6, -3+(i//4)*1.6, 1.)) for i, o in enumerate(WP.foam_lumps())]
    fl = mesh("floor", [[-60, -60, 0], [60, -60, 0], [60, 60, 0], [-60, 60, 0]], [[0, 1, 2, 3]], [simple("fl", (.10, .07, .05), .35)]); obj("floor", fl, S.collection); w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .50, .42, 1); S.world = w
    l = bpy.data.lights.new("s", "SUN"); l.energy = 5; l.angle = .03; lo = obj("s", l, S.collection); lo.rotation_euler = Vector((.5, .75, .7)).to_track_quat("Z", "Y").to_euler(); c = bpy.data.cameras.new("c"); c.lens = 24; co = obj("c", c, S.collection, (17, -15, 3.4)); co.rotation_euler = (Vector((2, 0, 6.2))-Vector(co.location)).to_track_quat("-Z", "Y").to_euler(); S.camera = co
    look.gpu(S); look.apply(S, "wave"); S.render.resolution_percentage = 40; S.cycles.samples = 24; os.makedirs(os.path.join(HERE, "tests", "pc"), exist_ok=True)
    for f in (1, 2, 3): S.frame_set(f); S.render.filepath = os.path.join(HERE, "tests", "pc", "f_%04d.png" % f); t = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", f, "%.1fs" % (time.time()-t), flush=True)
