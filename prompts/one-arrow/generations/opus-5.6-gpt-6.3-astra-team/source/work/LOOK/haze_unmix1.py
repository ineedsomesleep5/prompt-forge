"""LOOK: the winter air, computed from the Mist pass (antialiased, lens-blurred) instead of a rendered volume. Pure function of (pixels, frame).
Height fog (density falls off with height) lit by the baked sky, plus the glow of every fire in the air (exact single-scatter integral of a point light along each camera ray).
add(rgb, mist, frame, C, depth) -> rgb      C = settings (see DEF).    Camera: core/cams/FILM.json.   Fires: cache/LOOK/lamps.json (written by core/look.py)"""
import os, json, math, numpy as np, cv2
from functools import lru_cache
from numba import njit, prange
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIST = 300.; SKY = 2.2                       # must match core/look.py
DEF = dict(vis=135., height=26., sky=1.0, fire=1.0, g=.55, floor=.32, low=70., lowh=1.1)      # floor: nothing (sky, great fire) keeps less than this, so edges against the sky get no halo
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
def optics(d, dx, dy, dz, o, F, sig, hs, fire, g, fl, slow, hl):
    """what the air does on the first d metres of a ray: share of the picture that is left, glow of the fires added"""
    k = dz * d / hs; e = (1 - math.exp(-k)) / k if abs(k) > 1e-4 else 1.
    kl = dz * d / hl; el = (1 - math.exp(-min(kl, 60.))) / kl if kl > 1e-4 else (1. if kl > -1e-4 else (math.exp(min(-kl, 12.)) - 1) / -kl)
    tau = sig * math.exp(-max(o[2], 0.) / hs) * d * e + slow * min(d, math.exp(-max(o[2], 0.) / hl) * d * el); T = max(fl, math.exp(-max(tau, 0.)))
    r0 = r1 = r2_ = 0.
    for i in range(F.shape[0]):
        qx = F[i, 0] - o[0]; qy = F[i, 1] - o[1]; qz = F[i, 2] - o[2]; t0 = qx * dx + qy * dy + qz * dz; r2 = qx * qx + qy * qy + qz * qz
        h2 = max(r2 - t0 * t0, 0.) + F[i, 7]; h = math.sqrt(h2); dd = min(d, 400.); I = (math.atan((dd - t0) / h) + math.atan(t0 / h)) / h
        if I <= 0: continue
        c = t0 / math.sqrt(r2 + 1e-6); ph = (1 - g * g) / (4 * math.pi * (1 + g * g - 2 * g * c) ** 1.5); R = math.sqrt(r2); s = I * ph * F[i, 3] * math.exp(-sig * R) * sig * fire
        r0 += s * F[i, 4]; r1 += s * F[i, 5]; r2_ += s * F[i, 6]
    return T, r0, r1, r2_
@njit(cache=True, fastmath=True, parallel=True)
def lay(a, mist, near, far, mix, o, M, fx, A, F, sig, hs, sky, fire, g, fl, slow, hl):
    """near, far: mist values of the things that share a pixel; mix: 0 = pure pixel (use its own distance), 1 = edge, blur or defocus: each part gets the haze of ITS distance"""
    H, W, _ = a.shape; ah, aw, _ = A.shape
    for y in prange(H):
        for x in range(W):
            cx = (x + .5 - W / 2) / W * fx; cy = -(y + .5 - H / 2) / W * fx
            dx = M[0, 0] * cx + M[0, 1] * cy - M[0, 2]; dy = M[1, 0] * cx + M[1, 1] * cy - M[1, 2]; dz = M[2, 0] * cx + M[2, 1] * cy - M[2, 2]
            n = 1 / math.sqrt(dx * dx + dy * dy + dz * dz); dx *= n; dy *= n; dz *= n
            m = min(1., max(0., mist[y, x])); w = mix[y, x]; T = r0 = r1 = r2 = 0.
            if w < 1: T, r0, r1, r2 = optics(m * m * 300., dx, dy, dz, o, F, sig, hs, fire, g, fl, slow, hl)
            if w > 0:
                p, q = near[y, x], far[y, x]; c = min(1., max(0., (q - m) / max(q - p, 1e-3)))
                Ta, a0, a1, a2 = optics(p * p * 300., dx, dy, dz, o, F, sig, hs, fire, g, fl, slow, hl); Tb, b0, b1, b2 = optics(q * q * 300., dx, dy, dz, o, F, sig, hs, fire, g, fl, slow, hl)
                T = (1 - w) * T + w * (c * Ta + (1 - c) * Tb); r0 = (1 - w) * r0 + w * (c * a0 + (1 - c) * b0); r1 = (1 - w) * r1 + w * (c * a1 + (1 - c) * b1); r2 = (1 - w) * r2 + w * (c * a2 + (1 - c) * b2)
            u = (.5 - math.atan2(dy, dx) / (2 * math.pi)) * aw - .5; v = max(0., math.asin(max(-1., min(1., dz))) / (.5 * math.pi) * ah); iv = min(ah - 2, int(v)); tv = min(1., v - iv); iu = int(math.floor(u)); tu = u - iu
            for j in range(3):
                q = (A[iv, iu % aw, j] * (1 - tu) + A[iv, (iu + 1) % aw, j] * tu) * (1 - tv) + (A[iv + 1, iu % aw, j] * (1 - tu) + A[iv + 1, (iu + 1) % aw, j] * tu) * tv
                a[y, x, j] = a[y, x, j] * T + q * sky * (1 - T) + (r0 if j == 0 else r1 if j == 1 else r2)
def parts(mist, z, fx):
    """Depth is one single sample per pixel, Mist the mean of all: a small window of Depth shows WHICH distances meet here, Mist says how much of each. -> near, far, mix"""
    h, w = mist.shape; k = w / 1920.; cx = ((np.arange(w) + .5 - w / 2) / w * fx).astype(np.float32); cy = ((np.arange(h) + .5 - h / 2) / w * fx).astype(np.float32)
    mz = np.sqrt(np.clip(z * np.sqrt(1 + cx[None] ** 2 + cy[:, None] ** 2) / MIST, 0, 1)).astype(np.float32); r = max(3, int(round(9 * k))) | 1; K = np.ones((r, r), np.uint8); bl = lambda x: cv2.blur(x, (r, r), borderType=cv2.BORDER_REPLICATE)
    lo, hi = bl(cv2.erode(mz, K)), bl(cv2.dilate(mz, K)); lo = np.minimum(lo, mist); hi = np.maximum(hi, mist)
    t = np.clip((np.abs(mist - mz) - .012) / .035, 0, 1); t = cv2.GaussianBlur(t * t * (3 - 2 * t), (0, 0), .7 + .5 * k); return lo, hi, np.where(hi - lo > .02, np.clip(t * 1.4, 0, 1), 0).astype(np.float32)
def add(rgb, mist, frame, C=None, z=None):
    C = {**DEF, **(C or {})}; K = cams(); a = np.ascontiguousarray(rgb, np.float32).copy()
    if K: c = K[max(min(K), min(max(K), int(round(frame))))]; o, M, lens = np.array(c["loc"], float), rot(c["quat"]), c["lens"]
    else: o, M, lens = np.array([0, 0, 1.7]), np.array([[0, 0, -1.], [-1, 0, 0], [0, 1, 0]]), 26.
    F = []
    for l in fires():
        k = l["k"]; f = [p[0] for p in k]; F.append([*l["at"], np.interp(frame, f, [p[1] for p in k]) / (4 * math.pi), *l["col"], l["r"] ** 2])
    F = np.array(F, float).reshape(-1, 8); m = np.ascontiguousarray(mist, np.float32)
    lo, hi, mix = parts(m, z, 36. / lens) if z is not None else (m, m, np.zeros_like(m)); lay(a, m, np.ascontiguousarray(lo, np.float32), np.ascontiguousarray(hi, np.float32), mix, o, M, 36. / lens, air(), F, 1. / C["vis"], C["height"], C["sky"], C["fire"], C["g"], C["floor"], 1. / C["low"], C["lowh"]); return a
