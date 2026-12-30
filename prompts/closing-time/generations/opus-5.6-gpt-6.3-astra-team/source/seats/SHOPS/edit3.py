import re
f = open("fashion.py", encoding="utf8").read(); i = f.index("def hanger(g, M, r, garment):"); j = f.index("def rail(g, M, r, n):")
new = '''CLOTH = [("tee", None, "c9c0ac"), ("knit", None, "a8562f"), ("denim", None, "4a6076"), ("moss", None, "565b3f"), ("floral", "fab_floral", None), ("plaid", "fab_plaid", None), ("satin", None, "5a2436"), ("hounds", "fab_hounds", None), ("navy", None, "2b3350"), ("rust", None, "7d3f2c"), ("dove", None, "86808a"), ("mustard", None, "9a7430")]
def cloth(r):
    n, im, c = r.choice(CLOTH); return fab(n, im) if im else fab(n, None, LIN(c), rgb2=tuple(v * .72 for v in LIN(c)))
def tubegrid(g, C, A, B, m, M, ph, folds=.0, nf=7, w=.3):
    """cloth tube round a centre line: C centres (k,3), A half widths in x, B in y"""
    n = 40; t = np.linspace(0, 2 * np.pi, n, endpoint=False); k = len(C); v = np.linspace(0, 1, k)[:, None]
    fo = 1 + folds * v ** .7 * (np.sin(nf * t + ph)[None] * .6 + np.sin((nf * 2 - 3) * t + ph * 1.7 + v * 1.3) * .4); X = C[:, :1] + A[:, None] * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .75 * (1 + (fo - 1) * .25); Y = C[:, 1:2] + B[:, None] * np.sin(t) * fo; Z = np.broadcast_to(C[:, 2:3], X.shape).copy(); V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(k - 1)[:, None] * n; j = np.arange(n)[None]; q = (j + 1) % n; return V, np.stack([i + j, i + n + j, i + n + q, i + q], -1).reshape(-1, 4), n, k, t
def hanger(g, M, r, garment):
    """wire, white or wooden hanger. With garment: a top with sleeves, a dress, or a skirt, hanging from sloped shoulders in deep folds"""
    k = r.choice((CHR(), WHT(), OAK())); g.tube(neon.smooth(np.array([(0, 0, .012), (.018, 0, .03), (.004, 0, .05), (-.016, 0, .03), (0, 0, -.01), (0, 0, -.05)]), .006), .0018, CHR(), M, 4); g.tube(np.array([(-.20, 0, -.115), (0, 0, -.05), (.20, 0, -.115), (-.20, 0, -.115)]), .004, k, M, 5)
    if not garment: return
    m = cloth(r); room_ = max(.35, M.translation.z - .24); kind = r.choice(("top", "top", "short", "dress", "dress", "skirt")); ph = r.random() * 6; v = np.linspace(0, 1, 25); sway = r.uniform(-.025, .025)
    L = min(room_, {"top": r.uniform(.56, .68), "short": r.uniform(.50, .62), "dress": r.uniform(.85, 1.05), "skirt": r.uniform(.42, .62)}[kind]); z0 = -.062 if kind != "skirt" else -.125
    prof = {"top": ([0, .06, .3, .7, 1], [.198, .205, .185, .182, .190]), "short": ([0, .06, .3, .7, 1], [.198, .205, .180, .178, .186]), "dress": ([0, .05, .20, .40, 1], [.170, .176, .155, .135, .215]), "skirt": ([0, .1, 1], [.135, .145, .215])}[kind]
    A = np.interp(v, *prof); B = .016 + .030 * np.minimum(1, v * 2.4) + (.022 * v if kind in ("dress", "skirt") else 0); C = np.stack([sway * v ** 2, .012 * np.sin(v * 2 + ph), z0 - L * v], 1); V, Q, n, kk, t = tubegrid(g, C, A, B, m, M, ph, .55 if kind in ("dress", "skirt") else .38, 9 if kind in ("dress", "skirt") else 6)
    P = V.reshape(kk, n, 3)
    if kind != "skirt":                                         # shoulders fall away from the neck, the neckline dips in front
        fall = np.exp(-(v / .10) ** 2)[:, None]; ax = np.abs(P[..., 0]); P[..., 2] -= fall * np.clip(ax - .055, 0, 1) * .42; P[..., 2] -= fall * np.clip(1 - ax / .075, 0, 1) * (.075 * (np.sin(t) < 0) + .015)[None]
    P[..., 2] -= .016 * v[:, None] ** 3 * (1 + np.sin(3 * t + ph))[None]; gridpiece(g, P.reshape(-1, 3), Q, m, M, .3, True)
    if kind in ("top", "short"):
        ls = min(room_ - .1, r.uniform(.50, .58)) if kind == "top" else r.uniform(.16, .22)
        for s in (-1, 1):
            u = np.linspace(0, 1, 17); c = np.stack([s * (.178 + .040 * np.minimum(1, u * 5) - .018 * u + .010 * np.sin(u * 5 + ph)), .010 * np.sin(u * 4 + ph + s) - .02 * u * r.uniform(-1, 1), -.108 - ls * u], 1); V, Q, *_ = tubegrid(g, c, np.interp(u, (0, .2, 1), (.022, .034, .026)), np.interp(u, (0, .15, 1), (.030, .050, .034)), m, M, ph + s, .22, 3); gridpiece(g, V, Q, m, M, .3, True)
def heap(g, M, r, a=.30, b=.22, h=.085):
    """a garment that slid off its hanger and was left lying"""
    n = 44; u = np.linspace(-1, 1, n); U, W = np.meshgrid(u, u); p = [r.uniform(0, 6.28) for _ in range(8)]; rho = np.sqrt(U ** 2 * .9 + W ** 2 * .9); e = np.clip(1 - rho ** 2.4, 0, 1)
    X = a * U * (1 + .16 * np.sin(3 * W + p[0])) + .035 * np.sin(6 * W + p[1]) + .018 * np.sin(13 * U + p[2]); Y = b * W * (1 + .22 * np.sin(2.4 * U + p[3])) + .030 * np.sin(7 * U + p[4]) + .014 * np.sin(12 * W + p[5]); rd = np.abs(np.sin(3.3 * U + 2.1 * np.sin(1.7 * W + p[6]))) ** 1.6 * .55 + np.abs(np.sin(4.6 * W + 1.6 * np.sin(2.2 * U + p[7]))) ** 1.8 * .45
    Z = .006 + h * e ** .6 * (.30 + .85 * rd) + .006 * np.abs(np.sin(9 * U + 8 * W)); V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([i, i + 1, i + 1 + n, i + n], 1); uv = np.stack([U, W], -1).reshape(-1, 2) * 1.1; g.add(V, F, g.k(cloth(r)), uv=uv[F].reshape(-1, 2), smooth=True, M=M)
'''
f = f[:i] + new + f[j:]
f = f.replace('LIN("6f4650"), LIN("4e323b"), .05)', 'LIN("4f2b37"), LIN("371d27"), .03)').replace('g.box((lx(x), y, h / 2), (a, b, h), w_, .008, S); g.box((lx(x), y, h + .004), (a - .04, b - .04, .008), carpet_mat("fas_plinth", LIN("55727a"), LIN("3f575f"), .12), .002, S)', 'g.box((lx(x), y, h / 2), (a, b, h), mat("fas_plinthside", LIN("56666f"), .5, 0, .3, .12, 3), .008, S); g.box((lx(x), y, h + .004), (a - .04, b - .04, .008), carpet_mat("fas_plinth", LIN("36525d"), LIN("253b45"), .06), .002, S)')
assert "fas_plinthside" in f and '"4f2b37"' in f
f = f.replace("for x, y, n in ((22.35, 3.9, 9), (20.4, 4.1, 6)): rail(g, S @ T((lx(x), y, 0)), r, n)", "for x, y, n in ((22.35, 3.9, 13), (20.4, 4.1, 9)): rail(g, S @ T((lx(x), y, 0)), r, n)\n    for x, y, a in ((22.05, 3.25, 20), (20.95, 2.75, 75), (20.75, 4.55, 130)): heap(g, S @ T((lx(x), y, .004)) @ R(0, 0, a), r)"); assert "heap(g, S" in f
open("fashion.py", "w", encoding="utf8", newline="\n").write(f)
