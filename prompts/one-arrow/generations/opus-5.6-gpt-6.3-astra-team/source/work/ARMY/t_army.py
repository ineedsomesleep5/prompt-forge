"""quick test of core/army.py alone: trees valid, banner cloth waves, no jump from f814 (still copies) to f815 (moving copies). q.py cpu -- --python work/ARMY/t_army.py"""
import sys, time; sys.path[:0] = ['core']; from common import *; import numpy as np, film
film.FILE["army"] = P("work/ARMY/army_next.py"); film.FILE["B3"] = P("work/ARMY/B3_next.py")
reset(); t0 = time.time(); S = film.Film([800, 850], opt={"army": "stage"}); A = S.mod("army"); A.build(S); S.mod("B3").build(S); print("build %.1fs" % (time.time() - t0)); s = S.scene
# V8test
for f in (400, 700, 814, 815, 846):
    s.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); n = {}
    for x in dg.object_instances:
        if x.is_instance and x.parent and not x.parent.original.hide_render: k = x.parent.original.name; n[k] = n.get(k, 0) + 1
    print(f, {k: v for k, v in n.items()})
