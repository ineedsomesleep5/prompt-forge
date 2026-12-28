"""fresh foam coordinates for a finished simulation: python recoat.py <sim> <first> <last>
every bit of water remembers where it was at the last renewal (y, x in the drifting sea, z) and how steep the skin was there. Two such sets A and B, each renewed every 24 frames, 12 frames apart;
the one that is about to be renewed has no weight, so nothing jumps, and no pattern is ever drawn out for longer than 24 frames. Writes r_####.npz beside the s_####.npz (same cells as its mask cm)"""
import sys, os, time, numpy as np; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
from flip import *; import store; from coat import unpack
CACHE = r"C:\Users\Guest\museum_water_cache\water_wave"; HALF = 12; V3 = wp.array(dtype=wp.vec3); G3 = wp.array3d(dtype=wp.vec3); G4 = wp.array3d(dtype=wp.vec4)
@wp.kernel
def r_splat(x: V3, v: V3, W: A3, S: G3):
    t = wp.tid(); p = x[t]*0.5; i = int(p[0]); j = int(p[1]); k = int(p[2])
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                I = i+a; J = j+b; K = k+c
                if I >= 0 and J >= 0 and K >= 0 and I < W.shape[0] and J < W.shape[1] and K < W.shape[2]:
                    d = p-wp.vec3(float(I)+0.5, float(J)+0.5, float(K)+0.5); q = 1.0-wp.dot(d, d)/2.0
                    if q > 0.0: q = q*q*q; wp.atomic_add(W, I, J, K, q); wp.atomic_add(S, I, J, K, v[t]*q)
@wp.kernel
def r_norm(W: A3, S: G3, V: G3, ok: A3):
    i, j, k = wp.tid(); w = W[i, j, k]; ok[i, j, k] = wp.where(w > 0.05, 1.0, 0.0); V[i, j, k] = S[i, j, k]/wp.max(w, 1.0e-6)*ok[i, j, k]
@wp.kernel
def r_ext(V: G3, ok: A3, V2: G3, ok2: A3, last: int, U: wp.vec3):
    i, j, k = wp.tid()
    if ok[i, j, k] > 0.5: V2[i, j, k] = V[i, j, k]; ok2[i, j, k] = 1.0; return
    s = wp.vec3(0.0, 0.0, 0.0); w = float(0.0)
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                I = i+a; J = j+b; K = k+c
                if I >= 0 and J >= 0 and K >= 0 and I < ok.shape[0] and J < ok.shape[1] and K < ok.shape[2]: s = s+V[I, J, K]*ok[I, J, K]; w = w+ok[I, J, K]
    if w > 0.0: V2[i, j, k] = s/w; ok2[i, j, k] = 1.0
    else: V2[i, j, k] = wp.where(last == 1, U, wp.vec3(0.0, 0.0, 0.0)); ok2[i, j, k] = 0.0
@wp.func
def s3(a: G3, p: wp.vec3):
    x = wp.clamp(p[0], 0.0, float(a.shape[0])-1.001); y = wp.clamp(p[1], 0.0, float(a.shape[1])-1.001); z = wp.clamp(p[2], 0.0, float(a.shape[2])-1.001); i = int(x); j = int(y); k = int(z); f = x-float(i); g = y-float(j); h = z-float(k); r = wp.vec3(0.0, 0.0, 0.0)
    for c in range(8): q = c & 1; s = (c >> 1) & 1; t = c >> 2; r = r+a[i+q, j+s, k+t]*(wp.where(q == 1, f, 1.0-f)*wp.where(s == 1, g, 1.0-g)*wp.where(t == 1, h, 1.0-h))
    return r
@wp.func
def s4(a: G4, p: wp.vec3, e: float, U: wp.vec3):
    x = wp.clamp(p[0], 0.0, float(a.shape[0])-1.001); y = wp.clamp(p[1], 0.0, float(a.shape[1])-1.001); z = wp.clamp(p[2], 0.0, float(a.shape[2])-1.001); i = int(x); j = int(y); k = int(z); f = x-float(i); g = y-float(j); h = z-float(k); r = wp.vec4(0.0, 0.0, 0.0, 0.0)
    for c in range(8): q = c & 1; s = (c >> 1) & 1; t = c >> 2; r = r+a[i+q, j+s, k+t]*(wp.where(q == 1, f, 1.0-f)*wp.where(s == 1, g, 1.0-g)*wp.where(t == 1, h, 1.0-h))
    return r+wp.vec4((p[1]-y)*e, (p[0]-x)*e, (p[2]-z)*e, 0.0)          # beyond the box the sea goes on evenly
@wp.kernel
def r_adv(a: G4, b: G4, V: G3, s: float, e: float, U: wp.vec3):
    i, j, k = wp.tid(); p = wp.vec3(float(i), float(j), float(k)); m = p-s3(V, p)*(0.5*s); b[i, j, k] = s4(a, p-s3(V, m)*s, e, U)
@wp.kernel
def r_reset(a: G4, phi: A3, o: wp.vec3, h: float, x0: float, adv: float):
    i, j, k = wp.tid(); x = float(i)*2.0+0.5; y = float(j)*2.0+0.5; z = float(k)*2.0+0.5; e = 1.5
    gx = samp(phi, x+e, y, z)-samp(phi, x-e, y, z); gz = samp(phi, x, y, z+e)-samp(phi, x, y, z-e); w = gx*gx/(gx*gx+gz*gz+1.0e-5)
    a[i, j, k] = wp.vec4(o[1]+(y+0.5)*h, o[0]+(x+0.5)*h-x0+adv, o[2]+(z+0.5)*h, wp.smoothstep(0.30, 0.72, w))
def run(sim, a, b):
    t0 = time.time(); D = os.path.join(CACHE, sim); X = [None, None]; tp = None; Vp = None
    for f in range(a, b+1):
        p = os.path.join(D, "s_%04d.npz" % f); d = store.load(p); z = np.load(p); n, h, o = d["n"], d["h"], d["o"]; m = tuple(q//2 for q in n); cur = float(z["m_cur"]); t = float(z["m_time"]) if "m_time" in z else (f-float(z["m_t00"]))/30.; x0 = float(o[0])+n[0]*h+60; U = wp.vec3(-cur, 0., 0.); L = lambda k, dim, *q: wp.launch(k, dim, list(q), device=DEV); O = wp.vec3(*[float(q) for q in o])
        if X[0] is None: (cu, cv, _), _ = unpack(z, n); X[0] = wp.array(np.stack([cu, cv, 0*cu, 0*cu], -1), dtype=wp.vec4, device=DEV); X[1] = wp.zeros(m, dtype=wp.vec4, device=DEV); T = wp.zeros(m, dtype=wp.vec4, device=DEV); one = True
        if tp is not None and t-tp > 1e-6:
            for c in (0, 1):
                if c == 1 or not one or f-a <= HALF: L(r_adv, m, X[c], T, Vp, (t-tp)/(2*h), 2*h, U); X[c], T = T, X[c]
        phi = wp.array(d["phi"].astype(np.float32)/31., dtype=float, device=DEV)
        if (f-a) % HALF == 0: c = 1-((f-a)//HALF) % 2; L(r_reset, m, X[c], phi, O, h, x0, cur*t); one = one and c == 1
        q = ((f-a) % HALF)/HALF; q = q*q*(3-2*q); fw = q if ((f-a)//HALF) % 2 == 0 else 1-q
        W = wp.zeros(m, dtype=float, device=DEV); S = wp.zeros(m, dtype=wp.vec3, device=DEV); L(r_splat, len(d["x"]), wp.array(d["x"], dtype=wp.vec3, device=DEV), wp.array(d["v"], dtype=wp.vec3, device=DEV), W, S); V = wp.zeros(m, dtype=wp.vec3, device=DEV); V2 = wp.zeros(m, dtype=wp.vec3, device=DEV); k = wp.zeros(m, dtype=float, device=DEV); k2 = wp.zeros(m, dtype=float, device=DEV); L(r_norm, m, W, S, V, k)
        for i in range(6): L(r_ext, m, V, k, V2, k2, 1 if i == 5 else 0, U); V, V2, k, k2 = V2, V, k2, k
        Vp, tp = V, t; bm = np.unpackbits(z["cm"])[:int(np.prod(m))].astype(bool).reshape(m); A, B = X[0].numpy()[bm], X[1].numpy()[bm]; tm = os.path.join(D, "r_%04d.tmp.npz" % f); np.savez(tm, a=A[:, :3], b=B[:, :3], wa=A[:, 3].astype(np.float16), wb=B[:, 3].astype(np.float16), fw=np.float64(fw), old=np.int64(one)); os.replace(tm, tm.replace(".tmp", ""))
        if (f-a) % 12 == 0: print("OUT f", f, "fw %.2f" % fw, "old", one, "cells", int(bm.sum()), "%.1fs" % (time.time()-t0), flush=True)
    print("DONE recoat %s %.0fs" % (sim, time.time()-t0))
if __name__ == "__main__": run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
