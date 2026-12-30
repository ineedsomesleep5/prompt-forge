"""old flat facets against new soft clumps at 8, 14, 22, 30 px (plain python, 4x enlarged)"""
import numpy as np, cv2
def soft(i):
    g = np.random.default_rng(640 + i); m = int(g.integers(2, 5)); C = g.normal(0, 1, (m, 3)) * (.17, .13, .10); w = g.dirichlet(np.ones(m) * 3.); k = 84; l = g.choice(m, k, p=w); r = .035 + .13 * np.sqrt(w[l]); d = g.normal(0, 1, (k, 3)); d *= (np.minimum(1., 1.7 / np.linalg.norm(d, axis=1)))[:, None]; P = C[l] + d * r[:, None]; e = np.linalg.norm(d, axis=1)
    Q = np.linalg.qr(g.normal(size=(k, 3, 3)))[0]; z = np.clip(np.exp(g.normal(np.log(.21), .40, k)) * (1.25 - .45 * e), .05, .36); K = np.array([(-1, -.5, 0), (.6, -1, 0), (1, .7, 0), (-.4, 1, 0)]) * .5 * g.uniform(.45, 1.25, (k, 4, 1)); V = (P[:, None] + np.einsum('kvi,kij->kvj', K * z[:, None, None], Q)).reshape(-1, 3); V -= V.mean(0); V /= np.ptp(V, 0).max(); return V, np.arange(4 * k).reshape(-1, 4)
def low():
    R = np.random.default_rng(3); O = []
    for i in range(6):
        V, F = [], []
        for j in range(2 + i // 2):
            a = np.linspace(0, 2 * np.pi, 7)[:-1] + R.random(); p = np.stack([np.cos(a), np.sin(a), 0 * a], 1) * (R.uniform(.25, .5, 6)[:, None]); q = np.linalg.qr(R.normal(size=(3, 3)))[0]; p = np.concatenate([[[0, 0, .1]], p]) @ q + R.normal(0, .12, 3); k = len(V); V += p.tolist(); F += [(k, k + 1 + s, k + 1 + (s + 1) % 6) for s in range(6)]
        V = np.array(V); V /= np.ptp(V, 0).max(); O.append((V, np.array(F)))
    return O
def draw(V, F, px, rot):
    N = 48; ss = 8; Q = np.linalg.qr(np.random.default_rng(rot).normal(size=(3, 3)))[0]; v = V @ Q; a = np.zeros((N * ss, N * ss), np.float32); c = np.zeros_like(a)
    for f in F[np.argsort(v[F][:, :, 2].mean(1))]:
        p = v[f]; n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n) + 1e-9; sh = .45 + .5 * abs(n @ (.5, -.6, .62)); m = np.zeros_like(a); cv2.fillPoly(m, [np.round((p[:, :2] * px + N / 2) * ss).astype(np.int32)], 1.); al = m * .62; c = c * (1 - al) + sh * al; a = a * (1 - al) + al
    im = .13 * (1 - a) + c; return cv2.resize(cv2.GaussianBlur(cv2.resize(im, (N, N), interpolation=cv2.INTER_AREA), (0, 0), .55), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
L = low(); rows = [np.hstack([draw(*L[i % 6], px, i) for i, px in enumerate((8, 14, 14, 22, 22, 30, 30, 30))]), np.hstack([draw(*soft(i), px, i) for i, px in enumerate((8, 14, 14, 22, 22, 30, 30, 30))])]
cv2.imwrite("stills/WORLD/soft.jpg", np.clip(np.vstack(rows) * 255, 0, 255).astype(np.uint8), [1, 92])
