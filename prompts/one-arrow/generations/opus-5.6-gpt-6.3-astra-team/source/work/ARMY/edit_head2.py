p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
rep("def head(mb, m, c, seed, q=0, mask=True, gaze=(0, 0)):",'''def hair(mb, m, seed, q):
    """black hair combed back under the hat, loose strands at temples and nape"""
    r = rng(seed + 50); k = np.isin(DOM, ['head']); f = BT[k[BT].all(1)]; ce = BV[f].mean(1); x, y, z = ce.T; line = np.interp(y, [-.13, -.085, -.045, .0, .03], [1.715, 1.695, 1.665, 1.600, 1.572]); ear = (np.abs(x) > .068) & (np.abs(y + .035) < .032) & (z < 1.672); f = f[(z > line + .004 * np.sin(x * 160 + seed)) & ~ear]
    u, inv = np.unique(f, return_inverse=True); ff = inv.reshape(-1, 3); V = BV[u]; cen = np.array([0, -.045, 1.64]); N = nz(V - cen); mb.wf = 'head'; mb.col = (.010, .0085, .0075); V2 = V + N * .0045; mb.add(V2, np.c_[ff, ff[:, 2]], m['cord'], V[:, :2], 0., .5)
    if q: return
    n = 2600; i = r.integers(len(f), size=n); b = r.dirichlet([1, 1, 1], n); P0 = (BV[f[i]] * b[..., None]).sum(1); N0 = nz(P0 - cen); up = np.array([0, .75, .65]); D = nz(up - N0 * (N0 @ up)[:, None] + r.normal(0, .12, (n, 3))); loose = r.random(n) < .10
    for p0, n0, d, lo in zip(P0, N0, D, loose):
        l = r.uniform(.018, .045); g = r.uniform(.6, 1.5)
        C = [p0 + n0 * .003, p0 + n0 * .0065 + d * l * .5, p0 + n0 * .006 + d * l - n0 * l * .12] if not lo else [p0 + n0 * .004, p0 + n0 * .014 + [0, .004, -l * .4], p0 + n0 * .012 + [r.normal(0, .006), r.normal(0, .006), -l * 1.3]]
        mb.col = (.012 * g, .010 * g, .009 * g); K.tube(mb, m['cord'], C, .00055 if not lo else .0003, k=3, step=.010, wear=0)
def wrap(mb, m, c, seed, q, over):
    """cloth wound round mouth, nose and neck; its upper edge is uneven, folds run round, a knot at the nape"""
    r = rng(seed + 60); n, mm = (150, 52) if q == 0 else (18, 6); th = np.linspace(-np.pi, np.pi, n + 1)[:-1]; v = np.linspace(0, 1, mm); V, T = np.meshgrid(v, th, indexing='ij'); fr = np.clip(-np.sin(T), 0, 1); top = 1.578 + .040 * fr ** 1.6 - .012 * np.clip(np.sin(T), 0, 1) + .006 * np.sin(T * 1. + r.random() * 6) + .003 * fbm(np.stack([np.cos(T) * 3, np.sin(T) * 3, T * 0], -1), seed, 1); Z = top + (1.462 - top) * V
    R = headr(Z, T); k1, k2 = (5, 15) if q == 0 else (1, 3); R = maximum_filter(R, (k1, k2), mode=('nearest', 'wrap')); R = gaussian_filter(R, (k1 * .6, k2 * .5), mode=('nearest', 'wrap')) + (.012 if not over else .023); dr = np.interp(Z, [1.45, 1.50, 1.58, 1.64], [.128, .110, .094, .088]) * (1 + .08 * np.sin(T) + .05 * np.sin(T * 3 + seed)) + (.008 if over else 0); R = np.maximum(R, dr)
    q1 = np.stack([np.cos(T) * 1.1, np.sin(T) * 1.1, Z * 24 + 1.6 * np.sin(T + seed) + .8 * np.cos(T * 2)], -1); w = 1 - 2 * np.abs(fbm(q1, seed + 5, 1.25, 3)); w2 = 1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 5, np.sin(T) * 5, Z * 11 + T * .5], -1), seed + 9, 1.2, 2)); R = R + (.0085 * w + .0035 * w2) * sst(0, .06, V) + .0035 * np.exp(-((V - .05) / .035) ** 2) - .0075 * np.exp(-(V / .018) ** 2)
    P = ring(Z, T, R, -.02); mb.col = np.array(c); mb.wf = ['head', 'neck', 'chest']; mb.grid(P[:, ::-1], m['cloth'], np.stack([T * .1, Z], -1)[:, ::-1], 0., .6, close=True)
    if q == 0:       # knot and two ends
        a0 = np.pi / 2 + r.normal(0, .5); k0 = np.array([.112 * math.cos(a0), -.02 + .118 * math.sin(a0), 1.545]); d = nz(k0 * [1, 1, 0]); P, uv = tube_grid(np.array([k0 + [0, 0, .020], k0 + d * .014 + [0, 0, .004], k0 + d * .010 + [0, 0, -.018]]), np.array([.010, .021, .010]), 14, seed, .004, (40, 1.5)); mb.grid(P[:, ::-1], m['cloth'], uv, 0., .6, close=True)
        for sg in (-1, 1): t = np.linspace(0, 1, 24); L_ = r.uniform(.10, .20); e = np.cross(d, [0, 0, 1]); C = k0 + d * (.016 + .030 * np.sin(t * 2.4))[:, None] + e * (sg * .035 * t + .010 * np.sin(t * 6 + sg))[:, None] + np.array([0, 0, -1]) * (t * L_)[:, None]; wd = (e * np.cos(t * 2 + sg)[:, None] + d * np.sin(t * 2 + sg)[:, None]) * np.interp(t, [0, .2, 1], [.010, .024, .030])[:, None]; G = np.stack([C + wd * j + d * .004 * math.sin(j * 5) for j in np.linspace(-1, 1, 9)], 1); K.solid(mb, m['cloth'], G, .0016, rnd=.6)
def cords(mb, m, seed):
    """the hat is tied under the chin"""
    r = rng(seed + 70); mb.wf = ['head', 'neck']; mb.col = [(.17, .145, .11), (.105, .022, .017), (.05, .045, .042)][seed % 3]; kn = np.array([.004, -.150, 1.545])
    for sg in (1, -1):
        for j in range(2):
            t = np.linspace(0, 1, 16); A_ = np.interp(t, [0, .45, 1], [.02 - .16 * j, -.38 - .10 * j, -1.42]); z = np.interp(t, [0, .5, .85, 1], [1.742, 1.640, 1.566, 1.545]); T = A_ if sg > 0 else np.pi - A_; R = np.maximum(headr(z, T) + .031, np.interp(z, [1.45, 1.50, 1.58, 1.64], [.140, .122, .106, .098])); C = np.stack([R * np.cos(T), -.02 + R * np.sin(T), z], -1); C[-1] = kn + [sg * .006, 0, 0]; K.tube(mb, m['cord'], K.smooth(C, .004) if len(C) > 3 else C, .0033, k=7, step=.006, wear=0)
    P, uv = tube_grid(np.array([kn + [0, 0, .010], kn + [0, -.004, 0], kn + [0, 0, -.012]]), np.array([.005, .009, .005]), 10, seed, .001); mb.grid(P[:, ::-1], m['cord'], uv, 0., .5, close=True)
    for sg in (1, -1): l = r.uniform(.07, .13); K.tube(mb, m['cord'], [kn, kn + [sg * .012, -.012, -l * .3], kn + [sg * .020, -.006, -l * .7], kn + [sg * r.uniform(.01, .03), -.002, -l]], .0032, k=7, step=.006, wear=0)
def head(mb, m, c, seed, q=0, mask=True, gaze=(0, 0), hat_=True):''')
rep("    n, mm = (128, 74) if q == 0 else (20, 9); th = np.linspace(-np.pi, np.pi, n + 1)[:-1]; top = BV[:, 2].max()","""    mode = seed % 5; c2 = np.array(c) * r.uniform(.45, 1.5) * ([1, .9, .8] if seed % 2 else [.9, .95, 1.05])
    if q == 0 and hat_: cords(mb, m, seed)
    if mode in (1, 3, 4): wrap(mb, m, c2, seed, q, mode == 1)
    if mode in (3, 4): hair(mb, m, seed, q); return      # open cheeks, ears, hair: no hood
    n, mm = (150, 84) if q == 0 else (20, 9); th = np.linspace(-np.pi, np.pi, n + 1)[:-1]; top = BV[:, 2].max()""")
rep("R = R + .0055 * w1 * (.5 + lo_) + .006 * w2 * lo_","R = R + .0072 * w1 * (.55 + lo_) + .0070 * w2 * (.25 + lo_) + .0032 * (1 - 2 * np.abs(fbm(np.stack([np.cos(T) * 7, np.sin(T) * 7, Z * 26], -1), seed + 12, 1., 2)))")
rep("lo_h, hi_h = .0150 + .004 * r.random(), .0145 + .005 * r.random()","lo_h, hi_h = .0185 + .006 * r.random(), .0185 + .006 * r.random()")
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/soldier.py'; s=open(p,encoding='utf8').read()
rep('s, q, gaze=c.get("gaze", (0, 0)))','s, q, gaze=c.get("gaze", (0, 0)), hat_=c["hat"] != "helm")')
# seeds of the actors: 124 -> open face with scarf, 121 hood + scarf, 133 open face
rep('"TURNER": (dict(side="B", pose="BRACE", seed=121)','"TURNER": (dict(side="B", pose="BRACE", seed=124)')
open(p,'w',encoding='utf8').write(s)
