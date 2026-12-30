"""WORLD: the trampled ground. Walks a few hundred thousand feet and hooves through snow. -> tmp/WORLD/near.npz (1 cm) wide.npz (4 cm), publish/world/feet.npz (ground_z).
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe work/WORLD/ground_sim.py"""
import sys, os, time, numpy as np, numba as nb
sys.path.insert(0, "core"); from ground import *
from scipy import ndimage as ni
nb.set_num_threads(4); T0 = time.time(); RNG = np.random.default_rng(11)
@nb.njit(parallel=True, fastmath=True, cache=True)
def _nbn(x, y, o, sd, g):
    out = np.empty(x.size, np.float32)
    for k in nb.prange(x.size):
        t = 0.; a = 1.; n = 0.; f = 1.
        for q in range(o):
            X = x[k] * f + 17.3 * q; Y = y[k] * f - 9.1 * q; ix = np.floor(X); iy = np.floor(Y); u = X - ix; v = Y - iy; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); e = np.zeros(4)
            for c in range(4):
                h = (np.int64(ix + (c & 1)) * 374761393 + np.int64(iy + (c >> 1)) * 668265263 + (sd + q) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; e[c] = ((h ^ (h >> 16)) & 0xffff) / 65535.
            t += a * (((e[0] + (e[1] - e[0]) * u) * (1 - v) + (e[2] + (e[3] - e[2]) * u) * v) * 2 - 1); n += a; a *= g; f *= 2.
        out[k] = t / n
    return out
def fbm(x, y, s=0, o=4, g=.5):                 # same numbers as ground.fbm, many times faster
    x, y = np.broadcast_arrays(np.asarray(x, np.float64), np.asarray(y, np.float64)); return _nbn(np.ascontiguousarray(x).ravel(), np.ascontiguousarray(y).ravel(), o, s, g).reshape(x.shape)
def vnoise(x, y, s=0): return fbm(x, y, s, 1)
import ground as _g; _g.fbm = fbm; _g.vnoise = vnoise
def tread(x, y):
    """how much fighting / standing: 0 untouched .. 1 churned"""
    r = np.abs(y); n = fbm(x / 4.2, y / 3.4, 40, 4) * 1.5
    a = .55 * ss(-34, -8, x) * (1 - ss(-4, 1, x)) + .72 * ss(-2, 4, x) * (1 - ss(20, 27, x)) + 1.0 * ss(21, 28, x) * (1 - ss(46, 55, x)) + .62 * ss(77.5, 81.0, x) * (1 - ss(83, 87, x)) * ss(-.28, .30, fbm(x / 1.9, y / 2.3, 39, 4) + .55 * np.exp(-(r / 1.3) ** 2)) + .75 * ss(82, 90, x) * (1 - ss(108, 122, x))
    q = fbm(y / 6.5, x / 9, 44, 4); e = ss(50.5, 58.5, x + 2.2 * n + 3 * q) * (1 - ss(76.8, 81.2, x + 1.1 * n + 5.5 * q * ss(.8, 3.5, r)))                       # the empty place, with a torn edge
    return np.clip(a + .33 * n * (a > .02), 0, 1.15) * (1 - e) * (1 - .55 * ss(45, 70, r))
def army(x, y):
    """the front ranks have trodden the snow round and behind A, over the whole width the lens sees; soft torn edge to the clean field. A's own mound stays as it is"""
    r = np.abs(y); n = fbm(x / 2.3, y / 2.9, 401, 4); m = fbm(x / .8, y / .9, 403, 3)
    return ss(75.4, 78.6, x + 2.6 * n + .8 * m) * (1 - ss(101, 108, x)) * (1 - ss(25, 33, r + 4 * n)) * ss(1.3, 2.7, np.hypot(x - 80.1, y))
def trodden(x, y): return np.maximum(tread(x, y), army(x, y) * (.66 + .24 * fbm(x / 1.9, y / 1.7, 405, 3)))
def cross(x): return ss(37.5, 41.5, x) * (1 - ss(51.5, 60, x))          # here the men of the duel and the banner have trodden the cart ruts away: their melt water mirrored the banner fire as a gold line
# ---- stamps: x, y, heading, half length, half width, kind (0 foot, 1 hoof), push (skid)
def walkers(N, steps, spread, dirx=.8):
    out = []
    x = RNG.uniform(-32, 112, N); y = np.where(RNG.random(N) < .45, RNG.normal(0, 6, N), RNG.uniform(-60, 60, N)); h = np.where(RNG.random(N) < .5, 0, np.pi) + RNG.normal(0, 1 - dirx, N) * 2.2; hoof = RNG.random(N) < .10; L = RNG.uniform(.42, .72, N); s = RNG.choice([-1, 1], N)
    for k in range(steps):
        h = h + RNG.normal(0, .11, N); x = x + np.cos(h) * L; y = y + np.sin(h) * L; s = -s; ok = RNG.random(N) < np.clip(tread(x, y) * 1.7, 0, 1); w = np.where(hoof, .16, .085) * s
        out.append(np.stack([x - np.sin(h) * w, y + np.cos(h) * w, h + s * RNG.normal(.12, .1, N), np.where(hoof, .068, RNG.uniform(.118, .142, N)), np.where(hoof, .06, RNG.uniform(.046, .056, N)), hoof * 1., np.abs(RNG.normal(0, .025, N))], 1)[ok])
    return np.concatenate(out)
def brawl(N):
    x = RNG.uniform(-32, 112, N); y = np.where(RNG.random(N) < .5, RNG.normal(0, 7, N), RNG.uniform(-60, 60, N)); ok = RNG.random(N) < tread(x, y) ** 1.6; x, y = x[ok], y[ok]; n = len(x)
    return np.stack([x, y, RNG.uniform(0, 6.283, n), RNG.uniform(.105, .15, n), RNG.uniform(.045, .06, n), (RNG.random(n) < .05) * 1., np.abs(RNG.normal(.03, .07, n))], 1)
import firetable; FIRES = [(v["at"][0], v["at"][1], v["w"]) for v in firetable.FIRES.values() if v["kind"] == "wood"]; assert len(FIRES) > 5; print(len(FIRES), "fires")
def drags(N):
    """long smears: somebody was dragged, fell, slid"""
    g = np.random.default_rng(23); out = []
    for _ in range(N):
        x, y = g.uniform(20, 52), g.normal(0, 6)
        if g.random() > tread(np.array([x]), np.array([y]))[0]: continue
        h = g.uniform(0, 6.283); L = g.uniform(.7, 2.8); w = g.uniform(.13, .24); n = int(L / .07); t = np.linspace(0, L, n); hh = h + .5 * np.sin(t * g.uniform(.6, 1.6)); out.append(np.stack([x + np.cumsum(np.cos(hh)) * .07, y + np.cumsum(np.sin(hh)) * .07, hh, np.full(n, .15), w * (1 - .3 * t / L) * g.uniform(.9, 1.1, n), np.zeros(n), np.full(n, .02)], 1))
    return np.concatenate(out)
def lone(x0, y0, x1, y1, L=.62, hoof=0, w=.09, seed=1):
    g = np.random.default_rng(seed); n = int(np.hypot(x1 - x0, y1 - y0) / L); u = np.linspace(0, 1, n); x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + .5 * np.sin(u * 5 + seed) * u * (1 - u) * 3; h = np.arctan2(np.gradient(y), np.gradient(x)); s = np.where(np.arange(n) % 2, 1, -1)
    return np.stack([x - np.sin(h) * w * s + g.normal(0, .02, n), y + np.cos(h) * w * s + g.normal(0, .015, n), h + s * .13 + g.normal(0, .06, n), np.full(n, .068 if hoof else .13), np.full(n, .06 if hoof else .052), np.full(n, float(hoof)), np.abs(g.normal(.02, .02, n))], 1)
W1 = walkers(9000, 70, 1); B1 = brawl(620000); W2 = walkers(4500, 60, 1); ST = np.concatenate([W1, B1, W2])
LONE = np.concatenate([lone(54, 3.0, 78, 5.2, seed=3), lone(79, 6.3, 55, 3.9, seed=5), lone(56, -2.3, 66, -5.8, seed=7), lone(52, -9, 90, -14, .78, 1, .15, 9), lone(86, 1.9, 80.3, .25, .5, seed=12), lone(87, -2.2, 80.4, -.4, .55, seed=14), lone(53, 7.4, 80, 2.4, .92, 1, .17, 21), lone(53.6, 6.9, 80.6, 1.9, .92, 1, .15, 22), lone(56, -1.5, 63.5, -3.6, .5, seed=23), lone(57, 8.8, 74, -8.8, .95, 1, .16, 31), lone(57.8, 8.8, 75, -8.8, .95, 1, .15, 32), lone(55, -4.2, 81, -5.0, .9, 1, .17, 33), lone(72, 8.8, 64, -8.8, .66, seed=34), lone(72.7, 8.8, 64.9, -8.8, .60, seed=35), lone(60, 14, 78, 9.6, .92, 1, .16, 36), lone(58, -16, 79, -10, .92, 1, .16, 37)])
_k = np.random.default_rng(2).permutation(len(ST)); NF = int(len(ST) * .95); ST = np.concatenate([ST[_k[:int(len(ST) * .8)]], drags(110), ST[_k[int(len(ST) * .8):NF]], ST[_k[NF:]], LONE]).astype(np.float32); NF = len(ST) - len(LONE) - (len(_k) - NF); print(len(ST), "prints", round(time.time() - T0, 1), "s", flush=True)
RN = RNG.random((len(ST), 4)).astype(np.float32)
def ranks(N):          # prints of the front ranks, own dice: nothing else on the ground changes
    g = np.random.default_rng(401); x, y = g.uniform(74.5, 108, N), g.uniform(-34, 34, N); k = g.random(N) < army(x, y) * (.22 + .78 * ss(-.16, .20, fbm(x / 1.5, y / 1.3, 409, 3))); x, y = x[k], y[k]; n = len(x); return np.stack([x, y, g.uniform(0, 6.283, n), g.uniform(.105, .15, n), g.uniform(.045, .06, n), (g.random(n) < .04) * 1., np.abs(g.normal(.02, .05, n))], 1).astype(np.float32), g.random((n, 4)).astype(np.float32)
def across(N):          # prints and scuffs over the ruts, own dice
    g = np.random.default_rng(419); x = g.uniform(37, 61, N); y = road_y(x) + g.choice((-.66, .66), N) + g.normal(0, 1, N) * (.24 + .50 * ss(49.5, 53.5, x)); k = g.random(N) < cross(x) * (1 - .62 * ss(50, 53.5, x)); x, y = x[k], y[k]; n = len(x); return np.stack([x, y, g.uniform(0, 6.283, n), g.uniform(.095, .15, n), g.uniform(.042, .06, n), (g.random(n) < .05) * 1., np.abs(g.normal(.02, .05, n))], 1).astype(np.float32), g.random((n, 4)).astype(np.float32)
CR, RC = across(1500); NC = int(len(CR) * .7)
EX, RX = ranks(98000); NE = int(len(EX) * .82); print(len(EX), "prints of the ranks", flush=True)
@nb.njit(nogil=True, fastmath=True, cache=True)
def stamp(H, M, G, C, ST, RN, x0, y0, r, wet, rim=1.):
    nx, ny = H.shape; G00 = G.copy()
    for k in range(ST.shape[0]):
        x, y, h, a, b, kind, push = ST[k]; R = a * 1.75 + push + .03; i0 = int((x - R - x0) / r); i1 = int((x + R - x0) / r) + 2; j0 = int((y - R - y0) / r); j1 = int((y + R - y0) / r) + 2
        if i1 < 1 or j1 < 1 or i0 > nx - 2 or j0 > ny - 2: continue
        i0 = max(i0, 0); j0 = max(j0, 0); i1 = min(i1, nx); j1 = min(j1, ny); ch = np.cos(h); sh = np.sin(h); ci = min(max(int((x - x0) / r), 0), nx - 1); cj = min(max(int((y - y0) / r), 0), ny - 1)
        hs = H[ci, cj]; md = M[ci, cj]; comp = .30 + .25 * RN[k, 0]; thin = max(0., 1 - hs / .055); sink = .012 + .030 * RN[k, 1] * wet[ci, cj]; vol = 0.
        for i in range(i0, i1):
            for j in range(j0, j1):
                dx = x0 + i * r - x; dy = y0 + j * r - y; u = dx * ch + dy * sh; v = -dx * sh + dy * ch
                if u < -push * .5: u = min(0., u + push)
                w = b * (1 + .15 * u / a - .20 * max(0., 1 - ((u / a + .15) / .6) ** 2) * (.5 + .5 * RN[k, 1])) if kind < .5 else b
                d = (abs(u / a) ** 2.7 + abs(v / w) ** 2.7) ** (1 / 2.7) if kind < .5 else np.sqrt((u / a) ** 2 + (v / w) ** 2)
                if kind > .5 and d < .62 and u < .02: d = 1.02 + (.62 - d) * .3          # the frog of the hoof stays up
                if d < 1:
                    t = min(1., (1 - d) * (4.5 if r < .02 else 2.)); hh = H[i, j]; ed = 1 - .10 * (u / a) * (1 if kind < .5 else 0)
                    H[i, j] = hh + (min(hh, max(hh * comp, .010) * ed) - hh) * t; C[i, j] = min(1., C[i, j] + .45 * t)
                    if thin > 0: G[i, j] -= sink * thin * t * max(0., 1 + (G[i, j] - G00[i, j]) / .055); M[i, j] = M[i, j] + (1 - M[i, j]) * .42 * thin * t
                    elif RN[k, 2] < .3 + .7 * md: M[i, j] = M[i, j] + (max(md, .25 * RN[k, 3]) - M[i, j]) * .35 * t
                elif d < 1.55:
                    q = (1.55 - d) / .55; q = q * q * (3 - 2 * q); f = 1 + .5 * np.sin(u * 61 + v * 47 + k) * np.cos(v * 83 - u * 29 + 2 * k)
                    G[i, j] += .0065 * q * f * thin * (1 + 4 * push) * max(0., 1 - (G[i, j] - G00[i, j]) / .035); H[i, j] += .0085 * rim * q * f * (1 - thin) * (hs / .14) * (1 + 3 * push); M[i, j] = M[i, j] + (1 - M[i, j]) * .10 * thin * q * f * (.4 + RN[k, 3])
def slabs(H, M, G, C, x0, y0, r, wet, ST, RN, rim=1., w=9.):
    """stamp in slabs along x, side by side in threads; .8 m of overlap, so the borders agree"""
    import concurrent.futures as cf
    m = int(.8 / r); k = int(w / r); nx = H.shape[0]; H0, M0, G0, C0 = H.copy(), M.copy(), G.copy(), C.copy()
    def one(a):
        lo = max(0, a - m); hi = min(nx, a + k + m); sl = [Q[lo:hi].copy() for Q in (H0, M0, G0, C0)]; X0 = x0 + lo * r; ok = (ST[:, 0] > X0 - .4) & (ST[:, 0] < x0 + hi * r + .4)
        stamp(sl[0], sl[1], sl[2], sl[3], ST[ok], RN[ok], X0, y0, r, wet[lo:hi], rim); b = min(nx, a + k)
        for Q, q in zip((H, M, G, C), sl): Q[a:b] = q[a - lo:b - lo]
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one, range(0, nx, k)))
def sim(x0, x1, y0, y1, r, name):
    t = time.time(); nx = int(round((x1 - x0) / r)) + 1; ny = int(round((y1 - y0) / r)) + 1; X = x0 + np.arange(nx) * r; Y = y0 + np.arange(ny) * r
    def field(fn, s):            # evaluate slow smooth things on a coarse grid
        k = max(1, int(round(s / r))); a = fn(*np.meshgrid(X[::k], Y[::k], indexing="ij")); return a.astype(np.float32) if k == 1 else ni.map_coordinates(a.astype(np.float32), np.stack(np.meshgrid(np.arange(nx) / k, np.arange(ny) / k, indexing="ij")).astype(np.float32), order=1, mode="nearest")
    B = field(terrain, .12); TR = field(trodden, .12); aw = field(lambda x, y: ss(.02, .45, army(x, y)), .12); op = 1 - np.clip(TR * 6, 0, 1)
    def wind(x, y):                     # wind-shaped crust: long scalloped ridges across the wind (wind from +X/-Y)
        a = x * .92 - y * .38; b = x * .38 + y * .92; w = a + .35 * fbm(x / 1.7, y / 1.7, 61, 3); q = (w * .9 + .25 * vnoise(b * .8, a * .3, 63)) % 1.; ridge = np.where(q < .72, q / .72, (1 - q) / .28) ** 1.6; return .034 * ridge * (.35 + .65 * ss(-.2, .5, fbm(x / 2.9, y / 4.5, 66, 3))) + .018 * fbm(a / .55, b / 2.1, 69, 3) + .085 * np.clip(1 - np.abs(((w * .27 + .12 * fbm(b / 3.1, a / 9., 62, 2)) % 1.) - .62) / np.where(((w * .27 + .12 * fbm(b / 3.1, a / 9., 62, 2)) % 1.) < .62, .60, .20), 0, 1) ** 1.8 * ss(-.15, .45, fbm(x / 5.5, y / 7.5, 67, 3))
    def crests(x, y, lam, face, seed, hmin, hmax, w1):
        """one family of snow ridges that run along y (along the wind), each with its own height and length; gentle from -x, a steep short face to +x (the castle)"""
        u = x / lam + w1 * fbm(x / (lam * 2.1), y / (lam * 2.4), seed, 3) + .30 * w1 * fbm(x / (lam * .8), y / (lam * .75), seed + 2, 2) + .17 * w1 * fbm(x / (lam * .24), y / (lam * .27), seed + 4, 3); c = np.floor(u); q = u - c
        fw = face / lam * (.75 + 2.6 * ss(-.05, .5, fbm(x / (lam * 1.4), y / (lam * .9), seed + 5, 2))); up = np.clip(q / (1 - fw), 0, 1); dn = np.clip((1 - q) / fw, 0, 1)          # some edges are sharp, some have drifted soft
        prof = np.minimum(up ** 2.1, ss(0, 1, dn) * .5 + .5 * dn); amp = ss(-.30, .32, fbm(y / (lam * .95) + 3.7 * c, c * 5.3, seed + 7, 3)); return prof * (hmin + (hmax - hmin) * amp) * ss(-.55, -.02, fbm(x / (lam * 2.2), y / (lam * 1.9), seed + 9, 3))
    def sastrugi(x, y):          # in front of A (x 66-80) the ridges turn a little, change their spacing and die out in bare patches: even ripples read as water in the blur
        z = ss(63.5, 68., x); x2 = x + z * (.26 * y + .95 * fbm(x / 3.7, y / 4.6, 209, 2)); p1 = 1 - z * (1 - (.30 + .70 * ss(-.24, .16, fbm(x / 4.2 + 5., y / 3.6, 211, 2)))); p2 = 1 - z * (1 - (.03 + .97 * ss(-.08, .26, fbm(x / 2.4 + 9., y / 3.0, 207, 3)))); p3 = 1 - z * (1 - ss(-.05, .24, fbm(x / 1.7 + 2., y / 2.2, 213, 3)))
        return crests(x2, y, 3.1, .24, 161, .012, .150, .75) * p1 + crests(x2 + .22 * y, y, 1.15, .10, 171, .004, .062, .85) * p2 + crests(x2 - .10 * y, y, .42, .05, 181, .0, .017, .8) * p3
    H = np.maximum(.03, .135 + .045 * field(lambda x, y: fbm(x / 3.1, y / 3.1, 51, 4), .06) + field(wind, .03 if r < .02 else .04) * (.25 + .30 * op) * (1 - aw) * (1 - ss(62., 66., X[:, None]) * (1 - .85 * field(lambda x, y: ss(-.02, .34, fbm(x / 2.1 + 4., y / 1.7, 215, 3)), .06))) + (ni.gaussian_filter(field(sastrugi, max(r, .02)), .014 / r) - .035) * op); G = (.012 * field(lambda x, y: fbm(x / .9, y / .9, 55, 4), .03) - .10).astype(np.float32)
    pat = field(lambda x, y: .55 * fbm(x / 2.3 + .4 * fbm(x / .8, y / .8, 31, 2), y / 1.7, 37, 4) + .75 * fbm(x / 6.5, y / 4.4, 38, 3), .05); H = (H * (1 - np.clip(TR, 0, 1) * np.clip(.62 - .55 * pat, .30, .93))).astype(np.float32)
    H = (H * (1 - .62 * ss(.10, .42, TR) * ss(76, 78, X[:, None]) * (1 - ss(90, 95, X[:, None])))).astype(np.float32)          # round A: trodden flat, no cushions
    heat = np.zeros_like(H)            # snow melts round the fires
    for fx, fy, fw in FIRES:
        i0, i1 = np.searchsorted(X, (fx - 3.2 * fw, fx + 3.2 * fw)); j0, j1 = np.searchsorted(Y, (fy - 3.2 * fw, fy + 3.2 * fw))
        if i1 - i0 > 2 and j1 - j0 > 2: gx, gy = np.meshgrid(X[i0:i1], Y[j0:j1], indexing="ij"); d = np.hypot(gx - fx, gy - fy) / fw * (1 + .30 * fbm(gx / .8, gy / .8, 47, 3)); heat[i0:i1, j0:j1] = np.maximum(heat[i0:i1, j0:j1], 1 - ss(.75, 1.9, d))
    H = H * (1 - .97 * heat); XX = X[:, None]; dy = Y[None] - road_y(X)[:, None]; pn = field(lambda x, y: fbm((x * .83 + y * .55 + .35 * fbm(x / .5, y / .5, 33, 3)) / 1.25, (y * .83 - x * .55 + .35 * fbm(x / .5, y / .5, 35, 3)) / .8, 58, 4), .03); hol = (ss(.20, .55, pn) * np.clip((TR - .55) * 3.5, 0, 1) * (1 - op)).astype(np.float32); 
    for px, py, r0, hh0 in ((67.6, 4.9, 1.05, .15), (66.7, 3.9, .55, .10), (61.2, -3.5, .8, .05), (70.6, -4.4, .7, .06)):          # snow drifted against what lies there
        dd = np.hypot((XX - px - .5) / 1.5, (Y[None] - py - .3)) / r0; H += (hh0 * np.exp(-dd ** 2)).astype(np.float32)
    cx = np.clip((XX - 69.6) / 9.7, 0, 1); cs = (Y[None] - (-6.1 + 5.2 * cx ** 1.15) + .55 * np.sin(cx * 7.5 + .6) * (1 - cx) + .95 * field(lambda x, y: fbm(x / 2.3, y / 2.3, 191, 2), .06) + .34 * field(lambda x, y: fbm(x / .55, y / .55, 192, 3), .04)) * .88; cu = ss(.0, .30, cx) * (1 - ss(.86, 1., cx)); cf = .22 + .25 * np.clip(field(lambda x, y: fbm(x / 1.3, y / 1.3, 193, 2), .08), 0, 1)          # one long drift that leads the eye to A: gentle toward the lens, a steep face to the castle
    H += (np.where(cs > 0, np.clip(1 - cs / 1.9, 0, 1) ** 1.8, np.clip(1 + cs / cf, 0, 1) ** .8) * cu * (.150 + .17 * field(lambda x, y: fbm(x / 1.3, y / 1.3, 195, 3), .06)) * op).astype(np.float32)
    G -= .050 * hol; H *= 1 - .75 * hol; H0 = H.copy(); M = (heat * .95).astype(np.float32); C = np.clip(heat * 1.2, 0, 1).astype(np.float32); wet = np.clip(.55 + .6 * field(lambda x, y: fbm(x / 2.6, y / 2.6, 58, 3), .1), 0, 1)
    cart = np.maximum(ss(55.5, 66.6, XX), 0) * (4.75 - road_y(X)[:, None]) * (XX < 67.2); on2 = (ss(55., 57., XX) * (1 - ss(66.9, 67.3, XX))).astype(np.float32); rdep = np.clip(.62 + 1.75 * field(lambda x, y: fbm(x / 1.5, y / .8, 73, 3), .06), .04, 1.2); rw = .050 + .030 * np.clip(.5 + 1.2 * field(lambda x, y: fbm(x / .7, y / .8, 74, 3), .05), 0, 1)
    fight = ss(-9, -5, XX) * (1 - ss(51, 56, XX))          # where men fight the old ruts are trodden to pieces: no long wet line down the lane (it mirrored the fire as a red trail)
    cr = cross(XX).astype(np.float32); band = (cr * np.exp(-((np.abs(dy) - .66) / .40) ** 4)).astype(np.float32)
    for s, cv, on in ((-.66, 0, 1.), (.66, 0, 1.), (-.62, cart, on2), (.62, cart, on2)):          # old cart ruts, half drifted in where nobody walked, with pushed-up edges; one pair turns off to the lost cart
        dq = np.abs(dy - cv - s + .05 * vnoise(XX / 1.3, 0 * XX + s, 71) + .012 * vnoise(XX / .21, 0 * XX + s, 72)); q = (np.exp(-(dq / rw) ** 4) * on * (1 - cr * (1. if isinstance(cv, int) else 0.)) * (1 - fight * (1 - .30 * ss(.10, .40, fbm(XX / .55, 0 * XX + 3 * s, 75, 2))))).astype(np.float32); e = (np.exp(-((dq - rw - .045) / .034) ** 2) * on * (1 - .9 * cr)).astype(np.float32) * op * np.clip(.75 * rdep, 0, 1.)
        G -= .055 * q * (1 - op) + .012 * q; H = H * (1 - .45 * q * (1 - op)) * (1 - .62 * q * op * rdep) + .030 * e; M += .55 * q * (1 - op) * np.clip(TR, 0, 1)
        q = np.exp(-((dy - s + .05 * vnoise(XX / 1.3, 0 * XX + s, 71)) / .085) ** 2).astype(np.float32) * (1 - .96 * cr); G -= .055 * q; H -= .035 * q * op; H *= 1 - .45 * q * (1 - op); M += .55 * q * (1 - op) * np.clip(TR, 0, 1)
    M = np.clip(M + .7 * hol, 0, 1); slabs(H, M, G, C, x0, y0, r, wet, ST[:NF], RN[:NF]); slabs(H, M, G, C, x0, y0, r, wet, EX[:NE], RX[:NE]); slabs(H, M, G, C, x0, y0, r, wet, CR[:NC], RC[:NC]); print(name, H.shape, "stamped", round(time.time() - t, 1), flush=True)
    H = np.clip(H, .004, .32); f = lambda a, s: ni.gaussian_filter(a, s / r) if s / r > .3 else a
    act = np.clip(C, 0, 1); wa = np.clip(f(act, .10) * 2.4 - .25, 0, 1); lo1 = f(np.minimum(H, .10), .05); Hs = H + wa * (np.minimum(H, lo1 + .004 + .008 * np.tanh((H - lo1) / .05)) - H); Hs = Hs + wa * (np.maximum(Hs, f(Hs, .07) - .030) - Hs); Hs = f(Hs, .009) * (1 - wa) + f(Hs, .020) * wa; G = f(G, .014); G = np.clip(G, f(G, .07) - .018, f(G, .07) + .007); M = np.clip(.16 * f(M, .025) + .84 * f(M, .30) + .85 * act * np.clip(-pat, -.45, .5), 0, 1).astype(np.float32)
    Hs = Hs + aw * (.050 * field(lambda x, y: ss(.02, .40, fbm(x / .46, y / .40, 411, 3)), .04) + .055 * field(lambda x, y: ss(.10, .42, fbm(x / 1.05, y / .85, 413, 4)), .04) + .012 * field(lambda x, y: fbm(x / .16, y / .16, 415, 2), .04))          # kicked-up clods and heaps between the men
    G = G + band * (.016 * field(lambda x, y: fbm(x / .20, y / .17, 421, 3), .02) + .010 * field(lambda x, y: ss(.05, .35, fbm(x / .11, y / .10, 423, 2)), .02))
    Hs = Hs.astype(np.float32); G = G.astype(np.float32); C = act.astype(np.float32); NL = len(ST) - len(LONE); slabs(Hs, M, G, C, x0, y0, r, wet, ST[NF:NL], RN[NF:NL]); slabs(Hs, M, G, C, x0, y0, r, wet, EX[NE:], RX[NE:], 1.5); slabs(Hs, M, G, C, x0, y0, r, wet, CR[NC:], RC[NC:]); slabs(Hs, M, G, C, x0, y0, r, wet, ST[NL:], RN[NL:], 2.6); act = np.clip(C, 0, 1); Hs = f(Hs, .0065); G = f(G, .0065); M = f(M, .012)          # the fresh prints keep their edges
    if r < .02:             # crumbs and lumps in what was walked on; grain stays for the shader
        c1 = field(lambda x, y: fbm(x / .045, y / .045, 81, 3, .62), r); Hs = Hs + act * .0032 * c1 * np.clip(Hs / .05, .25, 1); G = G + .0030 * act * field(lambda x, y: fbm(x / .035, y / .035, 85, 3, .6), r)
    S = G + Hs                                  # surface without land
    low = f(S, .16); lvl = f(G, .55) + .012     # melt water stands where the mud is lowest
    base = f(G, .9); zw = np.minimum(base - .012, -.118) ; W = np.clip((zw - S) / .009, 0, 1) * np.clip(hol * 4 + (M > .5) * np.clip((wet - .62) * 4, 0, 1), 0, 1) * np.clip((TR - .5) * 4, 0, 1); W = np.clip(W * 1.5, 0, 1).astype(np.float32) * (1 - fight * np.exp(-((Y[None] - .15) / .50) ** 4)).astype(np.float32) * (1 - fight * np.exp(-((np.abs(dy) - .66) / .34) ** 4) * (1 - ss(.12, .30, field(lambda x, y: fbm(x / .60, y / .45, 77, 2), .05)))).astype(np.float32); W = W * (1 - band); S = S + (np.maximum(S, zw) - S) * W
    strip = (1 - band) * (ss(3, 7, XX) * (1 - ss(47, 53, XX)) * (1 - ss(7, 14, np.abs(Y[None])))).astype(np.float32) * np.clip((TR - .45) * 4, 0, 1); wn = field(lambda x, y: fbm(x / 1.25, y / 1.35, 159, 3) - .75 * np.exp(-((y - .15) / .62) ** 2), .06); z2 = f(S, .42) - .0105 + .006 * np.clip(wn, -1, 1); W2 = np.clip((z2 - S) / .007, 0, 1) * np.clip((wn + .24) * 5, 0, 1) * strip * np.clip((M - .22) * 5, 0, 1); W2 = f(W2.astype(np.float32), .008); S = S + (np.maximum(S, z2) - S) * W2; W = np.maximum(W, W2).astype(np.float32); M = np.clip(M + .35 * f(W2, .09), 0, 1)          # melt water stands in the prints where men fought: it carries the light of the fires
    snow = np.clip(Hs / .05, 0, 1) * (1 - .0 * M); Z = B + S
    o = np.load("tmp/WORLD/feet_base.npz"); q = float(o["r"]); lo = ni.gaussian_filter(o["z"].astype(np.float32), .35 / q) + .010; lo = ni.map_coordinates(lo, np.stack(np.meshgrid((X - float(o["x0"])) / q, (Y - float(o["y0"])) / q, indexing="ij")).astype(np.float32), order=1, mode="nearest"); lk = np.maximum(aw, cr * (1 - ss(1.2, 1.9, np.abs(dy)))); Z = (Z + lk * (lo - ni.gaussian_filter(Z, .35 / r))).astype(np.float32)          # the mean height under the ranks stays what it was: nobody sinks or floats
    for px, py, hx, hy, z0, rad in ((80.1, 0, .7, .6, .055, 1.6), (-.1, 0, .55, .35, .010, 1.5)):          # level pads: A's low knoll, B's stand
        d = np.hypot(np.maximum(np.abs(XX - px) - hx, 0), np.maximum(np.abs(Y[None] - py) - hy, 0)); w = (1 - ss(.0, rad, d)).astype(np.float32); Z = Z + w * (z0 - f(Z, .22))
    print(name, "done", round(time.time() - t, 1), "mud", M.mean().round(3), "water", (W > .5).mean().round(4), "z near path", Z[:, ny // 2].min().round(3), Z[:, ny // 2].max().round(3), flush=True)
    np.savez(f"tmp/WORLD/{name}.npz", z=Z.astype(np.float32), mud=(M * 255).astype(np.uint8), snow=(snow * 255).astype(np.uint8), wat=(W * 255).astype(np.uint8), comp=(act * 255).astype(np.uint8), x0=x0, y0=y0, r=r); return Z, X, Y
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        import cv2; Z, X, Y = sim(55., 73., -7., 7., .02, "test"); gx, gy = np.gradient(Z, .02); sh = np.clip(.42 - 1.5 * gx + .2 * gy, 0, 1) if len(sys.argv) < 3 else np.clip(.55 - .5 * gx + .35 * gy, 0, 1); cv2.imwrite("stills/WORLD/sim_test.png", (sh * 255).astype(np.uint8)[::-1]); print("slope to castle, deg p50/90/99", np.degrees(np.arctan(np.percentile(-gx, (50, 90, 99)))).round(1), "relief", (Z.max(1) - Z.min(1)).mean().round(3)); sys.exit()
    if len(sys.argv) < 2:
        import subprocess; ps = [subprocess.Popen([sys.executable, __file__, k]) for k in ("near", "wide")]; sys.exit(max(p.wait() for p in ps))
    if sys.argv[1] == "wide": Zw, X, Y = sim(-34., 116., -62., 62., .04, "wide")
    else: sim(-9., 88., -9., 9., .01, "near")
    if sys.argv[1] == 'wide': feet = ni.gaussian_filter(Zw, 2.2)[::2, ::2] - .010; np.savez("tmp/WORLD/feet_new.npz", z=feet.astype(np.float32), x0=X[0], y0=Y[0], r=.08); print("feet wait for build_ground", round(time.time() - T0, 1)); sys.exit()
    import cv2; n = np.load("tmp/WORLD/near.npz"); z = n["z"]; i = lambda v: int((v + 9) / .01)
    def hill(z, r): gx, gy = np.gradient(z, r); return np.clip(.55 - .5 * gx + .35 * gy, 0, 1)
    for nm, xa in (("battle", 32), ("open", 58), ("B", -1)):
        s = np.s_[i(xa):i(xa + 9), 450:1350]; sh = hill(z[s], .01)[..., None]; col = np.array([.86, .84, .82]) * sh; m = n["mud"][s][..., None] / 255.; w = n["wat"][s][..., None] / 255.; col = col * (1 - m) + np.array([.10, .16, .22]) * sh * 1.4 * m; col = col * (1 - w) + np.array([.45, .4, .35]) * w; cv2.imwrite(f"stills/WORLD/sim_{nm}.jpg", (col * 255).clip(0, 255).astype(np.uint8))
    print("total", round(time.time() - T0, 1))
