"""the banner as it hangs before the arrow comes: real cloth on the world clock. 1 cm grid, gravity, wind of the fire in gusts, tied to crossbar and pole, two ties burnt through (free corner), slack between the ties.
-> cache/FIRE/banner_t/hang.npy (time, y, z, 3) every 1/120 s.   hang.py [seconds] [seed] [wind]"""
import sys, time, math, numpy as np; sys.path[:0] = ["core", "work/FIRE"]
import warp as wp; wp.config.quiet = True; wp.init()
wp.set_device("cpu"); XC = 51.78; WL, W2 = -.66, .37; TOP, BOT = 3.35, .55; H = .020; T = float(sys.argv[1]) if len(sys.argv) > 1 else 5.; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1; WI = float(sys.argv[3]) if len(sys.argv) > 3 else 1.; out = sys.argv[4] if len(sys.argv) > 4 else "hang"
Y = np.linspace(WL, W2, 52); Z = np.linspace(BOT, TOP, 141); ny, nz = 52, 141; yy, zz = np.meshgrid(Y, Z, indexing="ij"); SX, SZ = 1.13, 1.0; hy, hz = (Y[1] - Y[0]) * SX, (Z[1] - Z[0]) * SZ
P = np.stack((XC + .02 * np.sin(yy * 40) + .01 * np.sin(zz * 9 + yy * 5), yy, zz), -1).astype(np.float32); pin = np.zeros((ny, nz), np.float32); tgt = P.copy(); rng = np.random.default_rng(4)
for k, y in enumerate(np.linspace(WL + .02, W2 - .02, 9)):          # crossbar ties: 0 and 1 burnt through, some cords longer than others
    if k == 0: continue
    i = int(round((y - WL) / (Y[1] - Y[0]))); drop = (0, .075, .012, .0, .050, .010, .0, .030, .0)[k]; pin[i - 1:i + 1, -2:] = 1; tgt[i - 1:i + 1, -2:] = (XC, 0, 0); tgt[i - 1:i + 1, -2:, 1] = y + (0, 0, .02, 0, -.015, .012, 0, .01, 0)[k] + (np.arange(2) * hy)[:, None]; tgt[i - 1:i + 1, -2:, 2] = Z[-2:] - drop
for k, z in enumerate(np.arange(BOT + .05, TOP - .1, .30)):
    if z < 1.25: continue
    j = int(round((z - BOT) / (Z[1] - Z[0]))); pin[-2:, j - 1:j + 1] = 1; tgt[-2:, j - 1:j + 1, 0] = XC; tgt[-2:, j - 1:j + 1, 1] = Y[-2:, None] - (.0, .02, .0, .035, .01, .0, .02, 0, 0, 0)[k]; tgt[-2:, j - 1:j + 1, 2] = Z[j - 1:j + 1] + .012 * math.sin(k * 2.4)
bdn = zz - (BOT + .30); m = np.where(bdn < 0, .10, .21) * H * H
F = wp.float32
@wp.func
def spring(x: wp.array2d(dtype=wp.vec3), v: wp.array2d(dtype=wp.vec3), p: wp.vec3, vi: wp.vec3, i: int, j: int, L: F, k: F, c: F):
    if i < 0 or j < 0 or i >= x.shape[0] or j >= x.shape[1]: return wp.vec3(0., 0., 0.)
    d = x[i, j] - p; l = wp.length(d) + 1e-9; s = l - L; q = k
    if s < 0.: q = k * .10
    return d / l * (q * s + c * wp.dot(v[i, j] - vi, d) / l)
@wp.kernel
def step(x: wp.array2d(dtype=wp.vec3), v: wp.array2d(dtype=wp.vec3), m: wp.array2d(dtype=F), pin: wp.array2d(dtype=F), tgt: wp.array2d(dtype=wp.vec3), hy: F, hz: F, t: F, dt: F, wi: F, seed: int, x1: wp.array2d(dtype=wp.vec3), v1: wp.array2d(dtype=wp.vec3)):
    i, j = wp.tid(); p = x[i, j]; vi = v[i, j]
    if pin[i, j] > 0.: q = p + (tgt[i, j] - p) * .002; x1[i, j] = q; v1[i, j] = wp.vec3(0., 0., 0.); return
    f = wp.vec3(0., 0., 0.); k = 900.; c = .0032; dg = wp.sqrt(hy * hy + hz * hz)
    f += spring(x, v, p, vi, i + 1, j, hy, k, c) + spring(x, v, p, vi, i - 1, j, hy, k, c) + spring(x, v, p, vi, i, j + 1, hz, k, c) + spring(x, v, p, vi, i, j - 1, hz, k, c)
    for a in range(2):
        for b in range(2): f += spring(x, v, p, vi, i + 2 * a - 1, j + 2 * b - 1, dg, 90., .0006)
    f += spring(x, v, p, vi, i + 3, j, hy * 3., 1.6, .0002) + spring(x, v, p, vi, i - 3, j, hy * 3., 1.6, .0002) + spring(x, v, p, vi, i, j + 3, hz * 3., 1.6, .0002) + spring(x, v, p, vi, i, j - 3, hz * 3., 1.6, .0002)
    n = wp.cross(x[wp.min(i + 1, x.shape[0] - 1), j] - x[wp.max(i - 1, 0), j], x[i, wp.min(j + 1, x.shape[1] - 1)] - x[i, wp.max(j - 1, 0)]); ar = hy * hz; n = wp.normalize(n)
    r = wp.rand_init(seed); g = wp.noise(r, wp.vec2(t * 1.1, 3.)); lo = wp.smoothstep(2.35, 1.1, p[2]); s = wp.vec3(p[0] + 1.6 * t, p[1] - .9 * t, p[2] - .9 * t)
    w = wp.vec3(-(.30 + 1.75 * lo) * (1. + .8 * g), -.10 + .35 * g, .2 + .8 * lo) * wi + wp.vec3(wp.noise(r, wp.vec4(s[0] / .5, s[1] / .5, s[2] / .5, t * 1.3)), wp.noise(r, wp.vec4(s[0] / .5 + 9., s[1] / .5, s[2] / .5, t * 1.3)), wp.noise(r, wp.vec4(s[0] / .5, s[1] / .5 + 9., s[2] / .5, t * 1.3))) * (1.0 + .8 * lo) * wi
    d = w - vi; un = wp.dot(d, n); f += n * (.72 * un * wp.abs(un) * ar) + d * (.010 * wp.length(d) * ar)
    acc = f / m[i, j] + wp.vec3(0., 0., -9.81); q = vi + acc * dt; x1[i, j] = p + q * dt; v1[i, j] = q
A = lambda a, d: wp.array(a, dtype=d); x, x1 = A(P, wp.vec3), A(P, wp.vec3); v, v1 = wp.zeros((ny, nz), dtype=wp.vec3), wp.zeros((ny, nz), dtype=wp.vec3); mw, pw, tg = A(m.astype(np.float32), F), A(pin, F), A(tgt.astype(np.float32), wp.vec3); dt = 1 / 120 / 110; O = []; t0 = time.time(); q = 0
for fr in range(int(T * 120)):
    for _ in range(110): wp.launch(step, (ny, nz), [x, v, mw, pw, tg, hy, hz, q * dt, dt, WI, seed, x1, v1]); x, x1, v, v1 = x1, x, v1, v; q += 1
    O.append(x.numpy().copy())
O = np.stack(O); np.save(f"cache/FIRE/banner_t/{out}.npy", O.astype(np.float32)); print(O.shape, "nan", np.isnan(O).sum(), "x", O[-1, ..., 0].min().round(2), O[-1, ..., 0].max().round(2), "z", O[-1, ..., 2].min().round(2), round(time.time() - t0, 1), "s")
