p = 'beats/B2.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
# --- emit(): powder in coherent wisps + a few chips + clumps
a = s.index("def emit():"); b = s.index("def clean(D):")
s = s[:a] + '''def emit():
    """what flies: 'powder' = fine rime below one pixel, leaves in patches and wisps (neighbours fly alike); 'grain' = flat broken chips, few; 'lump' = small clumps. Pure numpy, seeded"""
    import path
    B = dict(np.load(os.path.join(ROOT, 'work', 'ARCHER', 'bow.npz'))); Q = dict(np.load(os.path.join(ROOT, 'work', 'ARCHER', 'burst.npz'))); r = np.random.default_rng(12); NB = int(B['NB']); sub = B['sub'].astype(float); nf = len(sub); T = np.array([path.tw(97 + .125 * i) for i in range(nf)]); T0 = T[0]; V = np.gradient(sub, T, axis=0); kx = int(round((float(B['fexit']) - 97) / .125)); Tx = T[kx]; out = dict(powder=[], grain=[], lump=[])
    BY = .019; LN = lambda n, m, sg: r.lognormal(math.log(m), sg, n)
    SIZE = dict(powder=lambda n: LN(n, .000125, .38), grain=lambda n: LN(n, .00036, .62), lump=lambda n: LN(n, .00095, .58)); DRAG = dict(powder=(18, 60), grain=(8, 26), lump=(2.5, 9))
    W = [(np.random.default_rng(40 + i).normal(0, 1, (5, 3)), np.random.default_rng(60 + i).uniform(0, 6.283, (5,))) for i in range(8)]
    def fld(p, k, i):
        """smooth noise of place, about -1..1: k = waves per metre"""
        w, f = W[i]; return sum(np.sin((p @ w[q]) * k * (1 + .55 * q) + f[q]) / (1 + .45 * q) for q in range(5)) / 1.9
    def put(kind, p, v, t0, size=None, drag=None): n = len(p); out[kind].append(dict(p0=p, v0=v, t0=np.broadcast_to(np.asarray(t0, float), (n,)).copy(), s=SIZE[kind](n) if size is None else size, drag=r.uniform(*(drag or DRAG[kind]), n)))
    def rod(nodes, n, t, kick, share, kind, string=True):
        """rime leaving a moving line (string or stave): sheds in patches; neighbours keep about the same share of the line's speed, so it hangs in veils and streams"""
        m = int(n * 3.2); j = r.uniform(0, len(nodes) - 1.001, m); L_ = np.stack([j / len(nodes) * 2.1, 0 * j, 0 * j], 1); dens = np.clip(.42 + .75 * fld(L_, 9., 0) + .45 * fld(L_, 31., 1), .03, 1.4); j = r.choice(j, n, p=dens / dens.sum()); L_ = np.stack([j / len(nodes) * 2.1, 0 * j, 0 * j], 1)
        a = j.astype(int); w = (j - a)[:, None]; t = t(n) + .0011 * np.clip(fld(L_, 17., 2), -.6, 1); i = np.clip(np.searchsorted(T, t), 0, nf - 1); X = sub[i, nodes[a]] * (1 - w) + sub[i, nodes[a + 1]] * w; U = V[i, nodes[a]] * (1 - w) + V[i, nodes[a + 1]] * w
        z = X[:, 1]; yy = BY * np.clip(np.abs(z - 1.5) / .5, 0, 1) if string else np.full(n, BY); ph = 2.6 * fld(L_, 12., 3) + r.normal(0, .75, n); d = np.stack([np.cos(ph), np.sin(ph), .55 * fld(L_, 20., 4) + r.normal(0, .18, n)], 1); rad = .0013 if string else .013
        sh = np.clip(share[0] + share[1] * (.5 + .5 * fld(L_, 14., 5)) + r.normal(0, .035, n) + share[1] * r.beta(1., 5., n), 0, 1.); k = (kick[0] + kick[1] * np.clip(.5 + .5 * fld(L_, 23., 6), 0, 1)) * r.lognormal(0, .38, n)
        put(kind, np.stack([X[:, 0], yy, z], 1) + d * rad, np.stack([U[:, 0], 0 * z, U[:, 1]], 1) * sh[:, None] + d * k[:, None], np.maximum(t, T0))
    st = NB + np.arange(sub.shape[1] - NB); bo = np.arange(NB); E = lambda t0, m: (lambda n: t0 + r.exponential(m, n)); go = lambda n: T0 + r.uniform(0, 1, n) ** .8 * (Tx - T0)
    # string: the first jerk leaves a hanging veil where the string was; it sheds on its way; at the stop the rest shoots on in streams
    for kind, f in (('powder', 1.), ('grain', .016), ('lump', .0022)):
        n = lambda q: int(q * f); rod(st, n(105000), E(T0, .0009), (.12, .75), (.02, .30), kind); rod(st, n(38000), go, (.15, .9), (.05, .45), kind); rod(st, n(42000), E(Tx, .0005), (.2, 1.6), (.10, .55), kind)
    # stave: shaken off by the shock, a little when it starts, hard when the string stops it
        rod(bo, n(30000), E(T0 + .0006, .0026), (.15, 1.1), (.15, .5), kind, False); rod(bo, n(80000), E(Tx, .0014), (.3, 2.1), (.15, .6), kind, False)
    # the man: gloves first, the wave runs up the arms into guards and helmet
    for k, delay, sp, m, back in (('gloveR', .0006, 1.4, 26000, (-4.0, -.4, .5)), ('gloveL', .0010, 1.0, 30000, (.9, 0, -.2)), ('sleeveR', .0040, .8, 16000, (-1.5, -.2, .2)), ('sleeveL', .0045, .7, 22000, (.4, 0, 0)), ('sode', .0070, .8, 18000, (0, -.3, .2)), ('helm', .0090, .45, 9000, (0, 0, .1)), ('snow', .0060, .45, 20000, (0, -.25, .25))):
        if k + '_p' not in Q: continue
        P0, N0 = Q[k + '_p'].astype(float), Q[k + '_n'].astype(float); dens = np.clip(.40 + .8 * fld(P0, 26., 0) + .4 * fld(P0, 70., 1), .02, 1.5) * (.45 + .55 * np.clip(N0[:, 2] + .3, 0, 1)); dens /= dens.sum()      # patches; most of it lies on what looks up
        for kind, f in (('powder', 1.), ('grain', .012), ('lump', .010 if k == 'snow' else .0035)):
            n = int(m * f); q = r.choice(len(P0), n, p=dens); nn = N0[q]; j = r.normal(0, .0045, (n, 3)); j -= nn * (j * nn).sum(1)[:, None]; p = P0[q] + j + nn * .0012; c = np.stack([fld(p, 38., 2 + i) for i in range(3)], 1); slow = dict(powder=1., grain=1., lump=.6)[kind]
            v = nn * (sp * slow * np.clip(.55 + .6 * fld(p, 30., 5), .1, 1.4) * r.lognormal(0, .35, n))[:, None] + c * .38 * sp * slow + r.normal(0, .09 * sp, (n, 3)) + np.array(back) * (np.clip(.18 + .30 * fld(p, 22., 6), 0, 1) + .3 * r.beta(1., 5., n))[:, None]
            put(kind, p, v, T0 + delay * (1 + .5 * fld(p, 20., 7)) + r.exponential(.0020, n))
    res = {}; top = dict(powder=.00034, grain=.0019, lump=.0048)
    for kind, L in out.items():
        D = {k: np.concatenate([x[k] for x in L]) for k in L[0]}; n = len(D['s']); s_ = np.clip(D.pop('s'), .00005, top[kind]); D['size'] = s_[:, None] * np.stack([np.ones(n), r.uniform(.45, 1., n), r.uniform(.4, 1.2, n)], 1); D['wind'] = np.array([[-.35, 1.5, 0]]) * np.clip(D['drag'] / 20, 0, 1)[:, None] * r.uniform(.4, 1., (n, 1)); D['r0'] = r.uniform(0, 6.283, (n, 3)); D['spin'] = r.normal(0, 60 if kind != 'lump' else 25, (n, 3)); D['pick'] = r.integers(0, 7, n)
        res[kind] = clean(D)
    return res
''' + s[b:]
open(p, 'w', encoding='utf8').write(s)
