"""removes the small loose flakes from the cloud skins (they look like bits of paper)"""
import numpy as np, glob, os
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for p in sorted(glob.glob("cache/cm/*.npz")):
    d = dict(np.load(p)); T = d["T"]; n = len(d["P"]); e = np.concatenate([T[:, :2], T[:, 1:]]); k, lab = connected_components(coo_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), shape=(n, n)), False); c = np.bincount(lab)
    if "sea" in p:                                                                 # parts that touch the tile border belong to the neighbour: keep them
        P = d["P"]; lo, hi = P.min(0), P.max(0); b = ((P[:, :2]-lo[:2] < .004*(hi-lo)[:2]) | (hi[:2]-P[:, :2] < .004*(hi-lo)[:2])).any(1); tb = np.zeros(k, bool); tb[np.unique(lab[b])] = True
    else: tb = np.zeros(k, bool)
    ok = (c > .02*c.max()) | tb; keep = ok[lab]; idx = np.cumsum(keep)-1; f = keep[T[:, 0]]; d["T"] = idx[T[f]].astype(T.dtype)
    for q in d:
        if q != "T" and getattr(d[q], "ndim", 0) and len(d[q]) == n: d[q] = d[q][keep]
    np.savez(p[:-4]+"_tmp.npz", **d); os.replace(p[:-4]+"_tmp.npz", p); print(os.path.basename(p), "parts", k, "kept", int(ok.sum()), "points", n, "->", int(keep.sum()), flush=True)
print("PRUNED")
