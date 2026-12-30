"""LOOK: the winter air, computed from the Mist pass (antialiased, lens-blurred) instead of a rendered volume. Pure function of (pixels, frame).
Height fog (density falls off with height) lit by the baked sky, plus the glow of every fire in the air (exact single-scatter integral of a point light along each camera ray).
add(rgb, mist, frame, C, depth) -> rgb      C = settings (see DEF).    Camera: core/cams/FILM.json.   Fires: cache/LOOK/lamps.json (written by core/look.py)"""
import os, json, math, numpy as np, cv2
from functools import lru_cache
from numba import njit, prange
from kernels import calm
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIST = 300.; SKY = 2.2                       # must match core/look.py
DEF = dict(vis=135., height=26., sky=1.0, fire=1.0, g=.55, floor=.32, low=70., lowh=1.1, bank=0., bankh=1.4, bankw=.16)      # floor: nothing (sky, great fire) keeps less than this, so edges against the sky get no halo
@lru_cache(None)
def cams():
    try: d = json.load(open(os.path.join(ROOT, "core", "cams", "FILM.json"), encoding="utf-8")); return {int(e["n"]): e for e in d["f"]}
    except Exception: return {}
@lru_cache(None)
def air():
    """colour of thick haze per direction = the low sky, smoothed the way haze smooths it. (180 az x 24 el, 0..60 deg)"""
    s = np.load(os.path.join(ROOT, "publish", "tex", "LOOK_sky_lo.npy")) * SKY; h, w = s.shape[:2]                   # row 0 = zenith, centre = +X
    up = np.concatenate([s[:h // 2], s[:h // 2][::-1]], 0); p = w // 4; q = np.concatenate([up[:, -p:], up, up[:, :p]], 1)
    n = cv2.GaussianBlur(q, (0, 0), sigmaX=16, sigmaY=6)[:, p:-p]; b = cv2.GaussianBlur(q, (0, 0), sigmaX=70, sigmaY=24)[:, p:-p]
    a = (.22 * n + .78 * b) * np.float32([.80, .99, 1.11])[:h // 2][::-1]; return np.ascontiguousarray(a, np.float32)                               # row 0 = horizon, row h/2 = zenith
@lru_cache(None)
def fires():
    try: return json.load(open(os.path.join(ROOT, "cache", "LOOK", "lamps.json")))
    except Exception: return []
def rot(q):
    w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
@njit(cache=True, fastmath=True)
def optics(d, dx, dy, dz, o, F, sig, hs, fire, g, fl, slow, hl, bk, bh, bw):
    """what the air does on the first d metres of a ray: share of the picture that is left, glow of the fires added"""
    k = dz * d / hs; e = (1 - math.exp(-k)) / k if abs(k) > 1e-4 else 1.
    kl = dz * d / hl; el = (1 - math.exp(-min(kl, 60.))) / kl if kl > 1e-4 else (1. if kl > -1e-4 else (math.exp(min(-kl, 12.)) - 1) / -kl)
    tau = sig * math.exp(-max(o[2], 0.) / hs) * d * e + slow * min(d, math.exp(-max(o[2], 0.) / hl) * d * el); r0 = r1 = r2_ = 0.
    if bk > 0. and dx > 1e-3:      # a bank of ground mist standing in the world between fighter A (x 80) and his army (x 84..): lit from behind by the fire
        a0 = max(0., (81. - o[0]) / dx); a1 = min(d, (97. - o[0]) / dx); w = a1 - a0
        if w > 0.:
            am = .5 * (a0 + a1); y = o[1] + dy * am; kb = dz * w / bh; z0 = max(0., o[2] + dz * a0); eb = (1 - math.exp(-kb)) / kb if kb > 1e-4 else 1.
            tb = bk * w * min(1., math.exp(-z0 / bh) * eb) * (1. + .28 * math.sin(.23 * y + 1.) + .20 * math.sin(.61 * y + 2.2)) * math.exp(-(y / 70.) ** 2)
            s = bw * (1 - math.exp(-tb)) * math.exp(-max(tau, 0.)); r0 += s; r1 += s * .47; r2_ += s * .20; tau += tb
    T = max(fl, math.exp(-max(tau, 0.)))
    for i in range(F.shape[0]):
        qx = F[i, 0] - o[0]; qy = F[i, 1] - o[1]; qz = F[i, 2] - o[2]; t0 = qx * dx + qy * dy + qz * dz; r2 = qx * qx + qy * qy + qz * qz
        h2 = max(r2 - t0 * t0, 0.) + F[i, 7]; h = math.sqrt(h2); dd = min(d, 400.); I = (math.atan((dd - t0) / h) + math.atan(t0 / h)) / h
        if I <= 0: continue
        c = t0 / math.sqrt(r2 + 1e-6); ph = (1 - g * g) / (4 * math.pi * (1 + g * g - 2 * g * c) ** 1.5); R = math.sqrt(r2); s = I * ph * F[i, 3] * math.exp(-sig * R) * sig * fire
        r0 += s * F[i, 4]; r1 += s * F[i, 5]; r2_ += s * F[i, 6]
    return T, r0, r1, r2_
@njit(cache=True, fastmath=True, parallel=True)
def field(mist, need, o, M, fx, F, sig, hs, fire, g, fl, slow, hl, bk, bh, bw):
    """optics() of a whole picture: share left, glow r g b.   need: pixels with 0 are skipped"""
    H, W = mist.shape; out = np.zeros((H, W, 4), np.float32)
    for y in prange(H):
        for x in range(W):
            if need[y, x] <= 0: continue
            cx = (x + .5 - W / 2) / W * fx; cy = -(y + .5 - H / 2) / W * fx
            dx = M[0, 0] * cx + M[0, 1] * cy - M[0, 2]; dy = M[1, 0] * cx + M[1, 1] * cy - M[1, 2]; dz = M[2, 0] * cx + M[2, 1] * cy - M[2, 2]
            n = 1 / math.sqrt(dx * dx + dy * dy + dz * dz); m = min(1., max(0., mist[y, x]))
            out[y, x, 0], out[y, x, 1], out[y, x, 2], out[y, x, 3] = optics(m * m * 300., dx * n, dy * n, dz * n, o, F, sig, hs, fire, g, fl, slow, hl, bk, bh, bw)
    return out
@njit(cache=True, fastmath=True, parallel=True)
def lay(a, Q, M, fx, A, sky):
    """picture x share left + colour of the air + glow"""
    H, W, _ = a.shape; ah, aw, _ = A.shape
    for y in prange(H):
        for x in range(W):
            cx = (x + .5 - W / 2) / W * fx; cy = -(y + .5 - H / 2) / W * fx
            dx = M[0, 0] * cx + M[0, 1] * cy - M[0, 2]; dy = M[1, 0] * cx + M[1, 1] * cy - M[1, 2]; dz = M[2, 0] * cx + M[2, 1] * cy - M[2, 2]
            n = 1 / math.sqrt(dx * dx + dy * dy + dz * dz); dx *= n; dy *= n; dz *= n; T = min(1., max(0., Q[y, x, 0]))
            u = (.5 - math.atan2(dy, dx) / (2 * math.pi)) * aw - .5; v = max(0., math.asin(max(-1., min(1., dz))) / (.5 * math.pi) * ah); iv = min(ah - 2, int(v)); tv = min(1., v - iv); iu = int(math.floor(u)); tu = u - iu
            for j in range(3):
                q = (A[iv, iu % aw, j] * (1 - tu) + A[iv, (iu + 1) % aw, j] * tu) * (1 - tv) + (A[iv + 1, iu % aw, j] * (1 - tu) + A[iv + 1, (iu + 1) % aw, j] * tu) * tv
                a[y, x, j] = a[y, x, j] * T + q * sky * (1 - T) + max(0., Q[y, x, j + 1])
def slope_far(mz, Z, k):
    """covariance and variance of haze over depth in a very wide soft window (small picture): the slope for places where every depth sample is a flame close to the lens"""
    h, w = mz.shape; q = max(1, int(round(8 * k))); s = (max(1, w // q), max(1, h // q)); sm = lambda x: cv2.GaussianBlur(cv2.resize(x, s, interpolation=cv2.INTER_AREA), (0, 0), 20, borderType=cv2.BORDER_REPLICATE)
    up = lambda x: cv2.resize(x, (w, h), interpolation=cv2.INTER_LINEAR); mix = lambda x: .9 * sm(x) + .1 * np.asarray(x.mean((0, 1)), np.float32)
    a, b = mix(mz), mix(Z); return up(mix(Z * mz[..., None]) - b * a[..., None]), up(np.maximum(mix(mz * mz) - a * a, 0))
def fit(mz, Z, m, r, wide):
    """least-squares line haze(depth) in a window, read at the averaged mist: exact for two distances in one pixel, one stray flake hardly counts.
    The line goes through the local mean; its slope takes one per cent of the wide window along, so it never has to be switched off where a window holds only one distance"""
    bl = lambda x: cv2.blur(x, (r, r), borderType=cv2.BORDER_REPLICATE)
    a = bl(mz); v = np.maximum(bl(mz * mz) - a * a, 0); b = bl(Z); k = (bl(Z * mz[..., None]) - b * a[..., None] + .01 * wide[0]) / (v + .01 * wide[1] + 1e-6)[..., None]
    return bl(b - k * a[..., None]) + bl(k) * m[..., None]
def quiet(m, mz, k):
    """Cycles' Mist is pure noise inside smoke and breath (many thin transparent layers) while Depth is clean there: where the depth is flat but the Mist flickers from pixel to pixel, take its local mean. Real edges (depth not flat) keep every pixel"""
    c = cv2.medianBlur(mz, 5); o3 = np.ones((3, 3), np.uint8); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    flat = (1 - ss(cv2.dilate(c, o3) - cv2.erode(c, o3), .012, .035)) * (1 - ss(cv2.GaussianBlur((np.abs(mz - c) > .015).astype(np.float32), (0, 0), 1.5), .04, .12));      # second part: thin things (spear shafts, straw) are not flat
    g = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); s = 6 * k + 1
    w = g(flat, s) + 1e-3; a = g(m * flat, s) / w; h = m - cv2.GaussianBlur(m, (0, 0), 1.); sd = np.sqrt(g(h * h * flat, s) / w); t = flat * ss(sd, .012, .03); return (m * (1 - t) + a * t).astype(np.float32)
def bound(m, mz, oz, M, cx, cy, k):
    """inside smoke Cycles' Mist reads 'very far' (what the smoke swallows counts as distance 1) and Depth can miss everything: that laid full haze on breath and smoke. The air in front of a pixel cannot be deeper than the farthest thing seen around it, and a ray that points down ends at the ground"""
    X, Y = cx[None], -cy[:, None]; dz = (M[2, 0] * X + M[2, 1] * Y - M[2, 2]) / np.sqrt(1 + X ** 2 + Y ** 2)
    mz = np.minimum(mz, np.where(dz < -.004, np.sqrt(np.clip((max(oz, 0.) + 1.5) / np.maximum(-dz, .004) / MIST, 0, 1)), 1.)).astype(np.float32); r = max(2, int(round(16 * k)))
    c = cv2.dilate(cv2.medianBlur(mz, 5), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))); e = m - cv2.GaussianBlur(c, (0, 0), .4 * r); t = np.clip((e - .04) / .06, 0, 1)
    return (m - e * t * t * (3 - 2 * t)).astype(np.float32), mz
def air_of(m, z, *P, rgb=None):
    """haze per pixel. Mist = mean over all samples of the pixel, Depth = ONE sample. Pure pixels use their own distance; edges, motion blur and defocus (Depth and Mist disagree) use the line fit, with a wide window where everything is out of focus"""
    if z is None: return field(calm(m, rgb, m.shape[1] / 1920.), np.ones_like(m), *P)
    M, fx = P[1], P[2]; h, w = m.shape; k = w / 1920.; cx = ((np.arange(w) + .5 - w / 2) / w * fx).astype(np.float32); cy = ((np.arange(h) + .5 - h / 2) / w * fx).astype(np.float32)
    mz = np.sqrt(np.clip(z * np.sqrt(1 + cx[None] ** 2 + cy[:, None] ** 2) / MIST, 0, 1)).astype(np.float32); odd = lambda x: max(3, int(round(x * k))) | 1; m, mz = bound(np.clip(np.nan_to_num(m), 0, 1), mz, P[0][2], M, cx, cy, k); m = calm(quiet(m, mz, k), rgb, k)
    t = np.clip((np.abs(m - mz) - .012) / .035, 0, 1); t = t * t * (3 - 2 * t); q = np.clip((cv2.blur(t, (odd(41), odd(41))) - .22) / .33, 0, 1); q = cv2.GaussianBlur(q * q * (3 - 2 * q), (0, 0), 12 * k); t = np.maximum(np.clip(1.4 * cv2.GaussianBlur(t, (0, 0), .7 + .5 * k), 0, 1), np.clip(2 * q, 0, 1))
    Z = field(mz, np.ones_like(m), *P); wide = slope_far(mz, Z, k); Q = fit(mz, Z, m, odd(9), wide)
    if q.max() > .01: Q = Q + (fit(mz, Z, m, odd(39), wide) - Q) * q[..., None]
    t = t.astype(np.float32)[..., None]; D = field(m, (t[..., 0] < 1).astype(np.float32), *P); return D * (1 - t) + Q * t
def add(rgb, mist, frame, C=None, z=None):
    C = {**DEF, **(C or {})}; K = cams(); a = np.ascontiguousarray(rgb, np.float32).copy()
    if K: c = K[max(min(K), min(max(K), int(round(frame))))]; o, M, lens = np.array(c["loc"], float), rot(c["quat"]), c["lens"]
    else: o, M, lens = np.array([0, 0, 1.7]), np.array([[0, 0, -1.], [-1, 0, 0], [0, 1, 0]]), 26.
    F = []
    for l in fires():
        k = l["k"]; f = [p[0] for p in k]; F.append([*l["at"], np.interp(frame, f, [p[1] for p in k]) / (4 * math.pi), *l["col"], l["r"] ** 2])
    F = np.array(F, float).reshape(-1, 8); m = np.ascontiguousarray(mist, np.float32); fx = 36. / lens
    Q = air_of(m, z, o, M, fx, F, 1. / C["vis"], C["height"], C["fire"], C["g"], C["floor"], 1. / C["low"], C["lowh"], C["bank"], C["bankh"], C["bankw"], rgb=np.ascontiguousarray(rgb, np.float32)); lay(a, np.ascontiguousarray(Q, np.float32), M, fx, air(), C["sky"]); return a
