p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('EX, EZ = .0318, 1.6345\n','''EX, EZ = .0318, 1.6345
def ogrid(mb, P, mat, cen, col=None):
    """closed grid whose normals look away from cen (skin and eyes need it: subsurface)"""
    n = P.shape[0] // 2; a, b, c_ = P[n, 0], P[min(n + 1, P.shape[0] - 1), 0], P[n, 1]; no = np.cross(b - a, c_ - a)
    if no @ (a - cen) < 0: P = P[::-1]; col = col if col is None else col[::-1]
    if col is not None: mb.col = col.reshape(-1, 3)
    mb.grid(P, mat, None, 0., .5, close=True)
''')
rep("mb.col = col.reshape(-1, 3); mb.grid(X, m['eye'], None, 0., .5, close=True)","ogrid(mb, X, m['eye'], c, col)")
i=s.index("mb.col = (np.asarray(sk) * tint[:, None, None] * np.where"); j=s.index("\n",i)
s=s[:i]+"col = np.asarray(sk) * tint[:, None, None] * np.where(np.arange(len(P)) < 2, 1, 0)[:, None, None] * [1.6, .9, .85] + np.asarray(sk) * tint[:, None, None] * np.where(np.arange(len(P)) < 2, 0, 1)[:, None, None]; ogrid(mb, P, m['skin'], c + [0, .02, 0], np.repeat(col, 72, 1))"+s[j:]
# hair has its own material
i=s.index("def hair("); j=s.index("def wrap("); s=s[:i]+s[i:j].replace("m['cord']","m['hair']")+s[j:]
# cloth round the mouth: deeper uneven folds, wavy edge
rep(".006 * np.sin(T * 1. + r.random() * 6) + .003 * fbm(np.stack([np.cos(T) * 3, np.sin(T) * 3, T * 0], -1), seed, 1); Z = top",".007 * np.sin(T * 1. + r.random() * 6) + .009 * fbm(np.stack([np.cos(T) * 2.6, np.sin(T) * 2.6, T * 0], -1), seed, 1); Z = top")
rep("R = R + (.0085 * w + .0035 * w2) * sst(0, .06, V) + .0035","w3 = fbm(np.stack([np.cos(T) * 1.6, np.sin(T) * 1.6, Z * 6 + .7 * np.sin(T * 2 + seed)], -1), seed + 21, 1., 2); R = R + (.0125 * w + .0045 * w2 + .008 * w3) * sst(0, .06, V) + .0035")
# cords lie on what is really there
i=s.index("def cords("); j=s.index("def head(mb"); s=s[:i]+'''def cords(mb, m, seed, V):
    """the hat is tied under the chin; V = everything the head wears so far"""
    r = rng(seed + 70); mb.wf = ['head', 'neck']; mb.col = [(.17, .145, .11), (.105, .022, .017), (.05, .045, .042)][seed % 3]; tv = np.arctan2(V[:, 1] + .02, V[:, 0]); rv = np.hypot(V[:, 0], V[:, 1] + .02)
    def surf(z, T):
        k = (np.abs(V[:, 2] - z) < .008) & (np.abs((tv - T + np.pi) % (2 * np.pi) - np.pi) < .10); return np.quantile(rv[k], .97) if k.sum() > 3 else np.nan
    kr = surf(1.552, -np.pi / 2); kn = np.array([.004, -.02 - (kr if np.isfinite(kr) else .13) - .006, 1.550])
    for sg in (1, -1):
        for j in range(2):
            t = np.linspace(0, 1, 26); A_ = np.interp(t, [0, .45, 1], [.02 - .16 * j, -.36 - .10 * j, -1.45]); z = np.interp(t, [0, .5, .85, 1], [1.690, 1.632, 1.570, 1.552]); T = A_ if sg > 0 else -np.pi - A_; R = np.array([surf(a, b) for a, b in zip(z, T)]); ok = np.isfinite(R); R = np.interp(t, t[ok], R[ok]) if ok.any() else t * 0 + .1; R = np.maximum(gaussian_filter(maximum_filter(R, 3), 1.6), R * .985) + .0035; C = np.stack([R * np.cos(T), -.02 + R * np.sin(T), z], -1); C = np.r_[[C[0] * [1.12, 1, 0] + [0, 0, 1.775]], C]; C[-1] = kn + [sg * .006, 0, 0]; K.tube(mb, m['cord'], C, .0030, k=7, step=.006, wear=0)
    P, uv = tube_grid(np.array([kn + [0, 0, .010], kn + [0, -.004, 0], kn + [0, 0, -.012]]), np.array([.005, .009, .005]), 10, seed, .001); mb.grid(P[:, ::-1], m['cord'], uv, 0., .5, close=True)
    for sg in (1, -1): l = r.uniform(.07, .13); K.tube(mb, m['cord'], [kn, kn + [sg * .012, -.012, -l * .3], kn + [sg * .020, -.010, -l * .7], kn + [sg * r.uniform(.01, .03), -.008, -l]], .0029, k=7, step=.006, wear=0)
'''+s[j:]
rep("    if q == 0 and hat_: cords(mb, m, seed)\n","    n0_ = len(mb.v) - 1; tie = lambda: cords(mb, m, seed, np.concatenate(mb.v[n0_:])) if q == 0 and hat_ else None\n")
rep("hair(mb, m, seed, q); return","tie(); hair(mb, m, seed, q); return")
rep("    # scarf: two or three loose turns","    tie()\n    # scarf: two or three loose turns")
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/amats.py'; s=open(p,encoding='utf8').read()
rep("def eye():","""def hair():
    m = _m('ARMY_hair'); k = NT(m); c, r = base(k, .3); co = k.attr('rco', True); n = k.noise(co, 90, 4, .65); c = k.mix(k.m('MULTIPLY', k.ss(n, .60, .74), .35), c, (.40, .42, .45)); k.out(Base_Color=c, Roughness=.38, Specular_IOR_Level=.5); return m
def eye():""")
rep("eye=eye(), snow=snow())","eye=eye(), hair=hair(), snow=snow())")
open(p,'w',encoding='utf8').write(s)
