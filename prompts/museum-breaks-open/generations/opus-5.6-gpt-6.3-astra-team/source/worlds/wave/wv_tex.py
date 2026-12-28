"""bakes the tileable textures of the wave world (plain python): foam lace, ripples, streaks. python wv_tex.py [size]"""
import numpy as np, sys, cv2, os, time
from scipy.spatial import cKDTree
import scipy.fft as sf
os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2048; R = np.random.default_rng(5); T0 = time.time()
kx = np.fft.fftfreq(N)*N; KX, KY = np.meshgrid(kx, kx, indexing="ij"); K = np.hypot(KX, KY); K[0, 0] = 1
def field(lo, hi, p=2., seed=0, ani=None):
    """periodic gaussian field, spectrum k^-p between lo and hi cycles per tile"""
    r = np.random.default_rng(seed); w = r.normal(size=(N, N)).astype(np.float32); F = sf.fft2(w, workers=5); A = K**(-p/1.)*(K >= lo)*np.exp(-(K/hi)**4); A = A if ani is None else A*ani
    f = sf.ifft2(F*A, workers=5).real; return ((f-f.mean())/f.std()).astype(np.float32)
def uniform(f): o = np.argsort(f.ravel(), kind="stable"); r = np.empty(o.size, np.float32); r[o] = np.linspace(0, 1, o.size, dtype=np.float32); return r.reshape(f.shape)
g = (np.arange(N)+.5)/N; GX, GY = np.meshgrid(g, g, indexing="ij")
def up(f, k): g_ = cv2.resize(np.pad(f, 4, mode="wrap"), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); return g_[4*k:-4*k, 4*k:-4*k]
def cells(n, warp, seed, jitter=1., gone=.22, sub=1, wall=True):
    """distance to the nearest wall between n x n jittered cells, and to the cell's middle, in cell widths. sub: worked out on a coarser grid"""
    r = np.random.default_rng(seed); i = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing="ij"), -1).reshape(-1, 2); p = ((i+.5+jitter*(r.random((n*n, 2))-.5))/n) % 1.; keep = r.random(len(p)) > gone; p = p[keep]
    q = np.stack([(GX+warp[0])[::sub, ::sub] % 1., (GY+warp[1])[::sub, ::sub] % 1.], -1).reshape(-1, 2).astype(np.float64); q[q >= 1] = 0; M = N//sub
    if not wall: d, _ = cKDTree(p, boxsize=1.).query(q, k=1, workers=5); c = (d*n).reshape(M, M).astype(np.float32); return None, (up(c, sub) if sub > 1 else c)
    d, k = cKDTree(p, boxsize=1.).query(q, k=5, workers=5); a = p[k[:, 0]]; e = np.full(len(q), 9.)
    for m_ in range(1, 5): ab = (p[k[:, m_]]-a+.5) % 1.-.5; e = np.minimum(e, (d[:, m_]**2-d[:, 0]**2)/(2*np.linalg.norm(ab, axis=1)+1e-9))
    e = (e*n).reshape(M, M).astype(np.float32); return (up(e, sub) if sub > 1 else e), None
psi = field(2, 14, 2.6, 1); wx, wy = np.gradient(psi, 1/N); m = np.sqrt((wx**2+wy**2).mean()); w1 = (-wy/m*.017, wx/m*.017)          # swirling warp: foam that has been stirred
psi2 = field(8, 60, 2.4, 2); vx, vy = np.gradient(psi2, 1/N); m = np.sqrt((vx**2+vy**2).mean()); w2 = (w1[0]-vy/m*.0035, w1[1]+vx/m*.0035)
print("warp", time.time()-T0)
S_ = N//1024; e1, _ = cells(9, w2, 1, sub=S_); e2, _ = cells(27, w2, 2, sub=S_); e3, _ = cells(76, w2, 3, sub=max(1, S_//2)); e4, _ = cells(210, w2, 4, gone=.35, sub=max(1, S_//2)); print("cells", time.time()-T0)
big = field(1, 9, 1.7, 7); mid = field(10, 200, 1.5, 8)
hole = lambda e, k: np.clip(e/k, 0, 1)**.7
P = hole(e1, .40)*.36+hole(e2, .40)*.30+hole(e3, .40)*.20+hole(e4, .42)*.10+.135*big+.05*mid+.035*field(60, N/4, 1.3, 10)
lace = 1-uniform(P)                                       # foam where lace > 1 - cover
wb = (w1[0]*.10-vy/m*.0009, w1[1]*.10+vx/m*.0009)                 # froth: round bubbles and lumps of several sizes, hardly stirred
dome = lambda n, sd, gone, k: np.clip(1-(cells(n, wb, sd, 1., gone, 1 if n > 400 else 2, False)[1]/k)**2, 0, 1)**.5
bub = .30*dome(70, 31, .30, .85)+.26*dome(190, 32, .45, .85)+.22*dome(520, 33, .55, .95)+.42*uniform(field(20, N/3.2, 1.28, 9)); bub = np.clip((bub-bub.min())/(bub.max()-bub.min())*1.1-.06, 0, 1)
ang = np.arctan2(KY, KX); streak = uniform(field(2, 260, 1.35, 11, ani=np.exp(-(KX/ (np.abs(KY)*.10+1.2))**2)))     # long along axis 0 (rows = v)
im = np.stack([streak, bub, lace], -1)                    # BGR on disk: R lace, G bubbles, B streak
cv2.imwrite("tex/foam_new.png", (np.clip(im, 0, 1)*65535).astype(np.uint16)); os.replace("tex/foam_new.png", "tex/foam.png"); print("foam", time.time()-T0)
# ripples: two directional seas, height, 16 bit
def sea(lo, hi, p, d, spread, seed): c = np.cos(ang-d); return field(lo, hi, p, seed, ani=np.clip(c, 0, 1)**spread+.12)
rip = sea(4, N/5, 1.95, .5, 2.5, 21)+.55*sea(9, N/4, 1.85, -.7, 2.0, 22); rip = rip-.18*np.abs(rip)**1.3*-1    # sharper crests
rip = (rip-rip.min())/(rip.max()-rip.min()); cv2.imwrite("tex/ripple_new.png", (rip*65535).astype(np.uint16)); os.replace("tex/ripple_new.png", "tex/ripple.png"); print("done", time.time()-T0)
v = np.zeros((900, 1800, 3), np.uint8)
for i, c in enumerate((.25, .5, .75)):
    M = np.clip((lace[:600, :600]-(1-c))/.06+.5, 0, 1)*(.55+.45*bub[:600, :600]); v[:600, i*600:(i+1)*600] = (np.array([90, 45, 12])*(1-M[..., None])+255*M[..., None])
for i, q in enumerate((streak, bub, rip)): v[600:, i*600:(i+1)*600] = (q[:300, :600, None]*255)
cv2.imwrite("tests/tex.jpg", v); k = N//4; cv2.imwrite("tests/tex2.jpg", np.hstack([(np.clip(bub[:k, :k], 0, 1)*255).astype(np.uint8), (lace[:k, :k]*255).astype(np.uint8)]))
