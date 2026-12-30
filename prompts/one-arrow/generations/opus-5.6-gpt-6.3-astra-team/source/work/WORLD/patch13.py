p="work/WORLD/ground_sim.py"; s=open(p,encoding="utf-8").read()
s=s.replace("pn = field(lambda x, y: fbm(x / 1.25, y / .85, 58, 3), .04)","pn = field(lambda x, y: fbm((x * .83 + y * .55 + .35 * fbm(x / .5, y / .5, 33, 3)) / 1.25, (y * .83 - x * .55 + .35 * fbm(x / .5, y / .5, 35, 3)) / .8, 58, 4), .03)")
s=s.replace("np.clip(hol * 4 + (M > .5) * wet * .8, 0, 1)","np.clip(hol * 4 + (M > .5) * np.clip((wet - .62) * 4, 0, 1), 0, 1)")
open(p,"w",encoding="utf-8").write(s)
p="core/snow.py"; s=open(p,encoding="utf-8").read()
a=s.index("def _seen("); b=s.index("def flakes(S):")
s=s[:a]+'''def _seen(cams, p, v, rmax, every=1):
    """closest distance while inside the picture (+ margin), first / last such frame. p sorted by x"""
    F, L, W, R, U, l, T = cams; n = len(p); best = np.full(n, 1e9, np.float32); a = np.full(n, 9999, np.int32); b = np.zeros(n, np.int32); allm = np.full(n, 1e9, np.float32); x0 = p[:, 0]; vm = np.abs(v[:, 0]).max() if n else 0
    for k in range(0, len(F), every):
        t = T[k]; i0, i1 = np.searchsorted(x0, (L[k, 0] - rmax - vm * t, L[k, 0] + rmax + vm * t)); q = p[i0:i1]
        if i1 <= i0: continue
        d = (q + v[i0:i1] * np.float32(t) - L[k].astype(np.float32)); w = d @ W[k].astype(np.float32); r2 = (d * d).sum(1); m = np.nonzero((r2 < rmax * rmax) & ((w > .02) | (r2 < .09)))[0]
        if not len(m): continue
        d, w, r = d[m], w[m], np.sqrt(r2[m]); x = np.abs(d @ R[k].astype(np.float32)); y = np.abs(d @ U[k].astype(np.float32)); tx = 18 / l[k]; ok = (w > .02) & (x < w * tx * 1.12 + .06) & (y < w * tx * .5625 * 1.12 + .06); ii = m + i0
        allm[ii] = np.minimum(allm[ii], r); j = ii[ok]; best[j] = np.minimum(best[j], r[ok]); a[j] = np.minimum(a[j], F[k]); b[j] = np.maximum(b[j], F[k])
    return best, a, b, allm
VERSION = 5              # raise it when the numbers above or the choice below change
'''+s[b:]
s=s.replace('here = open(__file__, "rb").read(); h = hashlib.md5(here + open','h = hashlib.md5(repr((VERSION, DENS, STEP, FALL, WIND.tolist())).encode() + open')
s=s.replace("        p = cloud(r, DENS[nm] if nm != \"far\" else DENS[nm], seed); g =","        p = cloud(r, DENS[nm], seed).astype(np.float32); p = p[np.argsort(p[:, 0], kind='stable')]; EV = 4 if nm == 'far' else 1; g =")
s=s.replace("best, a, b, allm = _seen(cams, p, v, r + (0 if nm == \"near\" else .3))","v = v.astype(np.float32); best, a, b, allm = _seen(cams, p, v, r + (0 if nm == \"near\" else .3), EV)")
s=s.replace('a, b = D[nm + "_a"] - STEP - 1, D[nm + "_b"] + STEP + 1','a, b = D[nm + "_a"] - 9, D[nm + "_b"] + 9')
open(p,"w",encoding="utf-8").write(s)
