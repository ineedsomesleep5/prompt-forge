"""Paints common/decay_maps/ground.exr + food.exr from what the floor MIRRORS (test/mirror/plan_*.npz, see mirror.py and unproj.py).
R: inside water = depth in mm, outside = minus the distance to the water in units of 10 cm. G dust, B damp, A silt. Run with conda Python from the project folder."""
import os, sys, json, math, numpy as np; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; import cv2
sys.path.insert(0, "common"); OUT = "common/decay_maps"; C0, AP, Z0, Z1 = (-1.5, 0.0), 9.0, 0.0, 4.8
def field(sh, px, length, seed, ax=1, ay=1):
    n = np.random.default_rng(seed).standard_normal(sh); fy = np.fft.fftfreq(sh[0], px)[:, None]; fx = np.fft.rfftfreq(sh[1], px)[None]
    r = np.fft.irfft2(np.fft.rfft2(n) * np.exp(-((fx * length * ax) ** 2 + (fy * length * ay) ** 2) * 3.2), sh); return (r - r.mean()) / r.std()
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def chain(X, Y, ch):
    best = np.full(X.shape, -9.0)
    for (ax, ay, ar), (bx, by, br) in zip(ch, ch[1:]):
        ux, uy = bx - ax, by - ay; h = np.clip(((X - ax) * ux + (Y - ay) * uy) / (ux * ux + uy * uy + 1e-9), 0, 1); d = np.hypot(X - ax - h * ux, Y - ay - h * uy); rr = np.maximum(ar + (br - ar) * h, .03); best = np.maximum(best, (rr - d) / .5)
    return best                                                                      # +1 = half a metre inside
def paint(name, x0, x1, y0, y1, W, chains, seed, z, guide=None, minarea=.10, edit=None, dampw=-.78, dampk=1.0):
    px = (x1 - x0) / W; H = int(round((y1 - y0) / px / 8) * 8); X, Y = np.meshgrid(x0 + (np.arange(W) + .5) * px, y0 + (np.arange(H) + .5) * (y1 - y0) / H); sh = (H, W); X = X.astype(np.float32); Y = Y.astype(np.float32)
    n0, n1, n2, n3, n4 = (field(sh, px, l, seed + i) for i, l in enumerate((5.0, 2.0, .9, .38, .14)))
    U, V = X + field(sh, px, 2.0, seed + 20) * .22, Y + field(sh, px, 1.6, seed + 21) * .16
    F = np.full(sh, -9.0)
    for c in chains: F = np.maximum(F, chain(U, V, c))
    F = np.maximum(F, -2.2) + n1 * .42 + n2 * .40 + n3 * .17 + n4 * .05 - .15
    if name.startswith("ground"):                                                   # every 1.2 m panel settled a little differently: water stops at brass strips and joints
        cx, cy = np.floor((X - .5) / 1.2).astype(int), np.floor((Y - .6) / 1.2).astype(int); J = np.random.default_rng(seed + 5).normal(0, .34, (80, 80)).clip(-.6, .6); F = F + J[cx + 30, cy + 30] + BIAS * ((np.abs(Y) < 3.5) & (X > 7.5) & (X < 29.5))
    if guide is not None: g = cv2.resize(guide, (W, H), interpolation=cv2.INTER_CUBIC); F = F + g
    if edit is not None: F = edit(X, Y, F, n1, n2, n3, n4, lambda l, k: field(sh, px, l, seed + 90 + k))
    m = (F > 0).astype(np.uint8); k, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4); m[(st[:, 4] * px * px < minarea)[lab]] = 0      # no spots
    inv = 1 - m; k, lab, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4); m[((st[:, 4] * px * px < .05)[lab]) & (inv > 0)] = 1
    din = cv2.distanceTransform(m, cv2.DIST_L2, 5) * px; dout = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) * px
    deep = 7.0 * (1 - np.exp(-din / .30)) * (1 + .18 * n2) ; depth = np.where(m > 0, np.maximum(deep, .02), -(dout / .10) * (1 + .22 * n2 + .10 * n3)); depth = cv2.GaussianBlur(depth.astype(np.float32), (0, 0), 1.0)
    wetm = ((F > dampw + .24 * n1 + .10 * n3) | (m > 0)).astype(np.uint8); k, lab, st, _ = cv2.connectedComponentsWithStats(wetm, connectivity=4); wetm[(st[:, 4] * px * px < .12)[lab]] = 0
    damp = cv2.GaussianBlur((wetm * (1 - m)).astype(np.float32), (0, 0), 1.3) * (.86 + .14 * np.clip(n2, -1, 1)) * dampk; lines = np.zeros(sh)
    def border(M_): return np.where(M_ > 0, cv2.distanceTransform(M_, cv2.DIST_L2, 5), cv2.distanceTransform(1 - M_, cv2.DIST_L2, 5)) * px
    for lv, wd, st_, sd in ((None, .012, .95, 0), (-1.05, .014, .70, 1), (-1.75, .018, .5, 2)):     # rim of the damp, and the outlines of older, larger puddles
        M_ = wetm if lv is None else (F > lv + .25 * n0 + .10 * n3).astype(np.uint8); br = sst(-.5, .5, field(sh, px, .8, seed + 60 + sd) + .25 * n4 + (.45 if lv is None else -.1)); lines = np.maximum(lines, st_ * br * np.exp(-((border(M_) / (wd * (1 + .4 * n2.clip(-1, 1)))) ** 2)))
    if name.startswith("ground"):
        ax, ay = np.abs(X - C0[0]), np.abs(Y); octd = AP - np.maximum(np.maximum(ax, ay), (ax + ay) / math.sqrt(2)); wall = sst(1.7, .1, np.maximum(octd, 6.0 - ay) + n3 * .12)
    else: wall = sst(1.6, .1, np.minimum(np.minimum(X - x0, x1 - X), 12 - np.abs(Y)) + n3 * .12)
    near = sst(2.2, .2, dout); dust = np.clip(.72 + .13 * n0 + .11 * n1 + .08 * n2 + .05 * n3 + .33 * wall - .30 * near * (1 - wall), .06, 1.1)
    silt = np.clip(lines * (1 - m), 0, 1)
    img = np.stack([depth, dust, damp, silt], -1).astype(np.float32); os.makedirs(OUT, exist_ok=True)
    cv2.imwrite(f"{OUT}/{name}.exr", img[::-1][..., [2, 1, 0, 3]], [cv2.IMWRITE_EXR_TYPE, cv2.IMWRITE_EXR_TYPE_HALF, cv2.IMWRITE_EXR_COMPRESSION, cv2.IMWRITE_EXR_COMPRESSION_ZIP])
    json.dump(dict(x0=x0, x1=x1, y0=y0, y1=y1, w=W, h=H, z=z), open(f"{OUT}/{name}.json", "w")); np.save(f"{OUT}/{name}.npy", img.astype(np.float16))
    c = np.repeat((dust * .8)[..., None], 3, -1) * (1 - .55 * damp)[..., None] * (1 - .8 * lines)[..., None]; c[m > 0] = (.35, .22, .08);
    if guide is not None:
        P = np.load(sys.argv[1] if len(sys.argv) > 1 else "seats/DECAY/test/mirror/plan_793_760_830.npz"); q = cv2.resize(np.clip(P["c793"] * 1.6, 0, 1) ** .4545, (W, H))[..., ::-1]; c = np.where((m > 0)[..., None], q, c * .8)
    cv2.imwrite(f"seats/DECAY/test/map_{name}.png", (np.clip(c, 0, 1) * 255).astype(np.uint8)[::-1]); print(name, W, H, "water share", round(float(m.mean()), 3), "pieces", int(cv2.connectedComponents(m)[0]) - 1)
    if name.startswith("ground"): q = (np.abs(Y) < 3.6) & (X > 8) & (X < 29.5); print("in the hero view: water", round(float(m[q].mean()), 2), "damp", round(float((wetm - m)[q].mean()), 2))

# --- the hero wide decides: brightness and colour of what is mirrored at f760, f793, f830
P = np.load("seats/DECAY/test/mirror/plan_793_760_830.npz"); L = 0; N = 0
for f in (793, 760, 830):
    c = P[f"c{f}"]; lum = c @ np.array([.25, .55, .20]); sat = c.max(-1) - c.min(-1); s = np.clip(lum * 1.0 + sat * 1.6, 0, .6); w = np.clip(P[f"n{f}"] * 3, 0, 1); L = L + s * w; N = N + w
S = cv2.GaussianBlur((L / np.maximum(N, .3)).astype(np.float32), (0, 0), 20 * .28); seen = np.clip(N, 0, 1)
G = (sst(.03, .16, S) * 1.5 - .75) * seen; G = cv2.GaussianBlur(G.astype(np.float32), (0, 0), 3)
Q = np.load("seats/DECAY/test/mirror/plan_313_385_457_529.npz")                          # the four protected low frames: shop windows and neon in the floor
for f in (313, 385, 457, 529):
    c = Q[f"c{f}"]; s = np.clip(c @ np.array([.25, .55, .20]) + (c.max(-1) - c.min(-1)) * 1.6, 0, .6); s = cv2.GaussianBlur(s.astype(np.float32), (0, 0), 20 * .28); w = np.clip(Q[f"n{f}"] * 3, 0, 1) * (np.abs(np.arange(G.shape[0]) / 20 - 9.5) < 4.7)[:, None]
    G = np.maximum(G, cv2.GaussianBlur(((sst(.05, .20, s) * 1.3 - .55) * w - 9 * (1 - w)).astype(np.float32), (0, 0), 3))
gx, gy = np.meshgrid(-21 + (np.arange(G.shape[1]) + .5) / 20, -9.5 + (np.arange(G.shape[0]) + .5) / 20); G = np.maximum(G, np.where((gx > 7) & (gx < 29.6) & (np.abs(gy) < 3.4), .10, -9))      # the hero wide adds water, it never takes the long run away
G = np.clip(G, -.75, .8); np.save("seats/DECAY/test/mirror/guide.npy", G)
# the long wet run of the protected frames (board/ref_2324, f276 to f560): escalators, tube bars and skylight as the low camera sees them
LONG = [[(7.6, -.7, .75), (8.8, -.5, .45), (9.6, -.35, .28), (10.6, -.1, .60), (12.0, .05, 1.05), (13.6, .05, .95), (14.7, -.1, .45), (15.7, .1, .22), (16.8, .2, .60), (18.0, .1, 1.0), (19.0, 0, 1.15), (20.4, -.15, .75), (21.4, -.2, .32), (22.5, -.05, .75), (23.8, .1, 1.2), (25.0, .05, 1.45), (26.2, -.1, 1.65), (27.6, 0, 1.6), (28.9, .1, 1.15), (29.4, .1, .7)],
        [(9.2, -4.0, .25), (10.2, -3.3, .75), (11.4, -2.6, .80), (12.4, -1.5, .30), (12.2, -.6, .25)], [(13.4, 3.5, .30), (14.6, 2.8, .85), (16.0, 2.2, .95), (17.3, 1.4, .45), (18.4, .6, .30)], [(17.6, -4.2, .15), (18.8, -3.6, .55), (20.2, -3.3, .75), (21.4, -2.6, .55), (22.6, -1.5, .20)], [(21.8, 3.6, .5), (23.0, 3.1, .6), (24.4, 2.4, .75), (25.6, 1.6, .5)]]
CH = LONG + [  # +Y band: video blade, blue glow, soffit panels
      [(18.2, 2.9, .10), (19.4, 3.0, .45), (20.8, 2.9, .50), (22.0, 3.1, .62), (23.4, 2.9, .75), (24.8, 3.1, .55), (26.2, 3.0, .75), (27.6, 2.8, .55), (28.6, 2.9, .15)],
      # -Y band: record blade, pink glow, fashion light
      [(17.0, -2.8, .10), (18.2, -2.9, .40), (19.6, -2.6, .35), (21.0, -2.8, .55), (22.2, -2.9, .75), (23.6, -2.7, .55), (25.0, -2.9, .70), (26.4, -2.8, .60), (27.8, -3.0, .45), (28.6, -2.9, .1)],
      # tube bars under the escalator's foot, joined to both bands
      [(25.6, -.9, .12), (26.4, -.4, .50), (26.7, .4, .62), (27.4, .3, .55), (28.2, .2, .80), (28.9, .4, .55), (29.3, .7, .2)], [(26.6, .5, .30), (26.1, 1.4, .22), (25.6, 2.4, .30)], [(28.2, -.2, .35), (27.8, -1.3, .18), (27.0, -2.3, .30)],
      # skylight and moon, and the escalators for the low cameras
      [(19.2, .2, .08), (20.4, .5, .35), (21.6, .5, .55), (22.8, .1, .60), (23.8, -.3, .45), (24.8, -.5, .15)],
      # the clock's dial
      [(11.8, -.3, .10), (12.8, -.05, .50), (14.0, .1, .60), (15.2, .15, .35), (16.0, .1, .08)],
      # shop fronts: record window with the wet floor sign, video, fashion, arcade
      [(7.4, -2.9, .08), (8.6, -3.1, .50), (10.0, -3.2, .70), (11.4, -3.3, .55), (12.8, -3.3, .12)], [(12.2, 2.7, .08), (13.4, 3.1, .50), (14.8, 3.2, .65), (16.2, 3.1, .40), (17.3, 2.9, .08)],
      [(17.4, -3.8, .08), (18.7, -3.9, .45), (20.1, -3.8, .60), (21.5, -3.6, .40), (22.4, -3.2, .20)], [(22.6, 3.6, .10), (24.0, 3.9, .50), (25.5, 3.8, .55), (27.0, 3.6, .25)],
      # court, seen from the first tilt down: the tube bars at f181 to f240
      [(1.2, -1.9, .10), (2.6, -1.5, .55), (4.0, -1.0, .85), (5.4, -.9, .85), (6.6, -.5, .35), (7.6, -.2, .08)], [(-6.2, 1.6, .1), (-5.0, 1.0, .5), (-3.6, .6, .35), (-2.8, .3, .1)], [(-17.0, .6, .1), (-15.0, 1.0, .55), (-13.0, .8, .6), (-11.4, .5, .1)]]
BIAS = float(os.environ.get('BIAS', -.16))
# food court: rain through the roof holes at (47,4) and (55,-5); the long pieces lie where the floor mirrors the menu boards (fc_mirror.py: y +3.5 at f900 to f1000, x 51 to 55 at f1060 to f1140)
FOOD = [[(45.0, -1.6, .15), (46.0, -1.45, .5), (47.3, -1.2, .7), (48.6, -1.0, .45), (49.4, -.9, .1)],
        [(44.4, 4.4, .15), (45.4, 4.0, .55), (46.8, 3.75, .85), (48.1, 3.5, .60), (49.2, 3.45, .50), (50.3, 3.6, .15)],
        [(50.9, -1.8, .10), (51.5, -2.5, .50), (52.7, -2.8, .65), (53.6, -2.1, .45), (54.7, -1.6, .42), (55.3, -1.5, .1)], [(52.7, -2.8, .5), (53.9, -3.9, .65), (55.0, -4.9, .90)], [(52.2, -.75, .08), (53.2, -.9, .32), (54.2, -1.2, .30)],
        [(43.4, 5.9, .10), (44.2, 5.5, .60), (45.3, 5.0, .85), (46.2, 4.4, .60)], [(45.3, 5.2, .6), (46.6, 6.2, .55), (47.6, 7.2, .2)],      # left of the palm: counter and hoods stand in it from f905 to f960
        [(56.0, 5.8, .3), (57.4, 5.2, .9), (58.8, 4.6, .4)], [(59.4, -7.0, .3), (60.6, -6.4, .8), (61.8, -5.9, .3)]]
# the second map, used from f630 on (no frame between f608 and f684 sees the hall floor): the hero wide. C and D keep ground.exr untouched
POOLS = [[(.9, -1.2, .35), (2.0, -1.5, 1.0), (3.4, -1.35, .55), (5.4, -1.0, 1.0), (6.6, -.8, .3)], [(5.2, -1.6, .4), (4.9, -3.8, 1.0), (4.2, -4.9, .3)], [(2.4, -2.2, .4), (4.4, -3.4, .4)], [(-14.3, -2.6, .3), (-13.2, -1.8, 1.0), (-11.6, -1.0, .9), (-10.4, -.5, .3)]]
BOOTH = [[(31.7, 3.6, .15), (32.6, 3.2, .55), (33.6, 3.2, .75), (34.6, 3.5, .45), (35.3, 3.9, .12)], [(36.0, 4.7, .15), (36.9, 5.0, .45), (37.9, 4.8, .2)]]
def edit_b(X, Y, F, n1, n2, n3, n4, fld):
    a, b, c = fld(.75, 0), fld(.30, 1), fld(.12, 2)
    k = sst(18.0, 20.5, X) * sst(29.45, 29.1, X) * sst(1.15, 1.7, np.abs(Y)) * sst(4.6, 3.9, np.abs(Y))                       # round the pink and the blue band: tongues and islands of damp stone, no straight rims
    F = F + k * (.50 * a + .20 * b + .07 * c - .02)
    t = fld(1.9, 3) * .75 + a * .25                                                                                             # damp stone lies across the straight rims of what is mirrored: soffit edges at y -2.05, -3.1, 2.2, 3.85
    for y0, x0_, w_ in ((-2.05, 21.0, .34), (-3.10, 23.4, .30), (2.20, 18.6, .36), (3.85, 22.0, .30)): F = F - 2.1 * np.exp(-(((Y - y0 - .16 * a - .07 * b) / (w_ * (1 + .45 * np.clip(b, -1, 1)))) ** 2)) * sst(-.25, .35, t * np.sign(y0) + .02) * sst(x0_ - .8, x0_ + .8, X) * sst(29.5, 29.2, X)
    for qx, qy, r_ in ((21.95, -3.42, .55), (24.62, 3.82, .55), (24.2, -2.55, .7), (25.6, 3.0, .7)): F = np.maximum(F, 1.1 - 1.3 * (np.hypot(X - qx, (Y - qy) * 1.3) / r_) ** 2 + .30 * a + .18 * b)     # record sign, wave sign and the lit panels stay whole
    k = sst(23.5, 25.0, X) * sst(29.45, 29.0, X) * sst(1.7, 1.2, np.abs(Y)); F = F + k * (.35 * a + .14 * b + .06 * c + .04)
    G_ = np.full(F.shape, -9.0)
    for q in POOLS: G_ = np.maximum(G_, chain(X, Y, q))
    F = np.where(X < 7.4, np.maximum(F, np.maximum(G_, -2.2) + .55 * a + .34 * b + .14 * c - .28), F)                          # the moon lies half on water, half on damp stone
    G_ = np.full(F.shape, -9.0)
    for q in BOOTH: G_ = np.maximum(G_, chain(X, Y, q))
    return np.where((X > 29.6) & (Y > 1.9), np.maximum(F, np.maximum(G_, -2.2) + .40 * a + .26 * b + .10 * c - .12), F)
if __name__ == "__main__":
    ONLY = os.environ.get("MAP", "ground food ground_b").split()
    if "ground" in ONLY: paint("ground", -21, 42, -9.5, 9.5, 4096, CH, 11, Z0, G)
    if "ground_b" in ONLY: paint("ground_b", -21, 42, -9.5, 9.5, 4096, CH, 11, Z0, G, edit=edit_b)
    if "food" in ONLY: paint("food", 41.5, 65.5, -12, 12, 2048, FOOD, 31, Z1, None, dampw=-.34, dampk=.42)
