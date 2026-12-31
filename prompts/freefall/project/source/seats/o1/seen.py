"""python seats/o1/seen.py <root> <rows,..> <f0> <f1> <step>: where rows are in the picture (x, y with +-.5 the edge, depth m, size in px at 1920) with that root's motion"""
import sys, os
os.chdir(sys.argv[1]); sys.path[:0] = ["seats/o1", "seats/o2", "common"]
import numpy as np, camera as c, motion, freefall_common as fc
rows = [int(x) for x in sys.argv[2].split(",")]; f0, f1, st = (float(x) for x in sys.argv[3:6])
for f in np.arange(f0, f1 + 1e-6, st):
    p = motion.state(float(fc.phys(f)))[0][rows]; q = c.project(f, p); d = np.linalg.norm(p - c.at(f)[0], axis=1)
    print(f, [f"{r}:({a[0]:.2f},{a[1]:.2f}) {e:.2f}m{'' if a[2] > 0 and abs(a[0]) < .53 and abs(a[1]) < .53 else ' OUT'}" for r, a, e in zip(rows, q, d)])
