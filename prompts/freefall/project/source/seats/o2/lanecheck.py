"""distance of everything to the lens, frame by frame: python lanecheck.py [first last step]"""
import sys, numpy as np, motion
from table import *
from scipy.spatial import cKDTree
T = motion.T; a, b, st = ([int(x) for x in sys.argv[1:4]] + [447, 700, 6][len(sys.argv) - 1:])[:3] if len(sys.argv) > 1 else (447, 700, 6)
Z = np.load(ROOT / "seats/o1/camera.npz"); fr = Z["frame"]; hz = np.sort(T["half"], 1); metal = T["cls"] == "brass" if "cls" in T else T["strand"] < 0; nm = T["name"]
S = motion.shard_info()
for f in range(a, b + 1, st):
    t = float(fc.phys(f)); C = Z["pos"][int(np.argmin(abs(fr - f)))]; p, q, s = motion.state(t); v = qrot(np.stack([q[:, 0], -q[:, 1], -q[:, 2], -q[:, 3]], 1), C - p); d = np.linalg.norm(np.maximum(abs(v) - T["half"] * T["scale"][:, None], 0), axis=1); d[s <= 0] = 9
    m = metal; i, j = int(np.argmin(np.where(m, d, 9))), int(np.argmin(np.where(m, 9, d))); ps, qs, ss, h = motion.shards(t); ds = np.linalg.norm(ps - C, axis=1) - np.linalg.norm(S["half"], axis=1) * S["scale"]; ds[ss <= 0] = 9
    print(f, "metal %.3f %s | piece %.3f %s | shard %.3f | n<10cm %d, 10-25cm %d, 25-60cm big %d" % (d[i], nm[i], d[j], nm[j], ds.min(), (d < .1).sum() + (ds < .1).sum(), ((d > .1) & (d < .25)).sum(), ((d < .6) & (hz[:, 2] > .02) & ~m).sum()), "sees", Z["pos"][int(np.argmin(abs(fr - f)))].round(2))
