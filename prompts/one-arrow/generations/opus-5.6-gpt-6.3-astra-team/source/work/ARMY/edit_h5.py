p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
i=s.index("def head(mb, m, c, seed"); j=s.index("def hat(mb, m, kind"); 
new='''def _skull(Z, T):
    """radius of the bare head round (0, -.02), closed at the crown"""
    top = BV[:, 2].max(); return headr(np.minimum(Z, top - .012), T) * np.where(Z > top - .015, np.sqrt(np.clip(1 - ((Z - top + .015) / .030) ** 2, .02, 1)), 1)
def knot(mb, m, k0, d, seed, q, L=(.07, .15), sz=1.):
    """a cloth knot with two uneven ends that fall over the neck"""
    r = rng(seed + 61); d = nz(np.asarray(d, float)); k0 = np.asarray(k0, float); P, uv = tube_grid(np.array([k0 + [0, 0, .015 * sz], k0 + d * .011 * sz + [0, 0, .002], k0 + d * .007 * sz + [0, 0, -.014 * sz]]), np.array([.007, .0155, .007]) * sz, 14 if q == 0 else 5, seed, .0035, (40, 1.5)); mb.grid(P[:, ::-1], m['cloth'], uv, 0., .6, close=True)
    for sg in (-1, 1):
        n = 24 if q == 0 else 5; t = np.linspace(0, 1, n); L_ = r.uniform(*L); e = np.cross(d, [0, 0, 1]); sp = r.uniform(.015, .05); C = k0 + d * (.010 + .022 * np.sin(t * 2.2) - .010 * t)[:, None] + e * (sg * sp * t + .006 * np.sin(t * 6 + sg + seed))[:, None] + np.array([0, 0, -1]) * (t * L_)[:, None]; tw = r.uniform(-1.2, 1.2); wd = (e * np.cos(t * tw + sg * .3)[:, None] + d * np.sin(t * tw + sg * .3)[:, None]) * (np.interp(t, [0, .2, .85, 1], [.006, .016, .024, .017]) * sz * r.uniform(.8, 1.2))[:, None]; G = np.stack([C + wd * j + d * (.005 * math.sin(j * 4 + sg) * t)[:, None] for j in np.linspace(-1, 1, 9 if q == 0 else 3)], 1); K.solid(mb, m['cloth'], G, .0014, rnd=.6)
def tail(mb, m, seed, q, p0, crown=False):
    """hair gathered and bound with a cord: hangs at the nape, or stands on the crown of a bare head"""
    r = rng(seed + 62); p0 = np.asarray(p0, float); L = r.uniform(.07, .125); sx = r.normal(0, .014); mb.wf = 'head'; mb.col = (.011, .0092, .008)
    C = np.array([p0 - [0, .012, -.004], p0 + [0, .010, .002], p0 + [sx * .3, .026, -.012], p0 + [sx * .8, .027, -L * .55], p0 + [sx, .018, -L]]) if not crown else np.array([p0 - [0, .004, .012], p0 + [0, .006, .010], p0 + [0, .014, .030], p0 + [sx, .034, .040], p0 + [sx * 1.6, .058, .026]])
    R = np.array([.016, .0085, .0115, .0125, .004]) * r.uniform(.85, 1.15); P, uv = tube_grid(C, R, 16 if q == 0 else 5, seed, .0025, (30, 2.)); mb.grid(P[:, ::-1], m['hair'], uv, 0., .5, close=True)
    if q: return
    t_ = np.linspace(0, 1, len(C))
    for j in range(230): a, k = r.random() * 6.283, r.uniform(.7, 1.45); f = r.uniform(.75, 1.22); e = np.array([math.cos(a), math.sin(a) * .7, math.sin(a) * .7]); g = r.uniform(.6, 1.7); mb.col = (.012 * g, .0100 * g, .0085 * g); K.tube(mb, m['hair'], [p0 + (c_ - p0) * (1 if i_ < 3 else f) + e * R_ * k * (1 if i_ < 3 else 1.25) + r.normal(0, .0016, 3) for i_, (c_, R_) in enumerate(zip(C, R)) if i_ > 0], .0006, k=3, step=.012, wear=0)
    d = nz(C[2] - C[0]); e1 = nz(np.cross(d, [1, 0, 0])); e2 = np.cross(d, e1); u = np.linspace(0, 6.283 * 4.5, 60); mb.col = [(.17, .145, .11), (.10, .028, .02), (.04, .036, .033)][seed % 3]; K.tube(mb, m['cord'], C[1] + d * (np.linspace(-.005, .006, 60))[:, None] + (e1 * np.cos(u)[:, None] + e2 * np.sin(u)[:, None]) * .0102, .0017, k=6, step=.004, wear=0)
def kerchief(mb, m, c, seed, q, brow=1.684):
    """thin cloth tied over the skull, creases run to the knot at the nape; the neck below stays bare"""
    r = rng(seed + 63); n, mm = (170, 76) if q == 0 else (20, 8); T1, V = np.meshgrid(np.linspace(-np.pi / 2, 1.5 * np.pi, n + 1), np.linspace(0, 1, mm) ** .8, indexing='ij'); T = T1; b = np.sin(T); zt = BV[:, 2].max() + .012; zlo = np.interp(b, [-1, -.8, -.4, .1, .7, 1], [brow, brow - .006, 1.620, 1.592, 1.580, 1.568]) + .005 * fbm(np.stack([np.cos(T) * 3, np.sin(T) * 3, T * 0], -1), seed + 3, 1, 2); Z = zt + (zlo - zt) * V
    R = _skull(Z, T); R = gaussian_filter(R, (2.2, 1.8) if q == 0 else .3, mode='nearest') + .0055; kz, kT = 1.588, np.pi / 2 + r.normal(0, .12); dx, dz = (T - kT) * .075, Z - kz; rad, an = np.hypot(dx, dz), np.arctan2(dz, dx); cr = 1 - 2 * np.abs(fbm(np.stack([an * 3.2, rad * 5, T * 0], -1), seed + 4, 1.3, 3)); R = R + .0060 * cr * np.exp(-rad / .055) * sst(0, .02, rad) + .0026 * (1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 2, np.sin(T) * 2, Z * 22 + 1.2 * b], -1), seed + 5, 1.2, 3))) + .0016 * fbm(np.stack([np.cos(T) * 9, np.sin(T) * 9, Z * 60], -1), seed + 7, 1, 2) - .004 * np.exp(-((V - 1) / .10) ** 2) * (b > .2) + .0012 * np.exp(-((V - .985) / .012) ** 2)
    mb.wf = 'head'; mb.col = np.array(c); P = ring(Z, T, R, -.02); K.solid(mb, m['cloth'], P if K._normals(P)[n // 2, mm // 2, 1] > 0 else P[::-1], .0013, rnd=.55, uv=np.stack([T * .1, Z], -1)); mb.wf = lambda X: _hn(X); knot(mb, m, [r.normal(0, .010), .052, 1.583], [r.normal(0, .15), 1, .05], seed, q)
def mask(mb, m, c, seed, q, tie=True):
    """face cloth from the cheekbones to under the chin, narrow behind the ears, tied at the nape"""
    r = rng(seed + 64); n, mm = (170, 46) if q == 0 else (18, 5); T, V = np.meshgrid(np.linspace(np.pi / 2, 2.5 * np.pi, n + 1), np.linspace(0, 1, mm), indexing='ij'); b = np.sin(T); nz1 = .006 * fbm(np.stack([np.cos(T) * 2.2, np.sin(T) * 2.2, T * 0], -1), seed + 3, 1, 2); top = np.interp(b, [-1, -.6, 0, .6, 1], [1.621, 1.614, 1.606, 1.592, 1.586]) + nz1; bot = np.interp(b, [-1, -.6, 0, .6, 1], [1.488, 1.505, 1.548, 1.560, 1.562]) - nz1; Z = top + (bot - top) * V
    R = _skull(Z, T); R = maximum_filter(R, (9, 7) if q == 0 else (1, 3), mode='nearest'); R = gaussian_filter(R, (4., 3.) if q == 0 else .3, mode='nearest') + .0055; fr = np.clip(-b, 0, 1); f1 = 1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 1.4, np.sin(T) * 1.4, Z * 26 + 1.8 * np.cos(T) ** 2], -1), seed + 5, 1.25, 3)); f2 = 1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 4, np.sin(T) * 4, Z * 12], -1), seed + 9, 1.2, 2)); R = R + (.0060 * f1 + .0030 * f2) * (.45 + .8 * fr) * sst(0, .10, V) + .010 * fr * sst(.55, 1, V) + .0018 * np.exp(-((V - .03) / .03) ** 2)
    P = ring(Z, T, R, -.02); mb.wf = ['head', 'neck']; mb.col = np.array(c); N_ = K._normals(P)[n // 2, mm // 2]; K.solid(mb, m['cloth'], P if N_[1] < 0 else P[::-1], .0014, rnd=.6, uv=np.stack([T * .1, Z], -1))
    if tie: mb.wf = lambda X: _hn(X); knot(mb, m, [r.normal(0, .014), .040, 1.574], [r.normal(0, .2), 1, 0], seed + 5, q, (.05, .12), .9)
def collar(mb, m, c, seed, q):
    """two crossed collars of quilted cloth; behind they stand a finger away from the neck"""
    r = rng(seed + 65)
    for k_, (col, dR, dz, th) in enumerate((((.150, .128, .100), 0., .010, .0035), (np.array(c) * .8, .010, 0., .0065))):
        n, mm = (150, 16) if q == 0 else (18, 3); T, V = np.meshgrid(np.linspace(-np.pi / 2 + .02, 1.5 * np.pi - .02, n + 1), np.linspace(0, 1, mm), indexing='ij'); b = np.sin(T); sg = np.where(np.cos(T) > 0, 1, -1); zb = np.interp(b, [-1, -.7, 0, .6, 1], [1.345, 1.385, 1.448, 1.462, 1.464]); hh = np.interp(b, [-1, -.5, .3, 1], [.050, .052, .050, .054]) * r.uniform(.9, 1.15); Z = zb + dz + hh * V + .004 * fbm(np.stack([np.cos(T) * 2.2, np.sin(T) * 2.2, V * .3], -1), seed + k_, 1, 2)
        R0 = np.interp(b, [-1, -.7, -.2, .3, 1], [.150, .128, .110, .102, .096]); R1 = np.interp(b, [-1, -.7, -.2, .3, 1], [.128, .106, .086, .082, .084]); R = R0 + (R1 - R0) * V ** .7 + dR + .0045 * fbm(np.stack([np.cos(T) * 3, np.sin(T) * 3, V * .8], -1), seed + 7 + k_, 1.2, 3) + .0022 * np.exp(-((V - .96) / .06) ** 2) + sg * .004 * np.clip(-b, 0, 1); R = np.maximum(R, headr(Z, T) + .007 + dR * .8)
        P = ring(Z, T, R, -.012); mb.wf = ['chest', 'neck', 'clav.L', 'clav.R']; mb.col = np.array(col); K.solid(mb, m['cloth'], P if K._normals(P)[n // 2, mm // 2, 1] > 0 else P[::-1], th, rnd=.4 + .3 * k_, uv=np.stack([T * .1, Z], -1))
def shawl(mb, m, c, seed, q):
    """one or two loose turns low round the neck; the nape above stays free"""
    r = rng(seed + 66); mb.col = np.array(c); mb.wf = ['neck', 'chest', 'clav.L', 'clav.R']
    for i in range(int(r.integers(1, 3)) if q == 0 else 1):
        a = np.linspace(0, 2 * np.pi, 90 if q == 0 else 12)[:-1]; ra = .080 + .014 * i + .007 * np.sin(a * 2 + r.random() * 6); C = np.stack([ra * 1.04 * np.cos(a), -.016 + ra * 1.05 * np.sin(a), 1.512 - .017 * i + .010 * np.sin(a + r.random() * 6) - .030 * np.maximum(0, -np.sin(a))], 1); C2 = np.r_[C, C[:2]]; P, uv = tube_grid(C2, (.0145 + .004 * np.sin(np.arange(len(C2)) * .35 + seed)) if q == 0 else np.full(len(C2), .020), 20 if q == 0 else 5, seed + 30 + i, .0055, (30, 1.2)); mb.grid(P[:, ::-1], m['cloth'], uv, 0., .75, close=True)
def strawcollar(mb, m, c, seed, q):
    """the neck of a rain cape: bundled straw stands up round the nape, ragged, bound with a rope"""
    r = rng(seed + 67); mb.wf = ['chest', 'neck']; c = np.array(c)
    if q: T, V = np.meshgrid(np.linspace(-.7, np.pi + .7, 14), np.linspace(0, 1, 4), indexing='ij'); mb.col = c * .8; P = ring(1.45 + (.12 + .03 * r.random(T.shape)) * V, T, .105 + .045 * V ** 1.4, -.01); K.solid(mb, m['straw'], P if K._normals(P)[7, 1, 1] > 0 else P[::-1], .006, rnd=.5, uv=np.stack([T, V * .1], -1)); return
    N = 1500; th = r.uniform(-.75, np.pi + .75, N); kl = 6.5; lk = np.round(th * kl + r.normal(0, .25, N)).astype(int); lk -= lk.min(); LR = rng(seed + 68).random((lk.max() + 1, 4)); lr = LR[lk]; ctr = (np.round(th * kl)) / kl; ed = np.clip(np.minimum(th + .75, np.pi + .75 - th) / .5, .35, 1); L = (.055 + .085 * lr[:, 0] + .03 * r.random(N)) * ed; seg = 6; s_ = np.linspace(0, 1, seg)[None]
    T = th[:, None] + (ctr - th)[:, None] * .5 * s_ + r.normal(0, .07, (N, 1)) * s_ ** 1.5 + (lr[:, 1:2] - .5) * .25 * s_ ** 2; Z = 1.455 + r.normal(0, .008, (N, 1)) + L[:, None] * (s_ - .22 * lr[:, 2:3] * s_ ** 3); R = .100 + .010 * r.random((N, 1)) + (.004 + (.012 + .052 * lr[:, 2:3]) * s_ ** 1.7) + r.normal(0, .004, (N, 1)) * s_; C = ring(Z, T, R, -.012); D = nz(np.gradient(C, axis=1)); out = nz(np.stack([np.cos(T), np.sin(T), 0 * T], -1)); side = nz(np.cross(D, out)); w = (r.uniform(.0011, .0024, (N, 1)) * np.interp(s_[0], [0, .1, .8, 1], [.8, 1, .8, .25]))[..., None]
    P = np.stack([C - side * w, C + out * .0009, C + side * w], 2); i = np.arange(N * seg * 3).reshape(N, seg, 3); F = np.stack([i[:, :-1, :-1], i[:, 1:, :-1], i[:, 1:, 1:], i[:, :-1, 1:]], -1).reshape(-1, 4); mb.col = (1, 1, 1); mb.add(P.reshape(-1, 3), F, m['straw'], np.stack([np.tile(np.array([0, .5, 1]), N * seg), np.repeat((s_ * L[:, None]).ravel(), 3)], -1), 0., np.repeat(r.random(N), seg * 3)); mb.c[-1] = c * (r.uniform(.4, 1.25, (N, 1)) * (.55 + .7 * lr[:, 3:4])).repeat(seg * 3, 0)
    a = np.linspace(-.8, np.pi + .8, 60); mb.col = c * .7; K.cord(mb, m['straw'], ring(1.474 + .004 * np.sin(a * 5), a, .118 + .003 * np.sin(a * 9), -.012), .0055, 3, step=.005, k=8)
def head(mb, m, c, seed, q=0, mask_=None, gaze=(0, 0), hat_=True, hv='a', c2=None, bare=False):
    """hv: a = bare nape, hair knot; b = kerchief tied at the nape; c = under a helmet; d = straw collar of the cape"""
    r = rng(seed); k = np.isin(DOM, ['head', 'neck']); f = BT[k[BT].all(1)]; c2 = np.array(c if c2 is None else c2)
    if q == 0: ce_ = BV[f].mean(1); f = f[~((ce_[:, 1] < -.10) & (((np.abs(ce_[:, 0]) - EX) / .0195) ** 2 + ((ce_[:, 2] - EZ) / .0112) ** 2 < 1))]
    u, inv = np.unique(f, return_inverse=True); ff = inv.reshape(-1, 3); sk = np.array([(.150, .078, .047), (.115, .058, .034), (.180, .098, .062)][seed % 3]) * .50; V_ = BV[u]; low = sst(-.02, .02, V_[:, 1])[:, None] * .35; mb.col = sk * (1 - low); mb.wf = ['head', 'neck']; mb.add(V_, np.c_[ff, ff[:, 2]], m['skin'], V_[:, :2], 0., .5)
    if q == 0: eyes(mb, m, sk, seed, r, gaze)
    n0_ = len(mb.v) - 1; mk = (r.random() < .72) if mask_ is None else mask_; cm = c2 * r.uniform(.6, 1.3)
    hair(mb, m, seed, q, np.array([0, .056, 1.622]) if not bare else np.array([0, .034, 1.735]))
    if hv == 'b': kerchief(mb, m, cm if not mk else np.array(c) * r.uniform(.6, 1.2), seed, q)
    elif bare: tail(mb, m, seed, q, [0, .030, 1.738], True); kerchief_band(mb, m, seed, q)
    elif hv != 'c': tail(mb, m, seed, q, [r.normal(0, .006), .056, r.uniform(1.600, 1.635)])
    if mk: mask(mb, m, cm, seed, q, tie=hv != 'b')
    if q == 0 and hat_ and not bare: cords(mb, m, seed, np.concatenate(mb.v[n0_:]))
    collar(mb, m, np.array(c), seed, q)
    if hv in 'ab' and r.random() < .45: shawl(mb, m, np.array(c2) * r.uniform(.5, 1.2), seed, q)
    if hv == 'd': strawcollar(mb, m, (.200, .168, .124) if seed % 2 else (.150, .128, .098), seed, q)
def kerchief_band(mb, m, seed, q):
    """headband of a man who lost his hat"""
    r = rng(seed + 69); n, mm = (150, 10) if q == 0 else (18, 3); T, V = np.meshgrid(np.linspace(np.pi / 2, 2.5 * np.pi, n + 1), np.linspace(0, 1, mm), indexing='ij'); Z = np.interp(np.sin(T), [-1, 1], [1.692, 1.646]) + .013 - .030 * V + .003 * np.sin(T * 3 + seed); R = _skull(Z, T) + .010 + .0025 * (1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 2, np.sin(T) * 2, V * 2.5], -1), seed, 1.2, 2))); P = ring(Z, T, R, -.02); mb.wf = 'head'; mb.col = (.16, .14, .115); K.solid(mb, m['cloth'], P if K._normals(P)[n // 2, mm // 2, 1] < 0 else P[::-1], .0016, rnd=.5, uv=np.stack([T * .1, Z], -1)); knot(mb, m, [0, .066, 1.640], [0, 1, 0], seed + 3, q, (.08, .16), .85)
'''
s=s[:i]+new+s[j:]
# hair: combed towards the knot
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep("def hair(mb, m, seed, q):","def hair(mb, m, seed, q, kn=(0, .056, 1.622)):")
rep("up = np.array([0, .75, .65]); D = nz(up - N0 * (N0 @ up)[:, None] + r.normal(0, .12, (n, 3)))","up = nz(np.asarray(kn) - P0); D = nz(up - N0 * (N0 * up).sum(1)[:, None] + r.normal(0, .10, (n, 3)))")
open(p,'w',encoding='utf8').write(s)
