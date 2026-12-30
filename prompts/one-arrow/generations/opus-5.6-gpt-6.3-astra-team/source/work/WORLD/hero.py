"""WORLD: close-up pieces of thrown snow, slush, mud, crust -> tmp/WORLD/hero.npz (unit size: longest half axis 1).  Wet snow = grains glued to grains, torn, with flat breaks; built as a distance field, skinned.
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe work/WORLD/hero.py"""
import numpy as np, time, sys
from concurrent.futures import ProcessPoolExecutor
def noise3(n, cell, rng):
    from scipy import ndimage as ni
    c = max(2, int(n / cell) + 3); a = rng.random((c, c, c)).astype(np.float32); q = ni.zoom(a, n / (c - 3), order=3)[:n, :n, :n] if False else ni.map_coordinates(ni.spline_filter(a, 3), np.meshgrid(*[np.linspace(1, c - 2, n)] * 3, indexing="ij"), order=3, prefilter=False); return (q - .5).astype(np.float32)
def make(job):
    from skimage import measure
    from scipy import ndimage as ni
    kind, seed, n = job; rng = np.random.default_rng(seed); R = 1.18; g = np.linspace(-R, R, n, dtype=np.float32); h = g[1] - g[0]; X, Y, Z = np.meshgrid(g, g, g, indexing="ij"); F = np.full((n, n, n), -1., np.float32)      # F: > 0 inside, about metres/unit
    def ball(c, r, sq=(1, 1, 1), k=0.):
        w = r * 1.5 + 2 * h; i0 = np.clip(((c - w + R) / h).astype(int), 0, n - 1); i1 = np.clip(((c + w + R) / h).astype(int) + 2, 1, n); s = np.s_[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]]; q = r - np.sqrt(((X[s] - c[0]) / sq[0]) ** 2 + ((Y[s] - c[1]) / sq[1]) ** 2 + ((Z[s] - c[2]) / sq[2]) ** 2)
        if k: a = F[s]; m = np.clip(.5 + .5 * (q - a) / k, 0, 1); F[s] = a * (1 - m) + q * m + k * m * (1 - m)
        else: F[s] = np.maximum(F[s], q)
    def surf(m, depth=1.2):
        i = np.argwhere(np.abs(F) < depth * h); i = i[rng.integers(0, len(i), m)]; return g[i] + rng.uniform(-.5, .5, (m, 3)) * h
    ax = np.sort(rng.uniform(.42, .95, 3))[::-1]; ax[0] = 1
    if kind == "crust":          # a piece of the frozen skin: thin plate, straight breaks, grains below
        th = rng.uniform(.07, .12); Q = np.minimum(th - np.abs(Z - .16 * (X * X * rng.uniform(-.5, .8) + X * Y * rng.uniform(-.4, .4)) - .05 * noise3(n, n / 5, rng)), 9.)
        for a in np.sort(rng.uniform(0, 6.283, 7)): d = np.array((np.cos(a), np.sin(a))); Q = np.minimum(Q, rng.uniform(.45, .92) - X * d[0] - Y * d[1] + .20 * noise3(n, n / 7, rng) + .07 * noise3(n, n / 22, rng))
        F = np.maximum(F, Q); p = surf(1100); p = p[p[:, 2] < .02 + .1 * rng.random(len(p))]
        for c in p: ball(c - (0, 0, rng.uniform(0, .05)), rng.uniform(.022, .062))
    elif kind == "mud":          # sheared soil: planes, cracks, some roots
        q = .80 - np.sqrt((X / ax[0]) ** 2 + (Y / ax[1]) ** 2 + (Z / ax[2]) ** 2) * .84
        for _ in range(9): d = rng.normal(size=3); d /= np.linalg.norm(d); q = np.minimum(q, rng.uniform(.30, .62) * (abs(d[0]) * ax[0] + abs(d[1]) * ax[1] + abs(d[2]) * ax[2]) - X * d[0] - Y * d[1] - Z * d[2])
        rid = np.abs(noise3(n, n / 5, rng)); q += .22 * noise3(n, n / 6, rng) + .13 * noise3(n, n / 13, rng) - .16 * np.exp(-(rid / .035) ** 2); F = np.maximum(F, q)
        for c in surf(90): ball(c, min(.07, rng.lognormal(np.log(.026), .5)), k=.03)
        F += .10 * noise3(n, 4., rng) + .05 * noise3(n, 2.4, rng)
    else:          # snow / slush: a chain of heavier lumps, then grains on grains
        m = rng.integers(5, 10); c = np.cumsum(rng.normal(0, .30, (m, 3)) * ax, 0); c -= c.mean(0); c *= .62 / max(.35, np.abs(c).max())
        for p in c: ball(p, rng.uniform(.20, .42), rng.uniform(.7, 1.2, 3), .10)
        F += (.34 * noise3(n, n / 5, rng) + .26 * noise3(n, n / 11, rng))
        for _ in range(2):          # a clean break here and there
            d = rng.normal(size=3); d /= np.linalg.norm(d); F = np.minimum(F, rng.uniform(.38, .60) - X * d[0] - Y * d[1] - Z * d[2] + .22 * noise3(n, n / 8, rng))
        if kind == "snow":
            for k, lo, hi in ((300, .035, .10), (2600 if n > 90 else 1500, .016, .046)):
                P = surf(k); P = P[(np.sin(P @ rng.normal(size=3) * 3.1 + rng.uniform(0, 6)) + rng.normal(0, .5, len(P))) > -.35]          # grainy here, broken smooth there
                for p in P: ball(p, rng.uniform(lo, hi), rng.uniform(.55, 1.25, 3), .012)
            F += .085 * noise3(n, 3.0, rng) + .05 * noise3(n, 6.5, rng)
        else:                       # slush: half melted, webs and drips, few grains left
            for p in surf(260): ball(p, rng.uniform(.04, .12), k=.07)
            for _ in range(9):
                p = surf(1)[0]; d = p / (np.linalg.norm(p) + 1e-6) + rng.normal(0, .3, 3); L = rng.uniform(.15, .45)
                for u in np.linspace(0, 1, 16): ball(p + d * L * u, (.075 * (1 - u) ** 1.2 + .020 + (.03 if u > .93 else 0)), k=.05)
            for p in surf(700): ball(p, rng.uniform(.016, .036))
            F = ni.gaussian_filter(F, .75)
    F[[0, -1]] = F[:, [0, -1]] = F[:, :, [0, -1]] = -.1; lab, k = ni.label(F > 0)
    if k > 1: sz = ni.sum(F > 0, lab, range(1, k + 1)); keep = np.isin(lab, 1 + np.nonzero(sz >= sz.max() * .9)[0]); F = np.where((lab > 0) & ~keep, -.02, F)
    v, t, _, _ = measure.marching_cubes(F, 0.); occ = (F > 0).astype(np.float32); cav = ni.map_coordinates(ni.gaussian_filter(occ, n / 28), v.T, order=1); fine = ni.map_coordinates(ni.gaussian_filter(occ, 1.6), v.T, order=1); v = v * h - R; v -= (v.max(0) + v.min(0)) / 2; v /= np.abs(v).max(); return f"{kind}{seed % 100}", v.astype(np.float32), t[:, ::-1].astype(np.int32), np.stack([cav, fine], 1).astype(np.float32)
JOBS = [("snow", 100 + i, 104 if i < 4 else 72) for i in range(9)] + [("slush", 200 + i, 96 if i < 3 else 68) for i in range(7)] + [("mud", 300 + i, 92 if i < 3 else 64) for i in range(7)] + [("crust", 400 + i, 92 if i < 2 else 70) for i in range(6)]
if __name__ == "__main__":
    t0 = time.time(); O = {}
    with ProcessPoolExecutor(4) as ex:
        for nm, v, t, a in ex.map(make, JOBS): O[nm + "_v"], O[nm + "_f"], O[nm + "_a"] = v, t, a; print(nm, len(t), round(time.time() - t0, 1), flush=True)
    np.savez("tmp/WORLD/hero.npz", **O)
