"""tex/web.png: tileable foam map (4 m wide). R: equal shares 0..1, white where R > 1-cover, a web of threads that grows together;  G: thickness of the foam;  B: fine bubbles.   plain CPU, 8 threads"""
import numpy as np, cv2, sys, time
from scipy.spatial import cKDTree
import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4096; T = time.time(); rng = np.random.default_rng(4)
def fbm(b, seed, lo=1, hi=None):
    """periodic noise with spectrum 1/f^b, about -1..1"""
    r = np.random.default_rng(seed); n = min(N, 1024 if (hi or 1e9) <= 200 else N); f = np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n, np.fft.rfftfreq(n)*n, indexing="ij")); a = np.where((f >= lo) & (f <= (hi or n/3)), np.maximum(f, 1.)**-b, 0); q = np.fft.irfft2(np.fft.rfft2(r.normal(size=(n, n)))*a, s=(n, n)); q = (q/q.std()*.5).astype(np.float32)
    return q if n == N else cv2.resize(np.pad(q, 2, mode="wrap"), None, fx=N/n, fy=N/n, interpolation=cv2.INTER_CUBIC)[2*N//n:2*N//n+N, 2*N//n:2*N//n+N]
yy, xx = np.meshgrid((np.arange(N)+.5)/N, (np.arange(N)+.5)/N, indexing="ij"); wx = fbm(1.9, 1)*.030+fbm(1.9, 2, 6, 60)*.017+fbm(1.7, 12, 24, 200)*.0035; wy = fbm(1.9, 3)*.030+fbm(1.9, 4, 6, 60)*.017+fbm(1.7, 14, 24, 200)*.0035
def web(m, seed, wk):
    r = np.random.default_rng(seed); p = r.random((m, 2)); P = np.concatenate([p+np.array([i, j]) for i in (-1, 0, 1) for j in (-1, 0, 1)]); P = P[((P > -.25) & (P < 1.25)).all(1)]; q = np.stack([xx+wx*wk, yy+wy*wk], -1).reshape(-1, 2); d, i = cKDTree(P).query(q, k=3, workers=8); a = P[i[:, 0]]; e = 9.
    for j in (1, 2): b = P[i[:, j]]; e = np.minimum(e, (d[:, j]**2-d[:, 0]**2)/(2*np.linalg.norm(b-a, axis=1)+1e-9))
    return (e.reshape(N, N)*m**.5).astype(np.float32)      # 0 at a thread, about .5 in the middle of a hole
E = [web(44, 5, 1.), web(300, 6, .9), web(1900, 7, .8), web(11000, 8, .6)]; g = [fbm(1.6, 20+i, 1, 60) for i in range(5)]; print("webs %.0fs" % (time.time()-T), flush=True)
t = np.zeros((N, N), np.float32)
for e, w, a, m in zip(E, (.17, .15, .15, .16), (1., .86, .66, .44), g): t = np.maximum(t, a*(1+.35*m)*np.exp(-e/(w*np.clip(1+1.1*m, .25, 2.5))))
t = t+.30*g[4]+.05*fbm(1.2, 40, 20); t = cv2.GaussianBlur(np.pad(t, 32, mode='wrap'), (0, 0), N/4096*2.6)[32:-32, 32:-32]; q = np.sort(t[::4, ::4].ravel()); R = np.interp(t, q, np.linspace(0, 1, len(q))).astype(np.float32)
G = cv2.GaussianBlur(np.tile(R, (1, 1)), (0, 0), N/400, borderType=cv2.BORDER_REFLECT); G = (G-G.min())/(G.max()-G.min()); b = np.exp(-E[3]/.10)*.6+fbm(.9, 50, 60)*.35+.3; B = np.clip(b, 0, 1)
im = np.stack([B, G, R], -1); cv2.imwrite("tex/web.png", (im*255+.5).clip(0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 4]); print("done %.0fs" % (time.time()-T), flush=True)
L = []; c = R[::max(1, N//1024), ::max(1, N//1024)][:512, :512]
for co in (.08, .2, .4, .6, .85): f = np.clip((c-(1-co))*14+.5, 0, 1)[..., None]; L.append((np.array([52, 60, 12])*(1-f)+240*f).astype(np.uint8))
cv2.imwrite("tests/web.jpg", np.concatenate(L, 1), [cv2.IMWRITE_JPEG_QUALITY, 90])
