"""true surface distance lens to every whole piece on the way down and through the crash (Blender, no render): blender -b --factory-startup -P truedist.py -- first last step"""
import bpy, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "common")]
import numpy as np, freefall_common as fc, motion
from table import qrot, ROOT
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a, b, st = [int(x) for x in sys.argv[sys.argv.index("--") + 1:][:3]]; T = motion.T; K = T["kinds"]
with bpy.data.libraries.load(str(ROOT / "seats/o3/parts.blend"), link=False) as (x, y): y.objects = [d["object"] for d in K if d["object"] in x.objects]
tree = {}
def bvh(k):
    if k not in tree:
        me = bpy.data.objects[K[k]["object"]].data; tree[k] = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]) if len(me.polygons) else None
    return tree[k]
Z = np.load(ROOT / "seats/o1/camera.npz"); low = {}
for f in range(a, b + 1, st):
    C = Z["pos"][int(np.argmin(abs(Z["frame"] - f)))]; p, q, s = motion.state(float(fc.phys(f))); R = np.linalg.norm(T["half"], axis=1); i = np.flatnonzero((s > 0) & (np.linalg.norm(p - C, axis=1) - R < .30)); out = []
    for r in i:
        t = bvh(int(T["kind"][r]))
        if t is None: continue
        c = qrot(q[r] * [1, -1, -1, -1], C - p[r]) / s[r]; n = t.find_nearest(Vector(c), .4)
        if n[3] is not None: out.append((n[3] * s[r], str(T["name"][r]), int(r)))
    out.sort(); m = [o for o in out if T["strand"][o[2]] < 0][:1]; g = [o for o in out if T["strand"][o[2]] >= 0][:1]
    print("DIST", f, "metal", [(round(o[0], 3), o[1], o[2]) for o in m], "strand", [(round(o[0], 3), o[1], o[2]) for o in g], flush=True)
