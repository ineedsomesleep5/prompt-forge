"""world 1: PAWN. Builds everything and saves pawn_dev.blend (build.py -> pawn.blend)."""
import bpy, sys, os, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "pub"), r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]; sys.dont_write_bytecode = True
if sys.platform == "win32":
    import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
t0 = time.time(); import look, gate, ramgate
if os.environ.get("PN_INLINE") != "1": ramgate.enter(heavy=False)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
import pn_core, pn_cam, pn_sky, pn_wheat, pn_army
def log(x): print("BUILD %5.1fs %s" % (time.time()-t0, x), flush=True)
cd = bpy.data.cameras.new("PN_cam"); cam = bpy.data.objects.new("PN_cam", cd); s.collection.objects.link(cam); s.camera = cam; cd.clip_start = .08; cd.clip_end = 60000; pn_cam.bake(cam); log("camera")
pn_sky.world(os.path.join(HERE, "tex", "cell.exr"), 0.); pn_sky.ground(); log("sky, ground")
pn_wheat.field(cam, pn_sky.haze); log("wheat")
libs = pn_army.build(cam, pn_sky.haze); log("armies"); pn_army.giants(pn_sky.haze); log("giants")
try:
    import pn_burst; pn_burst.build(cam, pn_sky.haze); log("bursts")
except ImportError as e: print("no bursts yet", e)
try:
    import pn_fx; pn_fx.build(cam, pn_sky.haze); log("effects")
except ImportError as e: print("no effects yet", e)
import pn_soil; pn_soil.build(cam, pn_sky.haze); log("soil, crows")
import pn_dust; pn_dust.build(cam, pn_sky.haze); log("dust, snow")
gate.add_debris(cam, 151, bpy.data.materials["PN_clod"], 1., n=60, kind="chunk"); log("entry debris")
look.apply(s, "pawn"); s.frame_set(200)
OUT = os.path.join(HERE, "pawn.blend" if os.path.basename(__file__) == "build.py" else "pawn_dev.blend")
for im in bpy.data.images:
    if im.source == "FILE" and im.filepath and "plates" not in im.filepath: im.pack()
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False); log("saved %s %.0f MB" % (OUT, os.path.getsize(OUT)/1e6))
