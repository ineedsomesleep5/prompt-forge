"""rods -> strips, fibres, flakes, dust, silk, feathers.  writes publish/arrow/<PART>.pc2 (foe frame, one sample per ps) + work/ARROW/split_topo.npz
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe work/ARROW/split_mesh.py"""
import numpy as np, struct, time, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'core'); import arrow as A
t00 = time.time(); Z = np.load('work/ARROW/split.npz'); X = Z['x'].astype('f8'); ps = Z['ps']; s = Z['s']; K1, K2 = int(Z['K1']), int(Z['K2']); K = K1 + K2; NS = len(ps); n = len(s); V = 55. * (1 + A.FOE_K); bro = Z['bro']; snf = Z['sn'][-1]; pairs = Z['pairs']; rg = np.random.default_rng(3)
NODES = (.285, .53, .775); topo = {}; ang2 = lambda q: (q + np.pi) % (2 * np.pi) - np.pi
def shaft_r(q):
    r = A.R * (1 + .02 * np.sin(q * 5 + 1))
    for k in NODES: d = q - k; r = r + 3.4e-4 * np.exp(-(d / .0011) ** 2) + 2.2e-4 * np.exp(-((d + .0032) / .0016) ** 2) - 2.0e-4 * np.exp(-((d - .0022) / .0013) ** 2)
    return r
def up2(a):          # smooth 2x along axis 1 (nodes)
    e = np.concatenate([2 * a[:, :1] - a[:, 1:2], a, 2 * a[:, -1:] - a[:, -2:-1]], 1); m = (-e[:, :-3] + 9 * e[:, 1:-2] + 9 * e[:, 2:-1] - e[:, 3:]) / 16; o = np.empty((a.shape[0], 2 * a.shape[1] - 1) + a.shape[2:]); o[:, 0::2] = a; o[:, 1::2] = m; return o
sys.path.insert(0, 'work/ARROW'); import bloom as BL
# when does ring i of rod k come free (p)
free = np.full((K, n), 9.)
for q, (a, b) in enumerate(pairs):
    first = np.where(bro[:, q].any(0), ps[np.argmax(bro[:, q], 0)], 9.); free[a] = np.minimum(free[a], first); free[b] = np.minimum(free[b], first)
# neighbours that stay together: slats of 1.2 - 4 mm instead of 31 equal noodles
G1, G2 = (3, 1, 2, 1, 3, 1, 1, 2, 1, 3, 1, 1), (2, 1, 2, 1, 1, 2, 1, 1); assert sum(G1) == K1 and sum(G2) == K2, (K1, K2)
def grp(sz, o): st = np.cumsum((0,) + sz[:-1]) + o; return st, st + np.array(sz) // 2
a1, m1 = grp(G1, 0); a2, m2 = grp(G2, K1); mid = np.concatenate([m1, m2]); Bo1, Bo2 = Z['B1'][a1], Z['B2'][a2 - K1]; free = np.stack([free[a:a + z].min(0) for a, z in zip(np.concatenate([a1, a2]), G1 + G2)]); snf = snf[mid]; X = X[:, mid]; K1, K2 = len(G1), len(G2); K = K1 + K2
if np.abs(X[-1]).max() < 1e-9: X[-1] = X[-2]
X = BL.bloom(X, ps); S = np.linspace(s[0], s[-1], 2 * n - 1); N = len(S); XX = np.stack([up2(X[j]) for j in range(NS)])
# do not smooth across a snapped place
for k, i in zip(*np.nonzero(snf)): XX[:, k, 2 * i + 1] = X[:, k, i] + (X[:, k, i] - X[:, k, max(i - 1, 0)]) * .5
KN = BL.kinks(K, N, S[1] - S[0]); XX = BL.stiffen(XX, S, [[0] + [2 * i + 1 for i in np.nonzero(snf[k])[0]] + [N] for k in range(K)], KN); XX = BL.avoid(BL.clear(XX, ps), ps); np.savez('work/ARROW/centre.npz', x=XX.astype('f4'), ps=ps, K1=K1)
if 'look' in sys.argv: raise SystemExit(f'centre lines {time.time() - t00:.1f} s')
def norm(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
Tn = np.gradient(XX, axis=2); Tn = norm(Tn)
# parallel transport from the nock end forward
def frames():
    F1 = np.empty_like(XX); th = np.arctan2(XX[0, :, -1, 2], XX[0, :, -1, 1]); n0 = np.stack([0 * th, np.cos(th), np.sin(th)], -1); N_ = np.broadcast_to(n0, (NS, K, 3)).copy(); t = Tn[:, :, -1]; N_ = norm(N_ - (N_ * t).sum(-1, keepdims=True) * t); F1[:, :, -1] = N_
    for i in range(N - 2, -1, -1):
        a, b = Tn[:, :, i + 1], Tn[:, :, i]; v = np.cross(a, b); c = (a * b).sum(-1, keepdims=True); N_ = N_ * c + np.cross(v, N_) + v * (v * N_).sum(-1, keepdims=True) / (1 + c + 1e-9); N_ = norm(N_ - (N_ * b).sum(-1, keepdims=True) * b); F1[:, :, i] = N_
    return F1
F1 = frames(); F2 = np.cross(Tn, F1)
def local(k, i, P):      # rest points -> coordinates in the rest frame of rod k ring i
    d = P - XX[0, k, i]; return np.stack([(d * Tn[0, k, i]).sum(-1), (d * F1[0, k, i]).sum(-1), (d * F2[0, k, i]).sum(-1)], -1)
def world(j, k, i, q): return XX[j, k, i] + Tn[j, k, i] * q[..., 0:1] + F1[j, k, i] * q[..., 1:2] + F2[j, k, i] * q[..., 2:3]
free = np.clip(free, s[None] - .035, s[None] + .06)
class Part:
    def __init__(c, name): c.name = name; c.nv = 0; c.f = []; c.m = []; c.at = {}; c.ev = []
    def add(c, faces, nv, mat, ev, **at):
        faces = np.asarray(faces); c.f.append(faces + c.nv); c.m.append(np.full(len(faces), mat)); c.ev.append(ev)
        for k, x in at.items(): c.at.setdefault(k, []).append((c.nv, np.asarray(x, 'f4')))
        c.nv += nv
    def save(c):
        with open(f'publish/arrow/{c.name}.pc2', 'wb') as fh:
            fh.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, c.nv, 0., 1., NS)); rest = None
            for j in range(NS):
                v = np.concatenate([e(j).reshape(-1, 3) for e in c.ev]).astype('<f4'); rest = v if j == 0 else rest
                if not np.isfinite(v).all(): raise SystemExit(c.name + ' nan')
                fh.write(v.tobytes())
        topo[c.name + '_v'] = rest; topo[c.name + '_f'] = np.concatenate(c.f); topo[c.name + '_m'] = np.concatenate(c.m)
        for k, L in c.at.items():
            d = L[0][1].shape[1:]; x = np.zeros((c.nv,) + d, 'f4')
            for o, y in L: x[o:o + len(y)] = y
            topo[c.name + '_a_' + k] = x
        print(c.name, 'verts', c.nv, 'faces', len(topo[c.name + '_f']), round(time.time() - t00, 1), 's', flush=True)
def gridf(nu, nv, wrap=False):
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing='ij'); j2 = (j + 1) % nv; return np.stack([i * nv + j, i * nv + j2, (i + 1) * nv + j2, (i + 1) * nv + j], -1).reshape(-1, 4)
# ------------------------------------------------------------ strips
B1 = np.stack([np.interp(S, s, b) for b in Bo1]); B2 = np.stack([np.interp(S, s, b) for b in Bo2])
fine = lambda m, amp: amp * (rg.normal(size=(m, N)) + .8 * np.roll(rg.normal(size=(m, N)), 1, 1)); spike = lambda m: .16 * rg.normal(size=(m, N)) * (rg.random((m, N)) < .10); B1 = B1 + fine(K1, .034) + spike(K1); B2 = B2 + fine(K2, .05) + spike(K2)      # torn, not cut
rb = lambda q, a: .00335 + 1.2e-4 * np.sin(9 * a + q * 40) + 8e-5 * np.sin(23 * a - q * 170)       # wavy border between outer and inner layer
st = Part('STRIPS'); wid = np.zeros((K, N)); side = {}
for k in range(K):
    out = k < K1; B = B1 if out else B2; q = k if out else k - K1; m = K1 if out else K2; lo = B[q]; hi = B[(q + 1) % m] + (2 * np.pi if q == m - 1 else 0); w = np.maximum(hi - lo, 0); c = .5 * (lo + hi); wid[k] = w
    e0 = rg.uniform(0, .010); taper = np.clip((S - S[0] - e0 * rg.random()) / (.004 + .012 * rg.random()), .0, 1) ** .7; cut = [0] + [2 * i + 1 for i in np.nonzero(snf[k])[0]] + [N]
    for a_, b_ in zip(cut, cut[1:]):
        if b_ - a_ < 4: continue
        ii = np.arange(a_, b_); L = len(ii); tp = np.ones(L)
        if a_ > 0: tp *= np.clip((np.arange(L) + .15) / (3 + 9 * rg.random()), 0, 1) ** .8
        if b_ < N: tp *= np.clip((np.arange(L)[::-1] + .15) / (3 + 9 * rg.random()), 0, 1) ** .8
        W_ = (w[ii] * .5 * tp)[:, None]; C = c[ii][:, None]; Sq = S[ii][:, None]; ro = (lambda a: shaft_r(Sq) * (1 + .006 * np.sin(3 * a + 1))) if out else (lambda a: rb(Sq, a)); ri = (lambda a: rb(Sq, a)) if out else (lambda a: .00185 + 1.0e-4 * np.sin(5 * a + Sq * 60)); u = np.linspace(-1, 1, 6)[None]; v = np.linspace(0, 1, 4)[None]
        def put(ang, r, mat, flip, **at):
            P = np.stack([np.broadcast_to(Sq, r.shape), r * np.cos(ang), r * np.sin(ang)], -1); lc = local(k, ii[:, None], P); f = gridf(L, r.shape[1]); f = f[:, ::-1] if flip else f
            st.add(f, r.size, mat, (lambda j, lc=lc, k=k, ii=ii: world(j, k, ii[:, None], lc)), rest=P.reshape(-1, 3) * (-1, 1, 1), ftk=np.full(r.size, k / K), **at)
        a_o = C + u * W_; put(a_o, ro(a_o) + 0 * a_o, 0 if out else 1, True); a_i = C + u * W_; put(a_i, ri(a_i) + 0 * a_i, 1, False)
        for sg in (-1, 1):
            al = C + sg * W_ + 0 * v; r1, r0 = ro(al), ri(al); rr = r0 + (r1 - r0) * v; al = al + sg * .02 * np.sin(np.pi * v) * np.sin(Sq * 900 + k); put(al, rr, 1, sg < 0)
st.save()
# ------------------------------------------------------------ fibres
def tubes(P, r, sides=3):
    """P (m, q, 3) -> verts (m, q, sides, 3)"""
    T = norm(np.gradient(P, axis=1)); ref = np.where(np.abs(T[..., :1]) > .9, np.array([0., 1., 0.]), np.array([1., 0., 0.])); a = norm(np.cross(T, ref)); b = np.cross(T, a); w = np.linspace(0, 2 * np.pi, sides, endpoint=False); return P[:, :, None] + (a[:, :, None] * np.cos(w)[None, None, :, None] + b[:, :, None] * np.sin(w)[None, None, :, None]) * r[..., None, None]
def tubef(m, q, sides=3): f = gridf(q, sides, True); return (f[None] + (np.arange(m) * q * sides)[:, None, None]).reshape(-1, 4)
Q = 9; un = np.linspace(0, 1, Q)
def gap(j, k, i, sg):
    m = np.where(k < K1, K1, K2); base = np.where(k < K1, 0, K1); nb = base + (k - base + sg) % m; d = XX[j, k, i] - XX[j, nb, i]; d0 = XX[0, k, i] - XX[0, nb, i]; return np.linalg.norm(d - d0, axis=-1), nb
def border(k, i, sg):
    """rest point on the side face of rod k"""
    o = k < K1; q = np.where(o, k, k - K1); m = np.where(o, K1, K2); B = np.where(o[:, None], B1[np.minimum(q, K1 - 1)], B2[np.minimum(q, K2 - 1)]); Bn = np.where(o[:, None], B1[np.minimum((q + 1) % K1, K1 - 1)], B2[np.minimum((q + 1) % K2, K2 - 1)]) + (2 * np.pi * (q == m - 1))[:, None]; al = np.where(sg > 0, Bn[np.arange(len(k)), i], B[np.arange(len(k)), i]); return al
def hairs(M, Lr, rr, seed):
    r = np.random.default_rng(seed); k = r.integers(0, K, M); i = r.integers(2, N - 2, M); h = r.random(M); kn = np.array([KN[a][min(len(KN[a]) - 1, 1 + int(b * (len(KN[a]) - 1)))] for a, b in zip(k, r.random(M))]); i = np.where(h < .42, np.clip(kn + np.rint(r.normal(0, 1.6, M)).astype(int), 2, N - 3), np.where(h < .56, r.integers(2, 16, M), i))          # torn brushes at the kinks and at the ends
    sg = r.choice([-1, 1], M); L = np.exp(r.uniform(np.log(Lr[0]), np.log(Lr[1]), M)); dr = np.where(r.random(M) < .75, -1, 1); al = border(k, i, sg); R_ = np.where(k < K1, r.uniform(.0031, .0042, M), r.uniform(.0019, .0030, M)); P = np.stack([S[i], R_ * np.cos(al), R_ * np.sin(al)], -1); lc = local(k, i, P)
    idx = np.clip(i[:, None] + dr[:, None] * un[None] * L[:, None] / (S[1] - S[0]), 0, N - 1.001); i0 = idx.astype(int); fr_ = (idx - i0)[..., None]; A_ = L * r.uniform(.10, .75, M); ph = r.uniform(0, 6.28, M); wv = r.uniform(.5, 2.2, M); lift = r.uniform(.2, 1., M); rad = (np.exp(r.uniform(np.log(rr[0]), np.log(rr[1]), M)))[:, None] * (1 - .75 * un[None] ** 2); curl = r.normal(0, .5, (M, 3))
    def ev(j):
        g, _ = gap(j, k, i, sg); op = np.clip((g - 2e-4) / .0035, 0, 1); op = op * op * (3 - 2 * op); kk = k[:, None]
        c = XX[j, kk, i0] * (1 - fr_) + XX[j, kk, i0 + 1] * fr_; e1 = F1[j, kk, i0]; e2 = F2[j, kk, i0]; T_ = Tn[j, kk, i0]; u2 = un[None] ** 1.7 * (op * A_)[:, None]; wob = np.sin(wv[:, None] * un[None] * 6 + ph[:, None] + 6 * ps[j]) * un[None] * (op * L)[:, None] * .07
        c = c + e1 * (lc[:, None, 1:2] + (u2 * lift[:, None] + wob)[..., None]) + e2 * (lc[:, None, 2:3] + ((u2 * (1 - .4 * lift[:, None])) * sg[:, None] + wob * .6)[..., None]) - T_ * (dr[:, None] * u2 * .28)[..., None] + curl[:, None] * ((op * L * .25)[:, None] * un[None] ** 2)[..., None]
        return tubes(c, rad)
    return ev, M * Q * 3, M, rad
fb = Part('FIBRES')
for M, Lr, rr, sd in ((4600, (.004, .026), (3.2e-5, 8.0e-5), 5), (3200, (.015, .075), (4e-5, 1.1e-4), 6), (620, (.03, .15), (8e-5, 2.6e-4), 7)):
    ev, nv, m_, _ = hairs(M, Lr, rr, sd); fb.add(tubef(M, Q), nv, 0, ev, frr=np.repeat(np.random.default_rng(sd).random(M), Q * 3), u=np.tile(np.repeat(un, 3), M))
def bridges(M, seed):
    r = np.random.default_rng(seed); k = r.integers(0, K, M); sg = r.choice([-1, 1], M); L = np.exp(r.uniform(np.log(.008), np.log(.05), M)); i1 = r.integers(2, N - 30, M); i2 = np.minimum(i1 + (L / (S[1] - S[0])).astype(int) + 1, N - 2); L = S[i2] - S[i1]; _, nb = gap(0, k, i1, sg); al = border(k, i1, sg); al2 = border(nb, i2, -sg); R_ = np.where(k < K1, r.uniform(.0031, .0042, M), r.uniform(.0019, .0030, M))
    P1 = np.stack([S[i1], R_ * np.cos(al), R_ * np.sin(al)], -1); P2 = np.stack([S[i2], R_ * np.cos(al2), R_ * np.sin(al2)], -1); l1, l2 = local(k, i1, P1), local(nb, i2, P2); st_ = 1.02 + .10 * r.random(M) ** 2; D = np.stack([np.linalg.norm(world(j, nb, i2, l2) - world(j, k, i1, l1), axis=-1) for j in range(NS)]); over = D > (L * st_)[None]; jb = np.where(over.any(0), np.argmax(over, 0), NS + 5); pb = np.where(jb < NS, ps[np.minimum(jb, NS - 1)], 99.); rad = np.exp(r.uniform(np.log(2e-5), np.log(6.5e-5), M)); cut = r.uniform(.25, .75, M); curl = r.normal(0, 1, (M, 2, 3)); ph = r.uniform(0, 6.28, M)
    def half(which):
        kk, ii, lc = (k, i1, l1) if which == 0 else (nb, i2, l2); frac = cut if which == 0 else 1 - cut
        def ev(j):
            a, b = world(j, k, i1, l1), world(j, nb, i2, l2); jj = np.minimum(j, jb - 1).clip(0); p, q = (a, b) if which == 0 else (b, a); u = (un[None] * frac[:, None])[..., None]; d = np.linalg.norm(q - p, axis=-1); slack = np.sqrt(np.maximum(L ** 2 * 1.0004 - d ** 2, 0)) * .5; bow = norm(np.cross(q - p, np.array([.3, .5, .8]))); line = p[:, None] + (q - p)[:, None] * u + bow[:, None] * (slack[:, None] * np.sin(np.pi * un[None] * frac[:, None]))[..., None]
            tau = np.clip((ps[j] - pb) / .02, 0, 1); tau = (tau * tau * (3 - 2 * tau))[:, None, None]; ax = Tn[j, kk, ii] * (1 if which == 0 else -1); e1, e2 = F1[j, kk, ii], F2[j, kk, ii]; l = (L * frac)[:, None] * un[None]; bend = l ** 1.6 / (L * frac)[:, None] ** .6
            free_ = p[:, None] + ax[:, None] * (l * .8)[..., None] + (e1[:, None] * .45 + curl[:, which][:, None] * .28 + e2[:, None] * .2) * bend[..., None] + (e1[:, None] * np.sin(9 * un[None] + ph[:, None])[..., None] * .06 * bend[..., None]); return tubes(line * (1 - tau) + free_ * tau, np.repeat(rad[:, None], Q, 1) * (1 - .5 * un[None]))
        return ev
    for h in (0, 1): fb.add(tubef(M, Q), M * Q * 3, 0, half(h), frr=np.repeat(r.random(M), Q * 3), u=np.tile(np.repeat(un, 3), M))
bridges(1300, 9); fb.save()
# ------------------------------------------------------------ flakes, splinters, dust
def quat(ax, an): return np.concatenate([np.cos(an / 2)[..., None], ax * np.sin(an / 2)[..., None]], -1)
def rot(ax, an, v): c, s_ = np.cos(an)[..., None], np.sin(an)[..., None]; return v * c + np.cross(ax, v) * s_ + ax * (ax * v).sum(-1, keepdims=True) * (1 - c)
db = Part('DEBRIS')
def ballistic(M, shape, faces, seed, vr, va, drag, spin, mat, start, size, on=True):
    """shape (q,3) unit body, size (M,3)"""
    r = np.random.default_rng(seed); i = r.integers(0, N, M); k = r.integers(0, K1, M); al = border(k, i, np.ones(M, int)) + r.normal(0, .1, M); rad = start(r, M); P0 = np.stack([S[i], rad * np.cos(al), rad * np.sin(al)], -1); p0 = np.interp(np.arange(N), np.arange(0, N, 2), np.arange(n))[i].astype(int); p0 = free[k, p0] + r.exponential(.006, M); p0 = np.where(r.random(M) < .12, p0 + r.exponential(.15, M), p0)
    e = np.stack([0 * al, np.cos(al), np.sin(al)], -1); tn = np.stack([0 * al, -np.sin(al), np.cos(al)], -1); v = e * np.abs(r.normal(vr[0], vr[1], M))[:, None] + tn * r.normal(0, vr[1] * .5, M)[:, None]; v[:, 0] = r.normal(va[0], va[1], M); dg = drag * np.exp(r.normal(0, .5, M)); ax = norm(r.normal(size=(M, 3))); om = r.normal(0, spin, M)
    body = np.zeros((M, len(shape), 3)); q = shape[None] * size[:, None]; body = np.stack([q[..., 0], q[..., 1] * np.cos(al)[:, None] - q[..., 2] * np.sin(al)[:, None], q[..., 1] * np.sin(al)[:, None] + q[..., 2] * np.cos(al)[:, None]], -1)
    def ev(j):
        t = np.maximum(ps[j] - p0, 0) / V; d = v * ((1 - np.exp(-dg * t)) / dg)[:, None]; b = rot(np.broadcast_to(ax[:, None], body.shape), np.broadcast_to((om * t)[:, None], body.shape[:2]), body); vis = np.clip(ps[j] - p0 + .012, 0, .001) / .001 if not on else np.ones(M); return P0[:, None] + d[:, None] + b * vis[:, None, None]
    db.add((faces[None] + (np.arange(M) * len(shape))[:, None, None]).reshape(-1, 4), M * len(shape), mat, ev, frr=np.repeat(r.random(M), len(shape)), rest=(P0[:, None] + body).reshape(-1, 3) * (-1, 1, 1))
# curved lacquer chip 5x3x2
gx, gy = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 4), indexing='ij'); jg = 1 + .25 * np.sin(gx * 5 + gy * 3); top = np.stack([gx * jg, 0 * gx - gy ** 2 * .35, gy * (1 - .35 * gx ** 2)], -1).reshape(-1, 3); chip = np.concatenate([top + (0, .16, 0), top]); f1 = gridf(5, 4); rim = [*range(0, 4), *range(7, 20, 4), *range(18, 15, -1), *range(12, 0, -4)]; chf = np.concatenate([f1[:, ::-1], f1 + 20, np.array([[a, b, b + 20, a + 20] for a, b in zip(rim, rim[1:] + rim[:1])])])
r0 = np.random.default_rng(1); M = 2600; L_ = np.exp(r0.uniform(np.log(.0007), np.log(.0048), M)); ballistic(M, chip, chf, 21, (11, 9), (-4, 6), 210, 900, 0, lambda r, M: np.full(M, A.R + 2e-5), np.stack([L_, np.minimum(L_, .0009) * .35, np.minimum(L_ * .26, .00055)], -1))
# short flat shards that spin free: lacquer on one side, flesh on the other, torn ends
def slab(M, seed, Lr, Wr, Tr, v, va, drag, spin):
    global r0
    L_, W_, T_ = [np.exp(r0.uniform(np.log(a), np.log(b), M)) for a, b in (Lr, Wr, Tr)]; x = np.array([-1, -.82, -.3, .35, .80, 1.]); j = np.array([.25, .85, 1., .95, .7, .12]); V_ = np.stack([np.stack([np.full(4, a), np.array([-1, 1, 1, -1.]), np.array([-b, -b, b, b])], -1) for a, b in zip(x, j)]); F_ = gridf(6, 4, True); q = np.arange(len(F_)) % 4
    sz = np.stack([L_, T_, W_], -1)
    for side_, mt in ((q == 1, 0), (q != 1, 1)): ballistic(M, V_.reshape(-1, 3), F_[side_], seed, v, va, drag, spin, mt, lambda r, M: np.full(M, A.R - 3e-4), sz, on=False)
slab(260, 25, (.004, .019), (.0003, .0011), (1.2e-4, 3.2e-4), (12, 9), (-5, 9), 150, 420); slab(800, 26, (.0015, .007), (.0002, .0006), (.8e-4, 2e-4), (13, 10), (-5, 10), 190, 700)
spk = np.concatenate([np.stack([np.full(4, x), w * np.array([1, -1, -1, 1.]), w * np.array([1, 1, -1, -1.])], -1) for x, w in ((-1, .15), (-.6, 1), (.3, .8), (1, .1))]); spf = gridf(4, 4, True); M = 3600; L_ = np.exp(r0.uniform(np.log(.0006), np.log(.011), M)); th_ = np.exp(r0.uniform(np.log(2.5e-5), np.log(1.6e-4), M)) * np.clip(L_ / .002, .5, 1.3); ballistic(M, spk, spf, 22, (13, 11), (-6, 12), 220, 1300, 1, lambda r, M: r.uniform(.002, .0041, M), np.stack([L_, th_, th_], -1), on=False)
octa = np.array([[1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]); of = np.array([[0, 1, 4, 4], [1, 2, 4, 4], [2, 3, 4, 4], [3, 0, 4, 4], [1, 0, 5, 5], [2, 1, 5, 5], [3, 2, 5, 5], [0, 3, 5, 5]]); M = 24000; L_ = np.exp(r0.normal(np.log(7.5e-5), .6, M)); ballistic(M, octa, of, 23, (17, 15), (-8, 16), 330, 800, 1, lambda r, M: r.uniform(.002, .0042, M), np.stack([L_ * r0.uniform(1, 2.5, M), L_, L_], -1), on=False); db.save()
# ------------------------------------------------------------ silk bindings
sk = Part('SILK'); maxr = np.hypot(XX[..., 1], XX[..., 2])[:, :K1].max(1)      # (NS, N)
def binding(s0, s1, r0_, pitch, npc, seed, lag):
    r = np.random.default_rng(seed); turns = (s1 - s0) / pitch; edges = np.concatenate([[0], np.sort(r.uniform(0, turns, npc - 1)), [turns]])
    for a, b in zip(edges, edges[1:]):
        m = max(6, int((b - a) * 18)); w = np.linspace(a, b, m); sq = s0 + w * pitch; an = w * 2 * np.pi; pb = lag + (0.5 * (a + b) * pitch) + s0 + r.exponential(.008); vr = r.uniform(3, 16); dirv = norm(np.array([r.normal(-.4, .5), r.normal(), r.normal()])); drift = r.uniform(3, 15); un_ = r.uniform(.15, .75); nz = r.normal(size=(5, 3)); fq = r.uniform(1, 5, 5); phs = r.uniform(0, 6.28, 5); uu = np.linspace(0, 1, m); kk = r.uniform(130, 300)
        def ev(j, m=m, w=w, sq=sq, an=an, pb=pb, vr=vr, dirv=dirv, drift=drift, un_=un_, nz=nz, fq=fq, phs=phs, uu=uu, kk=kk):
            t = max(ps[j] - pb, 0) / V; e = (1 - np.exp(-kk * t)) / kk; jh = j if ps[j] < pb else max(np.searchsorted(ps, pb) - 1, 0); hold = np.maximum(np.interp(sq, S, maxr[jh]) + .0007 - A.R, 0); x_ = np.clip(e * 160, 0, 1); an2 = an * (1 - un_ * x_) + un_ * x_ * an.mean(); rr = r0_ + hold + vr * e * (.6 + .4 * np.sin(np.pi * uu)); sm_ = sq.mean() + (sq - sq.mean()) * (1 + 5 * x_); P = np.stack([sm_, rr * np.cos(an2), rr * np.sin(an2)], -1) + dirv * drift * e; P += sum(nz[q] * np.sin(fq[q] * uu * 6.28 * 1.3 + phs[q] + 300 * t)[:, None] for q in range(5)) * (.0032 * x_); return tubes(P[None], np.full((1, m), pitch * .56), 5)
        sk.add(tubef(1, m, 5), m * 5, 0, ev, u=np.repeat(w, 5), ridge=np.tile([1, .6, .1, .1, .6], m), rest=np.repeat(np.stack([-sq, r0_ * np.cos(an), r0_ * np.sin(an)], -1), 5, 0), seedp=np.full(m * 5, r.random()))
binding(.0915, .122, .00445, .00030, 26, 31, -.082); binding(.1235, .1262, .00440, .00028, 5, 32, -.07); binding(.823, .839, .0045, .00028, 15, 33, -.035); binding(.9635, .9795, .00485, .00028, 15, 34, -.04); sk.save()
# ------------------------------------------------------------ feathers + nock: ride on the strip under them
from geo_np import feather_np, nock_np
ft = Part('FEATHERS'); th0 = np.arctan2(XX[0, :K1, :, 2], XX[0, :K1, :, 1])
for q in range(3):
    a = np.radians(90 + 120 * q); 
    for part in feather_np(a, seed=70 + q):
        Pv, Fv, mat, at = part; i = np.clip(np.rint((Pv[:, 0] - S[0]) / (S[1] - S[0])).astype(int), 0, N - 1); k = int(np.argmin(np.abs(ang2(th0[:, int(.9 * N)] - a)))); root = np.clip(np.rint((at['sroot'] - S[0]) / (S[1] - S[0])).astype(int), 0, N - 1); lc = local(k, root, Pv); bid = at.pop('barb'); rr = np.random.default_rng(q + 90); nb = int(bid.max()) + 1; loose = (rr.random(nb) < .16)[bid]; pl = (np.interp(at.pop('sroot'), s, free[k]) + rr.exponential(.05, nb)[bid]); vv = norm(rr.normal(size=(nb, 3)) + np.array([-.3, np.cos(a), np.sin(a)]) * 1.2)[bid] * rr.uniform(3, 12, nb)[bid][:, None]; ax = norm(rr.normal(size=(nb, 3)))[bid]; om = rr.normal(0, 260, nb)[bid]; cen = np.stack([np.bincount(bid, Pv[:, d]) / np.bincount(bid) for d in range(3)], -1)[bid]; ltc = local(k, root, cen)
        def ev(j, k=k, root=root, lc=lc, loose=loose, pl=pl, vv=vv, ax=ax, om=om, ltc=ltc):
            w = world(j, k, root, lc)
            t = np.where(loose, np.maximum(ps[j] - pl, 0), 0) / V; jj = np.minimum(j, np.searchsorted(ps, pl)).clip(0, NS - 1); c = world(jj, k, root, ltc); b = world(jj, k, root, lc) - c; fly = c + rot(ax, om * t, b) + vv * ((1 - np.exp(-90 * t)) / 90)[:, None]; return np.where((loose & (t > 0))[:, None], fly, w)
        ft.add(Fv, len(Pv), mat, ev, rest=Pv * (-1, 1, 1), **at)
Pv, Fv, sd = nock_np(); 
for h in (1, -1):
    m = sd == h; idx = np.nonzero(m)[0]; mp = -np.ones(len(Pv), int); mp[idx] = np.arange(len(idx)); F_ = mp[Fv[(sd[Fv] == h).all(1)]]; k = int(np.argmin(np.abs(ang2(th0[:, -1] - h * np.pi / 2)))); lc = local(k, np.full(len(idx), N - 4), Pv[idx]); ft.add(F_, len(idx), 2, (lambda j, k=k, lc=lc, m=len(idx): world(j, k, np.full(m, N - 4), lc)), rest=Pv[idx] * (-1, 1, 1))
ft.save()
# ------------------------------------------------------------ steel dust and sparks of the two points
sp = Part('SPARKS')
def spark(M, seed, v0, drag, sz, mat, life):
    r = np.random.default_rng(seed); a = r.uniform(0, 6.283, M); el = r.normal(0, .28, M); el = np.where(r.random(M) < .2, r.uniform(-1.4, 1.4, M), el); d = np.stack([np.sin(el), np.cos(el) * np.cos(a), np.cos(el) * np.sin(a)], -1); v = d * (v0 * np.exp(r.normal(0, .45, M)))[:, None]; pb = np.where(r.random(M) < .55, r.uniform(0, .0025, M), r.uniform(.002, .085, M) ** 1.0); P0 = np.stack([pb, 0 * pb, 0 * pb], -1) + d * .0018 * (0, 1, 1); dg = drag * np.exp(r.normal(0, .5, M)); L = np.exp(r.normal(np.log(sz), .4, M)); lf = life * np.exp(r.normal(0, .6, M)); body = octa[None] * L[:, None, None]
    def ev(j): t = np.maximum(ps[j] - pb, 0) / V; k = np.clip((ps[j] - pb) / .0015, 0, 1) * np.clip(1.6 * (1 - t / lf), 0, 1) ** .5; return P0[:, None] + (v * ((1 - np.exp(-dg * t)) / dg)[:, None])[:, None] + body * k[:, None, None]
    sp.add((of[None] + (np.arange(M) * 6)[:, None, None]).reshape(-1, 4), M * 6, mat, ev, heat=np.repeat(np.clip(lf / life, .2, 2.5), 6))
spark(1100, 41, 34., 260., 4.2e-5, 0, .0011); spark(7000, 42, 26., 520., 2.6e-5, 1, .02); sp.save(); topo['ps'] = ps; np.savez('work/ARROW/split_topo.npz', **topo); print('done', round(time.time() - t00, 1), 's')
