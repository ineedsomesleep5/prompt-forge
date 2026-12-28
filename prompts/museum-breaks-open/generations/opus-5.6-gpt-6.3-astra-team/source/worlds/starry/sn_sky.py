"""the matter of the sky: filaments, silk and sparks along the traced flow. numba, 4 threads.   python sn_sky.py <width> [preview]"""
import os, sys; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; os.environ["NUMBA_NUM_THREADS"] = "4"
import cv2, numpy as np, numba as nb, time
cv2.setNumThreads(4); R = r"D:\Blender Videos\museum\worlds\starry"; W = R+r"\work"; T0 = time.time()
@nb.njit(parallel=True, fastmath=True, cache=True)
def lic(c2, s2, no, H, Wd, n, step, taper):
    """line integral of a wrapping noise along an ORIENTATION field (double angle: no seams where the flow turns round). n steps to both sides, step in output pixels"""
    h, w = c2.shape; nh, nw = no.shape; out = np.empty((H, Wd), np.float32); sx, sy = (w-1)/(Wd-1), (h-1)/(H-1)
    for j in nb.prange(H):
        for i in range(Wd):
            a = no[j % nh, i % nw]; tw = 1.
            for sg in (1., -1.):
                x, y = float(i), float(j); px, py = 0., 0.
                for k in range(n):
                    fx, fy = min(max(x*sx, 0.), w-1.001), min(max(y*sy, 0.), h-1.001); ix, iy = int(fx), int(fy); fx -= ix; fy -= iy
                    a00, a01, a10, a11 = (1-fx)*(1-fy), fx*(1-fy), (1-fx)*fy, fx*fy
                    c = c2[iy, ix]*a00+c2[iy, ix+1]*a01+c2[iy+1, ix]*a10+c2[iy+1, ix+1]*a11; s = s2[iy, ix]*a00+s2[iy, ix+1]*a01+s2[iy+1, ix]*a10+s2[iy+1, ix+1]*a11
                    m = np.sqrt(c*c+s*s)+1e-6; c /= m; ux = np.sqrt(max(0., .5*(1+c))); uy = np.sqrt(max(0., .5*(1-c))); uy = uy if s >= 0 else -uy
                    if k == 0: ux *= sg; uy *= sg
                    elif ux*px+uy*py < 0: ux = -ux; uy = -uy
                    px, py = ux, uy; x += ux*step; y += uy*step
                    gx, gy = np.floor(x), np.floor(y); tx, ty = x-gx, y-gy; x0, y0 = int(gx) % nw, int(gy) % nh; x1, y1 = (x0+1) % nw, (y0+1) % nh
                    v = (no[y0, x0]*(1-tx)+no[y0, x1]*tx)*(1-ty)+(no[y1, x0]*(1-tx)+no[y1, x1]*tx)*ty
                    q = 1.-(k+1)/(n+1.)*taper; a += v*q; tw += q
            out[j, i] = a/tw
    return out
def double(vx, vy): m = vx*vx+vy*vy+1e-9; return ((vx*vx-vy*vy)/m).astype(np.float32), (2*vx*vy/m).astype(np.float32)
def noise(n, sg, seed):
    f = np.random.default_rng(seed).standard_normal((n, n)).astype(np.float32)
    if sg > 0: f = cv2.GaussianBlur(np.pad(f, 64, mode="wrap"), (0, 0), sg)[64:-64, 64:-64]
    return (f-f.mean())/f.std()
def norm(a): return (a-a.mean())/a.std()
def curl(h, w, sg, seed):
    f = np.random.default_rng(seed).standard_normal((h, w)).astype(np.float32); f = cv2.GaussianBlur(f, (0, 0), sg); gy, gx = np.gradient(f); s = np.hypot(gx, gy).std()*1.5; return gy/s, -gx/s
def layers(WD, vx, vy, seed=0, turb=1., k=None):
    """-> silk, strands, threads: three normal-distributed maps (mean 0, std 1), each with its own turbulence so that the lines cross"""
    h, w = vx.shape; HD = int(round(WD*h/w)); k = k or WD/8192; o = []
    for q, (sg, n, st, am, wl, res) in enumerate(((11., 60, 4., .30, 34, 4), (3.2, 80, 2., .22, 17, 2), (1.05, 70, 1.3, .16, 9, 1))):
        a, b = curl(h, w, wl, 11+q+seed); a2, b2 = curl(h, w, wl*.45, 31+q+seed); dl = turb*(am*a+.5*am*b2); C, D = double(vx, vy); cd, sd = np.cos(2*dl), np.sin(2*dl); sx, sy = (C*cd-D*sd).astype(np.float32), (D*cd+C*sd).astype(np.float32); W_, H_ = WD//res, HD//res
        L = lic(sx, sy, noise(2048, sg*k/res, 51+q+seed), H_, W_, int(n*max(k, .35)), st/res*1., 1.); o.append(cv2.resize(norm(L), (WD, HD), interpolation=cv2.INTER_CUBIC) if res > 1 else norm(L)); print("  lic", q, "%.0fs" % (time.time()-T0), flush=True)
    return o
if __name__ == "__main__":
    WD = int(sys.argv[1]); z = np.load(W+r"\flow.npz"); vx, vy, col = z["vx"], -z["vy"], z["col"]; S = layers(WD, vx, vy)
    np.savez(W+r"\lic_%d.npz" % WD, *[s.astype(np.float16) for s in S]); print("done %.0fs" % (time.time()-T0))
