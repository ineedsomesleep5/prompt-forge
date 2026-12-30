"""ONE ARROW: ground heights without Blender. Owner: WORLD.   from ground import ground_z, terrain;  ground_z(x, y) -> z (floats or numpy arrays)"""
import os, numpy as np
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "publish", "world"); _M = {}
def _hash(ix, iy, s):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + s * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff) / 65535.
def vnoise(x, y, s=0):
    """smooth value noise -1..1, cell = 1"""
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64); ix = np.floor(x); iy = np.floor(y); u = x - ix; v = y - iy; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10)
    a, b, c, d = _hash(ix, iy, s), _hash(ix + 1, iy, s), _hash(ix, iy + 1, s), _hash(ix + 1, iy + 1, s); return ((a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v) * 2 - 1
def fbm(x, y, s=0, o=4, g=.5):
    t = 0; a = 1; n = 0
    for i in range(o): t = t + a * vnoise(x * 2 ** i + 17.3 * i, y * 2 ** i - 9.1 * i, s + i); n += a; a *= g
    return t / n
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def road_y(x): return 1.15 * np.sin(np.asarray(x) * .052 + .9) + .35 * np.sin(np.asarray(x) * .021)      # middle of the old cart road, it runs to the fortress
def terrain(x, y):
    """the land without prints: flat round the path, a shallow valley (sides rise), the fortress hill ahead, hills far away"""
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64); r = np.abs(y); far = ss(9, 45, r) + ss(96, 125, x) + ss(12, 45, -x); far = np.clip(far, 0, 1)
    z = .035 * fbm(x / 7, y / 7, 1, 3) + far * .55 * fbm(x / 23, y / 23, 5, 4)
    z = z + 2.6 * ss(10, 62, r) ** 1.25                                       # valley sides
    z = z + 13 * ss(98, 168, x + 5 * vnoise(x / 40, y / 40, 9)) * np.exp(-(y / 62.) ** 2) + 2.5 * ss(98, 150, x)       # the rise with the fortress
    z = z + 3.0 * ss(9, 60, -x)                                                 # behind B
    d = np.hypot(np.maximum(np.maximum(x - 175, -45 - x), 0) * .8, np.maximum(r - 62, 0)); return z + 58 * ss(0, 420, d) * (.62 + .55 * fbm(x / 130, y / 130, 21, 4)) + 6 * ss(5, 90, d) * fbm(x / 38, y / 38, 27, 3)
def _map(n):
    if n not in _M: d = np.load(os.path.join(R, n + ".npz")); _M[n] = (d["z"].astype(np.float32), float(d["x0"]), float(d["y0"]), float(d["r"]))
    return _M[n]
def _samp(m, x, y):
    a, x0, y0, r = m; u = (x - x0) / r; v = (y - y0) / r; i = np.clip(np.floor(u).astype(int), 0, a.shape[0] - 2); j = np.clip(np.floor(v).astype(int), 0, a.shape[1] - 2); u = np.clip(u - i, 0, 1); v = np.clip(v - j, 0, 1)
    return (a[i, j] * (1 - u) + a[i + 1, j] * u) * (1 - v) + (a[i, j + 1] * (1 - u) + a[i + 1, j + 1] * u) * v
def ground_z(x, y):
    """where a foot or a post stands: the trampled surface, averaged over a foot, 1 cm sunk in"""
    sc = np.ndim(x) == 0 and np.ndim(y) == 0; x, y = np.broadcast_arrays(np.asarray(x, np.float64), np.asarray(y, np.float64)); z = terrain(x, y) + .10
    try:
        m = _map("feet"); a, x0, y0, r = m; inside = (x > x0) & (x < x0 + r * (a.shape[0] - 1)) & (y > y0) & (y < y0 + r * (a.shape[1] - 1)); z = np.where(inside, _samp(m, x, y), z)
    except FileNotFoundError: pass
    return float(z) if sc else z
