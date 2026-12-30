"""embers and charred scraps torn out of the banner by the arrow, on the arrow clock -> cache/FIRE/banner/burst.npz + burst.pc2 (f474..552)"""
import sys, struct, numpy as np, math; sys.path[:0] = ["core"]; import path, json
rng = np.random.default_rng(23); REL = 476.9; F0, F1 = 474, 552; n = 560; t0 = path.ta(REL); ff = np.linspace(REL, 490, 200); tt = np.array([path.ta(f) for f in ff])
born = rng.uniform(0, 1, n) ** 1.7 * (path.ta(489) - t0); a = rng.uniform(0, math.tau, n); r = .015 + .30 * rng.uniform(0, 1, n) ** 1.3 * np.clip(born / .009, .12, 1); p0 = np.stack((51.86 + 34 * born * rng.uniform(0, .6, n), r * np.cos(a), 1.70 + r * np.sin(a)), 1)
wake = rng.uniform(size=n) < .55; vx = np.where(wake, rng.uniform(42, 61, n), rng.uniform(4, 30, n)); p0[wake, 0] = 52.17 + 55 * born[wake] - rng.uniform(0, .62, wake.sum()); q_ = np.where(wake, .35, 1.); p0[:, 1] *= q_; p0[:, 2] = 1.70 + (p0[:, 2] - 1.70) * q_; vr = rng.gamma(2., 2.2, n) * np.where(wake, .35, 1); v0 = np.stack((vx, vr * np.cos(a), vr * np.sin(a) + 1), 1); td = np.where(wake, rng.uniform(.10, .60, n), rng.uniform(.012, .05, n)); vi = np.stack((np.where(wake, rng.uniform(0, 14, n), 0), rng.normal(.8, .6, n), rng.normal(.8, .6, n)), 1)
sz = np.clip(rng.lognormal(math.log(.0026), .55, n), .0010, .012); heat = np.where(rng.uniform(size=n) < .72, rng.uniform(.42, .93, n), .08); spin = rng.normal(0, 260, (n, 3)); rot0 = rng.uniform(0, 6.28, (n, 3)); nu, nv = 5, 4; g = np.stack(np.meshgrid(np.linspace(-.5, .5, nu), np.linspace(-.5, .5, nv), indexing="ij"), -1).reshape(-1, 2); m = len(g)
asp = rng.uniform(.25, .9, n); cu = rng.uniform(-2.5, 2.5, (n, 2)); L = np.empty((n, m, 3)); jit = 1 + rng.normal(0, .16, (n, m)); L[..., 0] = g[:, 0] * jit; L[..., 1] = g[:, 1] * asp[:, None] * jit; L[..., 2] = cu[:, :1] * g[:, 0] ** 2 * .6 + cu[:, 1:] * g[:, 0] * g[:, 1]; L *= sz[:, None, None]
def rotm(w):
    q = np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; k = w / q; q = q[:, 0]; K = np.zeros((len(w), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -k[:, 2], k[:, 1], k[:, 2], -k[:, 0], -k[:, 1], k[:, 0]; return np.eye(3)[None] + np.sin(q)[:, None, None] * K + (1 - np.cos(q))[:, None, None] * K @ K
CJ = {int(e["n"]): e["loc"] for e in json.load(open("core/cams/FILM.json"))["f"]}; fr = np.arange(F0, F1 + 1); pos = []
for f in fr: t = np.maximum(path.ta(f) - t0 - born, 0); e = (1 - np.exp(-t / td))[:, None] * td[:, None]; pos.append(p0 + vi * t[:, None] + (v0 - vi) * e)
pos = np.array(pos)
near = np.min([np.linalg.norm(pos[i] - np.array(CJ[f]), axis=1) for i, f in enumerate(fr)], axis=0); keep = near > .085; print("kept", keep.sum(), "of", n, " ahead of the lens at f490/500/510:", [int((pos[f - F0][keep, 0] > CJ[f][0]).sum()) for f in (490, 500, 510)])
A = np.empty((len(fr), n, m, 3), np.float32)
for i, f in enumerate(fr): t = np.maximum(path.ta(f) - t0 - born, 0); R = rotm(rot0 + spin * (np.minimum(t, .4))[:, None] * .5); alive = (path.ta(f) - t0 > born)[:, None, None]; A[i] = pos[i][:, None] + np.einsum("nij,nmj->nmi", R, L) * alive
A = A[:, keep]; k = A.shape[1]; q = np.array([(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]); F = (np.arange(k)[:, None, None] * m + q[None]).reshape(-1, 4); rim = np.maximum(np.abs(g[:, 0]), np.abs(g[:, 1])) * 2
np.savez("cache/FIRE/banner/burst.npz", faces=F.astype(np.int32), rest=A[-1].reshape(-1, 3), heat=np.repeat(heat[keep], m).astype(np.float32), rim=np.tile(np.maximum(0, rim * 2 - 1), k).astype(np.float32), lco=np.tile(np.c_[g, g[:, :1] * 0], (k, 1)).astype(np.float32), F0=F0)
A = A.reshape(len(fr), -1, 3)
with open("cache/FIRE/banner/burst.pc2", "wb") as fh: fh.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, A.shape[1], float(F0), 1., len(A))); fh.write(A.tobytes())
print("verts", A.shape)
