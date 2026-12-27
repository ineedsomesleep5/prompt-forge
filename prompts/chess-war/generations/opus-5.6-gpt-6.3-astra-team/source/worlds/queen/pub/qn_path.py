"""the lens on its way through the gold, in the resting space of each crown (written by dump_path.py)"""
import os, numpy as np
def local(i, R=15.):
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "geo", "cam.npz")); q, r = [], []
    for f, p, (s, a) in zip(d["F"], d["P"], d["S"][i]):
        if d["hit"]+3 <= f <= d["gal"]+12: c, n = np.cos(-a), np.sin(-a); q.append(np.array([p[0]*c-p[1]*n, p[0]*n+p[1]*c, p[2]])/s); r.append(R/s)
    return np.array(q), np.array(r)
