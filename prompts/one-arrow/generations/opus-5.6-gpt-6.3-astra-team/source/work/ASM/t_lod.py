"""One level per run, so the levels can be tested side by side:  t_lod.py -- 300000 2048 0"""
import sys, time; sys.path.insert(0, 'core')
from common import *; import lod, bpy, cProfile, pstats
n, px, solid = (int(x) for x in args()[:3]); reset(); t = time.time(); c = append_collection("publish/SAM_A_CLASH.blend", "SAM_A_CLASH"); print("append", round(time.time() - t, 1), flush=True)
out = coll("OUT"); pr = cProfile.Profile(); pr.enable(); o = lod.reduce(c, n, f"A_{n}", px, bool(solid), out); pr.disable(); pstats.Stats(pr).sort_stats("tottime").print_stats(6)
for x in list(c.all_objects): bpy.data.objects.remove(x)
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=P("work/ASM", f"lod_{n}.blend"), compress=False)
