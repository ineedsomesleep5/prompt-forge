"""python seats/o1/near.py <root> <f0> <f1> <step> <m>: loose pieces in the picture nearer than m, and pieces that move faster than 1.5 m/s against their neighbours' median (stray flyers) while in the picture"""
import sys, os
os.chdir(sys.argv[1]); sys.path[:0] = ["seats/o1", "seats/o2", "common"]
import numpy as np, camera as c, motion, freefall_common as fc
f0, f1, st, lim = (float(x) for x in sys.argv[2:6]); T = motion.T; nm = np.array([k["name"] for k in T["kinds"]])[np.asarray(T["kind"])]; near, fast = {}, {}
for f in np.arange(f0, f1 + 1e-6, st):
    t = float(fc.phys(f)); p = motion.state(t)[0]; v = (motion.state(t + .002)[0] - p) / .002; q = c.project(f, p); on = (q[:, 2] > 0) & (abs(q[:, 0]) < .53) & (abs(q[:, 1]) < .53)
    d = np.linalg.norm(p - c.at(f)[0], axis=1); s = np.linalg.norm(v - np.median(v, axis=0), axis=1)
    for j in np.flatnonzero(on & (d < lim)): near.setdefault(int(j), []).append((round(float(d[j]), 2), f))
    for j in np.flatnonzero(on & (s > 1.5)): fast.setdefault(int(j), []).append((round(float(s[j]), 1), f))
for n, D, g in (("near", near, min), ("fast", fast, max)):
    print(n, len(D)); [print("  ", j, nm[j], g(v), "frames", v[0][1], "-", v[-1][1]) for j, v in sorted(D.items(), key=lambda x: g(x[1]) if g is min else (-g(x[1])[0],))[:10]]
