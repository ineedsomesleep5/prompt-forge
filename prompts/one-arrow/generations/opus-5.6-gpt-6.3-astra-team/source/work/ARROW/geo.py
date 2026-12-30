"""arrow geometry (numpy) -> blender meshes. local frame of core/arrow.py"""
import bpy, numpy as np, math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "core"))
import arrow as A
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
class Acc:
    """collects parts -> one mesh with several materials and point attributes"""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = []; s.at = {}; s.n = 0; s.sharp = []; s.nat = []
    def add(s, v, quads, mat, uv=None, sharp=None, **at):
        v = np.asarray(v, float); q = np.asarray(quads, int)
        s.v.append(v); s.f.append(q + s.n); s.m.append(np.full(len(q), mat)); s.uv.append(np.zeros((len(v), 2)) if uv is None else np.asarray(uv, float)); s.nat.append((s.n, len(v), at)); s.n += len(v)
        if sharp is not None: s.sharp.append(np.asarray(sharp, int) + (s.n - len(v)))
    def grid(s, P, mat, wrap=False, uv=None, flip=False, cap=False, **at):
        """P (nu, nv, 3); wrap in v"""
        nu, nv = P.shape[:2]; i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing='ij'); j2 = (j + 1) % nv
        q = np.stack([i * nv + j, i * nv + j2, (i + 1) * nv + j2, (i + 1) * nv + j], -1).reshape(-1, 4)
        if flip: q = q[:, ::-1]
        a = {k: np.broadcast_to(np.asarray(x, float), (nu, nv)).reshape(-1) if np.ndim(x) <= 2 else x for k, x in at.items()}
        s.add(P.reshape(-1, 3), q, mat, None if uv is None else uv.reshape(-1, 2), **a)
    def mesh(s, name, mats, smooth=True):
        V = np.concatenate(s.v); F = np.concatenate(s.f); M = np.concatenate(s.m); U = np.concatenate(s.uv)
        tri = F[:, 2] == F[:, 3]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype('f4').ravel())
        ln = np.where(tri, 3, 4); me.loops.add(int(ln.sum())); keep = np.ones(F.shape, bool); keep[tri, 3] = False; me.loops.foreach_set("vertex_index", F[keep].astype('i4'))
        me.polygons.add(len(F)); st = np.concatenate([[0], np.cumsum(ln)[:-1]]); me.polygons.foreach_set("loop_start", st.astype('i4')); me.polygons.foreach_set("material_index", M.astype('i4'))
        me.polygons.foreach_set("use_smooth", np.full(len(F), smooth)); me.update(calc_edges=True); me.validate()
        l = me.uv_layers.new(name="UV"); vi = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get("vertex_index", vi); l.data.foreach_set("uv", U[vi].astype('f4').ravel())
        names = sorted({k for _, _, a in s.nat for k in a})
        for k in names:
            x = np.zeros(len(V), 'f4')
            for o, n, a in s.nat:
                if k in a: x[o:o + n] = a[k]
            me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set("value", x)
        for m in mats: me.materials.append(m)
        ob = bpy.data.objects.new(name, me); return ob
# ---------------------------------------------------------------- heads
W_A = [(0, 0), (.02, .55), (.06, 1.75), (.12, 3.4), (.22, 5.9), (.36, 8.8), (.5, 11.0), (.62, 12.35), (.72, 12.95), (.79, 12.7), (.855, 11.2), (.91, 8.2), (.955, 5.3), (1, 3.9)]
H_A = [(0, 0), (.02, .32), (.06, .62), (.2, 1.15), (.5, 1.95), (.8, 2.75), (.93, 3.35), (1, 3.7)]
W_F = [(0, 0), (.03, .7), (.1, 1.9), (.25, 3.3), (.5, 4.4), (.72, 4.8), (.88, 4.5), (1, 3.5)]
H_F = [(0, 0), (.03, .6), (.1, 1.5), (.3, 2.5), (.7, 3.0), (1, 3.3)]
def head(ac, Lh=.08, Wk=W_A, Hk=H_A, neck=.012, nu=520, nv=44, seed=1, nick=True, bulge=.06, mat=0, forge0=.80):
    """four flats with a crisp ridge and a honed edge bevel; z = blade normal"""
    t = np.concatenate([np.linspace(0, .06, 70)[:-1] ** 1.0, np.linspace(.06, 1, nu - 69)]); w = pc(Wk, t) * 1e-3; h = pc(Hk, t) * 1e-3
    hand = noise1(t, seed, .13, 2) * 3.2e-4 * np.clip(t * 4, 0, 1) * np.clip((1.02 - t) * 6, 0, 1)      # hand-forged: outline not perfect
    for side in (1, -1):            # +y / -y half
        ww = np.maximum(w + hand * (1 if side > 0 else -.7) + noise1(t, seed + 5 + side, .02, 2) * 2.2e-5 * np.clip(t * 9, 0, 1), 0)
        nk = 0 * t
        if nick and side > 0: d = (t - .43) / .0085; nk = 5.2e-4 * np.exp(-np.abs(d) ** 3) * (1 + .4 * np.sin(9 * d)) - 1.0e-4 * np.exp(-((np.abs(d) - 1.35) / .3) ** 2)
        if nick and side < 0: d = (t - .235) / .004; nk = 1.6e-4 * np.exp(-np.abs(d) ** 3)
        if nick: nk = nk + np.clip(noise1(t, seed + 31 + side, .006, 2) - .55, 0, 1) * 7e-5 * np.clip(t * 6, 0, 1)
        for up in (1, -1):
            u = np.concatenate([np.linspace(0, .93, nv - 6) ** 1.0, np.linspace(.93, 1, 8)[1:-0 or None]])[:, None].T      # 0 ridge .. 1 edge
            bev = .00085 / np.maximum(ww, 1e-4)[:, None]; bev = np.clip(bev, .03, .35); ub = 1 - bev
            ze = 6.0e-5; zb = (h[:, None] * bev * .62 + ze)                                                            # height where the honed bevel starts
            prof = np.where(u < ub, h[:, None] + (zb - h[:, None]) * (u / ub), zb + (ze - zb) * (u - ub) / (1 - ub))
            x_ = np.clip(u / ub, 0, 1); prof = prof + bulge * h[:, None] * np.sin(np.pi * x_) * .5 * np.clip(t * 3, 0, 1)[:, None]
            rr = np.clip((.045 - u) / .045, 0, 1); prof = prof - rr ** 2 * 6e-5 * np.clip(h[:, None] / .002, 0, 1)                             # ridge radius
            forg = np.clip((t - forge0) / .10, 0, 1)[:, None]
            # towards the neck the diamond becomes round
            rn = np.clip((t - .9) / .1, 0, 1)[:, None]; rn = rn * rn * (3 - 2 * rn); ang = u * np.pi / 2; yr = ww[:, None] * np.sin(ang); zr = h[:, None] * np.cos(ang)
            Y = ww[:, None] * u * (1 - rn) + yr * rn; Z = prof * (1 - rn) + zr * rn
            e_ = np.clip((ww[:, None] - Y) / 8e-4, 0, 1); Y = Y - nk[:, None] * (1 - e_) ** 2
            Z = np.minimum(Z, h[:, None]) * np.clip(t * 60, 0, 1)[:, None] ** .7
            P = np.stack([np.broadcast_to(-t[:, None] * Lh, Y.shape), side * Y, up * Z], -1)
            uv = np.stack([np.broadcast_to(t[:, None] * Lh, Y.shape), side * Y], -1)
            ac.grid(P, mat, flip=(side * up > 0), uv=uv, forge=forg, edge=np.clip((u - ub) / (1 - ub) * 4, 0, 1), dist=(1 - u) * ww[:, None] * 1000, tt=t[:, None], half=max(side, 0))
    # neck
    s = np.linspace(0, 1, 40); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); w1, h1 = w[-1], h[-1]
    rad = np.interp(s, [0, .12, .22, .34, .8, 1], [1, 1.0, 1.16, 1.12, .98, 1.02]); ry = w1 * (1 - s) + .0036 * s; rz = h1 * (1 - s) + .0036 * s
    X = -Lh - s[:, None] * neck; P = np.stack([np.broadcast_to(X, (40, 48)), (ry * rad)[:, None] * np.cos(a), (rz * rad)[:, None] * np.sin(a)], -1); P[..., 1:] *= (1 + .012 * np.random.default_rng(seed).normal(size=(40, 48, 1)))
    ac.grid(P, mat, wrap=True, flip=True, uv=np.stack([np.broadcast_to(-X, (40, 48)), np.broadcast_to(a * .0036, (40, 48))], -1), forge=1., edge=0., dist=5., tt=1.)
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
def flexkeys(ob):
    me = ob.data; n = len(me.vertices); co = np.zeros(n * 3, 'f4'); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); ob.shape_key_add(name="Basis"); s = -co[:, 0]; so = np.argsort(s); g = np.linspace(-.02, 1.05, 2141)
    for nm, fn in (("F1", A.phi1), ("F2", A.phi2), ("F3", A.phi3), ("F4", A.phi4)):
        y = np.array([fn(float(x)) for x in g]); d = np.gradient(y, g); p = np.interp(s, g, y); dp = np.interp(s, g, d)
        for ax, X in ((1, "Y"), (2, "Z")):
            q = co.copy(); q[:, ax] += p; q[:, 0] += dp * co[:, ax]           # section stays square to the bent line (x = -s, so slope sign flips)
            k = ob.shape_key_add(name=nm + X, from_mix=False); k.data.foreach_set("co", q.ravel()); k.slider_min = -10; k.slider_max = 10; k.value = 0
    if "fu" in me.attributes and "ft" in me.attributes:        # feathers flutter: a wave that runs along each vane, growing to its free edge (two keys = sine and cosine)
        g_ = lambda k: (lambda b: (me.attributes[k].data.foreach_get("value", b), b)[1])(np.zeros(n, 'f4')); fu, ft = g_("fu"), g_("ft"); an = np.arctan2(co[:, 2], co[:, 1]); vane = np.round((an - math.pi / 2) / (2 * math.pi / 3)); ph = 2 * math.pi * 1.6 * fu + 2.1 * vane
        for nm, w in (("FLS", np.sin(ph)), ("FLC", np.cos(ph))):
            d = w * np.clip(ft, 0, 1) ** 1.6 * (.35 + .65 * fu); q = co.copy(); q[:, 1] -= np.sin(an) * d; q[:, 2] += np.cos(an) * d
            k = ob.shape_key_add(name=nm, from_mix=False); k.data.foreach_set("co", q.ravel()); k.slider_min = -10; k.slider_max = 10; k.value = 0
    me.shape_keys.name = "ARROW_KEYS_" + ob.name
