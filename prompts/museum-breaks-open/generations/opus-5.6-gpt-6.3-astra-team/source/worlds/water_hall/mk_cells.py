"""foam map for the flood: round cells of many sizes, walls of foam between them, no fibres. Value = share of foam at which this place turns white (uniform 0..1). tileable. -> tex/cells.png (16 bit)"""
import numpy as np, sys, time; from scipy.spatial import cKDTree; from scipy.ndimage import zoom, gaussian_filter
from PIL import Image
N = int(sys.argv[1]) if len(sys.argv) > 1 else 4096; r = np.random.default_rng(4); t0 = time.time()
def fn(n, seed):
    """smooth tileable noise, n lumps across, sd 1"""
    q = np.random.default_rng(seed); k = np.fft.fftfreq(512, 1/512); K = np.hypot(*np.meshgrid(k, k)); a = np.fft.ifft2(np.fft.fft2(q.normal(size=(512, 512)))*np.exp(-(K/n)**2)).real; a = (a-a.mean())/a.std(); a = np.pad(a, 1, mode="wrap"); z = N//512; u = (np.arange(N)+.5)/z-.5+1; i = np.floor(u).astype(int); f = (u-i).astype(np.float32); f = f*f*(3-2*f) if False else f; b = a[i]*(1-f[:, None])+a[i+1]*f[:, None]; return (b[:, i]*(1-f)+b[:, i+1]*f).astype(np.float32)
y, x = np.meshgrid((np.arange(N)+.5)/N, (np.arange(N)+.5)/N, indexing="ij"); x = x.astype(np.float32); y = y.astype(np.float32)
def warp(px, py, a): return (px+a*0) % 1.
W = np.zeros((N, N), np.float32); D = 0
wx = x+.0052*fn(7, 1)+.0024*fn(20, 2)+.0010*fn(60, 3); wy = y+.0052*fn(7, 4)+.0024*fn(20, 5)+.0010*fn(60, 6); P = np.stack([(wx % 1.).ravel(), (wy % 1.).ravel()], 1)
dens = np.random.default_rng(77)
def cells(n, clump, seed):
    """n = cells across; walls = 1, middle of a cell = 0"""
    q = np.random.default_rng(seed); g = fn(5, seed+50)[::8, ::8]; c = q.random((n*n*6, 2)); k = np.minimum((c*g.shape[0]).astype(int), g.shape[0]-1); p = np.exp(clump*g[k[:, 1], k[:, 0]]); p = p/np.percentile(p, 97); c = c[q.random(len(c)) < p]; c = c[:n*n]
    d, _ = cKDTree(c, boxsize=1.).query(P, k=2, workers=8); d = d.astype(np.float32); m = (d[:, 1]-d[:, 0])/(d[:, 1]+d[:, 0]+1e-9); s = np.minimum(d[:, 0]*n*1.6, 1.); return ((1-m)**1.0*(.35+.65*s)).reshape(N, N)      # small distance to the middle = hole, even in small cells
L = [(13, .5, .55), (30, .5, .80), (70, .5, .75), (160, .4, .50), (350, .2, .28)]; T = .22*fn(6, 31)+.16*fn(16, 32)+.10*fn(44, 33)
for i, (n, c, w) in enumerate(L):
    q = cells(n, c, 100+i); q = (q-q.mean())/q.std(); T += w*q*(1 if i < 2 else np.clip(.8+.5*fn(9, 200+i), .1, 2.)); print(n, "%.0fs" % (time.time()-t0), flush=True)
o = np.argsort(T.ravel()[::7]); s = T.ravel()[::7][o]; q = np.interp(T.ravel(), s[::50], np.linspace(0, 1, len(s[::50]))).reshape(N, N); q = q.T.copy(); Image.fromarray((q*65535).astype(np.uint16)).save("tex/cells.png"); print("done %.0fs" % (time.time()-t0))
a = N*3//8; S = [Image.fromarray(((q[:a, :a] > 1-c)*255).astype(np.uint8)).resize((700, 700)) for c in (.2, .45, .75)]; w = Image.new("L", (2100, 700)); [w.paste(p, (700*i, 0)) for i, p in enumerate(S)]; w.save(sys.argv[2])
