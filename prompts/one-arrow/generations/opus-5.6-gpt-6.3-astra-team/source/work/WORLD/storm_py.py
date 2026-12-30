"""storm + kept flakes without Blender: numbers per frame and a 2-D sketch over the graded preview (light, plain numpy)"""
import sys, json, types, numpy as np, cv2, os, glob
from unittest.mock import MagicMock
for m in ("bpy", "mathutils", "bmesh"): sys.modules[m] = MagicMock()
sys.path.insert(0, "core"); import path
sys.modules.setdefault("common", MagicMock(P=lambda *a: os.path.join(os.getcwd(), *a)))
import snow
R = sorted(json.load(open("core/cams/FILM.json"))["f"], key=lambda e: e["n"]); SH = json.load(open("core/cams/FILM.json")).get("shutter", .5)
class Cam: pass
class S:
    tw = staticmethod(path.tw)
    @staticmethod
    def cam_at(f):
        f = max(R[0]["n"], min(R[-1]["n"], f)); i = min(max(0, int(f - R[0]["n"])), len(R) - 2); a, b = R[i], R[i + 1]; u = (f - a["n"]) / (b["n"] - a["n"]); q0, q1 = np.array(a["quat"]), np.array(b["quat"]); q1 = q1 * np.sign(q0 @ q1); q = q0 * (1 - u) + q1 * u; w, x, y, z = q / np.linalg.norm(q); c = Cam()
        M = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]); c.right, c.up, c.fwd = M[:, 0], M[:, 1], -M[:, 2]; l = lambda k, d: a.get(k, d) + (b.get(k, d) - a.get(k, d)) * u; c.loc = np.array(a["loc"]) * (1 - u) + np.array(b["loc"]) * u; c.lens, c.fstop, c.focus, c.shutter = l("lens", 50), l("fstop", 4), l("focus", 1), l("shutter", SH); return c
print("LENS", [(f, round(S.cam_at(f).shutter, 2), round(S.cam_at(f).lens), round(S.cam_at(f).fstop), round(S.cam_at(f).focus, 3)) for f in (806, 816, 817, 820, 830, 846)])
T = snow.storm_table(S); print("streaks per frame", dict(zip(*[x.tolist() for x in np.unique(T[:, 0].astype(int), return_counts=True)])))
fn = glob.glob("cache/WORLD/snow_*.npz"); fn = max(fn, key=os.path.getmtime); D = dict(np.load(fn)); print(os.path.basename(fn)); KEEP = {}
FR = (780, 795, 806, 812, 816, 817, 818, 819, 820, 822, 825, 830, 835, 840, 846)
for nm in ("near", "mid", "far"):
    v = D["near_v"] if nm == "near" else D[nm + "_gv"][D[nm + "_g"]]; fr = snow.spare(S, D[nm + "_p"], v, D[nm + "_s"], .03 if nm == "near" else 0.); row = []; KEEP[nm] = (D[nm + "_p"][fr], v[fr], D[nm + "_s"][fr])
    for f in FR:
        c = S.cam_at(f); X = D[nm + "_p"] + v * S.tw(f); e, z, m = snow._cone(c, X); q = (z > 0) & (m < 1.05); a = q & (z < 1.05); row.append(f"{f}: {a.sum()}>{(a & fr).sum()} | {(q & ~a).sum()}>{(q & ~a & fr).sum()}")
    print(nm, "dropped", int((~fr).sum()), "front before>after | behind before>after:", "  ".join(row))
def draw(f, W=960):
    H = W * 9 // 16; im = np.zeros((H, W), np.float32); c = S.cam_at(f); M = np.array([c.right, c.up, c.fwd]); P = f"tmp/LOOK/pv1/F_{f:04d}.png"; P = P if os.path.exists(P) else P.replace(f"{f:04d}", f"{f+1:04d}"); bg = np.full((H, W, 3), .06, np.float32) if len(sys.argv) > 2 else cv2.resize(cv2.imread(P), (W, H)).astype(np.float32) / 255 if os.path.exists(P) else np.zeros((H, W, 3), np.float32); k = c.lens / 36 * W
    pj = lambda X: (lambda q: np.column_stack([q[:, 0] / q[:, 2] * k + W / 2, H / 2 - q[:, 1] / q[:, 2] * k, k / q[:, 2]]))((X - c.loc) @ M.T)
    q = T[T[:, 0] == f]; Z = [(pj(q[:, 1:4]), pj(q[:, 4:7]), pj(q[:, 7:10]), q[:, 10], q[:, 11] * q[:, 13], (q[:, 4:7] - c.loc) @ c.fwd > c.focus * 1.3)]
    for nm, (p, v, s) in KEEP.items():
        X = p + v * S.tw(f); e, z, m = snow._cone(c, X); i = np.nonzero((z > .05) & (m < 1.1))[0]
        if len(i): a, b = S.tw(f - c.shutter / 2), S.tw(f + c.shutter / 2); L = np.linalg.norm(v[i], axis=1) * (b - a); w = s[i]; Z.append((pj(p[i] + v[i] * a), pj(X[i]), pj(p[i] + v[i] * b), w, .7 * w / (w + L), z[i] > 1.3))
    for a, b, d, w, al, back in Z:
        for j in range(len(a)):
            r = max(1, int(round(w[j] * b[j, 2]))); l = np.zeros((H, W), np.float32) if r > 3 else None; g = float(np.clip(al[j] * min(1, w[j] * b[j, 2]), 0, 1)) * (.35 if back[j] else 1)
            t = l if l is not None else np.zeros((1, 1), np.float32)
            p0, p1 = np.clip(a[j, :2], -3000, 4000), np.clip(d[j, :2], -3000, 4000); x0, y0 = np.maximum(0, np.minimum(p0, p1) - r - 2).astype(int); x1, y1 = np.minimum((W, H), np.maximum(p0, p1) + r + 2).astype(int)
            if x1 <= x0 or y1 <= y0: continue
            l = np.zeros((y1 - y0, x1 - x0), np.float32); cv2.line(l, tuple(int(v) for v in np.round((p0 - (x0, y0)) * 16)), tuple(int(v) for v in np.round((p1 - (x0, y0)) * 16)), g, r, cv2.LINE_AA, 4); s = im[y0:y1, x0:x1]; s[:] = 1 - (1 - s) * (1 - l)
    o = np.clip(bg * (1 - im[..., None]) + im[..., None] * np.array((.62, .58, .56)), 0, 1); o = (o * 255).astype(np.uint8).copy(); cv2.putText(o, str(f), (14, 34), 0, 1, (0, 255, 255), 2); return o
F = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [806, 813, 817, 819, 821, 825, 837, 845]; I = [draw(f, 800) for f in F]; cv2.imwrite("stills/WORLD/storm2d.jpg", np.vstack([np.hstack(I[i:i + 2]) for i in range(0, len(I) // 2 * 2, 2)]))
