"""STARRY world 2: publishes worlds/starry/starry.blend (packed, no handlers). The parts are in sn_scene.py and sn_fx.py; every failing part stops the build, so a broken scene is never published"""
import os, sys, runpy, shutil
H = os.path.dirname(os.path.abspath(__file__)); tmp = os.path.join(H, "starry_new.blend"); sys.argv = sys.argv[:sys.argv.index("--")+1] if "--" in sys.argv else sys.argv+["--"]; sys.argv += ["publish=1", "frames=1", "out="+tmp]
runpy.run_path(os.path.join(H, "build_dev.py"), run_name="__main__"); dst = os.path.join(H, "starry.blend")
if os.path.exists(dst): os.replace(dst, os.path.join(H, "starry_prev.blend"))
os.replace(tmp, dst); print("PUBLISHED", dst, "%.0f MB" % (os.path.getsize(dst)/2**20), flush=True)
