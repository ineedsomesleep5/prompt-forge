"""FIRE: low dark smoke that the wind drags over the field, f488-764 (B5 second half to B7). No render cost: laid into the picture by depth before the haze, so it stands correctly between grass, men and carts.
add(rgb, mist, frame, C) -> rgb     rgb scene-linear, mist = Blender's Mist pass (sqrt, 300 m, as in post/haze.py).  Pure function of (pixels, frame); smoke moves on path.tw, the lens flies through it (real parallax)."""
import os, sys, math, numpy as np
from numba import njit, prange
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import path
R = (488, 764); AMOUNT = 1.; NS = 110; D0, D1 = .7, 62.
@njit(cache=True, fastmath=True)
def h3(i, j, k):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791); n = (n ^ (n >> 13)) * 1274126177; return ((n ^ (n >> 16)) & 0xffff) / 65535.
@njit(cache=True, fastmath=True)
def vn(x, y, z):
    i, j, k = math.floor(x), math.floor(y), math.floor(z); u, v, w = x - i, y - j, z - k; i, j, k = int(i), int(j), int(k); u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10)
    a = (h3(i, j, k) * (1 - u) + h3(i + 1, j, k) * u) * (1 - v) + (h3(i, j + 1, k) * (1 - u) + h3(i + 1, j + 1, k) * u) * v; b = (h3(i, j, k + 1) * (1 - u) + h3(i + 1, j, k + 1) * u) * (1 - v) + (h3(i, j + 1, k + 1) * (1 - u) + h3(i + 1, j + 1, k + 1) * u) * v; return a * (1 - w) + b * w
@njit(cache=True, fastmath=True)
def ss(x, a, b): t = min(1., max(0., (x - a) / (b - a))); return t * t * (3 - 2 * t)
@njit(cache=True, fastmath=True)
def rho(x, y, z, t, px):
    """density: long tongues along the wind (+y, a little -x), lying on the snow, curling up at their heads"""
    if z < -.6 or z > 4.2 or x < 49. or x > 118.: return 0.
    x += .30 * t * 3.; yy = y - 1.7 * t * 3.                      # wind, three times world speed: it hugs the ground and is seen to crawl
    p = vn(x * .26 + 3.1, yy * .075, 1.7) * .62 + vn(x * .61, yy * .19, 9.2) * .38; p = ss(p, .44, .62)
    if p <= 0.: return 0.
    wx = vn(x * .55, yy * .30, z * .9 + 4.) - .5; wz = vn(x * .5 + 7., yy * .33, z * .8) - .5; q = vn((x + wx * 1.6) * .95, (yy + wx) * .36, (z + wz * .9) * 1.5 - t) * .55 + (vn((x + wx * 1.3) * 2.3, yy * .95, (z + wz) * 3.4 - 2 * t) - .5) * .30 * (1. - ss(px, .5, 1.6)) + .15 + (vn(x * 5.6 + wx * 6, yy * 2.4, z * 8. - 4 * t) - .5) * .20 * (1. - ss(px, .2, .7)) + .08
    top = .40 + 3.0 * vn(x * .33 + 11., yy * .16, 3.3) ** 2; f = ss(q, .42, .70) * math.exp(-(max(z, 0.) / top) ** 2 * 1.4) * ss(z, -.25, .28)
    lane = .22 + .78 * ss(abs(y), .8, 3.2); return p * f * lane * ss(x, 49., 56.) * (1. - ss(x, 104., 118.)) * (1. - .55 * ss(x, 73., 78.) * (1. - ss(abs(y), 2., 5.)))
@njit(cache=True, fastmath=True, parallel=True)
def table(W, H, NS, D0, D1, o, M, fx, t, sig, hz):
    T = np.zeros((H, W, NS), np.float32); lg = math.log(D1 / D0) / (NS - 1)
    for j in prange(H):
        for i in range(W):
            cx = (i + .5 - W / 2) / W * fx; cy = -(j + .5 - H / 2) / W * fx; dx = M[0, 0] * cx + M[0, 1] * cy - M[0, 2]; dy = M[1, 0] * cx + M[1, 1] * cy - M[1, 2]; dz = M[2, 0] * cx + M[2, 1] * cy - M[2, 2]; n = 1 / math.sqrt(dx * dx + dy * dy + dz * dz); dx *= n; dy *= n; dz *= n; s = 0.; a = D0
            for k in range(1, NS):
                b = D0 * math.exp(lg * k); d = .5 * (a + b); x = o[0] + dx * d; hh = hz[min(len(hz) - 1, max(0, int((x - 40) * 2)))]; s += rho(x, o[1] + dy * d, o[2] + dz * d - hh, t, b - a) * (b - a) * sig; T[j, i, k] = s; a = b
    return T
@njit(cache=True, fastmath=True, parallel=True)
def lay(a, m, T, o, M, fx, D0, D1, sky, warm, sun):
    H, W, _ = a.shape; h, w, NS = T.shape; lg = (NS - 1) / math.log(D1 / D0)
    for y in prange(H):
        for x in range(W):
            mm = min(1., max(0., m[y, x])); d = mm * mm * 300.
            if d <= D0: continue
            k = min(NS - 1.001, math.log(d / D0) * lg); k0 = int(k); fk = k - k0; u = min(w - 1.001, max(0., (x + .5) / W * w - .5)); v = min(h - 1.001, max(0., (y + .5) / H * h - .5)); i = int(u); j = int(v); fu = u - i; fv = v - j; s = 0.
            for (jj, wj) in ((j, 1 - fv), (j + 1, fv)):
                for (ii, wi) in ((i, 1 - fu), (i + 1, fu)): s += wj * wi * (T[jj, ii, k0] * (1 - fk) + T[jj, ii, k0 + 1] * fk)
            if s <= 1e-4: continue
            cx = (x + .5 - W / 2) / W * fx; cy = -(y + .5 - H / 2) / W * fx; dx = M[0, 0] * cx + M[0, 1] * cy - M[0, 2]; dy = M[1, 0] * cx + M[1, 1] * cy - M[1, 2]; dz = M[2, 0] * cx + M[2, 1] * cy - M[2, 2]; n = 1 / math.sqrt(dx * dx + dy * dy + dz * dz); c = (dx * sun[0] + dy * sun[1] + dz * sun[2]) * n; g = math.exp(-(1 - c) * 9.); tr = math.exp(-s)
            for q in range(3): a[y, x, q] = a[y, x, q] * tr + (1 - tr) * (sky[q] + warm[q] * g)
def rot(q): w, x, y, z = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
_G = {}
def add(rgb, mist, frame, C=None, amount=None):
    """C = the camera entry of core/cams/FILM.json for this frame"""
    f = int(frame)
    if not R[0] <= f <= R[1] or C is None: return rgb
    if "hz" not in _G: import ground; _G["hz"] = np.array([float(ground.ground_z(40 + i * .5, 0.)) for i in range(170)])
    k = (AMOUNT if amount is None else amount) * min(1., (f - R[0]) / 24.) * min(1., max(0., (R[1] - f) / 30.)); a = np.ascontiguousarray(rgb, np.float32).copy(); o = np.array(C["loc"], float); M = rot(C["quat"]); fx = 36. / C["lens"]; s = np.array((.955, .06, .10)); s /= np.linalg.norm(s)
    T = table(480, 270, NS, D0, D1, o, M, fx, path.tw(f), 1.45 * k, _G["hz"]); import cv2; m = np.ascontiguousarray(mist, np.float32); q = m.shape[1] / 1920.; e = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(round(n * q)) | 1),) * 2); m = cv2.medianBlur(m, 3 if q < .5 else 5); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, e(17)); m = cv2.GaussianBlur(cv2.dilate(cv2.medianBlur(m, 5), e(15)), (0, 0), 1.6 * q + .3); lay(a, m, T, o, M, fx, D0, D1, np.array((.024, .028, .036)), np.array((.085, .036, .013)), s); return a
