"""ARMY parts in the rest pose (faces -Y, own left +X, metres). Every part goes into a PB (armour_kit.MB + colour + weights)."""
import sys, math; sys.path[:0] = ['core', 'work/ARMY', 'work/ARMY/py313']; import numpy as np, armour_kit as K
from armour_kit import nz, sst, wob
from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter, maximum_filter, distance_transform_edt
import samurai as SM
rng = np.random.default_rng; J = {k: (np.array(a), np.array(b)) for k, (a, b, p) in SM.J.items()}
B_ = np.load('work/ARMY/data/body.npz'); BV, BT, BW = B_['v'], B_['t'], B_['W']; BN = [str(b) for b in B_['bones']]; DOM = np.array(BN)[BW.argmax(1)]; HANDS = np.load('work/ARMY/data/hands.npz')
def sm(x): return x * x * (3 - 2 * x)
def fbm(p, seed, f, oct=3, stretch=None):
    """value noise -1..1 on (n,3) points"""
    p = np.asarray(p, float) * f + seed * 17.31; out = 0.; amp = 1.; tot = 0.
    for o in range(oct):
        i = np.floor(p).astype(np.int64); t = sm(p - i); v = 0.
        for c in range(8):
            d = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); q = i + d; h = (q[..., 0] * 73856093 ^ q[..., 1] * 19349663 ^ q[..., 2] * 83492791 ^ int(seed * 977 + o * 131)) & 0xffff; h = ((h * 40503) ^ (h >> 3)) & 0xffff
            v = v + (h / 32767.5 - 1) * np.prod(np.where(d == 1, t, 1 - t), -1)
        out = out + v * amp; tot += amp; amp *= .5; p = p * 2.03 + 5.2
    return out / tot
class PB(K.MB):
    """adds: pc colour per vertex, w = {bone: weights} per vertex"""
    def __init__(s): super().__init__(); s.c = []; s.bw = []; s.col = (.05, .05, .05); s.wf = 'chest'; s.grp = []; s.g = ''; s.strands = None
    def add(s, v, f, mat, uv=None, wear=0., rnd=0.):
        super().add(v, f, mat, uv, wear, rnd); V = s.v[-1]; k = len(V); s.c.append(np.broadcast_to(np.asarray(s.col, float), (k, 3)).copy()); s.grp.append(np.full(k, s.g == 'cloth'))
        s.bw.append(weights(V, s.wf))
def weights(V, w):
    if isinstance(w, str):
        W = np.zeros((len(V), len(BN))); W[:, BN.index(w)] = 1; return W
    if callable(w): return w(V)
    return near(V, w)          # list of bones
_T = {}
def near(V, bones, k=6):
    key = tuple(bones)
    if key not in _T: m = np.isin(DOM, bones); W = BW[m] * np.isin(BN, bones); _T[key] = (cKDTree(BV[m]), W / W.sum(1, keepdims=True))
    t, W = _T[key]; d, i = t.query(V, k); q = 1 / (d + .01) ** 2; q /= q.sum(1, keepdims=True); return (W[i] * q[..., None]).sum(1)
def torso(V):
    """soft pelvis -> spine -> chest"""
    z = V[:, 2]; W = np.zeros((len(V), len(BN))); a = sst(1.02, 1.10, z); b = sst(1.14, 1.26, z); W[:, BN.index('pelvis')] = 1 - a; W[:, BN.index('spine')] = a * (1 - b); W[:, BN.index('chest')] = a * b; return W
def skirt(f=.55):
    def g(V):
        W = np.zeros((len(V), len(BN))); t = sst(1.0, .74, V[:, 2]) * f; l = sst(-.07, .07, V[:, 0]); W[:, BN.index('thigh.L')] = t * l; W[:, BN.index('thigh.R')] = t * (1 - l); W[:, BN.index('pelvis')] = 1 - t; return W
    return g
# ------------------------------------------------ hull of the torso
ZZ = np.linspace(.70, 1.50, 41); TH = np.linspace(-np.pi, np.pi, 97)[:-1]
def _hull():
    m = np.isin(DOM, ['pelvis', 'spine', 'chest', 'clav.L', 'clav.R', 'thigh.L', 'thigh.R']) & (np.abs(BV[:, 0]) < .20); P = BV[m]; H = np.zeros((len(ZZ), len(TH)))
    for i, z in enumerate(ZZ):
        q = P[np.abs(P[:, 2] - z) < .02]; a = np.arctan2(q[:, 1], q[:, 0]); r = np.hypot(q[:, 0], q[:, 1]); b = ((a + np.pi) / (2 * np.pi) * len(TH)).astype(int) % len(TH); np.maximum.at(H[i], b, r); h = H[i]; k = h > 0; H[i] = np.interp(np.arange(len(TH)), np.nonzero(k)[0], h[k], period=len(TH))
    H = maximum_filter(H, (3, 9), mode=('nearest', 'wrap')); return gaussian_filter(H, (2, 4), mode=('nearest', 'wrap'))
HULL = _hull()
def hull(z, th):
    z, th = np.broadcast_arrays(z, th); i = np.clip((z - ZZ[0]) / (ZZ[1] - ZZ[0]), 0, len(ZZ) - 1.001); j = ((th + np.pi) / (2 * np.pi) * len(TH)) % len(TH); a, b = i.astype(int), j.astype(int) % len(TH); u, v = i - a, j - np.floor(j); b2 = (b + 1) % len(TH)
    return (HULL[a, b] * (1 - v) + HULL[a, b2] * v) * (1 - u) + (HULL[a + 1, b] * (1 - v) + HULL[a + 1, b2] * v) * u
def ring(z, th, r, cy=0.): return np.stack(np.broadcast_arrays(r * np.cos(th), cy + r * np.sin(th), z), -1)
def Rdo(z, th): s, c = np.sin(th), np.cos(th); e = 1 / np.sqrt((c / .192) ** 2 + (s / np.where(s < 0, .178, .150)) ** 2); return np.maximum(hull(z, th) + .020, e * (1 - .10 * sst(1.12, 1.02, z)))
def Rout(z, th, armour=True): return Rdo(z, th) + .004 if armour else hull(z, th) + .024          # what lies outside: straps, bundles, capes
# ------------------------------------------------ armour
def do(mb, m, c, seed, lames=5, ribs=False, q=0):
    r = rng(seed); n, mm = (150, 60) if q == 0 else (40, 14); th = np.linspace(-np.pi, np.pi, n); s = np.sin(th)
    top = np.interp(np.abs(np.cos(th)), [0, .55, .80, 1], [1, .93, .35, 0]); zt = np.where(s < 0, 1.235 + .125 * top, 1.24 + .175 * top); t = np.linspace(0, 1, mm); T, Z = np.meshgrid(th, t, indexing='ij'); Z = zt[:, None] + (1.02 - zt[:, None]) * Z
    R = Rdo(Z, T); h = (1.42 - 1.02) / lames; f = ((Z - 1.02) / h) % 1; R = R + (.0022 * (1 - f) + .0012 * np.exp(-((f - .04) / .05) ** 2)) * (1 if not ribs else .3)
    if ribs: a = (T / (2 * np.pi) * 26) % 1; R = R + .0018 * np.abs(np.sin(a * np.pi)) ** .5
    R = R + .0022 * fbm(ring(Z, T, R), seed, 9, 3) + .004 * sst(.025, 0, zt[:, None] - Z) * sst(0, .012, zt[:, None] - Z); P = ring(Z, T, R); P[-1] = P[0]; mb.col, mb.wf = c, torso; w = np.maximum(sst(.14, .0, f) * .6, np.maximum(sst(.012, 0, zt[:, None] - Z), sst(.01, 0, Z - 1.02))); w = np.maximum(w, .5 * (np.abs(fbm(P, seed + 3, 14, 2)) > .55))
    K.solid(mb, m['lacq'], P, .0028, wear=w, rnd=r.random(), closed=False, uv=np.stack([T * .18, Z], -1), back=False)
    if q == 0:      # rivets on the plate edges, hinge gap on the left
        for i in range(lames):
            z0 = 1.02 + h * (i + .22)
            for a in np.linspace(-np.pi, np.pi, 34)[:-1] + r.normal(0, .01, 33):
                if z0 < np.interp(a, th, zt) - .015: p = ring(z0, a, Rdo(z0, a) + .0035); dome(mb, m['lacq'], p, [math.cos(a), math.sin(a), 0], .0032, r.random())
    # shoulder straps
    for sx in (1, -1):
        a = np.linspace(0, 1, 26 if q == 0 else 7); mid = np.array([[sx * .10, .135, 1.40], [sx * .105, .105, 1.455], [sx * .108, .045, 1.485], [sx * .105, -.03, 1.475], [sx * .10, -.105, 1.42], [sx * .095, -.150, 1.345]]); C = K.smooth(mid, .01); C = C[np.linspace(0, len(C) - 1, len(a)).astype(int)]
        w = .024; P = np.stack([C + [w * k, 0, -.006 * k * k] for k in np.linspace(-1, 1, 7 if q == 0 else 3)], 1); mb.wf = ['chest', 'clav.L', 'clav.R', 'neck']; N = K._normals(P); flip = N[len(a) // 2, 1, 2] < 0; K.solid(mb, m['lacq'], P[::-1] if flip else P, .006, wear=.35 * np.ones(P.shape[:2]), rnd=r.random())
        if q == 0: mb.col = (.030, .020, .013); K.cord(mb, m['cord'], [C[-3] + [0, -.006, .01], C[-1] + [0, -.012, -.01], C[-1] + [0, -.012, -.04]], .0035, 2); mb.col = c
def dome(mb, mat, p, n, r, rnd=0., k=6):
    n = nz(np.asarray(n, float)); a = nz(np.cross(n, [.31, .17, .93])); b = np.cross(n, a); t = np.arange(k) / k * 2 * np.pi; rr = np.array([1., .72, .02])[:, None, None]; h = np.array([0, .55, .85])[:, None, None]
    P = p + (a * np.cos(t)[:, None] + b * np.sin(t)[:, None])[None] * r * rr + n * r * h; mb.grid(P, mat, None, .8, rnd, close=True)
def kusazuri(mb, m, c, seed, rows=4, panels=7, q=0, lace=(.02, .02, .03)):
    r = rng(seed)
    for p in range(panels):
        a0 = -np.pi / 2 + p / panels * 2 * np.pi; wd = 2 * np.pi / panels * .46; sw = r.normal(0, .012); prev = None
        if r.random() < .05: continue                 # one lost
        for i in range(rows - (r.random() < .08)):
            z1 = .995 - i * .062; z = np.linspace(z1, z1 - .066, 5); th = np.linspace(a0 - wd, a0 + wd, 9 if q == 0 else 4); T, Z = np.meshgrid(th, z, indexing='ij'); R = hull(np.maximum(Z, .80), T) + .036 + .050 * sst(1.0, .72, Z) + sw * (1 - Z) * 2 + i * .002 + (Z - z1) * -.05
            C = ring(Z, T, R); mb.col = np.array(c) * r.uniform(.8, 1.2); mb.wf = skirt(.5 if math.sin(a0) < .5 else .18)
            if q == 0:
                L = K.Lame(C, thick=.0024, pitch=None, seed=seed * 10 + p * 7 + i, res=.010, rows=8, dent=1.5); L.add(mb, m['lacq'], back=False); mb.col = lace
                if prev is not None:
                    for s in np.linspace(.10, .90, 6): K._hang(mb, m['cord'], prev, L, s * prev.L, s * L.L, prev.H * .55, .006, .0022, .004, step=.006, k=6, sm=1)
                prev = L
            else: K.solid(mb, m['lacq'], C[:, ::2], .003, wear=np.full(C[:, ::2].shape[:2], .25), rnd=r.random(), back=False)
        if q == 0:
            for s in np.linspace(-.8, .8, 5): a = a0 + wd * s; mb.col = lace; mb.wf = torso; K.tube(mb, m['cord'], [ring(1.03, a, Rdo(1.03, a) + .004), ring(1.01, a, hull(1.01, a) + .040), ring(.985, a, hull(.985, a) + .043)], .0028, k=5, step=.008)
# ------------------------------------------------ limbs
def frames(C):
    T = nz(np.gradient(C, axis=0)); up = np.array([0, -1., 0]); A = nz(np.cross(T, up)); return T, A, np.cross(A, T)
def tube_grid(C, R, n, seed, amp=.004, f=(26, 1.6), sq=1.):
    """closed tube, C (m,3), R (m,) ; cross wrinkles"""
    T, A, Bb = frames(C); a = np.linspace(0, 2 * np.pi, n + 1)[:-1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; S, Aa = np.meshgrid(s, a, indexing='ij'); q = np.stack([S * f[0], np.cos(Aa) * f[1], np.sin(Aa) * f[1]], -1); w = 1 - np.abs(fbm(q, seed, 1, 3)) * 2
    r = R[:, None] + amp * w * sst(0, .02, S) * sst(0, .02, s[-1] - S); P = C[:, None] + (A[:, None] * np.cos(Aa)[..., None] + Bb[:, None] * np.sin(Aa)[..., None] * sq) * r[..., None]; return P, np.stack([Aa * np.mean(R), S], -1)
def arm_line(s, n, a=0., b=1.):
    S_, E, W = J['upperarm.' + s][0], J['forearm.' + s][0], J['hand.' + s][0]; C = K.resample(K.smooth(np.array([J['clav.' + s][1] * .72 + J['clav.' + s][0] * .28 + [0, 0, -.012], S_, (S_ + E) / 2, E, (E + W) / 2, W]), .01), n=n); return C
def sleeves(mb, m, c, seed, fat=1., q=0):
    for i, s in enumerate("LR"):
        n = 74 if q == 0 else 16; C = arm_line(s, n); t = np.linspace(0, 1, n); R = np.interp(t, [0, .12, .30, .55, .75, 1], [.070, .080, .078, .068, .054, .037]) * fat; P, uv = tube_grid(C, R, 52 if q == 0 else 10, seed + i, .0065); mb.col = np.array(c); mb.g = 'cloth'; mb.wf = ['chest', 'clav.' + s, 'upperarm.' + s, 'forearm.' + s]; mb.grid(P[:, ::-1], m['cloth'], uv, 0., .3 + i * .1, close=True); mb.g = ''
def splints(mb, m, c, seed, q=0, leg=False, lace=(.03, .025, .02)):
    r = rng(seed + 9)
    for s in "LR":
        if leg: a, b = J['shin.' + s]; bone = 'shin.' + s; C0 = a + (b - a) * .14; C1 = a + (b - a) * .92; angs = np.linspace(-1.15, 1.15, 5); rad = (.064, .050); w = .0125; fr = np.array([0, -1., .0])
        else: a, b = J['forearm.' + s]; bone = 'forearm.' + s; C0 = a + (b - a) * .16; C1 = a + (b - a) * .93; angs = np.linspace(-1.0, 1.0, 4); rad = (.060, .0445); w = .0095; fr = np.array([1. if s == 'L' else -1., .25, .25])
        ax = nz(C1 - C0); f = nz(fr - ax * fr.dot(ax)); g = np.cross(ax, f); mb.wf = bone; t = np.linspace(0, 1, 9 if q == 0 else 3)
        for an in angs:
            if r.random() < .06: continue
            d = f * math.cos(an) + g * math.sin(an); e = np.cross(ax, d); C = C0 + (C1 - C0) * t[:, None] + d * (rad[0] + (rad[1] - rad[0]) * t + .004 * np.sin(np.pi * t))[:, None]; P = np.stack([C + e * w * k - d * .0012 * k * k * 2 for k in (np.linspace(-1, 1, 5) if q == 0 else (-1, 1))], 1); N = K._normals(P); P = P if (N[1, 0] * d).sum() > 0 else P[:, ::-1]
            mb.col = np.array(c) * r.uniform(.7, 1.3); K.solid(mb, m['lacq'], P, .0022, wear=np.full(P.shape[:2], .45), rnd=r.random(), back=False)
        if q == 0:
            for t0 in ((.2, .5, .85) if not leg else (.12, .55, .95)):        # cloth ties round the limb
                rr = rad[0] + (rad[1] - rad[0]) * t0 + .003; u = np.linspace(0, 2 * np.pi, 22); mb.col = lace; K.cord(mb, m['cord'], C0 + (C1 - C0) * t0 + (f * np.cos(u)[:, None] + g * np.sin(u)[:, None]) * rr + ax * .006 * np.sin(u * 2 + t0 * 9)[:, None], .0032, 2, step=.006, k=6)
def legs(mb, m, c, seed, q=0, c2=(.03, .028, .025)):
    for i, s in enumerate("LR"):
        sg = 1 if s == "L" else -1; H, Kn, A = J['thigh.' + s][0], J['shin.' + s][0], J['foot.' + s][0]; n = 72 if q == 0 else 14
        C = K.resample(K.smooth(np.array([H + [0, 0, .10], H + [sg * .008, 0, -.02], (H + Kn) / 2 + [sg * .004, 0, 0], Kn, Kn + (A - Kn) * .22, Kn + (A - Kn) * .34]), .01), n=n); t = np.linspace(0, 1, n); R = np.interp(t, [0, .2, .55, .82, .93, 1], [.102, .128, .128, .124, .108, .060]); P, uv = tube_grid(C, R, 60 if q == 0 else 10, seed + 5 + i, .015, (13, 1.5)); P[..., 0] = np.where(P[..., 0] * sg < .004, sg * .004 + (P[..., 0] - sg * .004) * .1, P[..., 0])
        mb.col = np.array(c); mb.g = 'cloth'; mb.wf = ['pelvis', 'thigh.' + s, 'shin.' + s]; mb.grid(P[:, ::-1], m['cloth'], uv, 0., .5 + i * .1, close=True); mb.g = ''
        # gaiter, wound cloth
        n = 40 if q == 0 else 6; C = Kn + (A - Kn) * np.linspace(.20, 1.02, n)[:, None]; R = np.interp(np.linspace(0, 1, n), [0, .15, .4, 1], [.064, .066, .060, .043]); R = R + (.0022 * (np.linspace(0, 7.5, n) % 1)); P, uv = tube_grid(C, R, 36 if q == 0 else 8, seed + 15 + i, .002, (30, 1)); mb.col = np.array(c2); mb.wf = 'shin.' + s; mb.grid(P[:, ::-1], m['cloth'], uv, 0., .8, close=True)
        # foot: sock = body foot blown up, straw sandal
        k = np.isin(DOM, ['foot.' + s, 'toe.' + s]) | ((DOM == 'shin.' + s) & (BV[:, 2] < .16)); f = BT[k[BT].all(1)]; u, inv = np.unique(f, return_inverse=True); V = BV[u]; ce = V.mean(0); V = V + nz(V - (ce * [1, 0, 0] + V * [0, 1, 0] + [0, 0, .04])) * .008; ff = inv.reshape(-1, 3)
        mb.col = (.05, .045, .04); mb.wf = ['foot.' + s, 'toe.' + s, 'shin.' + s]; mb.add(V, np.c_[ff, ff[:, 2]], m['cloth'], V[:, :2], 0., .9)
        fo = V[V[:, 2] < .05]; x0, y0, y1 = fo[:, 0].mean(), fo[:, 1].min() - .012, fo[:, 1].max() + .012; a = np.linspace(0, 2 * np.pi, 28 if q == 0 else 9); hw = .050; yy = np.linspace(y0, y1, 24 if q == 0 else 6)
        kk = np.linspace(-1, 1, 9 if q == 0 else 3); tt = (yy - y0) / (y1 - y0); ww = hw * np.clip(1 - np.abs(tt * 2 - 1) ** 3.2, .05, 1) ** .5; cx = np.interp(yy, np.sort(fo[:, 1])[[0, -1]], [fo[fo[:, 1].argmin(), 0], fo[fo[:, 1].argmax(), 0]]); P = np.stack([np.stack([cx + ww * v, yy, np.full(len(yy), .012) + .003 * np.abs(np.sin(yy * 260 + (v > 0) * 1.5))], -1) for v in kk], 1); mb.col = (.19, .145, .082); K.solid(mb, m['straw'], P[::-1], .018, rnd=.4 + i * .1)
        if q == 0:
            for y in (.35, .62, .85): yq = y0 + (y1 - y0) * y; xq = np.interp(yq, yy, cx); zt = .085 if y > .5 else .055; mb.col = (.17, .13, .075); K.cord(mb, m['straw'], [[xq - .05, yq, .012], [xq - .046, yq, zt * .7], [xq, yq + .01, zt + .012 + (.03 if y > .8 else 0)], [xq + .046, yq, zt * .7], [xq + .05, yq, .012]], .0045, 2, step=.007, k=6)
def jacket(mb, m, c, seed, q=0, lo=.70, loose=False, flare=.05):
    """torso cloth: upper body + short skirt"""
    n, mm = (110, 84) if q == 0 else (24, 14); th = np.linspace(-np.pi, np.pi, n + 1)[:-1]; z = np.linspace(1.47, lo, mm); Z, T = np.meshgrid(z, th, indexing='ij'); f = sst(1.05, .72, Z)
    fo = np.sin(T * 15 + 3 * fbm(np.stack([np.cos(T), np.sin(T), Z * 2], -1), seed, 1.5)) * .011 * f; R = hull(np.maximum(Z, .80), T) + .013 + flare * f + fo; R = R - .10 * sst(1.40, 1.47, Z) * (np.abs(np.cos(T)) * .7 + .25)
    wv = 1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 1.5, np.sin(T) * 1.5, Z * 16], -1), seed + 2, 1.)); R = R + .005 * wv * (1 - f)
    if loose: up = sst(1.06, 1.16, Z) * sst(1.44, 1.34, Z); R = R + up * (.018 + .014 * (1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 3.4, np.sin(T) * 3.4, Z * 5], -1), seed + 5, 1., 2))) + .010 * (1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 2, np.sin(T) * 2, Z * 13 + np.cos(T) * 4], -1), seed + 6, 1., 2)))) + .022 * np.exp(-((Z - 1.085) / .030) ** 2)
    P = ring(Z, T, R); mb.col = np.array(c); mb.g = 'cloth'
    def w(V): a = torso(V); b = skirt(.5)(V); k = sst(1.05, .98, V[:, 2])[:, None]; return a * (1 - k) + b * k
    mb.wf = w; mb.grid(P, m['cloth'], np.stack([T * .17, Z], -1), 0., .2, close=True); mb.g = ''
def sash(mb, m, c, seed, q=0):
    r = rng(seed); mb.wf = torso; mb.col = np.array(c)
    for i in range(3 if q == 0 else 1):
        z = 1.045 - i * .018 + r.normal(0, .003); th = np.linspace(-np.pi, np.pi, 70 if q == 0 else 12); R = Rdo(np.full(len(th), 1.03), th) + .006 + i * .001; C = ring(z + .008 * np.sin(th * 2 + i * 2), th, R); K.tube(mb, m['cloth'], C, .012 if q == 0 else .022, k=8 if q == 0 else 5, step=.012 if q == 0 else .1, wear=0)
# ------------------------------------------------ head
HC = np.array([0, -.025, 1.665])
def _headr():
    m = np.isin(DOM, ['head', 'neck']) & (BV[:, 2] > 1.44); P = BV[m] - [0, -.02, 0]; zz = np.linspace(1.44, BV[:, 2].max() - .006, 35); H = np.zeros((35, 72))
    for i, z in enumerate(zz):
        q = P[np.abs(P[:, 2] - z) < .008]; q = q if len(q) else P[P[:, 2] > P[:, 2].max() - .02]; a = np.arctan2(q[:, 1], q[:, 0]); b = ((a + np.pi) / (2 * np.pi) * 72).astype(int) % 72; np.maximum.at(H[i], b, np.hypot(q[:, 0], q[:, 1])); k = H[i] > 0; H[i] = np.interp(np.arange(72), np.nonzero(k)[0], H[i][k], period=72)
    return zz, gaussian_filter(H, (1, 1.5), mode=('nearest', 'wrap'))
HZ, HR = _headr()
def headr(z, th):
    i = np.clip((z - HZ[0]) / (HZ[1] - HZ[0]), 0, 33.999); j = ((th + np.pi) / (2 * np.pi) * 72) % 72; a, b = i.astype(int), j.astype(int) % 72; u, v = i - a, j - np.floor(j); b2 = (b + 1) % 72; return (HR[a, b] * (1 - v) + HR[a, b2] * v) * (1 - u) + (HR[a + 1, b] * (1 - v) + HR[a + 1, b2] * v) * u
def head(mb, m, c, seed, q=0, mask=True):
    """skin in the dark slit, cloth hood with an eye opening, thick scarf"""
    r = rng(seed); k = np.isin(DOM, ['head', 'neck']); f = BT[k[BT].all(1)]
    if q: f = f[::1]
    u, inv = np.unique(f, return_inverse=True); ff = inv.reshape(-1, 3); mb.col = (.17, .085, .050); mb.wf = ['head', 'neck']; mb.add(BV[u], np.c_[ff, ff[:, 2]], m['skin'], BV[u][:, :2], 0., .5)
    n, mm = (128, 74) if q == 0 else (20, 9); th = np.linspace(-np.pi, np.pi, n + 1)[:-1]; top = BV[:, 2].max(); z = np.linspace(top + .016, 1.45, mm); Z, T = np.meshgrid(z, th, indexing='ij'); R = headr(np.minimum(Z, top - .012), T) * np.where(Z > top - .015, np.sqrt(np.clip(1 - ((Z - top + .015) / .032) ** 2, .05, 1)), 1)
    k1, k2 = (5, 13) if q == 0 else (1, 3); R = maximum_filter(R, (k1, k2), mode=('nearest', 'wrap')); R = gaussian_filter(R, (k1 * .7, k2 * .55), mode=('nearest', 'wrap')) + .010; dr = np.interp(Z, [1.45, 1.50, 1.58, 1.64, 1.70], [.128, .108, .094, .090, 0.]) * (1 + .10 * np.sin(T) + .05 * np.sin(T * 3 + seed)); R = np.maximum(R, dr) + .4 * np.minimum(R, dr) * 0; fr = np.stack([np.cos(T) * 1.3, np.sin(T) * 1.5, Z * 16 + 1.1 * np.sin(T * 2 + seed)], -1); w1 = 1 - 2 * np.abs(fbm(fr, seed, 1.3, 3)); w2 = 1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 4, np.sin(T) * 4, Z * 5], -1), seed + 4, 1.3, 2)); lo_ = sst(1.72, 1.58, Z); R = R + .0055 * w1 * (.5 + lo_) + .006 * w2 * lo_
    fm = np.exp(-((Z - 1.600) / .030) ** 2) * sst(.35, .85, -np.sin(T)); R = R + .010 * fm + .0045 * fm * (1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 1.2, T * 0, Z * 60 + np.cos(T) * 3], -1), seed + 6, 1.2, 2)))      # mask cloth over nose and mouth
    P = ring(Z, T, R, -.02); i = np.arange(mm * n).reshape(mm, n); i = np.c_[i, i[:, :1]]; Q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1); ce = (P[:-1] + P[1:]) / 2; eh = .0165 * np.sqrt(np.clip(1 - (ce[..., 0] / .066) ** 2, 0, 1)); eye = (ce[..., 1] < -.05) & (np.abs(ce[..., 2] - 1.652 - .10 * ce[..., 0] * (seed % 3 - 1)) < eh); mb.col = np.array(c); mb.wf = ['head', 'neck', 'chest']; mb.add(P, Q[~eye], m['cloth'], np.stack([T * .1, Z], -1), 0., .7)
    # scarf: two or three loose turns
    mb.col = np.array(c) * r.uniform(.6, 1.5); mb.wf = ['neck', 'chest', 'clav.L', 'clav.R']
    for i in range(3 if q == 0 else 1):
        a = np.linspace(0, 2 * np.pi, 80 if q == 0 else 12)[:-1]; ra = .082 + .012 * i + .006 * np.sin(a * 2 + r.random() * 6); C = np.stack([ra * 1.02 * np.cos(a), -.018 + ra * 1.05 * np.sin(a), 1.525 - .020 * i + .012 * np.sin(a + r.random() * 6) - .018 * np.maximum(0, -np.sin(a))], 1); C2 = np.r_[C, C[:2]]; P, uv = tube_grid(C2, np.full(len(C2), .020 if q == 0 else .03), 18 if q == 0 else 6, seed + 30 + i, .005, (30, 1.2)); mb.grid(P[:, ::-1], m['cloth'], uv, 0., .75, close=True)
def hat(mb, m, kind, c, seed, tilt=(0, 0), q=0):
    """jingasa and friends. local z = height over the rim, placed on the head bone"""
    r = rng(seed); n, mm = (192, 46) if q == 0 else (18, 5); a = np.linspace(-np.pi, np.pi, n + 1); t = np.linspace(0, 1, mm) ** .9
    Rr, Hh = dict(cone=(.215, .115), bowl=(.205, .105), fuji=(.200, .150), wide=(.245, .098), straw=(.262, .125), helm=(.128, .128))[kind]; Rr *= r.uniform(.95, 1.06); Hh *= r.uniform(.92, 1.08)
    prof = dict(cone=lambda x: 1 - x, bowl=lambda x: np.sqrt(np.clip(1 - .93 * x ** 2.0, 0, 1)) * 1.0 - .26 * x, fuji=lambda x: (1 - x) ** 1.45, wide=lambda x: 1 - x ** 1.35, straw=lambda x: 1 - x ** 1.12, helm=lambda x: np.sqrt(np.clip(1 - .85 * x ** 2.2, 0, 1)))[kind]; A, T = np.meshgrid(a, t, indexing='ij'); T = np.maximum(T, .004); z = prof(T); z = (z - prof(np.array(1.))) / (prof(np.array(0.)) - prof(np.array(1.))) * Hh
    seg = dict(cone=8, bowl=0, fuji=6, wide=0, straw=0, helm=10)[kind]; rad = T * Rr; ph = r.random() * 6
    if seg: x = ((A + ph) / (2 * np.pi) * seg) % 1; fl = np.cos((x - .5) * 2 * np.pi / seg) / 1; rad = rad * (1 - .55 * (1 / np.cos(np.pi / seg) - 1) * (1 - (np.abs(x - .5) * 2) ** 2) * (T > .05)); z = z + .0022 * np.exp(-(np.minimum(x, 1 - x) * T * Rr * 2 * np.pi / seg / .005) ** 2) * (T > .06)
    X = np.stack([rad * np.cos(A), rad * np.sin(A) * (1.12 if kind == 'helm' else 1), z], -1); X[..., 2] += .004 * fbm(X, seed, 11, 2) * sst(0, .3, T) + .006 * np.sin(A + ph) * T ** 2 * r.uniform(-1, 1.6) + .004 * np.sin(2 * A + ph) * T ** 2
    for _ in range(r.integers(1, 5)): p = np.array([*(r.uniform(-.8, .8, 2) * Rr), 0]); d = np.hypot(X[..., 0] - p[0], X[..., 1] - p[1]); X[..., 2] -= r.uniform(.002, .008) * np.exp(-(d / r.uniform(.015, .035)) ** 2)      # dents
    ed = (1 - T) * Rr; X[..., 2] += .0030 * np.exp(-(ed / .004) ** 2) * (kind not in ('straw', 'helm')); wear = np.maximum(.75 * np.exp(-(ed / .006) ** 2), .35 * np.exp(-(T / .06) ** 2))
    if seg: wear = np.maximum(wear, .55 * np.exp(-(np.minimum(x, 1 - x) * T * Rr * 2 * np.pi / seg / .004) ** 2))
    wear = np.maximum(wear, .55 * sst(.25, .6, fbm(X, seed + 8, 18, 3)))
    M = SM.Matrix.Rotation(math.radians(tilt[0]), 3, 'X') @ SM.Matrix.Rotation(math.radians(tilt[1]), 3, 'Y'); M = np.array(M); base = np.array([0, -.022, dict(helm=1.700, straw=1.755, cone=1.752, bowl=1.750, fuji=1.742, wide=1.760)[kind]]); W = lambda Y: Y @ M.T + base
    mb.wf = 'head'; mb.col = np.array(c); mat = m['straw'] if kind == 'straw' else m['lacq']
    if kind == 'straw' and q == 0:      # woven: overlapping radial bundles, rings of stitching, ragged rim
        w = .0016 * np.abs(np.sin(A * 64)) ** .7 + .0016 * np.abs(np.sin(T * 40)); X[..., 2] += w * sst(.03, .1, T); K.solid(mb, mat, W(X), .004, rnd=r.random(), uv=np.stack([A * 3, T], -1))
        for a0 in np.linspace(0, 6.283, 230) + r.normal(0, .02, 230):
            l = r.uniform(.003, .017); d = np.array([math.cos(a0), math.sin(a0), 0]); p = d * Rr * .985 + [0, 0, .0]; e = nz(d + r.normal(0, .22, 3) + [0, 0, -.45]); K.tube(mb, mat, W(np.array([p, p + e * l * .5, p + e * l + [0, 0, -.003]])), .0009, k=3, step=.012, wear=0, rnd=r.random())
    else: K.solid(mb, mat, W(X), .0026, wear=wear, rnd=r.random(), uv=np.stack([A * .2, T * .2], -1))
    if q == 0 and kind != 'straw':
        if seg:
            for i in range(seg):
                for u in (.30, .52, .74, .92): an = (i / seg) * 2 * np.pi - ph; j = np.interp(an % (2 * np.pi), (a % (2 * np.pi))[np.argsort(a % (2 * np.pi))], np.argsort(a % (2 * np.pi))); p = X[int(j) % n, int(np.searchsorted(t, u))]; dome(mb, m['lacq'], W(p + [0, 0, .001]), M @ [0, 0, 1], .0034, r.random())
        p = W(np.array([0, 0, X[0, 0, 2]])); dome(mb, m['lacq'], p, M @ [0, 0, 1], .011, .3, 12)
    if kind == 'helm':       # neck guard of three plates
        for i in range(3):
            th = np.linspace(-.55, np.pi + .55, 40 if q == 0 else 9); zz = np.linspace(0, 1, 5); T2, Z2 = np.meshgrid(th, zz, indexing='ij'); R = .132 + .020 * i + .022 * Z2 + .004 * i; C = np.stack([R * np.cos(T2), R * np.sin(T2) * 1.08, -.004 - .034 * i - .036 * Z2], -1); C = W(C)
            if q == 0: K.Lame(C, thick=.0022, seed=seed + i, res=.01).add(mb, m['lacq'])
            else: K.solid(mb, m['lacq'], C, .003)
        a2 = np.linspace(-np.pi * .85, -np.pi * .15, 26 if q == 0 else 6); P = np.stack([W(np.stack([(.132 + d) * np.cos(a2), (.140 + d * 1.35) * np.sin(a2), np.full(len(a2), .004 - d * .30)], -1)) for d in (0, .016, .034)], 1); N = K._normals(P); K.solid(mb, m['lacq'], P if N[3, 1, 2] > 0 else P[::-1], .0024, wear=np.array([[0, .2, .8]] * len(a2)))
    return dict(top=float(W(X).reshape(-1, 3)[:, 2].max()), R=Rr)
def flap(mb, m, c, seed, q=0, Rr=.2, tilt=(0, 0), L=.20):
    """cloth hanging from the back half of the hat"""
    r = rng(seed); n, mm = (80, 26) if q == 0 else (12, 4); th = np.linspace(-.25, np.pi + .25, n); v = np.linspace(0, 1, mm); T, Vv = np.meshgrid(th, v, indexing='ij'); fold = np.sin(T * 13 + 2.5 * fbm(np.stack([T * 2, T * 0, Vv], -1), seed, 1)) * .012 * sst(0, .5, Vv) + .006 * fbm(np.stack([T * 5, Vv * 3, T * 0], -1), seed, 1)
    R = np.interp(Vv, [0, .25, 1], [Rr * .80, Rr * .74, .150]) + fold; ln = L * (1 + .10 * fbm(np.stack([T * 4, T * 0, T * 0], -1), seed + 2, 1.5)); P = np.stack([R * np.cos(T), -.022 + R * np.sin(T) * .96, 1.768 - Vv * ln - .012 * np.cos(T * 2)], -1); mb.col = np.array(c); mb.wf = lambda V: _hn(V); K.solid(mb, m['cloth'], P, .0022, rnd=r.random(), uv=np.stack([T * .2, Vv * L], -1))
def _hn(V):
    W = np.zeros((len(V), len(BN))); t = sst(1.74, 1.56, V[:, 2]) * .8; W[:, BN.index('head')] = 1 - t; W[:, BN.index('chest')] = t; return W
# ------------------------------------------------ gear
def on_back(z, th, d, armour=True): return ring(z, th, Rout(z, th, armour) + d)
def ricebag(mb, m, c, seed, q=0, side=1, arm=True):
    """long cloth tube with a knot between every meal, over one shoulder"""
    r = rng(seed); a = np.linspace(0, 2 * np.pi, 200 if q == 0 else 26); z = 1.23 + .215 * np.cos(a); x = .135 * side * np.cos(a); back = np.sin(a) > 0; th = np.arctan2(np.where(back, 1, -1) * np.sqrt(np.clip(1 - np.cos(a) ** 2 * .72, .05, 1)), x / .19); C = ring(z, th, Rout(np.clip(z, 1.03, 1.40), th, arm) + .028); C[:, 2] += .055 * sst(.75, 1, np.cos(a)); 
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; k = (s / .085) % 1; R = .014 + .019 * np.sin(np.pi * k) ** .55
    if q: R = np.full(len(a), .028)
    P, uv = tube_grid(C, R, 22 if q == 0 else 6, seed, .0022, (60, 2)); mb.col = np.array(c); mb.wf = torso; mb.grid(P[:, ::-1], m['cloth'], uv, 0., r.random(), close=True)
def roll(mb, m, c, seed, q=0, straw=True, arm=True, z=1.20, tilt=.12):
    """rolled mat / blanket tied across the back"""
    r = rng(seed); L = r.uniform(.40, .52); R = r.uniform(.055, .075); y = Rout(z, np.pi / 2, arm) + R * .96; n = 60 if q == 0 else 5; x = np.linspace(-L / 2, L / 2, n); ax = np.array([math.cos(tilt), 0, math.sin(tilt)]); C = np.array([0, y, z]) + x[:, None] * ax; rr = np.full(n, R)
    for p in (-.28, .26): rr = rr - .012 * np.exp(-((x / L - p) / .035) ** 2)
    a = np.linspace(0, 2 * np.pi, (90 if q == 0 else 8) + 1)[:-1]; e = np.cross(ax, [0, 1, 0]); mb.wf = 'chest'; mb.col = np.array(c); Aa, _ = np.meshgrid(a, x); bump = .0022 * np.abs(np.sin(Aa * 30)) if straw else .005 * fbm(np.stack([_ * 14, np.cos(Aa) * 1.5, np.sin(Aa) * 1.5], -1), seed, 1.3); rad = (rr[:, None] + bump * (q == 0)) * (1 + .06 * np.sin(2 * Aa + 1)); P = C[:, None] + (np.array([0, 1, 0]) * np.cos(Aa)[..., None] + e * np.sin(Aa)[..., None]) * rad[..., None]; mat = m['straw' if straw else 'cloth']; N = K._normals(P)[n // 2, 0]; mb.grid(P if N[1] < 0 else P[:, ::-1], mat, np.stack([Aa * R, _], -1), 0., r.random(), close=True)
    for s in (0, -1):          # spiral ends
        t = np.linspace(0, 1, 60 if q == 0 else 6); an = t * 2 * np.pi * (4.2 if q == 0 else 1); 
        if q == 0: K.tube(mb, mat, C[s] + ax * (.002 if s else -.002) + (np.array([0, 1, 0]) * np.cos(an)[:, None] + e * np.sin(an)[:, None]) * (R * .95 * t)[:, None], .0065, k=6, step=.008, wear=0)
        else: cap = np.r_[[C[s]], P[s]]; k = len(a); mb.add(cap, [(0, 1 + i, 1 + (i + 1) % k, 1 + (i + 1) % k) for i in range(k)], mat)
    if q == 0:
        for p in (-.28, .26):
            u = np.linspace(0, 2 * np.pi, 26); Cc = np.array([0, y, z]) + ax * p * L; mb.col = (.13, .10, .06); 
            for d in (-.006, .006): K.cord(mb, m['straw'], Cc + ax * d + (np.array([0, 1, 0]) * np.cos(u)[:, None] + e * np.sin(u)[:, None]) * (R - .006), .0042, 3, step=.005, k=8)
            sd = 1 if p > 0 else -1; K.cord(mb, m['straw'], [Cc + [0, -R, .01], ring(1.36, np.pi / 2 - sd * .55, Rout(1.36, np.pi / 2 - sd * .55, arm) + .008), np.array([sd * .108, .05, 1.500]), np.array([sd * .10, -.10, 1.435]), ring(1.30, -np.pi / 2 + sd * .55, Rout(1.30, -np.pi / 2 + sd * .55, arm) + .008), ring(1.10, -sd * .1 if sd > 0 else np.pi + .1, Rout(1.10, 0., arm) + .010)], .0050, 3, step=.007, k=8)
def sword(mb, m, c, seed, q=0, short=False):
    """scabbard through the sash at the left hip, edge up"""
    r = rng(seed); L = .42 if short else .70; p = np.array([.165, -.10, 1.055]); d = nz(np.array([.18, .86, -.36 + r.normal(0, .08)])); up = np.array([0, .2, 1.]); t = np.linspace(0, 1, 26 if q == 0 else 5); C = p + d * (t * L)[:, None] + up * (.035 * (t - .5) ** 2 * 4 - .035)[:, None] * -1
    T = nz(np.gradient(C, axis=0)); A = nz(np.cross(T, up)); Bb = np.cross(A, T); a = np.arange(14 if q == 0 else 5) / (14 if q == 0 else 5) * 2 * np.pi; mb.wf = lambda V: weights(V, 'pelvis') * .5 + weights(V, 'spine') * .5
    def el(C, A, Bb, w, h): P = C[:, None] + A[:, None] * (np.cos(a)[None, :, None] * w) + Bb[:, None] * (np.sin(a)[None, :, None] * h); return P
    mb.col = np.array(c); P = el(C, A, Bb, .0125, .021); mb.grid(np.concatenate([P[:, ::-1], np.repeat(C[-1:, None] + T[-1] * .006, len(a), 1)]), m['lacq'], None, .25, r.random(), close=True)
    hd = -nz(d + [0, 0, -.12]); hl = .16 if short else .245; tt = np.linspace(0, 1, 40 if q == 0 else 3); H = p + hd * (.012 + tt * hl)[:, None]; T = nz(np.gradient(H, axis=0)); A = nz(np.cross(T, up)); Bb = np.cross(A, T); P = el(H, A, Bb, .0125 + 0 * tt.mean(), .0175); 
    if q == 0: P = H[:, None] + (P - H[:, None]) * (1 + .10 * np.sin(tt * 2 * np.pi * 8)[:, None, None] * np.sign(np.cos(a))[None, :, None])
    mb.col = np.array([.022, .020, .024]); mb.grid(np.concatenate([P, np.repeat(H[-1:, None] + T[-1] * .004, len(a), 1)]), m['cloth'], None, 0., .2, close=True)
    k = 24 if q == 0 else 8; b = np.arange(k) / k * 2 * np.pi; pr = [(.012, .003), (.034, .003), (.036, 0), (.034, -.003), (.012, -.003)]; mb.col = (.05, .042, .036); mb.grid(np.stack([p + hd * (.006 + h) + (A[0] * np.cos(b)[:, None] + Bb[0] * np.sin(b)[:, None]) * rr for rr, h in pr])[:, ::-1], m['iron'], None, .5, .5, close=True)
def gourd(mb, m, seed, q=0, sx=-1):
    r = rng(seed); t = np.linspace(0, 1, 30 if q == 0 else 6); R = np.interp(t, [0, .06, .18, .32, .45, .70, .92, 1], [.006, .010, .030, .036, .022, .052, .046, .004]); R = gaussian_filter(R, 1.2 if q == 0 else 0); a = np.arange(20 if q == 0 else 6) / (20 if q == 0 else 6) * 2 * np.pi; p = np.array([sx * .195, .10, 1.0]); P = p + np.stack([R[:, None] * np.cos(a), R[:, None] * np.sin(a), np.repeat(-t[:, None] * .19, len(a), 1)], -1); mb.col = (.20, .105, .045); mb.wf = 'pelvis'; mb.grid(P, m['wood'], None, .2, r.random(), close=True)
def quiver(mb, m, c, seed, q=0):
    r = rng(seed); p = np.array([-.10, .20, 1.02]); ax = nz(np.array([-.28, .10, 1.])); mb.wf = torso; mb.col = np.array(c); k = 24 if q == 0 else 6; a = np.arange(k) / k * 2 * np.pi; u = nz(np.cross(ax, [0, 1, 0])); v = np.cross(ax, u); P = np.stack([p + ax * h + (u * np.cos(a)[:, None] * .062 + v * np.sin(a)[:, None] * .04) for h in (0, .02, .12, .25, .36)]); mb.grid(P[:, ::-1], m['leather'], None, .4, .3, close=True)
    for i in range(14 if q == 0 else 5):
        b = r.random() * 6.28; o = p + ax * .05 + (u * math.cos(b) * .042 + v * math.sin(b) * .025) * math.sqrt(r.random()); e = nz(ax + r.normal(0, .035, 3)); L = r.uniform(.72, .80); mb.col = (.16, .11, .06); K.tube(mb, m['wood'], [o, o + e * L], .0042, k=5, step=.4, wear=0)
        mb.col = [(.16, .14, .12), (.045, .035, .028), (.10, .075, .05)][i % 3]
        for j in range(3): w = nz(np.cross(e, r.normal(0, 1, 3))); s = np.linspace(0, 1, 6); F = np.stack([o + e * (L - .03 - .13 * s)[:, None] + w * .004, o + e * (L - .035 - .135 * s)[:, None] + w * (.004 + .013 * np.interp(s, [0, .15, .9, 1], [.4, 1, .9, .3]))[:, None]], 1); mb.grid(F, m['cloth'], None, 0., r.random())
def mino(mb, m, c, seed, q=0, arm=True, lo=.92):
    """straw rain cape: layers of loose straw from the shoulders"""
    r = rng(seed); wf = lambda V: _cape(V)
    def surf(z, th):        # outer surface over shoulders and armour
        w = np.interp(z, [.85, 1.10, 1.32, 1.42, 1.50], [.255, .262, .272, .205, .085]); d = np.interp(z, [.85, 1.10, 1.32, 1.42, 1.50], [.215, .200, .185, .150, .085]); return 1 / np.sqrt((np.cos(th) / w) ** 2 + (np.sin(th) / np.where(np.sin(th) < 0, d, d * 1.02)) ** 2)
    if q:
        th = np.linspace(-1.05, np.pi + 1.05, 18); z = np.linspace(1.50, lo - .03, 7); T, Z = np.meshgrid(th, z, indexing='ij'); mb.wf = wf; mb.col = np.array(c); R = surf(Z, T) + .012 + .014 * r.random(T.shape); K.solid(mb, m['straw'], ring(Z, T, R), .012, rnd=r.random(), uv=np.stack([T, Z], -1)); return
    N = 5200; layer = r.integers(0, 5, N); z0 = np.array([1.505, 1.43, 1.34, 1.24, 1.14])[layer] + r.normal(0, .012, N); th = r.uniform(-1.05, np.pi + 1.05, N); th = np.round(th * 34) / 34 * .55 + th * .45 + 0; ln = r.uniform(.30, .46, N) * np.where(layer == 0, 1.1, 1); seg = 7; s = np.linspace(0, 1, seg)
    kl = 8.5; lk = np.round(th * kl + layer * .5 + r.normal(0, .22, N)).astype(int); lid = (lk - lk.min()) * 5 + layer; LR = rng(seed + 9).random((lid.max() + 1, 5)); lr = LR[lid]; ctr = (lk - layer * .5) / kl      # wet locks: neighbours stick together towards the tip, every lock its own length, lean and tone
    ln = ln * (.72 + .55 * lr[:, 0]); z = z0[:, None] - ln[:, None] * s; z = np.maximum(z, lo - .14 + .10 * lr[:, 1:2] + .05 * r.random((N, 1))); T = th[:, None] + (ctr - th)[:, None] * (.50 + .4 * lr[:, 2:3]) * s ** 1.3 + (r.normal(0, .035, (N, 1)) + (lr[:, 3:4] - .5) * .22) * s ** 1.5 + .016 * np.sin(s * 5 + r.random((N, 1)) * 6); stray = r.random((N, 1)) < .07; T += stray * r.normal(0, .22, (N, 1)) * s ** 1.5
    lift = (.004 + .0075 * (4 - layer)[:, None] * .6 + (.010 + .034 * lr[:, 4:5]) * s ** 1.6 + .008 * r.random((N, 1))) + stray * .06 * s ** 2
    C = ring(z, T, surf(z, T) + lift); D = nz(np.gradient(C, axis=1)); out = nz(np.stack([np.cos(T), np.sin(T), 0 * T], -1)); side = nz(np.cross(D, out)); w = (r.uniform(.0011, .0026, (N, 1)) * np.interp(s, [0, .1, .8, 1], [.6, 1, .9, .25]))[..., None]; up = out * .0009
    P = np.stack([C - side * w, C + up, C + side * w], 2); V = P.reshape(-1, 3); i = np.arange(N * seg * 3).reshape(N, seg, 3); F = np.stack([i[:, :-1, :-1], i[:, 1:, :-1], i[:, 1:, 1:], i[:, :-1, 1:]], -1).reshape(-1, 4); mb.wf = wf; n0 = len(mb.c); mb.col = (1, 1, 1); rr = np.repeat(r.random(N), seg * 3); mb.strands = (sum(len(x) for x in mb.v), N, seg, w); mb.add(V, F, m['straw'], np.stack([np.tile(np.array([0, .5, 1]), N * seg), np.repeat((s[None] * ln[:, None]).ravel(), 3)], -1), 0., rr)
    mb.c[-1] = np.array(c) * (r.uniform(.45, 1.25, (N, 1)) * (.62 + .75 * lr[:, 3:4]) * np.where(r.random((N, 1)) < .08, 1.6, 1)).repeat(seg * 3, 0) * (np.interp(s, [0, .5, 1], [1.10, .85, .42])[None] * np.interp(z, [.9, 1.45], [.55, 1.1]))[:, :, None].repeat(3, 2).reshape(-1, 1)
    a = np.linspace(-.8, np.pi + .8, 50); mb.col = np.array(c) * .8
    for k, z1 in enumerate((1.500, 1.485)): K.cord(mb, m['straw'], ring(np.full(50, z1), a, surf(z1, a) + .012), .006, 3, step=.006, k=8)
    # dark inside so the strands have a floor
    th = np.linspace(-1.0, np.pi + 1.0, 60); z = np.linspace(1.50, lo + .04, 16); T, Z = np.meshgrid(th, z, indexing='ij'); mb.col = np.array(c) * .25; K.solid(mb, m['straw'], ring(Z, T, surf(Z, T) - .004), .004, rnd=.1, uv=np.stack([T, Z], -1))
def _cape(V):
    b = torso(V); t = sst(.12, .27, np.abs(V[:, 0])) * sst(1.02, 1.34, V[:, 2]) * .42; W = b * (1 - t)[:, None]; W[:, BN.index('upperarm.L')] += t * (V[:, 0] > 0); W[:, BN.index('upperarm.R')] += t * (V[:, 0] <= 0); return W
def hands(mb, m, c, q=0):
    """gloved fists in the katana frame; placed by the solver, not by skinning"""
    out = {}
    for s in "RL": out[s] = (HANDS[s + 'v'], HANDS[s + 't'])
    return out
