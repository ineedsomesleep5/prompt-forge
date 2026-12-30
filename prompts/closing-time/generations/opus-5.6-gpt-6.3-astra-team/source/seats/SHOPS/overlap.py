"""vertices of SHOPS inside the (shrunk) boxes of another seat's objects. args: SEAT/file COLL"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
from collections import defaultdict
seat, coll = sys.argv[sys.argv.index("--") + 1:][:2]; s = ct.reset(); R = ct.ROOT + "/seats/"; ct.append(R + "SHOPS/out/shops.blend", "SHOPS"); ct.append(f"{R}{seat.split('/')[0]}/out/{seat.split('/')[1]}.blend", coll); s.frame_set(470); bpy.context.view_layer.update()
def wv(o): V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", V); M = np.array(o.matrix_world); return V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
A = [o for o in bpy.data.collections["SHOPS"].all_objects if o.type == "MESH"]; B = [o for o in bpy.data.collections[coll].all_objects if o.type == "MESH" and len(o.data.vertices)]
P = {o.name: wv(o) for o in A}; bb = {k: (v.min(0), v.max(0)) for k, v in P.items()}; hit = defaultdict(int); ex = {}
print("OTHER", len(B), "objects")
for o in B:
    v = wv(o); lo, hi = v.min(0) + .025, v.max(0) - .025
    if (hi <= lo).any() or (hi - lo).max() > 2.5: continue
    for k, (a, b) in bb.items():
        if (a > hi).any() or (b < lo).any(): continue
        n = ((P[k] > lo) & (P[k] < hi)).all(1);
        if n.sum(): hit[(o.name, k)] += int(n.sum()); ex[(o.name, k)] = P[k][n].mean(0).round(2).tolist()
for (a, b), n in sorted(hit.items(), key=lambda x: -x[1])[:45]: print("HIT", n, a, "|", b, ex[(a, b)])
big = sorted(((o.name, [round(float(q), 2) for q in np.r_[wv(o).min(0), wv(o).max(0)]]) for o in B), key=lambda x: x[0])
for n, q in big[:0]: print(n, q)
