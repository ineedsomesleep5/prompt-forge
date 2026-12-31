"""python seats/o1/lane_search.py [f0 f1 step]   clearest line through the metal: exact distance to the metal VERTICES and edges' samples of parts.npz"""
import sys; from pathlib import Path
import numpy as np
R0 = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R0 / x) for x in ("seats/o1", "common", "seats/o2")]
import motion, camera as cam
from scipy.spatial import cKDTree
T = motion.T; K = T["kinds"]; kind = np.asarray(T["kind"]); pos = np.asarray(T["pos"], float); q = np.asarray(T["quat"], float)
V = np.load(R0 / "seats/o1/_partverts.npz"); pts = []
for k, d in enumerate(K):
    if d["material"] not in ("brass", "steel", "sleeve") or d["name"] not in V: continue
    v = V[d["name"]]
    for i in np.flatnonzero(kind == k):
        w, u = q[i][0], q[i][1:]; t = 2 * np.cross(u, v); pts.append(v + w * t + np.cross(u, t) + pos[i])
P = np.concatenate(pts); tree = cKDTree(P); s = cam.sol(); a0, a1, st = (int(x) for x in (sys.argv[1:4] or (170, 336, 6)))
DA, DR = np.meshgrid(np.arange(-24, 25, 2), np.arange(-.3, .31, .05), indexing="ij"); DA, DR = DA.ravel(), DR.ravel()
for f in range(a0, a1, st):
    c = s["C"][f * 4]; r = np.hypot(c[0], c[1]); a = np.degrees(np.arctan2(c[1], c[0])); x = np.radians(a + DA); Q = np.stack([(r + DR) * np.cos(x), (r + DR) * np.sin(x), np.full(len(x), c[2])], 1)
    e = (tree.query(Q)[0] * 1000).astype(int); now = int(tree.query(c)[0] * 1000); o = np.lexsort((np.abs(DA) * r * np.pi / 180 + np.abs(DR), -np.minimum(e, 180)))[:3]
    print(f, f"r {r:.2f} az {a:6.1f} z {c[2]:.2f} now {now} mm | best (mm, d az, d r)", [(int(e[i]), int(DA[i]), round(float(DR[i]), 2)) for i in o])
