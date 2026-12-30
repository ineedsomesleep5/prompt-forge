"""--python work/ASM/t_men.py -- R06 R07 554   which ARMY men/instances stand in one section but not in the other (x 74..100, |y| < 9)"""
import sys, os, json; sys.path[:0] = [os.getcwd() + "/core"]; import bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; sys.argv = sys.argv[:sys.argv.index("--") + 1]; import film; SEC = json.load(open("core/sections.json")); f = int(a[2]); R = []
for sec in a[:2]:
    S = film.build([f], tuple(SEC[sec]), None, ["ARMY", "WORLD"]); S.scene.frame_set(f); d = bpy.context.evaluated_depsgraph_get(); T = {}
    for i in d.object_instances:
        o = i.object.original; n = (i.parent.original.name if i.is_instance and i.parent else "") + ">" + o.name
        if "ARMY" not in n or i.object.hide_render or not i.show_self: continue
        p = i.matrix_world.translation
        if i.object.type == "MESH" and 74 < p.x < 100 and abs(p.y) < 9: T.setdefault((round(p.x, 1), round(p.y, 1)), set()).add(n)
    R.append(T); print("MEN", sec, "places", len(T), flush=True)
near = lambda k, T: any((k[0] - q[0]) ** 2 + (k[1] - q[1]) ** 2 < .15 ** 2 for q in T)
for x, y, s in ((R[0], R[1], a[0]), (R[1], R[0], a[1])):
    L = [(k, sorted(v)[:3]) for k, v in sorted(x.items()) if not near(k, y)]; print("MEN only in", s, len(L)); [print("MEN   ", l) for l in L[:25]]
