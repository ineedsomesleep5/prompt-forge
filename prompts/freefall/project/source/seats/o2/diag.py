import sys, numpy as np, cv2, motion
from table import *
T = motion.T; t = float(sys.argv[2]) if len(sys.argv) > 2 else 1.9
p, q, s = motion.state(t); ps, qs, ss, h = motion.shards(t); S = motion.shard_info(); nm = np.array([n.split("_")[1] for n in S["names"]])[S["kind"]]
sets = {"strand rows": p[(s > 0) & (T["strand"] >= 0)], "shards": ps[(ss > 0) & ~np.isin(nm, ["splinter", "grain", "wood"])], "splinters": ps[(ss > 0) & np.isin(nm, ["splinter", "grain"])], "metal": p[(s > 0) & (T["cls"] == "brass")]}
out = []
for k, P in sets.items():
    a = np.zeros((420, 640), np.float32); np.add.at(a, (np.clip(210 - (P[:, 1] * 62).astype(int), 0, 419), np.clip(320 + (P[:, 0] * 62).astype(int), 0, 639)), 1.)
    b = np.zeros((300, 640), np.float32); np.add.at(b, (np.clip(290 - (P[:, 2] * 62).astype(int), 0, 299), np.clip(320 + (P[:, 0] * 62).astype(int), 0, 639)), 1.)
    im = np.vstack([a, b]); im = np.clip(np.log1p(im) / 2.2 * 255, 0, 255).astype(np.uint8); cv2.putText(im, k + " %d" % len(P), (6, 18), 0, .55, 255, 1); im[420] = 90; out.append(im)
cv2.imwrite(sys.argv[1], np.hstack(out))
