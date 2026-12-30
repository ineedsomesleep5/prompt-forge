"""fire that the arrow carries out of the banner: fine sim (3.5 mm) in the arrow's frame, streaming back along the shaft like silk -> cache/FIRE/banner2/g<k>_####.exr + shaft.json
shaft.py [coarse] [--frames 474-512] [--w 1920] [--out dir]"""
import sys; sys.path[:0] = ["work/FIRE", "core"]
from bk import *
fa, fb = [int(a) for a in opt("--frames", "475-512").split("-")]; q = .0034 * K; org = (-1.16, -.16, -.13); size = (1.26, .32, .34); n = tuple(int(round(a / q / 16)) * 16 for a in size); U0 = 9.
@wp.kernel
def shaftbl(u: wp.array3d(dtype=F), v: wp.array3d(dtype=F), w: wp.array3d(dtype=F), org: wp.vec3, dx: F, t: F):
    """air sticks to the shaft (arrow frame: it stands still there); slow swirls feed the folds"""
    i, j, c = wp.tid(); p = org + wp.vec3(float(i), float(j) + .5, float(c) + .5) * dx
    if p[0] > .0: return
    r = wp.sqrt(p[1] * p[1] + p[2] * p[2]); g = wp.exp(-(r / .008) * (r / .008)); u[i, j, c] = u[i, j, c] * (1. - .5 * g); v[i, j, c] = v[i, j, c] * (1. - .4 * g); w[i, j, c] = w[i, j, c] * (1. - .4 * g)
@wp.kernel
def gust(v: wp.array3d(dtype=F), w: wp.array3d(dtype=F), org: wp.vec3, dx: F, t: F, k: F, u0: F):
    i, j, c = wp.tid(); p = org + wp.vec3(float(i) + .5, float(j) + .5, float(c) + .5) * dx; r = wp.rand_init(31); x = p[0] + t * u0 * .8
    v[i, j, c] = v[i, j, c] + k * wp.noise(r, wp.vec4(x / .11, p[1] / .09, p[2] / .09, t * 9.)); w[i, j, c] = w[i, j, c] + k * wp.noise(r, wp.vec4(x / .11 + 9., p[1] / .09, p[2] / .09, t * 9.))
caps = [((-.10, 0, 0), (-.17, 0, 0), .011, .9), ((-.20, .002, .0), (-.38, 0, 0), .0105, 1.), ((-.42, 0, 0), (-.60, 0, 0), .010, .9), ((-.66, 0, 0), (-.80, 0, 0), .011, .85)]
S = sim.Sim(n=n, dx=q, org=org, caps=caps, g=60, wind=(-U0, .4, 0), cover=.02, noise=.035, conf=.5, zst=.17, cool=1.2, jet=.8, hz=1500 / min(K, 1.6), seed=8, mix=.03); S.kmax = lambda: n[2] - 1
V = march.State(S, life=.16, smk=(.12, .35), ks=.010 * K, top=12.); print("grid", n, flush=True); tm = time.time()
def adv(dt): S.step(dt); o = wp.vec3(*org); wp.launch(shaftbl, n, [S.u, S.v, S.w, o, S.dx, S.t]); wp.launch(gust, n, [S.v, S.w, o, S.dx, S.t, 260. * dt, U0])
for _ in range(int(.20 * S.hz)): adv(S.dt)
print("spin", round(time.time() - tm, 1), "wmax", round(float(np.abs(S.w.numpy()).max()), 1), flush=True); V.grab(); pool = ThreadPoolExecutor(8); fut = []; meta = {}; os.makedirs(OUTD, exist_ok=True); NK = 8; b = [.035, .085, .13, .18, .25, .35, .48, .68]; t0 = tau(fa); W0 = WD; mx = 0
for f in range(fa, fb + 1, step):
    while t0 < tau(f) - 1e-9: dt = min(S.dt, tau(f) - t0); adv(dt); t0 += dt
    V.grab(); gain = float(np.interp(f, [REL - 1.5, REL + 1.5, REL + 13, REL + 32], [0, 1, .9, 0])); E0, M0, L0 = cam(f); T0_ = np.array(path.tip(f)); fwd = -M0[:, 2]; r = [-.52, .52, -.52 * 9 / 16, .52 * 9 / 16]; W = int(1.04 * WD); H = int(1.04 * WD * 9 / 16); ey, p0, U, VV = [], [], [], []; nb = 6; dm = np.full((nb, H, W), 1e6, np.float32); SH = CJ[f].get("shutter", .45)
    for s in range(nb):
        g_ = f + ((s + .5) / nb - .5) * SH; E1, M1, L1 = cam(g_); E1 = E1 - np.array(path.tip(g_)); P = lambda a, b_: E1 + (M1[:, 0] * a + M1[:, 1] * b_) / L1 - M1[:, 2]; A = P(r[0], r[3]); ey.append(E1); p0.append(A); U.append(P(r[1], r[3]) - A); VV.append(P(r[0], r[2]) - A)
        u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H); d = A - E1 + U[-1] * u[..., None] + VV[-1] * v[..., None]; d /= np.linalg.norm(d, axis=-1, keepdims=True); aa = d[..., 1] ** 2 + d[..., 2] ** 2; bb = E1[1] * d[..., 1] + E1[2] * d[..., 2]; cc = E1[1] ** 2 + E1[2] ** 2 - .0046 ** 2; di = bb * bb - aa * cc; t = (-bb - np.sqrt(np.maximum(di, 0))) / np.maximum(aa, 1e-9); x = E1[0] + t * d[..., 0]; dm[s][(di > 0) & (t > 0) & (x < 0) & (x > -.92)] = t[(di > 0) & (t > 0) & (x < 0) & (x > -.92)]
    v3 = lambda a: wp.vec3(*map(float, a)); va = lambda a: wp.array([tuple(map(float, z)) for z in a], dtype=wp.vec3); out = wp.zeros((NK, H, W), dtype=wp.vec4)
    wp.launch(marchk, (H, W), [V.b, V.b, V.v, V.l, float(V.q), 0., v3(n), v3(org), S.dx, va(ey), va(p0), va(U), va(VV), wp.array(dm, dtype=F), v3(fwd), wp.array(b, dtype=F), W, H, .6 * max(1, .8 / K), THICK, .42, V.ks, .015, 1, 1., .03, out]); a = out.numpy(); a[..., 0] *= gain; a[..., 1:] *= gain; mx = max(mx, float(a[..., 0].max())); a = colour(a, 8.); used = []
    for k in range(NK):
        ok = bool(a[k, ..., 3].max() > .003); used += [k] * int(ok); fut.append(pool.submit(exr.write, f"{OUTD}/g{k}_{f:04d}.exr", a[k] if ok else np.zeros((4, 4, 4), np.float32), "RGBA"))
    meta[str(f)] = dict(d=[round(b[k] + .35 * ((b[k + 1] if k < NK - 1 else b[k] + .4) - b[k]) + .002, 4) for k in range(NK)], r=r, used=used)
    if f % 6 == 0 or step > 1: print(f, used, "gain", round(gain, 2), "max", round(float(a.max()), 2), "alpha", round(float(a[..., 3].max()), 2), round(time.time() - tm), "s", flush=True)
for k in range(NK): fut.append(pool.submit(exr.write, f"{OUTD}/g{k}_{fa - 1:04d}.exr", np.zeros((4, 4, 4), np.float32), "RGBA"))
[z.result() for z in fut]; json.dump(meta, open(OUTD + "/shaft.json", "w")); print("brightest", round(mx, 2), "done", round(time.time() - tm), "s")
