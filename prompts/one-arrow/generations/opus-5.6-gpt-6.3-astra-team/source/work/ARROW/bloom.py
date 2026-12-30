"""from the simulated rods to stiff split bamboo: open the flower round the lens, straight runs with sudden kinks, nothing in our arrow or in the lens"""
import numpy as np
WIDE = 2.1; LENS = np.array([-.037, .029])       # where the lens rides beside the shaft (y, z) in f640-660; strips on that side part like a curtain
def _ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _n(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def lens_at(ps):
    """the lens in the foe's frame when our point is p deep"""
    import cam, arrow as A, path; F = np.arange(596, 690, .5); p = np.array([(1 + A.FOE_K) * (path.tip(f)[0] - 64.) for f in F]); C = np.array([np.array(cam.at(f)['loc']) - np.array(A.foe_tip(f)) for f in F]); return np.stack([np.interp(ps, p, C[:, i]) for i in range(3)], -1)
def avoid(X, ps, R=.042):
    """nothing comes closer to the lens than about 3 cm: points flow round a soft ball"""
    q = X - lens_at(ps)[:, None, None]; D = np.linalg.norm(q, axis=-1, keepdims=True); w = np.exp(-(D / R) ** 2); return X + q / (D + 1e-3) * R * w * .9
def bloom(X, ps):
    """X (NS, K, n, 3): the sideways way of every strip grows more than linearly, most on the side of the lens; there the strips part and go by left and right of it"""
    X = X.astype('f8').copy(); O = X[:1, ..., 1:]; d = X[..., 1:] - O; r = np.linalg.norm(d, axis=-1, keepdims=True); q = _ss(.004, .034, r); L = LENS / np.linalg.norm(LENS)
    c = (d @ L)[..., None] / (r + 1e-9); c = _ss(.1, .9, c); d = d * (1 + (1.15 + 2.0 * c) * q)
    far = d[-1, :, 2:12].mean(1); rest = O[0, :, 2:12].mean(1); rest = rest / np.linalg.norm(rest, axis=-1, keepdims=True); far = far + rest * .035; ph = np.arctan2(far[:, 1], far[:, 0]) - np.arctan2(L[1], L[0]); ph = (ph + np.pi) % (2 * np.pi) - np.pi; pt = np.where(ph > 0, np.radians(46), np.radians(56)); u = np.abs(ph) / np.pi; new = np.sign(ph) * (pt + (np.pi - pt) * u ** np.where(ph > 0, 1.7, 1.25)); a = (new - ph)[None, :, None] * _ss(.004, .020, r[..., 0])
    ca, sa = np.cos(a), np.sin(a); d = np.stack([d[..., 0] * ca - d[..., 1] * sa, d[..., 0] * sa + d[..., 1] * ca], -1)
    # every slat really leaves our arrow: at least this far out along its own way, the further behind our point the more
    e = far / np.linalg.norm(far, axis=-1, keepdims=True); f = new - ph; e = np.stack([e[:, 0] * np.cos(f) - e[:, 1] * np.sin(f), e[:, 0] * np.sin(f) + e[:, 1] * np.cos(f)], -1); rg = np.random.default_rng(5); dist = np.maximum(ps[:, None, None] - X[..., 0] - rg.uniform(.0, .02, X.shape[1])[None, :, None], 0)
    want = rg.uniform(.20, .42, X.shape[1])[None, :, None] * dist * (1 - np.exp(-dist / .03)); lack = np.maximum(want - (d * e[None, :, None]).sum(-1), 0); d = d + lack[..., None] * e[None, :, None]; X[..., 1:] = O + d; return X
def smooth_t(a, sig):
    """calm in time: gauss over the samples (axis 0)"""
    h = int(3 * sig); w = np.exp(-.5 * (np.arange(-h, h + 1) / sig) ** 2); w /= w.sum(); e = np.concatenate([np.repeat(a[:1], h, 0), a, np.repeat(a[-1:], h, 0)]); return sum(w[i] * e[i:i + len(a)] for i in range(2 * h + 1))
def kinks(K, N, ds, seed=17):
    r = np.random.default_rng(seed); out = []
    for k in range(K):
        q = [0]
        while q[-1] < N - 1: q.append(min(N - 1, q[-1] + int(np.clip(r.lognormal(np.log(.110), .5), .040, .30) / ds)))
        out.append(np.array(q))
    return out
def stiffen(XX, S, cuts, KN, seed=18, stiff=.96):
    """XX (NS, K, N, 3) on the grid S; cuts[k] = piece borders; KN = kink places.  Directions, not positions, are made straight, then the strip is laid out again with its true length"""
    r = np.random.default_rng(seed); out = XX.copy(); ds = S[1] - S[0]; AM = np.radians(r.uniform(30, 58, XX.shape[1])); R0 = np.linalg.norm(XX[..., 1:] - XX[:1, ..., 1:], axis=-1)
    for k in range(XX.shape[1]):
        for a, b in zip(cuts[k], cuts[k][1:]):
            if b - a < 6: continue
            P = XX[:, k, a:b]; L = b - a; T = _n(np.gradient(P, axis=1)); w = _ss(.0035, .015, R0[:, k, a:b])[..., None]
            q = np.unique(np.concatenate([[a], KN[k][(KN[k] > a + 2) & (KN[k] < b - 3)], [b - 1]])) - a; seg = np.clip(np.searchsorted(q, np.arange(L), side='right') - 1, 0, len(q) - 2); D = _n(P[:, q[1:]] - P[:, q[:-1]]); m = _n((T * w).sum(1, keepdims=True) + 1e-9 * T[:, -1:])
            D = _n(.62 * D + .38 * m); D = _n(D * np.array([1., WIDE, WIDE])); D = _n(smooth_t(D, 5.)); j = r.normal(size=(len(q) - 1, 3)); j = j / np.linalg.norm(j, axis=-1, keepdims=True) * r.uniform(.02, .13, (len(q) - 1, 1)); D = _n(D + j[None]); Tn = _n(T * (1 - stiff * w) + D[:, seg] * stiff * w)
            am = AM[k]; ca = np.arccos(np.clip(Tn[..., :1], -1, 1)); cb = am * np.tanh(ca / am); yz = Tn[..., 1:] / (np.linalg.norm(Tn[..., 1:], axis=-1, keepdims=True) + 1e-9); Tn = np.concatenate([np.cos(cb), np.sin(cb) * yz], -1)      # a splinter leans out, it never bends over
            step = .5 * (Tn[:, 1:] + Tn[:, :-1]) * ds; up = np.concatenate([np.cumsum(step[:, ::-1], 1)[:, ::-1], 0 * step[:, :1]], 1)          # from point i to the last one
            Y = P[:, -1:] - up
            if b < XX.shape[2]: Y = Y + (P.mean(1, keepdims=True) - Y.mean(1, keepdims=True)) * _ss(.0, .004, R0[:, k, b - 1])[:, None, None]
            out[:, k, a:b] = Y
    return out
def clear(X, ps):
    """keep the strips outside our own arrow (coaxial, its point is p deep)"""
    d = ps[:, None, None] - X[..., 0]; env = np.interp(d, [-.002, .002, .012, .035, .060, .080, .100, 2.], [0, .0016, .0045, .0085, .0100, .0072, .0062, .0062]); r = np.linalg.norm(X[..., 1:], axis=-1); q = np.where(r < env * 1.3, env + (r / (env * 1.3 + 1e-9)) * env * .3, r); X = X.copy(); X[..., 1:] *= (q / (r + 1e-9))[..., None]; return X
