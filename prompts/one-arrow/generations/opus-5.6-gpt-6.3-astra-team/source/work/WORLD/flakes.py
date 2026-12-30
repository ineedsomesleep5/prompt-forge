"""WORLD: snow flakes as real things -> tmp/WORLD/flakes.npz (meshes).  Crystals grown with Reiter's cellular model on a hexagonal grid, then piled into clumps.
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe work/WORLD/flakes.py"""
import numpy as np, numba as nb, time, cv2
t0 = time.time(); RNG = np.random.default_rng(5)
@nb.njit(fastmath=True, cache=True)
def reiter(n, alpha, beta, gamma, steps):
    s = np.full((n, n), beta); c = n // 2; s[c, c] = 1.; ice = np.zeros((n, n), nb.boolean); D = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))
    for t in range(steps):
        rec = np.zeros((n, n), nb.boolean); far = False
        for i in range(1, n - 1):
            for j in range(1, n - 1):
                r = s[i, j] >= 1
                if not r:
                    for a, b in D:
                        if s[i + a, j + b] >= 1: r = True; break
                rec[i, j] = r
                if s[i, j] >= 1 and (i < n * .08 or j < n * .08): far = True
        if far: break
        u = np.where(rec, 0., s); v = np.where(rec, s + gamma, 0.); q = u.copy()
        for i in range(1, n - 1):
            for j in range(1, n - 1):
                m = 0.
                for a, b in D: m += u[i + a, j + b]
                q[i, j] = u[i, j] + alpha / 2 * (m / 6 - u[i, j])
        s = q + v
    return s
def crystal(a, b, g, n=121, steps=2000):
    """plate mesh (unit diameter): hex cells that are ice, two sides + rim"""
    s = reiter(n, a, b, g, steps); ice = s >= 1; i, j = np.nonzero(ice); c = n // 2; x = (i - c) + (j - c) * .5; y = (j - c) * .8660254; R = np.hypot(x, y).max()
    # triangle lattice of cell centres: triangles whose three corners are ice
    id_ = -np.ones((n, n), int); id_[i, j] = np.arange(len(i)); T = []
    for (p, q) in (((1, 0), (0, 1)), ((0, 1), (-1, 1))):
        k = id_[i, j]; k1 = id_[np.clip(i + p[0], 0, n - 1), np.clip(j + p[1], 0, n - 1)]; k2 = id_[np.clip(i + q[0], 0, n - 1), np.clip(j + q[1], 0, n - 1)]; ok = (k1 >= 0) & (k2 >= 0); T.append(np.stack([k, k1, k2], 1)[ok])
    T = np.concatenate(T); th = .010 + .016 * np.clip(s[i, j] - 1, 0, 1.2); V = np.stack([x / R / 2, y / R / 2, th], 1); nv = len(V); V2 = V.copy(); V2[:, 2] *= -1
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); es = np.sort(e, 1); _, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True); b = e[cnt[inv.ravel()] == 1]
    F = np.concatenate([T, T[:, ::-1] + nv, np.stack([b[:, 1], b[:, 0], b[:, 0] + nv], 1), np.stack([b[:, 1], b[:, 0] + nv, b[:, 1] + nv], 1)]); return np.concatenate([V, V2]), F
def fern(seed, rich=1., k3=True, light=False):
    """stellar dendrite, 1 wide, thin ridged ribbons: 6 arms, side branches at 60 deg, small ones on those. No two arms quite alike, as in nature"""
    g = np.random.default_rng(seed); V, F = [], []; n = [0]; nb = int(g.integers(5, 10) * rich); pos = np.sort(g.uniform(.16, .93, nb)); ln = g.uniform(.10, .30, nb) * (1.15 - pos) * 1.6; tip = g.uniform(.6, 1.6); wid = g.uniform(.010, .019)
    def rib(p, d, L, w0, w1, z=0.):
        s = np.array((-d[1], d[0]))
        if light: k = n[0]; w0 *= 1.7; w1 *= 1.7; e = p + d * L; V.extend([(*(p - s * w0), z), (*(p + s * w0), z), (*(e + s * w1), z + L * .06), (*(e - s * w1), z - L * .03)]); F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)]); n[0] += 4; return
        m = 4; u = np.linspace(0, 1, m)
        for q in u: c = p + d * L * q; w = (w0 + (w1 - w0) * q) * (1 + .25 * g.normal()); V.extend([(*(c - s * w), z), (*c, z + w * .55), (*(c + s * w), z)])
        for i in range(m - 1): k = n[0] + i * 3; F.extend([(k, k + 3, k + 4), (k, k + 4, k + 1), (k + 1, k + 4, k + 5), (k + 1, k + 5, k + 2)])
        n[0] += m * 3
    for a in range(6):
        t = a * np.pi / 3 + g.normal(0, .015); d = np.array((np.cos(t), np.sin(t))); L = .5 * g.uniform(.82, 1.); rib(np.zeros(2), d, L, wid * 1.25, wid * .35 * tip)
        for q, l in zip(pos, ln):
            for sg in (-1, 1):
                if g.random() < .08: continue
                e = t + sg * np.pi / 3 + g.normal(0, .03); d2 = np.array((np.cos(e), np.sin(e))); l2 = l * g.uniform(.75, 1.1) * .62; b = d * L * q; rib(b, d2, l2, wid * .8, wid * .22, .002 * sg)
                if k3 and l2 > .055:
                    for r in np.linspace(.35, .85, 3):
                        for s3 in (-1, 1): e3 = e + s3 * np.pi / 3; rib(b + d2 * l2 * r, np.array((np.cos(e3), np.sin(e3))), l2 * .34 * (1.2 - r) * g.uniform(.6, 1.1), wid * .5, wid * .15, .003)
    r0 = g.uniform(.03, .10); k = n[0]; V.append((0, 0, .006)); V.extend([(r0 * np.cos(i * np.pi / 3), r0 * np.sin(i * np.pi / 3), .001) for i in range(6)]); F.extend([(k, k + 1 + i, k + 1 + (i + 1) % 6) for i in range(6)]); n[0] += 7; return np.array(V, float), np.array(F, int)
CR = [fern(200 + i) for i in range(10)]; LO = [fern(300 + i, .45, False, True) for i in range(8)]; print([len(f) for _, f in CR], [len(f) for _, f in LO], round(time.time() - t0, 1), "s", flush=True)
def rot(r):
    q = r.normal(size=4); q /= np.linalg.norm(q); w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def clump(k, lib, r, flat=.6, broken=.3):
    """k crystals stuck together one after the other: each new one is pushed in from outside until it touches"""
    V, F, n = [], [], 0; C = []
    for i in range(k):
        v, f = lib[r.integers(len(lib))]; size = r.uniform(.45, 1.) * (1 if i else 1.1); v = v * size
        if r.random() < broken: side = r.normal(size=2); side /= np.linalg.norm(side); keep = (v[:, :2] @ side) < r.uniform(-.05, .25) * size; ok = keep[f].all(1); f = f[ok]; u, f = np.unique(f, return_inverse=True); v = v[u]; f = f.reshape(-1, 3)
        v = v + np.stack([0 * v[:, 0], 0 * v[:, 0], r.uniform(-.5, .5) * (v[:, 0] ** 2) * .5], 1); v = v @ rot(r).T
        if C:
            d = r.normal(size=3); d[2] *= flat; d /= np.linalg.norm(d); P = np.array(C); t = max(0, (P @ d).max()) + .12 * size; c = d * t * r.uniform(.5, .95) + r.normal(0, .06, 3)
        else: c = np.zeros(3)
        C.append(c); V.append(v + c); F.append(f + n); n += len(v)
    V = np.concatenate(V); F = np.concatenate(F); V -= (V.min(0) + V.max(0)) / 2; return V / (np.ptp(V, 0).max()), F
OUT = {}
r = np.random.default_rng(21)
for i, k in enumerate((1, 2, 5, 9, 15, 24, 34, 46)): v, f = clump(k, CR, r, broken=0 if k == 1 else .55); OUT[f"near{i}_v"] = v.astype(np.float32); OUT[f"near{i}_f"] = f.astype(np.int32)
for i, k in enumerate((2, 3, 4, 5, 7, 9)): v, f = clump(k, LO, r); OUT[f"mid{i}_v"] = v.astype(np.float32); OUT[f"mid{i}_f"] = f.astype(np.int32)
np.savez("tmp/WORLD/flakes.npz", **OUT); print({k: len(v) for k, v in OUT.items() if k[-1] == "f"}, round(time.time() - t0, 1), "s")
