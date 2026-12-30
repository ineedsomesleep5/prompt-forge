"""numpy twin of the travelling steel in mats.py (bgr)"""
import numpy as np, cv2, os, math
def _ng(seed, n=512): return np.random.default_rng(seed).random((n, n)).astype('f4')
_G = {}
def rd(p):
    import OpenEXR
    c = OpenEXR.File(p).channels(); k = 'RGB' if 'RGB' in c else 'RGBA' if 'RGBA' in c else next(q for q in c if 'Combined' in q or q.endswith('RGB')); return np.asarray(c[k].pixels)[..., 2::-1].astype('f4')
def noise(x, y, seed=0, oc=3):
    s = 0; a = 1.; t = 0
    for o in range(oc):
        g = _G.setdefault(seed + o, _ng(seed + o)); q = x * 2 ** o + 31.7 * o; r = y * 2 ** o + 17.3 * o; i, j = np.floor(q).astype(int), np.floor(r).astype(int); u, v = q - i, r - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); n = 512
        s = s + a * ((g[j % n, i % n] * (1 - u) + g[j % n, (i + 1) % n] * u) * (1 - v) + (g[(j + 1) % n, i % n] * (1 - u) + g[(j + 1) % n, (i + 1) % n] * u) * v); t += a; a *= .5
    return (s / t - .5) * 1.5 + .5
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def nrm(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
_E = {}
def env(name):
    if name in _E: return _E[name]
    p = 'work/ARROW/pan' + name[3:] + '.exr'
    if os.path.exists(p): E = rd(p)
    else:       # stand-in until the panorama is rendered: castle picture ahead, dusk sky, blue snow, dark trees
        H, W = 768, 1536; el = (np.linspace(90, -90, H))[:, None]; az = np.linspace(180, -180, W)[None]; E = np.zeros((H, W, 3), 'f4'); sky = np.array([.42, .34, .28]) * (.55 + .5 * np.exp(-np.maximum(el, 0) / 18))[..., None]; snow = np.array([.26, .20, .155]) * np.ones_like(el)[..., None]; E[:] = np.where(el[..., None] > 0, sky, snow)
        tr = 3 + 7 * noise(np.linspace(0, 160, W), np.zeros(W), 9, 3); E[(el < tr[None]) & (el > -1.5)] = (.035, .028, .022); m = rd('work/ARROW/m3a.exr'); h = int(36 / 180 * H); w = int(72 / 360 * W); y0 = int((90 - 29) / 180 * H); x0 = W // 2 - w // 2; E[y0:y0 + h, x0:x0 + w] = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
    E = np.minimum(E, 14.); s = E.shape[1] / 360 * .9; E = cv2.GaussianBlur(np.concatenate([E, E, E], 1), (0, 0), s)[:, E.shape[1]:2 * E.shape[1]]; _E[name] = E; return E
def look(E, R):
    H, W = E.shape[:2]; u = (.5 - np.arctan2(R[:, 1], R[:, 0]) / (2 * np.pi)) * W; v = (.5 - np.arcsin(np.clip(R[:, 2], -1, 1)) / np.pi) * H; u = (u % W).astype('f4'); v = np.clip(v, 0, H - 1.01).astype('f4'); n = len(u); m = -n % 1000; q = lambda a: np.pad(a, (0, m)).reshape(-1, 1000); return cv2.remap(np.concatenate([E, E[:, :2]], 1), q(u), q(v), cv2.INTER_LINEAR).reshape(-1, 3)[:n]
def calm(e):      # on the flats the fires are a satin sheen, only the bevel shows them hot
    L = (e @ np.array([.0722, .7152, .2126], 'f4'))[:, None]; q = e / (1 + 2.4 * np.maximum(L - .24, 0)); l = L / (1 + 2.4 * np.maximum(L - .24, 0)); return (q * .52 + l * .48) * np.array([1.07, .97, .90], 'f4')
def shade(d, N, I, M, f):
    x, y = d['uv'][:, 0] * 1000, d['uv'][:, 1] * 1000; sd = np.sign(d['P'][:, 1]); up = np.sign(d['P'][:, 2]); wy = np.abs(y); u = wy / (wy + d['dist'] + 1e-3); ed, tt, fo = d['edge'], d['tt'], d['forge']
    # shape the lens cannot see in the outline but in the mirror: hollow-to-convex grind across, planishing waves along
    n1 = noise(x / 11, y / 9, 1, 2) - .5; n2 = noise(x / 14 + 9, y / 7, 2, 2) - .5; n3 = noise(x / 4.2, y / 3.1, 3, 2) - .5; n4 = noise(x / 3.4, y / 4.4 + 5, 4, 2) - .5
    wh = noise(x / .55 + y * .25, y / 9, 5, 3); wl = noise(x / .16 + y * .1, y / 6, 6, 2)      # whetstone, across the flat
    ty = sd * (.30 * (u - .45)) + .20 * n1 + .07 * n3; tx = .16 * n2 + .06 * n4 + .11 * (wh - .5) + .07 * (wl - .5)
    T = np.stack([tx, ty, 0 * tx], -1) * (1 - ed)[:, None]; n = nrm(N + T @ M.T); c = -(I * n).sum(1, keepdims=True); R = I + 2 * np.maximum(c, .02) * n; R = nrm(R); E = env('envb' if 470 < f < 650 else 'envc' if f >= 650 else 'enva'); e = calm(look(E, R))
    oxi = ss(.34, .92, .5 + .85 * (noise(x / 9, y / 6, 7, 5) - .5) + .75 * (tt - .52) + .34 * (.42 - u) + .22 * (wh - .5)); a = .74 * (1 - .80 * oxi) * (.66 + .66 * wh); base = np.array([.98, .97, .95]); tint = np.array([.92, .93, .95]); col = e * (a * 1.)[:, None] * (base * (1 - oxi[:, None]) + tint * oxi[:, None])
    scr = ss(.80, .86, noise(x / 1.3 + y * .9, y / 14, 11, 2)); col = col * (1 + .9 * scr)[:, None]; pit = ss(.74, .80, noise(x / .8, y / .8, 12, 2)) * ss(.3, .8, tt); col = col * (1 - .75 * pit)[:, None]
    bn = noise(x / 6.5, y * 0 + sd * 3, 21, 3); be = ss(.30, .62, ed); rim = look(E, nrm(R + np.array([0, 0, .25]))); col = col * (1 - be[:, None]) + be[:, None] * rim * ((.5 + wh) * (.16 + 1.25 * ss(.36, .70, bn)))[:, None]
    rd = np.interp(f, [530, 542, 576, 588, 603, 614], [0, .30, .35, 1, 1, 0]); hf = d['half']; br = .30 + 1.1 * ss(.34, .68, bn); cold = be * (1 - hf) * br * 1.55 + .34 * ss(-.035, -.008, -u); fire = be * hf * br * 1.2 + hf * (1 - be) * (1 - .8 * oxi) * (.12 + .88 * ss(.30, .78, wh)) * (.15 + .47 * ss(-1., -.25, -tt)); col = col + rd * (cold[:, None] * np.array([1., .86, .70]) + fire[:, None] * np.array([.14, .43, 1.]))
    if f >= 768:
        L = _E.setdefault('last', rd('publish/tex/ARROW/mirror_last.exr')); w1 = noise(x / 13.3, y / 9, 31, 2) - .5; w2 = noise(x / 4.8, y / 3.6, 32, 2) - .5; h_, w_ = L.shape[:2]; U = x / 62. + .25 * (R[:, 0] * 0) + .20 * w1 + .08 * w2; V = u + .25 * w1 + .13 * w2; px = L[(np.clip(1 - V, 0, 1) * (h_ - 1)).astype(int), (np.clip(U, 0, 1) * (w_ - 1)).astype(int)]; k = (sd < 0) * .87; k = k[:, None]; col = col * (1 - k) + k * px * (.55 + .6 * wh)[:, None]
    col = col * (1 - fo[:, None]) + fo[:, None] * (.030 + .10 * e); return col.astype('f4')
