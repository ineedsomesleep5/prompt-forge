"""WORLD: wet snow torn out of the ground, caught in the air: joined sheets with holes, ropes, fingers, heavy lumps at their heads.  Points thrown on straight rays -> density grid -> skin.  -> tmp/WORLD/erupt.npz
Local frame: origin = impact on the ground, metres, main direction built in for the big one (d0), along +X and up for the foot plumes.   tools/q.py run -- venv/Scripts/python.exe work/WORLD/erupt.py"""
import numpy as np, time
from concurrent.futures import ProcessPoolExecutor
OUTC = {}
def make(job):
    from skimage import measure
    from scipy import ndimage as ni
    nm, seed, d, H, size, nj, sheets, cone, spread, rmax = job; r = np.random.default_rng(seed); d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross(d, (.31, .87, .39)); a /= np.linalg.norm(a); b = np.cross(d, a); P, D = [], []
    K = [(r.normal(size=3) * 6.283 / lam, np.cross(r.normal(size=3), r.normal(size=3)), r.uniform(0, 6.28), amp) for lam, amp in ((.45, .055), (.22, .035), (.10, .017), (.05, .008)) for _ in range(7)]
    def curl(p):
        o = np.zeros_like(p)
        for k, v, ph, amp in K: c = np.cross(k, v); o += np.sin(p @ k + ph)[:, None] * c / (np.linalg.norm(c) + 1e-9) * amp * .55
        return o
    def ray(n, deg): th = np.radians(deg) * r.uniform(0, 1, n) ** .6; ph = r.uniform(0, 6.283, n); return d * np.cos(th)[:, None] + (a * np.cos(ph)[:, None] + b * np.sin(ph)[:, None]) * np.sin(th)[:, None]
    def dens(rad): return max(12, int(3.2 * 4.19 * rad ** 3 / H ** 3))
    def noise2(u, v, s): q = np.random.default_rng(s).normal(size=(9, 4)); return sum(np.sin(u * q[i, 0] * 3.1 * (1 + i * .5) + v * q[i, 1] * 3.1 * (1 + i * .5) + q[i, 2] * 9) / (1 + i * .5) for i in range(9)) / 2.2
    # jets: broken lumps in front (grains glued to grains), crumbs that tear off and follow on the same ray, slower
    def clump(c, h, soil):
        k = r.integers(12, 28); cc = c + r.normal(0, .44, (k, 3)) * h * r.uniform(.55, 1.25, 3)
        pl = r.normal(size=(3, 3)); pl /= np.linalg.norm(pl, axis=1)[:, None]; cut = r.uniform(.12, .62, 3) * h          # broken faces: three planes shear it
        for q0 in cc:
            rr = max(H * 1.1, h * r.uniform(.17, .44)); m = max(10, int(dens(rr) * .75)); e = r.normal(size=(m, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; w = q0 + e * (r.random(m) ** .40)[:, None] * rr * r.uniform(.6, 1.25, 3)
            if h > 3 * H: w = w[((w - c) @ pl.T < cut + r.normal(0, .035 * h, (m, 1))).all(1)]
            P.append(w); D.append(np.full(len(w), np.clip(soil + r.normal(0, .25), 0, 1) if soil else 0.))
    q = ray(nj, cone); L = size * (.28 + .90 * r.beta(1.4, 2.0, nj)); o = r.normal(0, 1, (nj, 3)) * (spread, spread, .0); hr = np.clip(r.lognormal(np.log(rmax * .36), .60, nj), H * 1.8, rmax); CR = []
    for i in range(nj):
        soil = (r.random() < .34) * r.uniform(.45, 1.); c0 = o[i] + q[i] * L[i]; c0 = c0 + curl(c0[None])[0]; clump(c0, hr[i], soil); nc = int(26 + 1600 * hr[i]); u = r.beta(1.6, 1.3, nc) * 1.12; w = hr[i] * (.35 + 1.5 * r.random(nc)) + .035 * size * (1.1 - u).clip(.1)
        pc = o[i] * (1 - .4 * u)[:, None] + q[i] * (L[i] * u)[:, None]; pc = pc + curl(pc) + r.normal(0, .55, (nc, 3)) * w[:, None]; sz = np.minimum(r.lognormal(np.log(.0024), .62, nc), .55 * hr[i]).clip(.0009, .013); CR.append(np.column_stack([pc, sz, np.repeat(q[i][None], nc, 0), np.full(nc, soil * .8)]))
        for _ in range(r.integers(1, 4)): j = r.integers(nc); clump(pc[j], hr[i] * r.uniform(.22, .55), soil)
    # low torn wall at the foot, full of holes, already falling apart into grains
    for j in range(sheets):
        n = int(size * size * 300000 * (.0045 / H) ** 2); az0 = r.uniform(-.7, .7) + (j - (sheets - 1) / 2) * 1.5; wide = r.uniform(.4, .8); az = az0 + wide * r.uniform(-1, 1, n); s = r.uniform(0, 1, n) ** .8; el = np.radians(r.uniform(26, 44)) + .16 * noise2(az * 1.4, s * 1.2, seed + 20 + j); top = size * r.uniform(.26, .46) * np.clip(.70 + .50 * noise2(az * 3.6, 0 * s + 3, seed + 40 + j) + .45 * noise2(az * 12, 0 * s + 5, seed + 60 + j), .08, 1.6)
        hole = noise2(az * 7, s * 4, seed + 80 + j) + .8 * noise2(az * 19, s * 11, seed + 90 + j); keep = hole > -.45 + 1.9 * s ** 1.2; th = .011 * (1 - .4 * s) * size ** .5; di = d * np.cos(el)[:, None] + (a * np.cos(az)[:, None] + b * np.sin(az)[:, None]) * np.sin(el)[:, None]; base = (a * np.cos(az)[:, None] + b * np.sin(az)[:, None]) * spread * .9 * [1, 1, .1]
        p = base + di * (s * top)[:, None]; p = p + curl(p) * s[:, None] + r.normal(0, 1, (n, 3)) * th[:, None] * .6; P.append(p[keep]); D.append(np.clip(.60 - .9 * s + .35 * noise2(az * 4, s * 3, seed + 7), 0, 1)[keep])
        nc = 900; i = r.integers(0, n, nc); pc = p[i] + di[i] * r.exponential(.07 * size, nc)[:, None] + r.normal(0, .02, (nc, 3)); CR.append(np.column_stack([pc, r.lognormal(np.log(.0026), .6, nc).clip(.0009, .012), di[i], r.uniform(0, .6, nc)]))
    # the heap at the foot
    m = int(dens(spread * .55)); p = r.normal(0, 1, (m, 3)) * [spread * .75, spread * .75, spread * .20]; P.append(p); D.append(r.uniform(0, .8, m))
    P = np.concatenate(P); D = np.concatenate(D); ok = P[:, 2] > -.03; P, D = P[ok], D[ok]; lo = P.min(0) - 5 * H; I = ((P - lo) / H).astype(int); n = I.max(0) + 6; k = (I[:, 0] * n[1] + I[:, 1]) * n[2] + I[:, 2]; N = int(np.prod(n)); g = np.bincount(k, minlength=N).astype(np.float32); gd = np.bincount(k, D, N).astype(np.float32); g = np.minimum(g, 4).reshape(n) + 0.; gd = gd.reshape(n); c = np.minimum(g, 4)
    F = ni.gaussian_filter(g, .95); jit = ni.gaussian_filter(r.random(tuple(n)).astype(np.float32), .62); jit = (jit - .5) / jit.std(); F = F * np.clip(1 + .52 * jit, .1, 2.4); lab, kk = ni.label(F > .42); sz = np.bincount(lab.ravel()); F = np.where((lab > 0) & (sz[lab] < 14), .0, F); v, t, _, _ = measure.marching_cubes(F, .42)
    occ = (F > .42).astype(np.float32); cav = ni.map_coordinates(ni.gaussian_filter(occ, 3.), v.T, order=1); fine = ni.map_coordinates(ni.gaussian_filter(occ, 1.3), v.T, order=1); dirt = ni.map_coordinates(ni.gaussian_filter(gd, 1.6) / (ni.gaussian_filter(np.bincount(k, minlength=N).astype(np.float32).reshape(n), 1.6) + 1e-3), v.T, order=1)
    CR = np.concatenate(CR); CR = CR[CR[:, 2] > .0]; OUTC[nm] = CR
    return nm, (v * H + lo).astype(np.float32), t[:, ::-1].astype(np.int32), np.stack([cav, fine, dirt], 1).astype(np.float32), len(P), CR.astype(np.float32)
JOBS = [("big0", 11, (-.62, -.18, .76), .0045, 1.15, 210, 3, 46, .20, .046), ("foot0", 21, (.45, 0, .89), .0038, .62, 70, 2, 34, .10, .024), ("foot1", 22, (.62, 0, .78), .0038, .70, 80, 1, 27, .10, .026), ("foot2", 23, (.25, 0, .97), .0038, .55, 70, 2, 46, .11, .022), ("tall0", 24, (.10, 0, .99), .0044, 1.15, 100, 1, 16, .10, .030)]
if __name__ == "__main__":
    t0 = time.time(); O = {}
    with ProcessPoolExecutor(3) as ex:
        for nm, v, t, a, n, c in ex.map(make, JOBS): O[nm + "_v"], O[nm + "_f"], O[nm + "_a"], O[nm + "_c"] = v, t, a, c; print(nm, "points", n, "crumbs", len(c), "tris", len(t), "box", v.min(0).round(2), v.max(0).round(2), round(time.time() - t0, 1), flush=True)
    np.savez("tmp/WORLD/erupt.npz", **O)
