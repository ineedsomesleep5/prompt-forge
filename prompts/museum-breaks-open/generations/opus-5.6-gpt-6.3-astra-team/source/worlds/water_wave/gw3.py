"""the great wave in 3D. python gw3.py <h> <name> [last frame]: solves from frame 117 on, saves surface band + particles of every frame"""
import sys, os, time, numpy as np; sys.path.insert(0, r"D:\Blender Videos\museum\worlds\water_wave")
from flip import *; from gw import *; from store import Saver
from wv_num import fbm
CACHE = r"C:\Users\Guest\museum_water_cache\water_wave"
h = float(sys.argv[1]); name = sys.argv[2]; LAST = int(sys.argv[3]) if len(sys.argv) > 3 else 236; EV = int(sys.argv[4]) if len(sys.argv) > 4 else 1; out = os.path.join(CACHE, name); os.makedirs(out, exist_ok=True)
D = 20.; X0, Y00, Z0 = -240., 10., -D; SZ = (336., 208., 176.); r8 = lambda q: int(np.ceil(q/8))*8; n = tuple(r8(q/h) for q in SZ); H = 131.; F0 = 117
P = dict(c=34., cf=3., thr=22., up=16., k0=.90, dx=-5.)
def shape(y):
    """height factor, curl factor, place of the crest for one cut"""
    near, far, y0 = 52., 58., 97.; q = (y-y0)/(near if y < y0 else far); g = 1/(1+abs(q)**2.4*.9) if q < 0 else np.exp(-abs(q)**2.*.8); g *= float(smooth(y0-1.45*near, y0-.85*near, y))*float(1-smooth(200, 214, y)); c = 1-.55*float(smooth(.5, 1.7, abs(q))) if q < 0 else 1-.8*float(smooth(.12, 1.05, q))
    return g, c, -.45*max(y-y0, 0)**1.35*.38
if __name__ == "__main__":
    T0 = time.time(); xs = X0+(np.arange(n[0])+.5)*h; ys = Y00+(np.arange(n[1])+.5)*h; zs = Z0+(np.arange(n[2])+.5)*h; phi = np.empty(n, np.float32); U = np.empty(n, np.float32); W = np.empty(n, np.float32); hs = max(1., h); st = max(1, int(round(2./h)))
    from concurrent.futures import ThreadPoolExecutor
    cuts = list(range(0, n[1], st))+[n[1]-1]
    def cut(j):
        g, c, bx = shape(ys[j]); wob = .05*float(vnoise(np.array([[ys[j]/26., 0, 3.3]]), 11)[0]); poly = section(H*max(g, .004), np.clip(P["k0"]*c+wob, 0, 1.2), -55+P["dx"]-P["cf"]*52/30.+bx, D); f = solid2(poly, X0, Z0, n[0], n[2], h, D, ss=2); p = {**P, "thr": P["thr"]*g**.5*c, "up": P["up"]*g**.5}; u, w = speed2(f, h, D, X0, Z0, p, H*max(g, .15)); return j, f, u, w
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(cut, cuts))
    for (j0, f0, u0, w0), (j1, f1, u1, w1) in zip(R, R[1:]):
        for j in range(j0, j1+1): a = (j-j0)/max(j1-j0, 1); phi[:, j] = f0+(f1-f0)*a; U[:, j] = u0+(u1-u0)*a; W[:, j] = w0+(w1-w0)*a
    # the sea is never smooth: turbulence of many sizes in the start speed, strongest in the crest
    X, Z = np.meshgrid(xs, zs, indexing="ij"); amp = 1.2+3.4*smooth(40, 110, Z)
    rs = np.random.default_rng(5)
    def turb(L, seed):
        q = np.random.default_rng(seed).normal(size=tuple(int(np.ceil(m*h/L))+3 for m in n)).astype(np.float32); from scipy.ndimage import zoom; z = zoom(q, [(m+0.)/(k-2.) for m, k in zip(n, q.shape)], order=3 if h > .8 else 1); return z[:n[0], :n[1], :n[2]]
    for L, a in ((26., 1.), (11., .8), (5., .6)):
        for A, sd in ((U, 1), (W, 2)): t = turb(L, int(L)*10+sd); A += t[:n[0], :n[1], :n[2]]*(amp*a*.7)[:, None]
    V = turb(26., 3)[:n[0], :n[1], :n[2]]*(amp*.7)[:, None]+turb(11., 4)[:n[0], :n[1], :n[2]]*(amp*.6)[:, None]
    s = Flip(n, h, int(min(30e6, 3.2e5*(1/h)**2*20)), U0=-P["c"]+P["cf"], U1=-P["c"]+P["cf"], drain=3., src=4, lev=D/h); u = np.zeros(s.fs[0], np.float32); u[1:-1] = .5*(U[1:]+U[:-1]); u[0] = u[1]; u[-1] = u[-2]; w = np.zeros(s.fs[2], np.float32); w[:, :, 1:-1] = .5*(W[:, :, 1:]+W[:, :, :-1]); v = np.zeros(s.fs[1], np.float32); v[:, 1:-1] = .5*(V[:, 1:]+V[:, :-1])
    del U, V, W; s.set(phi, [u, v, w]); del u, v, w; print("START", n, "np", s.np, "%.0fs" % (time.time()-T0), flush=True)
    save = Saver(s, out, (X0, Y00, Z0))
    for f in range(F0, LAST+1):
        if (f-119) % EV == 0: save(f)
        t = time.time(); k = s.frame(1/30., most=4)
        if f % 8 == 0: print("f", f, "steps", k, "cg", s.it, "np %.1fM" % (s.np/1e6), "%.1fs" % (time.time()-t), "v %.0f" % s.vmax(), flush=True)
    save.close(); print("DONE %.0fs" % (time.time()-T0))
