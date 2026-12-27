"""close every open rim of the gold meshes with a fan (system python). close_holes.py name ... ; keeps the original as work/<name>_open.npz"""
import sys, os, shutil, numpy as np
for name in sys.argv[1:]:
    p = "geo/%s.npz" % name; d = dict(np.load(p)); V, Q = d["V"], d["Q"]; tri = (Q[:, 3] == Q[:, 2]) | (Q[:, 3] < 0); n = len(V)
    E = np.concatenate([Q[~tri][:, [0, 1]], Q[~tri][:, [1, 2]], Q[~tri][:, [2, 3]], Q[~tri][:, [3, 0]], Q[tri][:, [0, 1]], Q[tri][:, [1, 2]], Q[tri][:, [2, 0]]]).astype(np.int64); E = E[E[:, 0] != E[:, 1]]
    k = np.minimum(E[:, 0], E[:, 1])*n+np.maximum(E[:, 0], E[:, 1]); u, i, c = np.unique(k, return_index=True, return_counts=True); B = E[i[c == 1]]; nxt = {}
    for a, b in B: nxt.setdefault(int(b), []).append(int(a))          # the cap runs against the direction of the neighbour face
    loops = []
    while nxt:
        s = next(iter(nxt)); L = [s]; q = s
        while q in nxt:
            r = nxt[q].pop()
            if not nxt[q]: del nxt[q]
            if r == s: break
            L.append(r); q = r
        loops.append(L)
    print(name, "verts", n, "faces", len(Q), "tris", int(tri.sum()), "open edges", len(B), "loops", len(loops), "sizes", sorted(map(len, loops))[-8:], [np.round(V[L].mean(0), 0).tolist() for L in sorted(loops, key=len)[-4:]])
    if not len(B): continue
    big = [L for L in loops if len(L) >= 3]; C = np.array([V[L].mean(0) for L in big], V.dtype); F = []
    for j, L in enumerate(big): m = n+j; F += [(L[t], L[(t+1) % len(L)], m) for t in range(len(L))]
    F = np.array(F); d["V"] = np.concatenate([V, C]); d["Q"] = np.concatenate([Q, np.stack([F[:, 0], F[:, 1], F[:, 2], F[:, 2] if (Q[:, 3] >= 0).all() else -np.ones(len(F), int)], 1).astype(Q.dtype)])
    for a in d:
        if a not in ("V", "Q") and d[a].ndim >= 1 and len(d[a]) == n: d[a] = np.concatenate([d[a], np.stack([d[a][L].mean(0) for L in big]).astype(d[a].dtype)])
    if "--write" in os.environ.get("CH", ""): os.path.exists("work/%s_open.npz" % name) or shutil.copy(p, "work/%s_open.npz" % name); np.savez(p, **d); print("   written", d["V"].shape, d["Q"].shape)
