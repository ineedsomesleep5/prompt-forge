"""quick 2-D drawing of the storm streaks over a CATCH still (no Blender render): q.py cpu -- --python work/WORLD/storm_chk.py"""
import sys; sys.path.insert(0, "core"); from common import *
import film, snow, numpy as np
S = film.Film([817, 846], None, {}); R = snow.storm_table(S); print("STORM", len(R), "per frame", np.bincount(R[:, 0].astype(int))[817:848])
out = {}
for f in (817, 818, 820, 824, 829, 834, 840, 845):
    c = S.cam_at(f); q = R[R[:, 0] == f]; M = np.array([c.right[:], c.up[:], c.fwd[:]]); L = np.array(c.loc[:]); P2 = []
    for i in (1, 4, 7): v = (q[:, i:i + 3] - L) @ M.T; P2.append(np.column_stack([v[:, 0] / v[:, 2] * c.lens / 36 * 960 + 480, 270 - v[:, 1] / v[:, 2] * c.lens / 36 * 960, q[:, 10] / v[:, 2] * c.lens / 36 * 960]))
    out[str(f)] = np.stack(P2, 1); out[f"a{f}"] = q[:, 11]
np.savez("tmp/WORLD/storm2d.npz", **out)
D = snow.flakes(S)
for nm in ("near", "mid", "far"):
    v = D["near_v"] if nm == "near" else D[nm + "_gv"][D[nm + "_g"]]; fr = snow.spare(S, D[nm + "_p"], v, D[nm + "_s"], .03 if nm == "near" else 0.); row = []; wm = []
    for f in (780, 795, 806, 812, 816, 817, 818, 819, 820, 822, 825, 830, 835, 840, 846):
        c = S.cam_at(f); X = D[nm + "_p"] + v * S.tw(f); e, z, m = snow._cone(c, X); q = (z > 0) & (m < 1.05); a = q & (z < 1.05); row.append((f, int(a.sum()), int((a & fr).sum()), int((q & ~a).sum()), int((q & ~a & fr).sum())))
    print("FLAKES", nm, "dropped", int((~fr).sum()), "frame:(front before, after, behind before, after)", row)
print("LENS", [(f, round(S.cam_at(f).shutter, 2), round(S.cam_at(f).lens), round(S.cam_at(f).focus, 3)) for f in (806, 816, 817, 820, 830, 846)])
