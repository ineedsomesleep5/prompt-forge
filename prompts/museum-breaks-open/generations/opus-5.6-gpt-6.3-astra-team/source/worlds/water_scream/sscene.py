"""frame of the scream for prod.py --scream: sheet of rings.py + spray torn off the breaking crests (drawn with splat.py of water_wave)"""
import sys, os, zlib, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "water_wave")]
import rings, mk, splat; from rings import *
CACHE = mk.CACHE; SIM = "scrS"; os.makedirs(os.path.join(CACHE, SIM), exist_ok=True); CEN = C["centre"] if C is not None and "centre" in C else np.array([0., 0.])
splat.cam = lambda f: C["M"][int(f-C["f"][0])]
def light(f):
    s = C["sun"][int(f-C["f"][0])][0]; d = s[:3]; e = np.linalg.norm(d); d = d/max(e, 1e-6); return d, .72*e*s[3:], np.array([0., 0., 1.]), np.zeros(3), np.array([1.25, .72, .46])
splat.light = light
@wp.kernel
def k_spray(A: V3, B: V3, R: V3, cx: float, cy: float, f: float, X: V3, V: V3, S: V3):
    """A = (angle, ring, frame of birth), B, R = random numbers: a crest that breaks there throws drops up and forward"""
    t = wp.tid(); an = A[t][0]; k = A[t][1]; b = A[t][2]; T = b-747.0; q = T*2.0+k*15.0; S[t] = wp.vec3(0.0, 0.0, 0.0)
    if q < 5.0: return
    ux = wp.cos(an); uy = wp.sin(an); r = q
    for i in range(4): x = cx+ux*r; y = cy+uy*r; r = q-4.2*ns(wp.vec3(x*0.022, y*0.022, 1.0), 91)-1.5*ns(wp.vec3(x*0.075, y*0.075, 5.0), 91)
    x = cx+ux*r; y = cy+uy*r; a = 0.80+0.85*ns(wp.vec3(x*0.040, y*0.040, k*7.7), 92)+0.45*ns(wp.vec3(x*0.12, y*0.12, k*3.1), 93); a = wp.clamp(a, 0.25, 1.55); en = wp.smoothstep(0.0, 10.0, T)*(1.0-wp.smoothstep(815.0, 835.0, b)); br = wp.smoothstep(0.80, 1.18, a+0.35*ns(wp.vec3(x*0.30, y*0.30, k*5.3), 94))
    cl = wp.smoothstep(0.05, 0.55, ns(wp.vec3(x*0.16, y*0.16, k*5.3+b*0.05), 95)+0.6*ns(wp.vec3(x*0.5, y*0.5, k*2.1+b*0.09), 96)); br = br*br*cl      # it comes off in bursts where the crest topples, not as an even veil
    if B[t][0] > br*en*wp.min(r/60.0, 1.0): return
    hh = en*2.45/(1.0+r*0.0035)*a; ag = (f-b)/30.0; sp = 60.0*(0.84+0.24*wp.sqrt(B[t][1])); up = 0.6+4.2*B[t][2]*B[t][2]*a; v = wp.vec3(ux*sp+R[t][0]*2.2, uy*sp+R[t][1]*2.2, up+R[t][2]*0.9); e = (1.0-wp.exp(-1.1*ag))/1.1
    p = wp.vec3(x+ux*(0.9+R[t][0]*0.4), y+uy*(0.9+R[t][1]*0.4), hh*(0.80+0.18*R[t][2]))+wp.vec3(v[0]*e, v[1]*e, v[2]*ag-4.9*ag*ag)
    if p[2] < 0.1: return
    X[t] = p; V[t] = v*0.25+wp.vec3(0.0, 0.0, -9.8*ag); S[t] = wp.vec3(ag, 1.0, 1.0)
def spray(f, T, out):
    lo = np.array([CEN[0]-220, CEN[1]-220, -4.]); n = (440, 440, 24); L_ = np.array(n)*np.array([1, 1, 1.6]); W = []
    for b in range(max(750, f-13), f+1):
        g = np.random.default_rng(b); N = 14000; kn = int((b-747)/7.5)+1; A = np.stack([g.random(N)*2*np.pi, -g.integers(0, kn, N).astype(float), b-g.random(N)], -1); B, R = g.random((N, 3)), g.normal(size=(N, 3)); s = g.random(N)**2.2; m = .16+.30*g.random(N); q = g.integers(0, 2**32, N, dtype=np.uint32); va = lambda a: wp.array(a.astype(np.float32), dtype=wp.vec3, device=DEV); X, V, S = (wp.zeros(N, dtype=wp.vec3, device=DEV) for _ in range(3))
        wp.launch(k_spray, N, [va(A), va(B), va(R), float(CEN[0]), float(CEN[1]), float(f), X, V, S], device=DEV); k = S.numpy()[:, 1] > 0; W.append((X.numpy()[k], V.numpy()[k], S.numpy()[k, 0], s[k], m[k]*share(f), q[k]))
    X, V, a, s, m, q = [np.concatenate(z) for z in zip(*W)] if W else (np.zeros((0, 3)), np.zeros((0, 3)), *(np.zeros(0) for _ in range(4))); k = ((X > lo) & (X < lo+L_)).all(1) & (m > .01); X, V, a, s, m, q = (z[k] for z in (X, V, a, s, m, q)); print("  spray", len(X), flush=True)
    if len(X) < 50:                                       # nothing breaks yet
        I = np.load(os.path.join(T, "c_%04d.npy" % f)); splat.cv2.imwrite(os.path.join(out, "o_%04d.png" % f), splat.agx(I[..., :3])[..., ::-1]); return
    np.savez(os.path.join(CACHE, SIM, "s_%04d.npz" % f), phi=np.frombuffer(zlib.compress(np.full(n, 124, np.int8).tobytes(), 1), np.uint8), n=np.array(n), x=np.zeros((4, 3), np.uint16), v=np.zeros((4, 3), np.float16), h=1., o=lo, wx=((X-lo)/L_*65535).astype(np.uint16), wv=V.astype(np.float16), wa=np.clip((a+.04)*50, 0, 255).astype(np.uint8), ws=(s*255).astype(np.uint8), wm=np.clip(m*100, 0, 255).astype(np.uint8), wq=q)
    splat.FOC = C["lens"][int(f-C["f"][0])][0]; splat.run(SIM, f, T, out, sig=.021, fm=.8, st=.80, bn=(.10, .16, .20), fine=1.)
def mesh(f, T, m=4):
    import time; t = time.time(); mk.finish({"ring-w1": rings.sea(f, CEN), "ring-far": rings.fill(f)}, T, f, t)
