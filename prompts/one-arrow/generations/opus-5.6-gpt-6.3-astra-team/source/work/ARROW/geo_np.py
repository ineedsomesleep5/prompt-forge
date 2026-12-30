"""made from geo.py: numpy only, x = +s"""
import numpy as np, math, sys
sys.path.insert(0, 'core'); import arrow as A
def pc(K, x):
    """monotone cubic through the keys"""
    K = np.array(K, float); X, Y = K[:, 0], K[:, 1]; h = np.diff(X); d = np.diff(Y) / h; m = np.zeros(len(X)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(X) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    x = np.clip(np.asarray(x, float), X[0], X[-1]); i = np.clip(np.searchsorted(X, x, 'right') - 1, 0, len(h) - 1); t = (x - X[i]) / h[i]
    return Y[i] * (1 + 2 * t) * (1 - t) ** 2 + m[i] * h[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + m[i + 1] * h[i] * t * t * (t - 1)
def noise1(x, seed, scale, octv=3):
    r = np.random.default_rng(seed); y = np.zeros_like(x, float); a = 1.
    for o in range(octv):
        g = r.normal(size=4096); q = x / scale * 2 ** o + 100 * o + 7; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); y += a * (g[i % 4096] * (1 - t) + g[(i + 1) % 4096] * t); a *= .5
    return y * .6
class Cap:
    def __init__(s): s.p = []
    def add(s, v, q, mat, uv=None, sharp=None, **at): s.p.append([np.asarray(v, float), np.asarray(q, int), mat, uv, {k: np.asarray(x, float) for k, x in at.items()}])
    def grid(s, P, mat, wrap=False, uv=None, flip=False, cap=False, **at):
        nu, nv = P.shape[:2]; i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing='ij'); j2 = (j + 1) % nv
        q = np.stack([i * nv + j, i * nv + j2, (i + 1) * nv + j2, (i + 1) * nv + j], -1).reshape(-1, 4); q = q[:, ::-1] if flip else q
        s.add(P.reshape(-1, 3), q, mat, None if uv is None else uv.reshape(-1, 2), **{k: np.broadcast_to(np.asarray(x, float), (nu, nv)).reshape(-1) for k, x in at.items()})
# ---------------------------------------------------------------- shaft
NODES = (.285, .53, .775)
def shaft_r(s, R=A.R):
    r = R * (1 + .02 * np.sin(s * 5 + 1) + .006 * noise1(s, 3, .05, 2))
    for k, n in enumerate(NODES):
        d = s - n; r = r + 3.4e-4 * np.exp(-(d / .0011) ** 2) + 2.2e-4 * np.exp(-((d + .0032) / .0016) ** 2) - 2.0e-4 * np.exp(-((d - .0022) / .0013) ** 2) + 1.2e-4 * np.exp(-(d / .012) ** 2)
    return r
def shaft_c(s, seed=4):
    """hand-straightened: tiny kinks at the nodes"""
    y = noise1(s, seed, .22, 2) * 5e-4; z = noise1(s, seed + 1, .25, 2) * 5e-4; k = np.clip((s - .12) / .1, 0, 1) * np.clip((1 - s) / .1, 0, 1); return y * k, z * k
def shaft(ac, s0=.092, s1=.988, mat=1, seed=4, na=56):
    s = np.unique(np.concatenate([np.linspace(s0, s1, 760)] + [np.linspace(n - .012, n + .012, 70) for n in NODES])); a = np.linspace(0, 2 * np.pi, na, endpoint=False)
    r = shaft_r(s)[:, None] * (1 + .006 * np.sin(3 * a + 1) + .004 * np.sin(7 * a))
    seg = np.searchsorted(NODES, s); g = np.zeros((len(s), na))
    for k in range(4):                           # shallow channel above every node, alternating sides
        top = NODES[k] if k < 3 else 1.0; m = seg == k; w = np.clip(1 - (top - s) / .13, 0, 1); da = (a - (k % 2) * np.pi - .4 + np.pi) % (2 * np.pi) - np.pi; g += m[:, None] * (w[:, None] * np.exp(-(da / .42) ** 2))
    r = r - 4.2e-4 * g; cy, cz = shaft_c(s, seed)
    P = np.stack([np.broadcast_to(-s[:, None], r.shape), cy[:, None] + r * np.cos(a), cz[:, None] + r * np.sin(a)], -1)
    nd = np.min([np.abs(s - n) for n in NODES], 0)
    ac.grid(P, mat, wrap=True, flip=True, uv=np.stack([np.broadcast_to(s[:, None], r.shape), np.broadcast_to(a[None] / (2 * np.pi), r.shape)], -1), sd=s[:, None], node=np.exp(-(nd / .006) ** 2)[:, None], burn=np.exp(-(nd / .035) ** 2)[:, None])
def wrap(ac, s0, s1, r0, pitch=.00042, mat=2, seed=0, r1=None, na=40):
    """silk thread wound tight, under lacquer; r0 = outside radius"""
    n = max(2, int((s1 - s0) / pitch * 6)); s = np.linspace(s0, s1, n); a = np.linspace(0, 2 * np.pi, na, endpoint=False); r1 = r1 or r0; rb = r0 + (r1 - r0) * (s - s0) / (s1 - s0)
    turn = s[:, None] / pitch - a / (2 * np.pi); k = np.floor(turn); fr = turn - k; rg = np.random.default_rng(seed + 11).normal(size=4096)[(k.astype(int) + 50) % 4096]
    e = np.minimum(s - s0, s1 - s) / .0012; rb = rb - 4e-4 * np.clip(1 - e, 0, 1) ** 2
    r = rb[:, None] + pitch * (.42 * np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)) - .3) + rg * 1.7e-5; cy, cz = shaft_c(s)
    P = np.stack([-s[:, None] + 0 * r + rg * 1.5e-5, cy[:, None] + r * np.cos(a), cz[:, None] + r * np.sin(a)], -1)
    ac.grid(P, mat, wrap=True, flip=True, uv=np.stack([np.broadcast_to(s[:, None] / pitch, r.shape), np.broadcast_to(a[None] / (2 * np.pi), r.shape)], -1), sd=s[:, None], ridge=np.sqrt(np.clip(1 - (2 * fr - 1) ** 2, 0, 1)), turn=np.abs(rg) / 3)
def nock(ac, mat=3, slot=.0032, depth=.0065):
    """horn nock with a real slot: two cheeks, each a closed half shell"""
    s0, s1 = .980, 1.0; ns = 70; s = np.linspace(0, 1, ns); R0 = pc([(0, 4.35), (.12, 4.75), (.3, 4.6), (.62, 4.9), (.85, 5.0), (.95, 4.7), (1, 3.9)], s) * 1e-3; dp = depth / (s1 - s0)
    nv = 40; a = np.linspace(0, 2 * np.pi, nv * 2, endpoint=False); rad = np.broadcast_to(R0[:, None], (ns, nv * 2)); P = np.stack([-(s0 + s[:, None] * (s1 - s0)) + 0 * rad, rad * np.cos(a), rad * np.sin(a)], -1)
    for sg in (1, -1):
        th = np.linspace(-1, 1, nv); hs = slot / 2 * np.clip((s - (1 - dp)) / (dp * .22), 0, 1) ** .5
        an = np.arcsin(np.clip(hs / R0, 0, 1)); ang = (np.pi / 2) + th[None, :] * (np.pi / 2 - an[:, None]); q = np.stack([-(s0 + s[:, None] * (s1 - s0)) + 0 * ang, R0[:, None] * np.cos(ang), sg * R0[:, None] * np.sin(ang)], -1)
        ac.grid(q, mat, flip=sg > 0, sd=1., uv=np.stack([s[:, None] * .02 + 0 * ang, ang * .0045], -1))
        # inside wall of the slot
        k = s >= 1 - dp; w = np.linspace(-1, 1, 14); yy = np.sqrt(np.maximum(R0[k] ** 2 - hs[k] ** 2, 0)); q = np.stack([-(s0 + s[k][:, None] * (s1 - s0)) + 0 * w, yy[:, None] * w, sg * hs[k][:, None] + 0 * w], -1); ac.grid(q, mat, flip=sg < 0, sd=1.)
        # end cap
        e = R0[-1]; r_ = np.linspace(0, 1, 8); z = hs[-1] + (e * np.sin(ang[-1]) - hs[-1])[None] * r_[:, None]; q = np.stack([0 * z - s1 - .0004 * (1 - (2 * r_[:, None] - 1) ** 2), np.broadcast_to(e * np.cos(ang[-1]), z.shape), sg * z], -1); ac.grid(q, mat, flip=sg < 0, sd=1.)
# ---------------------------------------------------------------- feathers
def feather(ac, ang, s0=.838, s1=.964, hmax=.0150, mat=4, seed=0, fray=1., pitch=.00036, qmat=5, twist=.10):
    """one split vane: quill strip + single barbs, ribbon each, sweeping back and up"""
    r = np.random.default_rng(seed); n = int((s1 - s0) / pitch); u = np.linspace(0, 1, n); s = s0 + u * (s1 - s0)
    H = pc([(0, .0), (.03, 3.2), (.12, 7.6), (.35, 11.8), (.7, 14.2), (.93, 15.), (1, 13.6)], u) / 15 * hmax
    lean = np.radians(np.interp(u, [0, 1], [24, 40]))        # barb angle from the quill
    # natural splits: groups of barbs that hold together
    cut = np.sort(r.choice(np.arange(8, n - 4), int(11 * fray), replace=False)); g = np.searchsorted(cut, np.arange(n)); ng = g.max() + 1
    dl = r.normal(0, .05 * fray, ng)[g]; dside = r.normal(0, .045 * fray, ng)[g]; dH = 1 - np.abs(r.normal(0, .05 * fray, ng))[g] - np.abs(r.normal(0, .018, n)) - .25 * (r.random(n) < .02 * fray) * r.random(n)
    gc = np.array([np.mean(np.where(g == k)[0]) for k in range(ng)]); pinch = (gc[g] - np.arange(n)) * pitch * .16            # groups close up at the tips
    m = 13; t = np.linspace(0, 1, m); Lb = H * dH / np.sin(lean); V = []; F = []; at = dict(fu=[], ft=[], fr=[]); UV = []
    a1 = lean + dl; cx = np.zeros((n, m)); cy = np.zeros((n, m))
    for k in range(1, m): th = a1 * (1 - .30 * t[k]); d = Lb / (m - 1); cx[:, k] = cx[:, k - 1] + np.cos(th) * d; cy[:, k] = cy[:, k - 1] + np.sin(th) * d
    cx += pinch[:, None] * t ** 1.5; side = (dside[:, None] + r.normal(0, .012, n)[:, None]) * cy * t + .0011 * np.sin(t * np.pi / 2) * (cy / hmax) ** 1.2 * (1 + .3 * np.sin(u * 7 + seed))[:, None]
    wd = pitch * (.62 - .30 * t ** 3); wd = np.broadcast_to(wd, (n, m)); base = shaft_r(s) + .0006
    sx = -(s[:, None] + cx); yy = base[:, None] + cy; tw = twist * (u - .5)[:, None] * .5
    # ribbon with a small roof shape (barbs overlap like shingles)
    P = np.stack([np.stack([sx + wd, yy, side - 3e-5], -1), np.stack([sx - wd, yy, side + 5e-5], -1)], 2)       # n,m,2,3
    q = P.reshape(-1, 3); aa = ang + np.repeat(tw * np.ones((n, m)), 2).reshape(-1); y = q[:, 1] * np.cos(aa) - q[:, 2] * np.sin(aa); z = q[:, 1] * np.sin(aa) + q[:, 2] * np.cos(aa); cyy, czz = shaft_c(np.repeat(s, 2 * m)); v = np.stack([q[:, 0], y + cyy, z + czz], -1)
    idx = np.arange(n * m * 2).reshape(n, m, 2); f = np.stack([idx[:, :-1, 0], idx[:, 1:, 0], idx[:, 1:, 1], idx[:, :-1, 1]], -1).reshape(-1, 4)
    rep = lambda x: np.repeat(np.broadcast_to(x, (n, m)).reshape(-1), 2)
    ac.add(v, f, mat, np.stack([rep(u[:, None] + cx / (s1 - s0)), np.tile([0., 1.], n * m)], -1), fu=rep(u[:, None] + cx / (s1 - s0)), ft=rep(cy / hmax), fr=rep(r.random(n)[:, None]), sd=rep(s[:, None] + cx), tipt=rep(t[None]))
    # quill
    qs = np.linspace(s0 - .006, s1 + .002, 160); qa = np.linspace(0, 2 * np.pi, 10, endpoint=False); h_ = np.interp(qs, [s0 - .006, s0, s1 - .02, s1], [.05, .55, 1., .9]); b_ = shaft_r(qs) + .00025
    tw2 = twist * ((qs - s0) / (s1 - s0) - .5) * .5; yy = b_[:, None] + .00075 * h_[:, None] * np.cos(qa); zz = .00062 * h_[:, None] * np.sin(qa); aa = ang + tw2[:, None]; cyy, czz = shaft_c(qs)
    ac.grid(np.stack([-qs[:, None] + 0 * yy, yy * np.cos(aa) - zz * np.sin(aa) + cyy[:, None], yy * np.sin(aa) + zz * np.cos(aa) + czz[:, None]], -1), qmat, wrap=True, flip=True, sd=qs[:, None], uv=np.stack([qs[:, None] + 0 * yy, qa[None] / 6.28 + 0 * yy], -1))

def feather_np(ang, seed):
    ac = Cap(); feather(ac, ang, seed=seed, hmax=.0185, fray=.9, pitch=.00050); out = []
    (v, q, m, uv, at), (v2, q2, m2, uv2, at2) = ac.p; n = len(v) // 26; b = np.repeat(np.arange(n), 26); root = np.repeat(-v.reshape(n, 26, 3)[:, :2, 0].mean(1), 26)
    out.append((v * (-1, 1, 1), q[:, ::-1], 0, dict(fu=at['fu'], ft=at['ft'], fr=at['fr'], tipt=at['tipt'], sroot=root, barb=b))); r2 = np.repeat(-v2.reshape(160, 10, 3)[:, :, 0].mean(1), 10); out.append((v2 * (-1, 1, 1), q2[:, ::-1], 1, dict(sroot=r2, barb=np.zeros(len(v2), int)))); return out
def nock_np():
    ac = Cap(); nock(ac); V = []; F = []; S = []; o = 0
    for v, q, *_ in ac.p: V.append(v * (-1, 1, 1)); F.append(q[:, ::-1] + o); o += len(v); S.append(np.full(len(v), 1 if v[:, 2].mean() > 0 else -1))
    return np.concatenate(V), np.concatenate(F), np.concatenate(S)
