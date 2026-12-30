"""real surface test: broom (DECAY) against the fallen E, gumball machine (SHELL) against everything of mine near it"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
from mathutils.bvhtree import BVHTree
s = ct.reset(); R = ct.ROOT + "/seats/"; ct.append(R + "SHOPS/out/shops.blend", "SHOPS"); ct.append(R + "DECAY/out/decay.blend", "DECAY"); ct.append(R + "SHELL/out/shell_next3.blend", "SHELL"); s.frame_set(470); bpy.context.view_layer.update()
def geo(o, lo=None, hi=None):
    d = o.data; V = np.empty(len(d.vertices) * 3, np.float32); d.vertices.foreach_get("co", V); M = np.array(o.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; F = [tuple(p.vertices) for p in d.polygons]
    if lo is not None: k = ((V > lo) & (V < hi)).all(1); F = [f for f in F if any(k[i] for i in f)]
    return V, F
def tree(V, F): return BVHTree.FromPolygons([tuple(map(float, v)) for v in V], F)
def test(a, b, lo=None, hi=None):
    A, B = geo(a, lo, hi), geo(b, lo, hi)
    if not A[1] or not B[1]: return
    ta, tb = tree(*A), tree(*B); o = ta.overlap(tb); U = A[0][sorted({i for f in A[1] for i in f})][::max(1, len(A[0]) // 4000)]; d = min((tb.find_nearest(tuple(map(float, v)))[3] or 9) for v in U)
    print("TOUCH", a.name, "|", b.name, "crossing faces", len(o), "nearest %.1f mm" % (d * 1000), ("at " + str(np.mean([A[0][A[1][i][0]] for i, _ in o], 0).round(3).tolist())) if o else "")
O = bpy.data.objects; test(O["DECAY_plastic_broom"], O["SHOPS_TV_fallen_E"])
G = [o for o in bpy.data.collections["SHELL"].all_objects if "gum" in o.name.lower()]; print("GUM", [o.name for o in G])
lo, hi = np.array([36.6, 6.0, 4.7]), np.array([37.7, 7.3, 6.6])
for g in G or [o for o in bpy.data.collections["SHELL"].all_objects if o.type == "MESH" and any(m and "gum" in m.name.lower() for m in o.data.materials)]:
    if g.type != "MESH": continue
    v = geo(g)[0]; print("BOX", g.name, v.min(0).round(2).tolist(), v.max(0).round(2).tolist())
for o in bpy.data.collections["SHOPS"].all_objects:
    if o.type == "MESH" and len(o.data.polygons):
        v = geo(o)[0]; k = ((v > lo) & (v < hi)).all(1)
        if k.any(): print("MINE near", o.name, int(k.sum()), v[k].min(0).round(2).tolist(), v[k].max(0).round(2).tolist())
