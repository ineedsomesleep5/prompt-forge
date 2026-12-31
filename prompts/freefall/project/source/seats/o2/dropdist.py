"""true distance of the floating drops to brass and lamps (Blender, no render): blender -b --factory-startup -P dropdist.py -- row first last step"""
import bpy, sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "common")]
import numpy as np, freefall_common as fc, motion
from table import qrot, ROOT
from mathutils.bvhtree import BVHTree
from mathutils import Vector
row, a, b, st = [int(x) for x in sys.argv[sys.argv.index("--") + 1:][:4]]; T = motion.T; K = T["kinds"]; tree = {}
with bpy.data.libraries.load(str(ROOT / "seats/o3/parts.blend"), link=False) as (x, y): y.objects = [d["object"] for d in K if d["object"] in x.objects]
def bvh(k):
    if k not in tree: me = bpy.data.objects[K[k]["object"]].data; tree[k] = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]) if len(me.polygons) else None
    return tree[k]
me = bpy.data.objects[K[int(T["kind"][row])]["object"]].data; V = np.array([v.co[:] for v in me.vertices])[::7]; R = np.linalg.norm(T["half"], axis=1); sid = T["strand"][row]
for f in range(a, b + 1, st):
    p, q, s = motion.state(float(fc.phys(f))); W = qrot(np.broadcast_to(q[row], (len(V), 4)), V * s[row]) + p[row]; d = np.linalg.norm(p - p[row], axis=1) - R - R[row]; out = []
    for r in np.flatnonzero((s > 0) & (d < .06) & (T["strand"] != sid)):
        t = bvh(int(T["kind"][r]))
        if t is None: continue
        L_ = qrot(np.broadcast_to(q[r] * [1, -1, -1, -1], (len(V), 4)), W - p[r]) / s[r]; m = min((t.find_nearest(Vector(v), .3)[3] or 9 for v in L_)) * s[r]; out.append((round(float(m), 3), str(T["name"][r]), int(r)))
    out.sort(); print("DROP", f, out[:3], flush=True)
