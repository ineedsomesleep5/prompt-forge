"""a few large curling ash flakes with a glowing rim that drift across the lens in the wake of the arrow (f500-546): placed in picture coordinates, 28-60 cm from the lens -> cache/FIRE/lens/lens.npz + lens.pc2 (camera must be final)"""
import sys, os, json, math, struct, numpy as np; sys.path[:0] = ["core", "work/FIRE"]; sys.argv = sys.argv[:1]
from bk import cam
F0, F1 = 497, 550; rng = np.random.default_rng(61)
# first frame, last frame, from (u, v) to (u, v) in picture widths from the centre (v up), distance from .. to, size m, heat, bow
L = [(499, 521, (.44, -.34), (-.30, .36), .30, .40, .024, .50, .07), (507, 534, (-.10, -.36), (.60, .12), .40, .34, .017, .56, -.06), (516, 543, (.60, .20), (.02, .42), .46, .58, .027, .46, .05), (503, 527, (.10, .36), (.58, -.10), .56, .48, .014, .60, .04), (524, 546, (.20, -.36), (.62, .02), .34, .42, .020, .52, .05)]
NR, NS = 8, 26; V, Q, RIM, LCO, EMB = [], [], [], [], []
def rot(a, w): k = a / np.linalg.norm(a); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(w) * K + (1 - math.cos(w)) * K @ K
for n, (f0, f1, p0, p1, d0, d1, sz, heat, bow) in enumerate(L):
    ph = rng.uniform(0, 6.28, 6); th = np.arange(NS) / NS * math.tau; asp = rng.uniform(.5, .8); out = 1 + .16 * np.sin(2 * th + ph[0]) + .11 * np.sin(3 * th + ph[1]) + .08 * np.sin(5 * th + ph[2]) + .06 * np.sin(9 * th + ph[3]) + rng.normal(0, .035, NS); out[rng.integers(0, NS, 2)] *= .72
    r = np.linspace(.04, 1, NR)[:, None]; X = .5 * r * out * np.cos(th); Y = .5 * asp * r * out * np.sin(th); cu = rng.uniform(2.2, 4.2); c2 = rng.uniform(-1.2, 1.2); a = X * cu + Y * c2 * .5
    Z = (1 - np.cos(a)) / cu + c2 * .5 * Y * Y * 2 + .018 * np.sin(17 * X + ph[4]) * np.cos(15 * Y + ph[5]) + rng.normal(0, .004, X.shape); X2 = np.sin(a) / cu; b = len(LCO) * 0 + sum(len(v) for v in V)
    V.append(np.stack((X2, Y, Z), -1).reshape(-1, 3)); LCO.append(np.stack((X * 2.2, Y * 2.2, Z + n * 3.1), -1).reshape(-1, 3)); RIM.append(np.repeat(np.clip((r[:, 0] - .62) / .38, 0, 1) ** 2.6, NS)); EMB.append(np.full(NR * NS, heat * .62))
    Q += [(b + i * NS + j, b + i * NS + (j + 1) % NS, b + (i + 1) * NS + (j + 1) % NS, b + (i + 1) * NS + j) for i in range(NR - 1) for j in range(NS)]
m = NR * NS; A = np.zeros((F1 - F0 + 1, len(L) * m, 3), np.float32); ax = rng.normal(0, 1, (len(L), 3)); ax2 = rng.normal(0, 1, (len(L), 3)); sp = rng.uniform(2.6, 5.5, len(L)); w0 = rng.uniform(0, 6, len(L))
for k, f in enumerate(range(F0, F1 + 1)):
    E, M, l = cam(f)
    for n, (f0, f1, p0, p1, d0, d1, sz, heat, bow) in enumerate(L):
        t = (f - f0) / (f1 - f0)
        if t < -.12 or t > 1.12: continue
        u = p0[0] + (p1[0] - p0[0]) * t + bow * math.sin(math.pi * t * 1.3) + .012 * math.sin(t * 9 + n); v = p0[1] + (p1[1] - p0[1]) * t + bow * .7 * math.sin(math.pi * t) + .010 * math.sin(t * 11 + 2 * n); d = d0 + (d1 - d0) * t; edge = max(0, abs(u) - .5) + max(0, abs(v) - .3)
        c = E + M @ np.array((u * d / l, v * d / l, -d)); R = rot(ax[n], w0[n] + sp[n] * t) @ rot(ax2[n], .8 * math.sin(3 * t + n)); A[k, n * m:(n + 1) * m] = c + (V[n] * sz) @ R.T
os.makedirs("cache/FIRE/lens", exist_ok=True); np.savez("cache/FIRE/lens/lens.npz", faces=np.array(Q, np.int32), rest=np.concatenate(V).astype(np.float32), heat=np.concatenate(EMB).astype(np.float32), rim=np.concatenate(RIM).astype(np.float32), lco=np.concatenate(LCO).astype(np.float32), F0=F0)
with open("cache/FIRE/lens/lens.pc2", "wb") as fh: fh.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, A.shape[1], float(F0), 1., len(A))); fh.write(A.tobytes())
print("flakes", len(L), "verts", A.shape)
