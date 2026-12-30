"""CAM: one explosion of powder snow as a sparse volume (cache/CAM/powder.vdb). Lumps fly out, each sheds a trail of fine powder that drag stops at once and turbulence tears.
local frame: origin = place of the impact on the ground, z up, main direction = d; units metres.   q.py cpu -- --python work/CAM/powder.py"""
import numpy as np, os, time, openvdb as vdb
t0 = time.time(); r = np.random.default_rng(1224); VX = .009; AGE = .165
d = np.array((-.62, -.18, .76)); d /= np.linalg.norm(d)
# turbulence: sum of random curl waves (divergence free), three octaves
K, A, PH = [], [], []
for lam, amp in ((.50, .17), (.22, .105), (.10, .055), (.05, .026)):
    for _ in range(14): k = r.normal(size=3); k = k / np.linalg.norm(k) * 6.283 / lam * r.uniform(.75, 1.3); a = np.cross(k, r.normal(size=3)); a = a / np.linalg.norm(a) * amp / 14 ** .5 * 1.6; K.append(k); A.append(a); PH.append(r.uniform(0, 6.283))
def turb(p):
    o = np.zeros_like(p)
    for k, a, ph in zip(K, A, PH): o += np.sin(p @ k + ph)[:, None] * a
    return o
def cone(n, deg, dr):
    a = np.cross(dr, [.31, .87, .39]); a /= np.linalg.norm(a); b = np.cross(dr, a); th = np.radians(deg) * r.uniform(0, 1, n) ** .6; ph = r.uniform(0, 6.283, n)
    return dr * np.cos(th)[:, None] + (a * np.cos(ph)[:, None] + b * np.sin(ph)[:, None]) * np.sin(th)[:, None]
P, W = [], []
def jets(n, m, dr, deg, v0, v1, rad, w, k=2.2, spread=.16):
    q = cone(n, deg, dr / np.linalg.norm(dr)); sp = v0 + (v1 - v0) * r.beta(1.3, 1.8, n); o = r.normal(0, 1, (n, 3)) * [spread, spread, .02]; o[:, 2] = np.abs(o[:, 2]); size = r.lognormal(0, .45, n)
    i = np.repeat(np.arange(n), m); s = AGE * r.uniform(0, 1, n * m) ** .80; e = (1 - np.exp(-k * s)) / k; pos = o[i] + q[i] * (sp[i] * e)[:, None]; pos[:, 2] -= 4.9 * s * s; vel = q[i] * (sp[i] * np.exp(-k * s))[:, None]; old = AGE - s
    kd = 16.; pos += vel * (.42 * (1 - np.exp(-kd * old)) / kd)[:, None]            # powder keeps a little of the speed
    width = rad * size[i] * (.35 + 5.5 * old); pos += r.normal(0, 1, pos.shape) * width[:, None]; gr = np.clip(old / AGE, 0, 1) ** .7; pos += turb(pos + o[i] * .15) * (.25 + 1.1 * gr)[:, None]
    P.append(pos); W.append(w * size[i] ** 1.3 / m * 400 * np.exp(-1.2 * old / AGE))
jets(150, 9000, d, 46, 3.0, 9.5, .022, 1.0)
jets(60, 9000, np.array((-.15, .10, 1.)), 30, 3.0, 8.0, .024, .9, spread=.12)
jets(120, 6000, np.array((-.80, -.10, .42)), 74, 1.2, 6.0, .020, .75, spread=.26)          # low rolling skirt along the ground
jets(260, 1600, d, 62, 5.0, 12.5, .007, .20)                                                # thin fast needles
P = np.concatenate(P); W = np.concatenate(W); ok = P[:, 2] > -.02; P, W = P[ok], W[ok]
lo = np.floor(P.min(0) / VX).astype(int) - 3; I = np.floor(P / VX - lo).astype(int); n = I.max(0) + 4; F = (P / VX - lo) - I
print("PW particles", len(P), "grid", n, "box", P.min(0).round(2), P.max(0).round(2), f"{time.time() - t0:.0f}s")
g = np.zeros(int(np.prod(n)), np.float32)
for a in (0, 1):
    for b in (0, 1):
        for c in (0, 1):
            w = W * np.abs(1 - a - F[:, 0]) * np.abs(1 - b - F[:, 1]) * np.abs(1 - c - F[:, 2]); g += np.bincount(((I[:, 0] + a) * n[1] + I[:, 1] + b) * n[2] + I[:, 2] + c, w, len(g)).astype(np.float32)
g = g.reshape(n)
for ax in range(3): g = .25 * np.roll(g, 1, ax) + .5 * g + .25 * np.roll(g, -1, ax)
top = np.percentile(g[g > 1e-4], 97); g = g / top; g = g / (1 + .9 * g) * 1.5; g = g ** 1.45; g[g < .006] = 0            # soft shoulder: the heart stays below about 2.5
col = g.sum(2) * VX; print("PW active", int((g > 0).sum()), "max", g.max().round(2), "mean column", col[col > 0].mean().round(3), "max column", col.max().round(3))
G = vdb.FloatGrid(); G.copyFromArray(g, ijk=tuple(int(x) for x in lo)); G.prune(); G.transform = vdb.createLinearTransform(voxelSize=VX); G.name = "density"; G.gridClass = vdb.GridClass.FOG_VOLUME
os.makedirs("cache/CAM", exist_ok=True); vdb.write("cache/CAM/powder_new.vdb", grids=[G]); os.replace("cache/CAM/powder_new.vdb", "cache/CAM/powder.vdb"); print("PW done", os.path.getsize("cache/CAM/powder.vdb") // 1000, "kB", f"{time.time() - t0:.0f}s")
