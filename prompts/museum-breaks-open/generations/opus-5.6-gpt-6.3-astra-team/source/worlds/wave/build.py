"""THE MUSEUM BREAKS OPEN / world 1 WAVE. Builds the scene headless and saves wave_dev.blend (build.py: wave.blend).
node shared/b.mjs worlds/wave/build_dev.py [--lo]"""
import os, sys, time
if sys.platform == "win32":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, r"D:\Blender Videos\museum\shared")
import ramgate; ramgate.enter(heavy=False)
import bpy
from wv_lib import *
import wv_mats as M, look, gate
T0 = time.time(); ARG = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; LO = "--lo" in ARG
def say(*a): print("[WV %.0fs]" % (time.time()-T0), *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.preferences.filepaths.save_version = 0; S = bpy.context.scene; S.name = "WV_scene"; S.render.fps = 30; S.frame_start, S.frame_end = F0, F1
C0 = coll("WV_world"); RNG = np.random.default_rng(7)
exec(open(os.path.join(HERE, "wv_sets.py")).read())
if S.camera is None: raise SystemExit("no camera")
look.apply(S, "wave"); S.frame_set(169); DIRECT = "--python" in sys.argv        # started by run.py --build: it renders straight from memory, no need to save
if DIRECT: out = os.path.join(HERE, "wave.blend" if os.path.basename(__file__) == "build.py" else "wave_dev.blend"); look.pack(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); say("SAVED", out, "%.0f MB" % (os.path.getsize(out)/1e6))
say("BUILD DONE")
