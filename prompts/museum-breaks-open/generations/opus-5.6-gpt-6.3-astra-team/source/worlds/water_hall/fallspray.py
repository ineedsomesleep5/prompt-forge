"""python fallspray.py sea6 sea7      fine spray and strings of drops torn off the thin edges of the falling sea (1573-1617).  Every drop has one fixed path (throw + fall), so nothing flickers.  All other files are linked."""
import sys, os, numpy as np, out
from scipy.spatial import cKDTree as KD
A, B = sys.argv[1:3]; R = "C:/Users/Guest/museum_water_cache/water_hall/"; os.makedirs(R+B, exist_ok=True); F0, F1 = 1573, 1617; r = np.random.default_rng(7); G = np.array((0, 0, -9.8)); born = []
keep = {}
for f in range(F0, F1+1):
    D, M = out.unpack(R+A+"/s_%04d.w" % f); keep[f] = ({k: v for k, v in D.items()}, M); V = D["V"]
    if len(V) < 500 or f > 1613: continue
    lo, hi = np.array(M["lo"], np.float32), np.array(M["hi"], np.float32); V = V*((hi-lo)/65535)+lo; th = D["th"].astype(np.float32); th = th/255*float(M.get("thm", 1.)) if D["th"].dtype == np.uint8 else th; q = th <= np.quantile(th, .12); c = V[q]; c = c[(c[:, 2] > .4)]
    if len(c) < 50: continue
    n = int(np.clip(len(V)/270000., .25, 1)*330*np.interp(f, (1573, 1580, 1613), (.25, 1, 1))); s = c[r.integers(0, len(c), n)]; v = np.stack([r.normal(0, .9, n), r.normal(.8, 1.2, n), r.uniform(-9.5, -5., n)], 1); m = r.integers(14, 60, n); i = np.repeat(np.arange(n), m); N = len(i)
    d = v/np.linalg.norm(v, axis=1, keepdims=True); L = r.uniform(.15, 1.1, n)[i]*(r.random(N)**1.3); born.append((np.full(N, f)+r.random(N), s[i]-d[i]*L[:, None]+r.normal(0, .007, (N, 3))*(1+L[:, None]*2), v[i]*(1-.25*L[:, None])+r.normal(0, .075, (N, 3)), r.uniform(3.5, 10, N), r.random(N), r.random(N)))
t0, p0, v0, li, u, w = [np.concatenate(q) for q in zip(*born)]; print("drops", len(t0))
for f in range(F0, F1+1):
    D, M = keep[f]; a = (f-t0); k = (a >= 0) & (a < li); s = a[k][:, None]/30.; P = p0[k]+v0[k]*s+.5*G*s*s; vel = v0[k]+G*s; ok = P[:, 2] > .03; P, vel = P[ok], vel[ok]; life = (1-a[k]/li[k])[ok]; uu, ww = u[k][ok], w[k][ok]; dq = KD(keep[f][0]["V"][::3]*((np.array(M["hi"])-np.array(M["lo"]))/65535)+np.array(M["lo"])).query(P, workers=6)[0] if len(P) and len(D["V"]) > 50 else np.full(len(P), 9.); fd = np.clip(1-(dq-.12)/.55, 0, 1); g_ = fd > .04; P, vel, life, uu, ww = P[g_], vel[g_], (life*fd)[g_], uu[g_], ww[g_]; lo, hi = np.array(M["lo"], np.float32), np.array(M["hi"], np.float32); V = D["V"]*((hi-lo)/65535)+lo
    if len(P):
        l2, h2 = np.minimum(lo, P.min(0)-.05).astype(np.float32), np.maximum(hi, P.max(0)+.05).astype(np.float32); D["V"] = out.quant(V.astype(np.float32), l2, h2); M["lo"], M["hi"] = [float(q) for q in l2], [float(q) for q in h2]; M.setdefault("olo", [float(q) for q in lo]); D["P"] = out.quant(P.astype(np.float32), l2, h2); T = lambda k_, dt: (D[k_].dtype if k_ in D and len(D[k_].shape) else dt)
        D["Pn"] = (uu*65535).astype(np.uint16); D["num"] = (ww*255).astype(np.uint8); D["Pv"] = np.clip(vel*4, -127, 127).astype(np.int8); D["kind"] = np.zeros(len(P), np.uint8); D["life"] = (np.clip(life*1.6, 0, 1)*255/5).astype(np.uint8)*5//1; D["life"] = np.clip(life*51*1.6, 1, 51).astype(np.uint8); D["big"] = np.clip(16*(3.+16.*ww**3)**.3, 16, 60).astype(np.uint8)
    out.pack(R+B+"/s_%04d.w" % f, D, M)
    if f % 6 == 0: print(f, "alive", len(P), flush=True)
for q in os.listdir(R+A):
    if not os.path.exists(R+B+"/"+q): os.link(R+A+"/"+q, R+B+"/"+q)
print("files", len(os.listdir(R+B)))
