"""ripple2.png: water surface from a wind-wave spectrum, crests sharpened by the sideways motion of the water (Tessendorf), tiling, 16 bit. python wv_rip.py"""
import numpy as np, cv2, sys, time
def field(N=4096, seed=3, lo=3.5, hi=150., p=4.3, dirs=((.35, 1.), (1.25, .55), (-.75, .45)), spread=1.6, chop=.36):
    R = np.random.default_rng(seed); k = np.fft.fftfreq(N, 1/N).astype(np.float32); kr = np.fft.rfftfreq(N, 1/N).astype(np.float32); KX, KY = np.meshgrid(kr, k); K = np.hypot(KX, KY); K[0, 0] = 1; th = np.arctan2(KY, KX)
    D = sum(w*(np.cos(th-a)**2)**spread for a, w in dirs)+.10; A = np.sqrt(D)*K**(-p/2)*np.exp(-(lo/K)**4)*np.exp(-(K/hi)**2); H = A*(R.normal(0, 1, K.shape)+1j*R.normal(0, 1, K.shape)).astype(np.complex64); H[0, 0] = 0
    ir = lambda F: np.fft.irfft2(F, s=(N, N)).astype(np.float32); h = ir(H); sl = np.sqrt((ir(1j*KX*H)**2+ir(1j*KY*H)**2).mean())*2*np.pi/N; h /= sl; dx, dy = ir(-1j*KX/K*H)/sl, ir(-1j*KY/K*H)/sl          # now the mean slope is 1 pixel per pixel
    q = .30*chop; gx, gy = np.meshgrid(np.arange(N, dtype=np.float32), np.arange(N, dtype=np.float32)); ux, uy = gx, gy; rm = lambda f, x, y: cv2.remap(f, np.mod(x, N).astype(np.float32), np.mod(y, N).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    for _ in range(7): ux, uy = gx-q*rm(dx, ux, uy), gy-q*rm(dy, ux, uy)
    return rm(h, ux, uy)
slope = lambda h: np.sqrt(((np.roll(h, 1, 0)-h)**2+(np.roll(h, 1, 1)-h)**2).mean())
if __name__ == "__main__":
    t = time.time(); h = field(); lo, hi = h.min(), h.max(); u = np.clip((h-lo)/(hi-lo), 0, 1); cv2.imwrite("tex/ripple2.png", (u*65535).astype(np.uint16)); o = cv2.imread("tex/ripple.png", cv2.IMREAD_UNCHANGED); print("old", o.shape, o.dtype); o = o if o.ndim == 2 else o[..., 0]; o = o/np.iinfo(o.dtype).max
    so, sn = slope(o.astype(np.float32)), slope(u); print("slope per pixel old %.5f new %.5f" % (so, sn)); amp = ((47, 3.4), (13, 1.05), (3.1, .24)); print("rms slope of the three layers old", [round(a*so*4096/t_, 3) for t_, a in amp], "new", [round(a*sn*4096/t_, 3) for t_, a in amp])
    def lit(z, k): gx = np.roll(z, -1, 1)-np.roll(z, 1, 1); gy = np.roll(z, -1, 0)-np.roll(z, 1, 0); n = np.stack([-gx*k, -gy*k, 1+0*gx], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); r = 2*n[..., 2:]*n-np.array([0, 0, 1.]); return np.clip(60+190*np.clip(r@np.array([.5, .3, .81]), 0, 1)**6, 0, 255)
    cv2.imwrite("tests/rp.jpg", np.hstack([cv2.resize(lit(u, .14/sn), (800, 800), interpolation=cv2.INTER_AREA), lit(u, .14/sn)[1000:1800, 1000:1800], lit(o, .14/so)[1000:1800, 1000:1800]])); print("%.0fs" % (time.time()-t))
