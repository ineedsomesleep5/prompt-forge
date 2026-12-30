"""sim result -> cache/FIRE/banner2/mesh.npz (faces, attributes) + banner.pc2 (positions F0..F1): smoothed cloth + frayed thread ends + threads that still bridge the tear"""
import numpy as np, struct, time; t0 = time.time(); D = np.load("cache/FIRE/banner2/cloth.npz"); P = np.load("cache/FIRE/banner2/pos.npy"); F0, F1 = int(D["F0"]), int(D["F1"]); ny, nz = D["yy"].shape; N = ny * nz; g = ~D["gone"].ravel(); E, K, b = D["E"], D["K"], D["brk"]
idx = np.arange(N).reshape(ny, nz); Q = np.stack((idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]), -1).reshape(-1, 4); Q = Q[g[Q].all(1)]; bt = np.full((2, N), 9999., np.float32)
for d in (0, 1): m = (K == d) & (b > 0); bt[d, E[m, 0]] = b[m]
tf = np.minimum.reduce((bt[0][Q[:, 0]], bt[0][Q[:, 3]], bt[1][Q[:, 0]], bt[1][Q[:, 1]])); used = np.unique(Q)
S = np.empty_like(P); st = K < 2; Es, bs = E[st], b[st]
for n, f in enumerate(range(F0, F1 + 1)):        # take out the zigzag of the grid, never across a tear
    x = P[n].astype(np.float64); ok = ~((bs > 0) & (bs <= f)); e = Es[ok]; w = np.bincount(e[:, 0], minlength=N) + np.bincount(e[:, 1], minlength=N)
    for it in range(4):
        a = np.stack([np.bincount(e[:, 0], x[e[:, 1], c], N) + np.bincount(e[:, 1], x[e[:, 0], c], N) for c in range(3)], 1); y = np.where(w[:, None] > 1, a / np.maximum(w, 1)[:, None], x); lam = .55 if it % 2 == 0 else -.38; x = x + lam * (y - x)
    S[n] = x
rng = np.random.default_rng(3); yy, zz, bd = D["yy"].ravel(), D["zz"].ravel(), D["bd"].ravel(); HZ = float(D["HZ"]); m = (K < 2) & (b > 0); ed, kb, bb = E[m], K[m], b[m]; step = {0: nz, 1: 1}; roots = []; back = []; tb = []
for s in (0, 1):
    r = ed[:, s]; o = r - (ed[:, 1 - s] - r); ok = (o >= 0) & (o < N); ok &= g[np.clip(o, 0, N - 1)] & g[r] & (rng.uniform(size=len(r)) < .62); roots.append(r[ok]); back.append(o[ok]); tb.append(bb[ok])
be = np.where(g & (bd > 0) & (bd < .006) & (rng.uniform(size=N) < .5))[0]; roots.append(be); back.append(np.clip(np.where(rng.uniform(size=len(be)) < .5, be + 1, be + nz * np.sign(rng.uniform(-1, 1, len(be))).astype(int)), 0, N - 1)); tb.append(np.zeros(len(be)))
R, B, T = np.concatenate(roots), np.concatenate(back), np.concatenate(tb); n = len(R); seg, sd = 4, 3; L = np.clip(rng.lognormal(np.log(.0075), .6, n), .002, .030); rad = rng.uniform(.00016, .00034, n); curl = rng.normal(0, 1, (n, 3)); c2 = rng.normal(0, 1, (n, 3)); nv = seg + 1
C = np.empty((len(P), n * nv * sd, 3), np.float32); V = np.empty((len(P), 3), np.float32)
for k, f in enumerate(range(F0, F1 + 1)):
    x = S[k]; d = x[R] - x[B]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; gr = np.clip((f - T) / .6, 0, 1)[:, None] * L[:, None]; vel = (S[min(k + 1, len(S) - 1)][R] - S[max(k - 1, 0)][R]) / 2; vl = -vel / (np.linalg.norm(vel, axis=1, keepdims=True) + .02); u = np.cross(d, curl); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; w = np.cross(d, u); pts = []
    for q in range(nv): t = q / seg; c = x[R] + gr * (d * t + (u * .55 + vl * .5) * t * t + c2 * .16 * np.sin(5 * t + curl[:, :1]) * t); pts.append(c)
    for q in range(nv):
        for j in range(sd): a = 2 * np.pi * j / sd; C[k, np.arange(n) * nv * sd + q * sd + j] = pts[q] + (u * np.cos(a) + w * np.sin(a)) * (rad * (1 - .6 * q / seg))[:, None] * np.minimum(1, gr / .001)
base = np.arange(n)[:, None] * nv * sd; fq = np.array([(q * sd + j, q * sd + (j + 1) % sd, (q + 1) * sd + (j + 1) % sd, (q + 1) * sd + j) for q in range(seg) for j in range(sd)]); FQ = (base[:, None] + fq[None]).reshape(-1, 4)
# threads that outlive the faces beside them: they bridge the tear, then snap
al = (K < 2); e = E[al]; te = np.where(b[al] > 0, b[al], 9999.); fa = np.full((2, N), 9999.); 
ft = np.full(N, 9999.); np.minimum.at(ft, Q.ravel(), np.repeat(tf, 4)); near = np.minimum(ft[e[:, 0]], ft[e[:, 1]]); pick = (near < 9000) & (te > near + .15) & g[e].all(1) & (rng.uniform(size=len(e)) < .8); e, te = e[pick], te[pick]; ne = len(e); W = np.empty((len(P), ne * 6, 3), np.float32); re = rng.uniform(.0002, .0004, ne)
for k in range(len(P)):
    a, c = S[k][e[:, 0]], S[k][e[:, 1]]; d = c - a; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; u = np.cross(d, (.3, .5, .8)); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; w = np.cross(d, u)
    for s, p in ((0, a), (1, c)):
        for j in range(3): an = 2 * np.pi * j / 3; W[k, np.arange(ne) * 6 + s * 3 + j] = p + (u * np.cos(an) + w * np.sin(an)) * re[:, None]
be_ = np.arange(ne)[:, None] * 6; WQ = (be_[:, None] + np.array([(j, (j + 1) % 3, 3 + (j + 1) % 3, 3 + j) for j in range(3)])[None]).reshape(-1, 4)
re_ = np.full(N, -1); re_[used] = np.arange(len(used)); nu = len(used); n1 = nu + C.shape[1]; faces = np.concatenate((re_[Q], FQ + nu, WQ + n1)); tbreak = np.concatenate((tf, np.full(len(FQ), 9999.), np.repeat(te, 3))); tborn = np.concatenate((np.zeros(len(Q)), np.repeat(T, len(fq)), np.zeros(len(WQ))))
src = np.concatenate((used, np.repeat(R, nv * sd), np.repeat(e.ravel(), 3) if ne else np.zeros(0, int))).astype(int); hot = np.zeros(len(src)); hot[nu:n1] = np.tile(np.repeat(np.linspace(0, 1, nv), sd), n) * np.repeat(rng.uniform(size=n) < .55, nv * sd); tear = np.minimum(ft, 9999.)
for _ in range(3):          # distance (in cells) from the torn edge, for scorched rims
    t2 = tear.reshape(ny, nz).copy(); t = tear.reshape(ny, nz); t2[1:] = np.minimum(t2[1:], t[:-1] + .35); t2[:-1] = np.minimum(t2[:-1], t[1:] + .35); t2[:, 1:] = np.minimum(t2[:, 1:], t[:, :-1] + .35); t2[:, :-1] = np.minimum(t2[:, :-1], t[:, 1:] + .35); tear = t2.ravel()
np.savez("cache/FIRE/banner2/mesh.npz", faces=faces.astype(np.int32), tbreak=tbreak.astype(np.float32), tborn=tborn.astype(np.float32), uv=np.stack((yy[src], zz[src]), 1).astype(np.float32), bd=bd[src].astype(np.float32), scorch=D["scorch"].ravel()[src].astype(np.float32), hot=hot.astype(np.float32), tear=tear[src].astype(np.float32), thread=(np.arange(len(src)) >= nu).astype(np.float32), F0=F0, F1=F1, rest=np.concatenate((S[0][used], C[0], W[0])))
A = np.concatenate((S[:, used], C, W), 1).astype(np.float32); A = np.nan_to_num(A)
with open("cache/FIRE/banner2/banner.pc2", "wb") as fh: fh.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, A.shape[1], float(F0), 1., len(A))); fh.write(A.tobytes())
print("verts", A.shape, "faces", len(faces), "strands", n, "bridging threads", ne, "MB", A.nbytes >> 20, round(time.time() - t0, 1), "s")
