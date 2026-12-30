"""WORLD: kicked-up mud and snow, frozen in the air -> tmp/WORLD/clods.npz.  Lumps = noise-displaced balls, stretched along the throw; big sheets = many lumps joined by strings, skinned with marching cubes.
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe work/WORLD/clods.py"""
import numpy as np, time
from skimage import measure
from scipy import ndimage as ni
t0 = time.time(); OUT = {}
def noise3(shape, cell, rng): c = [max(2, int(s / cell) + 3) for s in shape]; a = rng.random(c).astype(np.float32); return ni.zoom(a, [s / (k - 1.0001) for s, k in zip(shape, c)], order=3)[:shape[0], :shape[1], :shape[2]]
def fit(a, shape): return np.pad(a, [(0, max(0, s - k)) for s, k in zip(shape, a.shape)], mode="edge")[:shape[0], :shape[1], :shape[2]]
def skin(f, lo, h, iso=0.):
    f = np.pad(f, 1, constant_values=-1.); v, t, _, _ = measure.marching_cubes(f, iso, step_size=1); return (v - 1) * h + lo, t[:, ::-1]
def lump(seed, n=34, stretch=1., rough=1.):
    rng = np.random.default_rng(seed); g = np.linspace(-1, 1, n); X, Y, Z = np.meshgrid(g, g, g, indexing="ij"); ax = rng.uniform(.55, .85, 3); r = np.sqrt((X / ax[0] / stretch ** .5) ** 2 + (Y / ax[1]) ** 2 + (Z / ax[2]) ** 2); s = (n,) * 3
    q = 1 - r + rough * (.50 * (fit(noise3(s, 11, rng), s) - .5) + .34 * (fit(noise3(s, 5, rng), s) - .5) + .20 * (fit(noise3(s, 2.6, rng), s) - .5)); lab, k = ni.label(q > 0)
    if k > 1: big = 1 + np.argmax(ni.sum(q > 0, lab, range(1, k + 1))); q = np.where((lab == big) | (q <= 0), q, -.05)
    v, t = skin(q, np.array((-1., -1, -1)), g[1] - g[0]); v -= v.mean(0); return v / np.ptp(v, 0).max(), t
for i in range(10): v, t = lump(100 + i, 34 if i < 6 else 26, 1 + .5 * (i % 3), 1.); OUT[f"lump{i}_v"], OUT[f"lump{i}_f"] = v.astype(np.float32), t.astype(np.int32)
def burst(seed, n, size, up, fan, dirx, h=.007, sheet=0, crumbs=900, rmax=.022):
    """a kick: material leaves the ground at the origin mainly towards +X (dirx) and up; the cloud is caught after ~.12 s. Returns skin of the joined part + loose crumbs (pos, size, vel dir)"""
    rng = np.random.default_rng(seed); az = rng.normal(0, fan, n); el = np.clip(rng.normal(up, .24, n), .08, 1.45); sp = size * rng.beta(2., 2.2, n) * 1.6 + .05 * size; d = np.stack([np.cos(el) * np.cos(az) * dirx, np.cos(el) * np.sin(az), np.sin(el)], 1); P = d * sp[:, None]; P[:, 2] = np.maximum(P[:, 2] - .35 * (sp / size) ** 2 * size * .25, .0); rad = rng.lognormal(np.log(rmax * .42), .5, n).clip(.004, rmax) * (1.15 - .5 * sp / (sp.max() + 1e-6))
    seg = []                                # strings between neighbours along the same ray
    order = np.argsort(az)
    for a, b in zip(order[:-1], order[1:]):
        if np.linalg.norm(P[a] - P[b]) < size * .30 and rng.random() < .75: seg.append((a, b))
    for a in rng.integers(0, n, n // 3): seg.append((a, -1))
    lo = P.min(0) - .05; hi = P.max(0) + .05; dim = np.ceil((hi - lo) / h).astype(int) + 1; F = np.full(dim, -1., np.float32)
    def ball(c, r, el=None):
        i0 = np.maximum(((c - 2.2 * r - lo) / h).astype(int), 0); i1 = np.minimum(((c + 2.2 * r - lo) / h).astype(int) + 2, dim); g = np.meshgrid(*[lo[k] + np.arange(i0[k], i1[k]) * h - c[k] for k in range(3)], indexing="ij"); e = el if el is not None else c / (np.linalg.norm(c) + 1e-6); al = sum(g[k] * e[k] for k in range(3)); q = np.sqrt(sum(x * x for x in g) - al ** 2 * .62 + 1e-9); s = np.s_[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]; F[s] = np.maximum(F[s], 1 - q / r)
    for p, r in zip(P, rad): ball(p, r)
    for a, b in seg:
        A, B = P[a], (P[b] if b >= 0 else P[a] * rng.uniform(.35, .7)); m = max(3, int(np.linalg.norm(A - B) / (h * 1.1))); ra = rad[a]; rb = rad[b] if b >= 0 else ra * .8
        for u in np.linspace(0, 1, m): r = (ra * (1 - u) + rb * u) * (.30 + .5 * (2 * u - 1) ** 2); r = max(r, h * .62); ball(A * (1 - u) + B * u + np.array((0, 0, .1 * size * u * (1 - u))), r, (B - A) / (np.linalg.norm(B - A) + 1e-6))
    F += .55 * (fit(noise3(tuple(dim), 5, rng), dim) - .5) * (F > -.9) + .35 * (fit(noise3(tuple(dim), 2.5, rng), dim) - .5) * (F > -.9); v, t = skin(F, lo, h); k = crumbs; az = rng.normal(0, fan * 1.25, k); el = np.clip(rng.normal(up, .36, k), .03, 1.5); sp = size * rng.beta(1.9, 1.7, k) * 2.1; d = np.stack([np.cos(el) * np.cos(az) * dirx, np.cos(el) * np.sin(az), np.sin(el)], 1); C = d * sp[:, None]; C[:, 2] = np.maximum(C[:, 2] - .10 * (sp / size) ** 2 * size, .004); s = rng.lognormal(np.log(rmax * .28), .62, k).clip(.0015, rmax * 1.1); return v, t, C, s, d
SP = [("kick0", 31, 70, .42, .75, .45, 1), ("kick1", 32, 95, .60, .62, .62, 1), ("kick2", 33, 55, .32, .95, .9, 1), ("splash0", 34, 150, .55, .85, 1.5, 1), ("splash1", 35, 110, .75, .55, .38, 1), ("sheet0", 36, 210, .70, .50, .55, 1)]
for nm, sd, n, size, up, fan, dx in SP:
    v, t, C, s, d = burst(sd, n, size, up, fan, dx, h=.0065, crumbs=700 if "kick" in nm else 1100); OUT[nm + "_v"], OUT[nm + "_f"], OUT[nm + "_c"], OUT[nm + "_s"], OUT[nm + "_d"] = v.astype(np.float32), t.astype(np.int32), C.astype(np.float32), s.astype(np.float32), d.astype(np.float32); print(nm, len(t), round(time.time() - t0, 1), flush=True)
np.savez("tmp/WORLD/clods.npz", **OUT); print("total", round(time.time() - t0, 1))
