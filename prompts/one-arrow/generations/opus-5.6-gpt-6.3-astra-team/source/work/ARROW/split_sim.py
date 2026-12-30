"""B6: the foe's bamboo shaft split lengthwise by our head. Elastic rods with breaking bonds, real units, foe frame:
x = s (metres behind the foe's point), y z = world. Our point sits at x = p(t) = V t.   out: work/ARROW/split.npz
venv/Scripts/python.exe tools/q.py run -- venv/Scripts/python.exe work/ARROW/split_sim.py"""
import numpy as np, sys, os, time
sys.path.insert(0, 'core'); import arrow as A, path
rg = np.random.default_rng(12); V = 55. * (1 + A.FOE_K); S0, S1 = .092, .985; dx = .005; n = int(round((S1 - S0) / dx)) + 1; s = np.linspace(S0, S1, n); dx = s[1] - s[0]
K1, K2 = 20, 11; K = K1 + K2; NODES = (.285, .53, .775)
def sm(m, k, sc):
    """smooth noise along s, m rows, unit deviation"""
    x = s / sc; g = rg.normal(size=(m, 4096)); i = np.floor(x).astype(int) + 3; t = x - np.floor(x); t = t * t * (3 - 2 * t); return g[:, i] * (1 - t) + g[:, i + 1] * t
# borders between strips: wander slowly along the grain, shared by both neighbours
def borders(k, w1, w2):
    w = rg.uniform(.55, 1.6, k); th = np.concatenate([[0], np.cumsum(w)[:-1]]) / w.sum() * 2 * np.pi + rg.random() * 6; return th[:, None] + (w1 * sm(k, 0, .16) + w2 * sm(k, 0, .018)) * 2 * np.pi / k
B1, B2 = borders(K1, .30, .035), borders(K2, .22, .03)
def mid(B): N = np.roll(B, -1, 0); N[-1] += 2 * np.pi; return .5 * (B + N), np.maximum(N - B, 0)
T1, W1 = mid(B1); T2, W2 = mid(B2); R1, R2 = .00355, .00235
rad = np.concatenate([np.full(K1, R1), np.full(K2, R2)])[:, None]; th = np.concatenate([T1, T2]); wid = np.concatenate([W1, W2])
x0 = np.stack([np.broadcast_to(s, (K, n)), rad * np.cos(th), rad * np.sin(th)], -1); x = x0.copy(); v = np.zeros_like(x)
nrm = np.stack([0 * th, np.cos(th), np.sin(th)], -1)
h = np.concatenate([np.clip(rg.normal(.95e-3, .25e-3, K1), .55e-3, 1.5e-3), np.clip(rg.normal(.6e-3, .2e-3, K2), .3e-3, 1.0e-3)])[:, None] * np.clip(wid * 3.2, .5, 1.15); BB = (4200. * h / 12 ** .5) ** 2; BB = np.minimum(BB, 3.2)
kap = np.concatenate([np.abs(rg.normal(8.5, 5.5, K1)), rg.normal(7., 7., K2)])[:, None] * (1 + .5 * sm(K, 0, .12))          # growth stress: freed strips bow outwards
# bonds: tangential in both layers, radial between them
pairs = [(k, (k + 1) % K1) for k in range(K1)] + [(K1 + k, K1 + (k + 1) % K2) for k in range(K2)]
m0 = th[:, n // 2] % (2 * np.pi); pairs += [(K1 + k, int(np.argmin(np.abs((m0[:K1] - m0[K1 + k] + np.pi) % (2 * np.pi) - np.pi)))) for k in range(K2)]
pairs = np.array(pairs); P = len(pairs); a, b = pairs.T; off = x0[b] - x0[a]
tough = np.exp(sm(P, 0, .09) * .75 + rg.normal(0, .55, P)[:, None]) * 2.0e-4; tough *= 1 + 2.6 * sum(np.exp(-((s - q) / .006) ** 2) for q in NODES)
fork = (sm(P, 0, .14) > 1.35); tough = np.where(fork, tough * 9, tough)              # stretches that stay together = forked strips
alive = np.ones((P, n), bool); snap = np.ones((K, n - 1)); weak = .055 * np.exp(rg.normal(0, .5, (K, n - 1)))                                 # smallest bending radius before a strip breaks across
weak = np.where(rg.random((K, n - 1)) < .010, .045 * np.exp(rg.normal(0, .5, (K, n - 1))), 1e-4)
cs2 = 1000. ** 2; kb = (2 * np.pi * 6500.) ** 2; dt = 2.0e-6; pmax = 1.6; steps = int(pmax / V / dt); NS = 130
# samples: dense at the start
ps = pmax * np.linspace(0, 1, NS) ** 1.25; out = np.zeros((NS, K, n, 3), 'f4'); bro = np.zeros((NS, P, n), bool); sn = np.zeros((NS, K, n - 1), bool); j = 0
f_of = lambda p: np.interp(p, [(1 + A.FOE_K) * (path.tip(f)[0] - 64.) for f in range(600, 690)], range(600, 690))
Wk = np.array([(0, 0), (.02, .55), (.06, 1.75), (.12, 3.4), (.22, 5.9), (.36, 8.8), (.5, 11.0), (.62, 12.35), (.72, 12.95), (.79, 12.7), (.855, 11.2), (.91, 8.2), (.955, 5.3), (1, 3.9), (1.15, 4.0), (1.2, 4.9), (1.5, 4.9), (1.55, 4.4), (14, 4.4)]); Hk = np.array([(0, 0), (.02, .32), (.06, .62), (.2, 1.15), (.5, 1.95), (.8, 2.75), (.93, 3.35), (1, 3.7), (1.15, 4.0), (1.2, 4.9), (1.5, 4.9), (1.55, 4.4), (14, 4.4)])
burst = np.zeros(K, bool); t0 = time.time(); fre = np.zeros((K, n)); hit = np.zeros((K, n), bool); kick = np.where(rg.random((K, 1)) < .22, 7., 24. + 21. * np.abs(rg.normal(0, 1, (K, 1)))) * (1 + .22 * sm(K, 0, .13)); tng = np.stack([0 * th, -np.sin(th), np.cos(th)], -1); swirl = rg.normal(0, 7., (K, 1)) * (1 + .5 * sm(K, 0, .2))
for i in range(steps + 1):
    t = i * dt; p = V * t
    while j < NS and ps[j] <= p + 1e-9: out[j] = x; bro[j] = ~alive; sn[j] = snap < .5; j += 1
    if j >= NS: break
    acc = np.zeros_like(x); d = x[:, 1:] - x[:, :-1]; ln = np.linalg.norm(d, axis=-1); T = d / ln[..., None]
    fs = (cs2 / dx ** 2 * (ln - dx) * snap)[..., None] * T; acc[:, :-1] += fs; acc[:, 1:] -= fs
    # bending with a rest curvature that switches on where the strip has come free
    c = (x[:, 2:] - 2 * x[:, 1:-1] + x[:, :-2]) / dx ** 2; ok = np.minimum(snap[:, 1:], snap[:, :-1]); m = (c - (kap * fre)[:, 1:-1, None] * nrm[:, 1:-1]) * (BB[:, 1:-1] * ok)[..., None] / dx ** 2
    vb = (v[:, 2:] - 2 * v[:, 1:-1] + v[:, :-2]) / dx ** 2 * (2.2e-5 * BB[:, 1:-1] * ok)[..., None] / dx ** 2; m = m + vb
    acc[:, :-2] -= m; acc[:, 1:-1] += 2 * m; acc[:, 2:] -= m
    r = x[b] - x[a] - off; rl = np.linalg.norm(r, axis=-1); alive &= rl < tough; fb = (kb * r + 2 * .10 * kb ** .5 * (v[b] - v[a])) * alive[..., None]; np.add.at(acc, a, fb * .5); np.add.at(acc, b, -fb * .5)
    acc -= v * 9.                                                                    # air
    v += acc * dt; v = np.clip(v, -90, 90); xn = x + v * dt
    # our arrow inside: blade section is an ellipse w x h, then neck, binding, shaft
    dd = p - xn[..., 0]; u = dd / .08; w_ = np.interp(u, Wk[:, 0], Wk[:, 1]) * 1e-3 + 6.5e-4; h_ = np.maximum(np.interp(u, Hk[:, 0], Hk[:, 1]) * 1e-3 + 6.5e-4, .55 * w_); ro = A.roll(float(f_of(p))) if i % 40 == 0 else ro
    co, si = np.cos(ro), np.sin(ro); q1 = xn[..., 1] * co + xn[..., 2] * si; q2 = -xn[..., 1] * si + xn[..., 2] * co; k_ = np.sqrt((q1 / w_) ** 2 + (q2 / h_) ** 2) + 1e-9; inn = (u > 0) & (k_ < 1)
    if inn.any():
        g1, g2 = q1 / w_ ** 2, q2 / h_ ** 2; gl = np.sqrt(g1 ** 2 + g2 ** 2) + 1e-12; g1, g2 = g1 / gl, g2 / gl; pen = (1 - k_) * np.minimum(w_, h_) * inn; mv = np.minimum(pen, 26. * dt)
        N = np.stack([0 * g1, g1 * co - g2 * si, g1 * si + g2 * co], -1); xn += N * mv[..., None]; vn = (v * N).sum(-1); v += N * (np.maximum(mv / dt * 1.0 - vn, 0) * inn)[..., None]
        new = inn & ~hit; hit |= inn; v += nrm * (new * kick)[..., None] + tng * (new * swirl)[..., None]                       # freed all at once: strips jump outwards
    x = xn
    # freed where both bonds are gone
    if i % 10 == 0:
        cnt = np.zeros((K, n)); np.add.at(cnt, a, alive.astype(float)); np.add.at(cnt, b, alive.astype(float)); fre += (np.clip(1 - cnt / 2, 0, 1) - fre) * .06
        cv = np.linalg.norm(c, axis=-1); snap[:, 1:-1] = np.where((cv[:, 1:] * weak[:, 1:-1] > 1) & (fre[:, 1:-2] > .5) & (s[1:-2] < p - .02), 0, snap[:, 1:-1])
    # brooming of the front end at the first blow
    if p < .012 and i % 5 == 0: v += nrm * (np.exp(-(s - S0) / .012) * 3.0)[None, :, None]
print("sim", round(time.time() - t0, 1), "s, steps", steps, "broken bonds %.2f" % (~alive).mean(), "snaps", int((snap < .5).sum()), "nan", np.isnan(out).any())
for q in (.1, .25, .5, .8, 1.1, 1.5): J = np.searchsorted(ps, q); r = np.hypot(out[J, :, :, 1], out[J, :, :, 2]) * 100; print("p %.2f max r %.1f cm, r at front end: median %.1f, crack front %.2f" % (q, r.max(), np.median(r[:, 0]), s[(bro[J].mean(0) > .5).nonzero()[0].max()] if bro[J].any() else 0))
np.savez_compressed('work/ARROW/split.npz', x=out, ps=ps, s=s, B1=B1, B2=B2, K1=K1, K2=K2, bro=bro, sn=sn, pairs=pairs)
