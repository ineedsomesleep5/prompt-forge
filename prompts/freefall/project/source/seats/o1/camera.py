"""FREEFALL camera (seat O1). One 30 s take, a pure function of the (fractional) frame.

  python seats/o1/camera.py        -> checks, review/o1/camera.png, seats/o1/camera.npz, layout/lane.json, layout/hero.json (no Blender)
  build(scene, collection)         -> bakes the camera with keys at f-0.25, f, f+0.25 (exact motion blur)

Position: cylinder around the axis of the chandelier (r, azimuth) for the whole film. Height is keyed in the falling frame of the
chandelier until it has left it (about 341), and above the stage from there on.
Look: at points (c = in the chandelier frame, w = on the stage), mixed as two angles, "nose up/down" and "nose left/right", with the
house (+Y) always at the top of the picture when we look down. So the picture never spins and down stays down.
"""
import sys, json, math
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "common"))
import freefall_common as fc

SUB = 4                                              # samples per frame
FG = np.arange(0, (fc.FRAMES + 2) * SUB + 1) / SUB
Z = np.array([0.0, 0.0, 1.0])
HERO = np.array([0.0, -0.98, 2.80])                  # middle of the hero crystal while it hangs, chandelier frame
BALL = np.array([0.0, 0.0, 0.11])
END_CAM = np.array([0.60, -7.60, 0.045])
END_HERO = np.array([0.585, -7.365, 0.017])          # middle of the hero crystal where it stops, on the boards

# frame, r, azimuth in degrees (-90 = stage side, 0 = +X, 90 = house), height in the chandelier frame
PATH_C = [
    (1,   1.350,  -90.6, 2.785), (15,  1.315, -90.0, 2.785), (28,  1.225, -87.6, 2.790), (36, 1.07, -84.8, 2.775), (43, 0.76, -83.5, 2.800),
    (49,  0.44,   -84.5, 3.17), (55,  0.325,  -87.0, 3.80), (62,  0.375, -89.0, 4.47), (70, 0.350, -90.5, 4.80), (82, 0.320, -91.0, 4.90), (97, 0.290, -91.0, 4.925),
    (112, 0.37,   -91.0, 4.99), (134, 0.47,  -90.0, 5.06), (154, 0.50,  -84.0, 4.93), (171, 0.68,  -72.0, 4.45), (178, 0.82, -76.0, 4.02), (184, 0.86, -78.0, 3.74),
    (191, 0.86, -78.0, 3.59), (200, 0.85, -77.5, 3.53), (215, 0.83, -77.5, 3.46), (228, 0.78, -80.0, 3.37), (234, 0.68, -83.5, 3.08), (239, 0.67, -83.0, 2.72), (244, 0.82, -78.5, 2.28), (249, 0.90, -75.0, 1.86), (254, 0.90, -74.0, 1.52), (260, 0.89, -73.5, 1.30),
    (270, 0.88, -72.5, 1.13), (284, 0.76, -72.5, 0.96), (298, 0.62, -77.0, 0.80), (311, 0.48, -87.0, 0.62), (323, 0.350, -95.0, 0.44), (341, 0.34, -90.0, 0.075), (355, .58, -90.5, -.40)]
# the same from here on with the height above the stage
PATH_W = [
    (341, None, None, None), (355, None, None, None),
    (370, 1.85, -91.5, 3.15), (385, 3.02, -93.0, 1.80), (400, 3.38, -94.0, 0.98), (415, 2.98, -95.0, 0.54), (431, 1.98, -95.5, 0.33), (443, 1.40, -95.7, 0.285), (447, 1.36, -95.7, 0.285),
    (451, 1.48, -96.0, 0.285), (459, 2.18, -97.0, 0.28), (470, 3.12, -99.3, 0.30), (490, 4.30, -105.5, 0.48), (512, 5.35, -112.5, 0.90), (528, 6.10, -115.5, 1.18), (538, 6.32, -115.2, 1.29), (548, 6.12, -111.0, 1.28), (566, 5.25, -100.0, 1.12),
    (585, 3.95,  -84.0, 0.82), (599, 3.05, -71.0, 0.54), (609, 2.80, -65.5, 0.43), (617, 3.25, -66.0, 0.40), (628, 4.95, -73.0, 0.36), (638, 6.55, -80.3, 0.28), (648, 7.40, -84.3, 0.12), (658, 7.585, -85.45, 0.040), (690, 7.555, -85.46, 0.031), (720, 7.530, -85.46, 0.030)]
# frame, frame of reference, point, where it sits in the picture (-0.5..0.5 of width, height), lens
LOOK = [
    (1,   "c", HERO + [0, 0, .004],      -.100, .015, 80), (19, "c", HERO + [0, 0, .004], -.095, .015, 80), (30, "c", HERO + [0, 0, .006], -.20, .02, 68),
    (38,  "c", (.045, .3, 2.88),         .0,   .0,  50), (45,  "c", (.0, .0, 3.24),     .0,   .0,  34), (52,  "c", (0, 0, 4.12), .0, .0, 26), (58.5, "c", (0, 0, 4.76), .0, .0, 25), (64, "c", (0, 0, 4.82), .0, .0, 30), (72, "c", (0, 0, 4.838), .0, .0, 42), (97, "c", (0, 0, 4.842), .0, .0, 52),
    (112, "c", (0, .0, 4.66),            .0,   .0,  34), (132, "c", (0, -.03, 3.6),      .0,   .0,  22), (152, "c", (0, -.08, 1.6), .0, .0, 18),
    (171, "c", (0, .02, 3.00),           .0,   .0,  19), (188, "c", (1.6, -.42, 3.10), .0, .0, 22), (203, "c", (2.2, .10, 3.38), .0, .0, 26), (220, "c", (2.2, .10, 3.40), .0, .0, 27),
    (232, "w", (10.0, 2.6, 14.9),        .0,   .0,  28), (248, "w", (10.0, 2.6, 11.4), .0, .0, 28),
    (266, "c", (.05, .08, .90),          .0,   .0,  22), (282, "c", (.02, .06, .72), .0, .0, 20), (298, "c", (.01, .02, .52), .0, .0, 20), (311, "c", BALL + [0, 0, .16], .0, .02, 20), (326, "c", BALL, .0, .0, 21),
    (344, "c", BALL,                     .0,   .0,  21), (357, "c", (0, 0, .6),          .0,   .0,  18), (370, "c", (0, -.10, 1.75), .0, .0, 16.5), (385, "c", (0, -.15, 2.05), .0, .0, 16), (400, "c", (0, -.1, 2.0), .0, .0, 16.5),
    (417, "c", (0, 0, 2.1),              .0,   .0,  17.5), (433, "w", (0, 0, .22),      .0,   .0,  30), (443, "w", (0, 0, .11), .0, .0, 38), (450, "w", (0, 0, .10), .0, .0, 39),
    (460, "w", (0, 0, .24),              .0,   .0,  32), (473, "w", (0, 0, .62), .0, .0, 26), (505, "w", (0, 0, 1.30),        .0,   .0,  22.5), (541, "w", (.1, 0, 1.75), .0, .0, 22), (568, "w", (.15, 0, 1.70), -.03, .0, 21), (590, "w", (.2, 0, 1.75), -.02, .0, 20), (608, "w", (.25, 0, 1.95), .0, .0, 20),
    (619, "w", (0.25, 0, 1.45),          .0,   .0,  20), (634, "w", (0.55, 0, .80),      .0,   .0,  24), (648, "w", (1.0, 0, .50), .0, .0, 32), (660, "h", (0, 0, 0), .15, -.09, 38), (672, "h", (0, 0, 0), .08, -.10, 40), (686, "h", (0, 0, 0), -.06, -.075, 45), (720, "h", (0, 0, 0), -.07, -.065, 47)]
# frame, reference, point that is sharp, f-number
FOCUS = [
    (1, "c", HERO + [0, -.008, 0], 8.0), (33, "c", HERO + [0, -.008, 0], 8.0), (38.5, "c", (0, -.05, 2.9), 5.6), (51, "c", (0, -.05, 3.8), 4.0), (61, "c", (0, -.012, 4.80), 4.0), (72, "c", (0, -.010, 4.84), 5.0), (99, "c", (0, -.010, 4.842), 5.0), (128, "c", (0, 0, 3.6), 5.6), (154, "c", (0, 0, 2.6), 6.3), (171, "p", "touch_a", 4.0), (184, "p", "touch_a", 3.5), (200, "p", "touch_a", 2.8), (226, "p", "touch_a", 2.8),
    (232, "p", "float_breath", 3.5), (254, "p", "float_breath", 4.0), (264, "c", (.1, -.1, .95), 4.5), (290, "c", (.02, -.1, .6), 5.0), (312, "c", (0, -.1, .2), 4.5), (324, "c", BALL, 3.2), (342, "c", (0, -.09, .11), 3.2), (356, "c", (0, 0, .2), 4.0),
    (374, "c", (0, 0, 1.0), 6.0), (404, "c", (0, 0, .9), 6.0), (420, "c", (0, 0, .5), 5.0), (433, "w", (0, 0, .2), 3.5), (447, "w", (0, -.09, .09), 2.8), (462, "w", (0, -.3, .3), 3.5), (490, "w", (0, -1.0, 1.0), 6.0),
    (541, "w", (0, -1.2, 1.4), 2.2), (556, "w", (-1.4, -3.2, 1.3), 1.8), (572, "w", (-.4, -2.7, 1.2), 1.6), (590, "w", (0.4, -1.5, 1.2), 1.8), (606, "w", (.3, -.6, 1.6), 2.2), (618, "w", (.3, -.8, 1.4), 3.2), (632, "w", (0.4, -.8, .8), 4.5), (642, "w", (.8, -1.0, .6), 5.6),
    (653, "h", (0, -.01, 0), 7.0), (672, "h", (0, -.01, 0), 8.0), (686, "h", (0, -.010, 0), 9.5), (720, "h", (0, -.010, 0), 10.0)]


# ------------------------------------------------------------------ small maths (from NEON and TENANT)
def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def smooth(x, sigma):
    """gaussian along axis 0, flat ends; sigma in frames"""
    sg = sigma * SUB
    if sg <= 0: return x
    x = np.asarray(x, float); n = int(4 * sg) + 1
    w = np.exp(-0.5 * (np.arange(-n, n + 1) / sg) ** 2); w /= w.sum()
    one = x.ndim == 1; a = x[:, None] if one else x
    e = np.vstack([np.repeat(a[:1], n, 0), a, np.repeat(a[-1:], n, 0)])
    out = np.stack([np.convolve(e[:, i], w, "valid") for i in range(a.shape[1])], 1)
    return out[:, 0] if one else out


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def pchip(xk, yk, x):
    """monotone cubic through the keys, flat outside; yk may be (n,) or (n,k)"""
    xk, yk = np.asarray(xk, float), np.asarray(yk, float)
    if yk.ndim == 2:
        return np.stack([pchip(xk, yk[:, i], x) for i in range(yk.shape[1])], 1)
    h, d = np.diff(xk), np.diff(yk) / np.diff(xk)
    m = np.zeros(len(xk)); m[0], m[-1] = 0, 0
    for i in range(1, len(xk) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    x = np.clip(x, xk[0], xk[-1])
    i = np.clip(np.searchsorted(xk, x, "right") - 1, 0, len(h) - 1)
    t = (x - xk[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * yk[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * yk[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def wander(x, seed, rate):
    """smooth noise in about -1..1, sines that never line up; rate = cycles per unit of x"""
    r = np.random.default_rng(seed)
    return sum(np.sin(2 * math.pi * rate * (0.6 + 0.47 * k) * x + r.uniform(0, 6.28)) / (1 + 0.6 * k) for k in range(4)) / 1.9


def quat(M):
    """rotation matrices (n,3,3) -> quaternions wxyz, sign continuous"""
    out = np.zeros((len(M), 4))
    for n, m in enumerate(M):
        t = np.trace(m)
        if t > 0:
            s = math.sqrt(t + 1) * 2; q = [s / 4, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
        else:
            i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3
            s = math.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-12)) * 2; q = [0, 0, 0, 0]
            q[0] = (m[k, j] - m[j, k]) / s; q[i + 1] = s / 4; q[j + 1] = (m[j, i] + m[i, j]) / s; q[k + 1] = (m[k, i] + m[i, k]) / s
        out[n] = q
        if n and np.dot(out[n], out[n - 1]) < 0: out[n] = -out[n]
    return out / np.linalg.norm(out, axis=1)[:, None]


def key(idblock, path, values, frames):
    """fast linear keys, one curve per column (Blender 5 layered actions)"""
    values = np.asarray(values, float)
    if values.ndim == 1: values = values[:, None]
    owner, attr = (idblock, path) if "." not in path else (getattr(idblock, path.split(".")[0]), path.split(".")[1])
    if hasattr(getattr(owner, attr), "__len__"): setattr(owner, attr, [float(x) for x in values[0]])
    else: setattr(owner, attr, float(values[0, 0]))
    idblock.keyframe_insert(data_path=path, frame=float(frames[0]))
    act = idblock.animation_data.action
    try: curves = act.fcurves
    except AttributeError: curves = [c for l in act.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
    for c in curves:
        if c.data_path != path: continue
        n = len(frames); c.keyframe_points.add(n - len(c.keyframe_points))
        co = np.empty(2 * n); co[0::2] = frames; co[1::2] = values[:, c.array_index if values.shape[1] > 1 else 0]
        c.keyframe_points.foreach_set("co", co)
        c.keyframe_points.foreach_set("interpolation", np.full(n, 1, dtype=np.int32))   # LINEAR
        c.update()


# ------------------------------------------------------------------ the take
def body(FGs):
    """tilt and turn of the falling chandelier, from O2 when it exists: layout/body.npz with t, R (n,3,3), p (n,3): world = R @ c + p"""
    p = np.stack([0 * FGs, 0 * FGs, fc.fall_z(FGs)], 1); R = np.repeat(np.eye(3)[None], len(FGs), 0)
    f = ROOT / "layout" / "body.npz"
    if f.exists():
        d = np.load(f); t = np.clip(fc.phys(FGs), d["t"][0], fc.T_HIT)
        R = np.stack([np.interp(t, d["t"], d["R"].reshape(-1, 9)[:, i]) for i in range(9)], 1).reshape(-1, 3, 3)
        u, _, v = np.linalg.svd(R); R = u @ v; p = np.stack([np.interp(t, d["t"], d["p"][:, i]) for i in range(3)], 1)
    return R, p


def solve():
    f = FG; t = f / fc.FPS
    R, p = body(f); toW = lambda c: np.einsum("nij,nj->ni", R, np.broadcast_to(np.asarray(c, float), (len(f), 3))) + p
    hp = hero_track(f); calmed = smooth(hp, 4.0); w = step(676, 690, f); calmed[:, 2] = (END_HERO[2] + .35 * (calmed[:, 2] - END_HERO[2])) * (1 - w) + hp[:, 2] * w      # what the look follows: no bouncing
    where = lambda k, c, look: toW(c) if k == "c" else (calmed if look else hp) + np.asarray(c, float) if k == "h" else piece_track(f, c) if k == "p" else c[1] * piece_track(f, c[0]) + (1 - c[1]) * toW(c[2]) if k == "m" else np.broadcast_to(np.asarray(c, float), (len(f), 3))
    kc = PATH_C; kw = [k for k in PATH_W if k[1] is not None]; allk = kc + kw
    fr = np.array([k[0] for k in allk], float)
    tight = step(2, 30, f) * 0 + 1
    def sm(x):                                       # heavier smoothing where the move is big, lighter around the ball and the hit
        a, b = smooth(x, 7.0), smooth(x, 4.0); w = np.clip(step(300, 318, f) - step(372, 390, f) + step(430, 445, f) - step(476, 492, f) + step(622, 636, f), 0, 1)
        w = w if np.ndim(x) == 1 else w[:, None]; return a * (1 - w) + b * w
    r = sm(pchip(fr, [k[1] for k in allk], f)); az = np.radians(sm(pchip(fr, [k[2] for k in allk], f)))
    fz = fc.fall_z(f)
    zc = sm(pchip([k[0] for k in kc] + [372], [k[3] for k in kc] + [-1.45], f))
    wk = [(k[0], k[3]) for k in kw]; f0 = np.arange(300, 356, 5.0)       # the stage curve starts on the falling path itself
    zc0 = pchip([k[0] for k in kc] + [372], [k[3] for k in kc] + [-1.45], f0)
    zw = sm(pchip(np.r_[f0, [k[0] for k in wk]], np.r_[zc0 + fc.fall_z(f0), [k[1] for k in wk]], f))
    out = step(326, 354, f)
    C = np.stack([r * np.cos(az), r * np.sin(az), zc], 1); PC = toW(C)
    PW = np.stack([r * np.cos(az), r * np.sin(az), zw], 1)
    P = PC * (1 - out)[:, None] + PW * out[:, None]
    # organic drift: a heavy rig that breathes
    kf = np.array([k[0] for k in FOCUS], float)
    pts = np.stack([where(k[1], k[2], False) for k in FOCUS])
    far = np.exp(smooth(pchip(kf, [math.log(max(np.linalg.norm(pts[i][int(k[0] * SUB)] - P[int(k[0] * SUB)]), .02)) for i, k in enumerate(FOCUS)], f), 6))
    calm = 1 - .55 * (1 - step(30, 60, f)) - .75 * step(640, 690, f)
    P = P + np.stack([wander(t, 11, .17), .6 * wander(t, 12, .15), .8 * wander(t, 13, .19)], 1) * (np.minimum(far, 3.0) * .009 * calm)[:, None]
    # where to look
    lf = np.array([k[0] for k in LOOK], float); lens = np.exp(smooth(pchip(lf, np.log([k[5] for k in LOOK]), f), 6))
    A = []
    for k in LOOK:
        q = where(k[1], k[2], True) - P
        up = np.arctan2(q[:, 2], q[:, 1]); side = np.arctan2(q[:, 0], np.hypot(q[:, 1], q[:, 2]))
        A.append(np.stack([up - np.arctan(k[4] * 20.25 / lens), side - np.arctan(k[3] * 36 / lens)], 1))
    A = np.stack(A, 1); w = np.stack([pchip(lf, np.eye(len(LOOK))[i], f) for i in range(len(LOOK))], 1); w = np.clip(w, 0, 1); w /= w.sum(1, keepdims=True)
    ang = sm(np.einsum("nk,nkj->nj", w, A)); up, side = ang[:, 0], ang[:, 1]
    up = up + np.radians(.22) * wander(t, 21, .16) * calm; side = side + np.radians(.22) * wander(t, 22, .14) * calm
    fwd = np.stack([np.sin(side), np.cos(side) * np.cos(up), np.cos(side) * np.sin(up)], 1)
    top = np.stack([0 * up, -np.sin(up), np.cos(up)], 1)                 # the top of the picture, before levelling
    right = unit(np.cross(fwd, top)); top = np.cross(right, fwd)
    # level horizon where we stand on something, free in the fall
    lev = np.clip(1 - step(98, 125, f) + step(398, 440, f), 0, 1)
    zr = np.einsum("ni,i->n", right, Z); zt = np.einsum("ni,i->n", top, Z); tilt = np.arctan2(-zr, zt) * lev
    # bank into the curves
    vel = np.gradient(P, 1 / SUB, axis=0); vel[:, 2] += 0; lat = np.einsum("ni,ni->n", vel, right)
    air = step(120, 160, f) - step(318, 345, f); run = step(455, 490, f) - step(596, 625, f)
    bank = smooth(np.clip(lat, -.09, .09), 9) * (air * 150 + run * 30)                                        # degrees
    roll = tilt - np.radians(bank + .3 * wander(t, 23, .12) * calm)
    # small shudder: the fast breath, the hit
    sh = .10 * np.exp(-.5 * ((f - 242) / 8) ** 2) + .16 * np.exp(-np.maximum(f - 447, 0) / 7) * (f >= 447) * np.clip((f - 447) / 1.5, 0, 1)
    jit = [np.radians(sh) * sum(np.sin(2 * np.pi * q * t + s * 1.7 + j) for j, q in enumerate((5.3, 7.9, 9.7))) / 2 for s in range(2)]
    c, s = np.cos(roll)[:, None], np.sin(roll)[:, None]; right, top = right * c - top * s, top * c + right * s
    fwd = unit(fwd + right * jit[0][:, None] + top * jit[1][:, None]); right = unit(np.cross(fwd, top)); top = np.cross(right, fwd)
    M = np.stack([right, top, -fwd], -1)
    dist = np.stack([np.log(np.maximum(np.einsum("ni,ni->n", pts[i] - P, fwd), .03)) for i in range(len(FOCUS))], 1)
    w = np.stack([pchip(kf, np.eye(len(FOCUS))[i], f) for i in range(len(FOCUS))], 1); w = np.clip(w, 0, 1); w /= w.sum(1, keepdims=True)
    focus = np.exp(smooth(np.sum(w * dist, 1), 2.0)); stop = np.exp(smooth(pchip(kf, np.log([k[3] for k in FOCUS]), f), 5))
    Cc = np.einsum("nji,nj->ni", R, P - p)
    return dict(P=P, M=M, q=quat(M), lens=lens, focus=focus, fstop=stop, C=Cc, up=np.degrees(up), side=np.degrees(side), roll=np.degrees(roll), r=r, az=np.degrees(az))


def hero_track(f):
    """the flying hero crystal, from O2's cache through hero_path.py; rest position if there is no file"""
    p = ROOT / "layout" / "hero_path.npz"
    if not p.exists(): return np.broadcast_to(END_HERO, (len(f), 3)).copy()
    d = np.load(p); return np.stack([np.interp(f, d["frame"], d["pos"][:, i]) for i in range(3)], 1)


SHUTTER = [(1, .5), (150, .5), (166, .18), (188, .18), (196, .4), (226, .4), (232, .38), (238, .24), (256, .24), (264, .3), (272, .35), (326, .35), (342, .4), (360, .4), (446, .45), (456, .3), (530, .3), (608, .3), (618, .35), (645, .35), (660, .5), (720, .5)]
def shutter(f):
    """share of a frame the shutter is open: crisp like a high-speed camera in the slow dive, long gold streaks in the breath of real time"""
    k = np.array(SHUTTER, float); return round(float(np.exp(np.interp(f, k[:, 0], np.log(k[:, 1])))), 3)


def piece_track(f, tag):
    """one hanging piece the focus follows in the dive (hero_path.py: PIECES)"""
    d = np.load(ROOT / "layout" / "hero_path.npz"); i = [str(x) for x in d["piece_names"]].index(tag); return np.stack([np.interp(f, d["piece_frame"], d["piece_pos"][i, :, k]) for k in range(3)], 1)


def locked(s):
    """place, direction and lens up to frame 440 are fixed for good (approved 08:33) in camera_locked.npz; only focus, f-number and shutter may still change there. 441 to 447 goes over into the live path"""
    p = HERE / "camera_locked.npz"
    if not p.exists(): return s
    d = np.load(p); w = step(440, 447, FG)[:, None]; P = d["P"] * (1 - w) + s["P"] * w; M = d["M"] * (1 - w[:, :, None]) + s["M"] * w[:, :, None]; a, _, b = np.linalg.svd(M); M = a @ b
    R, p0 = body(FG); return dict(s, P=P, M=M, q=quat(M), lens=np.exp(np.log(d["lens"]) * (1 - w[:, 0]) + np.log(s["lens"]) * w[:, 0]), C=np.einsum("nji,nj->ni", R, P - p0))


_SOL = None
def sol():
    global _SOL
    if _SOL is None: _SOL = locked(solve())
    return _SOL


def at(frame):
    """position, rotation matrix (right, up, -forward), lens, focus, f-number at a fractional frame"""
    s = sol(); x = np.clip(frame, 0, fc.FRAMES + 2) * SUB; i = int(min(math.floor(x), len(FG) - 2)); u = x - i
    m = lambda k: s[k][i] * (1 - u) + s[k][i + 1] * u
    M = m("M"); a, _, b = np.linalg.svd(M); return m("P"), a @ b, float(m("lens")), float(m("focus")), float(m("fstop"))


def project(frame, pts):
    """screen position (x right, y up, -0.5..0.5) and distance along the view"""
    P, M, L, _, _ = at(frame); d = (np.atleast_2d(np.asarray(pts, float)) - P) @ M; z = -d[:, 2]; zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
    return np.stack([d[:, 0] / zz * L / 36, d[:, 1] / zz * L / 20.25, z], 1)


def build(scene, collection):
    import bpy
    s = sol(); cam = bpy.data.cameras.new("o1_cam"); ob = bpy.data.objects.new("o1_cam", cam)
    collection.objects.link(ob); scene.camera = ob
    cam.sensor_width = 36; cam.clip_start = 0.004; cam.clip_end = 200
    cam.dof.use_dof = True; cam.dof.aperture_blades = 0; cam.dof.aperture_ratio = 1.04; cam.dof.aperture_rotation = .2
    ob.rotation_mode = "QUATERNION"
    fr = np.arange(1, fc.FRAMES + 1); idx = np.sort(np.r_[fr * SUB - 1, fr * SUB, fr * SUB + 1])
    key(ob, "location", s["P"][idx], FG[idx]); key(ob, "rotation_quaternion", s["q"][idx], FG[idx])
    for path, name in (("lens", "lens"), ("dof.focus_distance", "focus"), ("dof.aperture_fstop", "fstop")): key(cam, path, s[name][idx][:, None], FG[idx])
    return ob


# ------------------------------------------------------------------ checks
def report(plot=True):
    s = sol(); i1 = np.arange(1, 721) * SUB; fps = fc.FPS; P, M, C = s["P"], s["M"], s["C"]
    fw = -M[i1][:, :, 2]; v = np.gradient(P[i1], axis=0) * fps; vc = np.gradient(C[i1], axis=0) * fps
    sp, spc = np.linalg.norm(v, axis=1), np.linalg.norm(vc, axis=1); acc = np.linalg.norm(np.gradient(v, axis=0) * fps, axis=1); accc = np.linalg.norm(np.gradient(vc, axis=0) * fps, axis=1)
    turn = np.r_[0, np.degrees(np.arccos(np.clip((fw[1:] * fw[:-1]).sum(1), -1, 1)))] * fps; dturn = np.abs(np.gradient(turn)) * fps
    fr = np.arange(1, 721)
    print(f"speed on the stage max {sp.max():.2f} m/s at {fr[sp.argmax()]} | inside the chandelier max {spc[:345].max():.2f} m/s at {fr[spc[:345].argmax()]}")
    print(f"turn max {turn.max():.0f} deg/s at {fr[turn.argmax()]} | change of turn max {dturn.max():.0f} deg/s2 at {fr[dturn.argmax()]} | roll {s['roll'][i1].min():.1f} .. {s['roll'][i1].max():.1f}")
    for f in (1, 24, 40, 50, 60, 72, 85, 97, 120, 140, 157, 175, 190, 210, 229, 243, 257, 275, 292, 308, 323, 332, 341, 350, 360, 372, 385, 400, 415, 430, 447, 460, 472, 490, 515, 540, 575, 608, 625, 640, 650, 685, 720):
        i = f * SUB; q = fc.fall_z(f) + BALL[2]; b = project(f, [[0, 0, q]])[0]
        print(f"f{f:4d} world {np.round(P[i], 3)} chand {np.round(C[i], 3)} r {np.hypot(*C[i][:2]):.2f} up {s['up'][i]:6.1f} side {s['side'][i]:6.1f} roll {s['roll'][i]:5.1f} lens {s['lens'][i]:4.1f} focus {s['focus'][i]:.3f} f/{s['fstop'][i]:.1f} | v {spc[f-1] if f < 345 else sp[f-1]:.2f} turn {turn[f-1]:3.0f} | ball {b[0]:+.2f} {b[1]:+.2f} d {b[2]:.2f}")
    np.savez(HERE / "camera.npz", frame=FG, pos=P, rot=M, quat=s["q"], lens=s["lens"], focus=s["focus"], fstop=s["fstop"], chand=C)
    if plot:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(6, 1, figsize=(16, 17), sharex=True); sc = (fr - 1) / fps
        ax[0].plot(sc, sp, label="speed on the stage m/s"); ax[0].plot(sc[:350], spc[:350], label="speed inside the chandelier m/s"); ax[1].plot(sc, np.minimum(acc, 25), label="acceleration stage m/s2"); ax[1].plot(sc[:350], accc[:350], label="acceleration inside")
        ax[2].plot(sc, turn, label="turn deg/s"); ax[2].plot(sc, dturn / 10, label="change of turn /10"); ax[3].plot(sc, s["up"][i1], label="nose up"); ax[3].plot(sc, s["side"][i1], label="nose right"); ax[3].plot(sc, s["roll"][i1], label="roll")
        ax[4].plot(sc, s["lens"][i1], label="lens"); ax[4].plot(sc, s["fstop"][i1] * 5, label="f x5"); ax[4].plot(sc, 10 * np.log10(s["focus"][i1]) + 20, label="focus dB+20"); ax[5].plot(sc, C[i1][:, 2].clip(-3, 6), label="height in chandelier"); ax[5].plot(sc, P[i1][:, 2], label="height on stage"); ax[5].plot(sc, np.hypot(*P[i1][:, :2].T), label="r")
        for a in ax:
            a.legend(loc="upper right"); a.grid(alpha=.3)
            for x in (63, 97, 229, 257, 341, 385, 447, 540, 608, 650): a.axvline((x - 1) / fps, color="k", lw=.5)
        plt.tight_layout(); plt.savefig(ROOT / "review/o1/camera.png", dpi=60)


def export():
    s = sol(); L = []; fr = []
    for f in range(1, 721):
        i = f * SUB; m = np.eye(4); m[:3, :3] = s["M"][i]; m[:3, 3] = s["P"][i]
        fr.append(dict(frame=f, t=float(fc.phys(f)), matrix=[[round(float(x), 6) for x in row] for row in m], lens=round(float(s["lens"][i]), 4), focus=round(float(s["focus"][i]), 5), fstop=round(float(s["fstop"][i]), 4)))
    (ROOT / "layout/camera.json").write_text(json.dumps(dict(about="camera-to-world, columns right, up, -forward, position. focus = metres along the view, fstop for a 36 mm sensor: lens opening radius = lens / (2 * fstop) mm", sensor_width=36, frames=fr)))
    for f in range(1, 361, 2):
        c = s["C"][f * SUB]; L.append(dict(frame=f, p=[round(float(x), 4) for x in c], radius=.16 if f > 60 else .10, strands_free=(.05 if f <= 97 else 0.0)))
    (ROOT / "layout/glide.json").write_text(json.dumps(dict(about="camera path after the hit, world: frame, position, where it looks (unit vector), lens", radius_free=.10, frames=[dict(frame=f, p=[round(float(x), 4) for x in s["P"][f * SUB]], look=[round(float(-x), 4) for x in s["M"][f * SUB][:, 2]], lens=round(float(s["lens"][f * SUB]), 2)) for f in range(447, 721)])))
    e = s["P"][720 * SUB]; h = END_HERO
    (ROOT / "layout/lane.json").write_text(json.dumps(dict(
        about="Free tunnel for the camera, chandelier frame. No METAL within `radius` of any point (0.10 before frame 60, under ring C; 0.16 after). Before the snap (frame 97) also no strand or crystal within `strands_free` (0.05), because nothing drifts yet. The lane between two points is a straight line.",
        radius=.16, points=[l["p"] for l in L], samples=L), indent=0))
    (ROOT / "layout/hero.json").write_text(json.dumps(dict(
        about="Hero crystal. hang = its middle while hanging, chandelier frame, long axis vertical, flat face towards -Y, chip visible from -Y. rest = its middle where it stops for good (world, on the boards), stops at frame 685, in front of the lens from 650 on. The camera looks from cam_rest towards rest.",
        hang=[float(x) for x in HERO], rest=[float(x) for x in h], cam_first=[round(float(x), 4) for x in s["C"][SUB]], cam_rest=[round(float(x), 4) for x in e]), indent=1))


if __name__ == "__main__":
    report(); export()
