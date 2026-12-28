"""the lace of old foam as one map: T = how long a spot stays white. cover c shows foam where T > 1-c, so foam opens holes, becomes lace, then strings, then dots.
Made by real transport: bubbles float on a sheet of water that wells up in cells of many sizes and gather where the cells meet; when a spot loses its bubbles is its T."""
import numpy as np, numba as nb, sys, cv2
from scipy.fft import fft2, ifft2, fftfreq
def field(N, L, lmin, lmax, seed):
    k = 2*np.pi*fftfreq(N, L/N); kx, ky = np.meshgrid(k, k, indexing="ij"); K = np.hypot(kx, ky); K[0, 0] = 1; lam = 2*np.pi/K; r = np.random.default_rng(seed); s = (r.normal(size=(N, N))+1j*r.normal(size=(N, N)))*np.exp(-((np.log(lam)-np.log((lmin*lmax)**.5))/np.log((lmax/lmin)**.5))**2)/K; s[0, 0] = 0; p = np.real(ifft2(s)); return p/p.std(), kx, ky, K
@nb.njit(parallel=True, fastmath=True, cache=True)
def warp(a, dx, dy):
    N = a.shape[0]; o = np.empty_like(a)
    for i in nb.prange(N):
        for j in range(N):
            x = i-dx[i, j]; y = j-dy[i, j]; i0 = int(np.floor(x)); j0 = int(np.floor(y)); fx = x-i0; fy = y-j0; a0 = a[i0 % N, j0 % N]*(1-fx)+a[(i0+1) % N, j0 % N]*fx; a1 = a[i0 % N, (j0+1) % N]*(1-fx)+a[(i0+1) % N, (j0+1) % N]*fx; o[i, j] = a0*(1-fy)+a1*fy
    return o
def cells(N, n, seed, jit=.95):
    """distance to the border between cells (0 on the border), periodic, n x n cells"""
    r = np.random.default_rng(seed); px = (np.arange(n)[:, None]+.5+jit*(r.random((n, n))-.5))/n; py = (np.arange(n)[None]+.5+jit*(r.random((n, n))-.5))/n; return _cells(N, n, px.astype(np.float32), py.astype(np.float32))
@nb.njit(parallel=True, fastmath=True, cache=True)
def _cells(N, n, px, py):
    o = np.empty((N, N), np.float32); I = np.empty((N, N), np.int32)
    for i in nb.prange(N):
        for j in range(N):
            x = (i+.5)/N; y = (j+.5)/N; ci = int(x*n); cj = int(y*n); d1 = 9.; bx = by = 0.; b = 0
            for a in range(-2, 3):
                for c in range(-2, 3):
                    u = ci+a; v = cj+c; qx = px[u % n, v % n]+(u-u % n)/n-x; qy = py[u % n, v % n]+(v-v % n)/n-y; d = qx*qx+qy*qy
                    if d < d1: d1 = d; bx = qx; by = qy; b = (u % n)*n+v % n
            m = 9.
            for a in range(-2, 3):
                for c in range(-2, 3):
                    u = ci+a; v = cj+c; qx = px[u % n, v % n]+(u-u % n)/n-x; qy = py[u % n, v % n]+(v-v % n)/n-y; ex = qx-bx; ey = qy-by; l = (ex*ex+ey*ey)**.5
                    if l > 1e-7: m = min(m, (.5*(qx+bx)*ex+.5*(qy+by)*ey)/l)
            o[i, j] = m*n; I[i, j] = b
    return o, I
@nb.njit(parallel=True, fastmath=True, cache=True)
def drift(x, y, gx, gy, k, M):
    """moves the bubbles along a flow given on M x M nodes (periodic, places in 0..1)"""
    for p in nb.prange(len(x)):
        u = x[p]*M; v = y[p]*M; i = int(np.floor(u)); j = int(np.floor(v)); f = u-i; g = v-j; a = (1-f)*(1-g); b = f*(1-g); c = (1-f)*g; d = f*g; i0 = i % M; i1 = (i+1) % M; j0 = j % M; j1 = (j+1) % M
        x[p] += k*(a*gx[i0, j0]+b*gx[i1, j0]+c*gx[i0, j1]+d*gx[i1, j1]); y[p] += k*(a*gy[i0, j0]+b*gy[i1, j0]+c*gy[i0, j1]+d*gy[i1, j1])
@nb.njit(cache=True, fastmath=True)
def splat(x, y, N):
    o = np.zeros((N, N), np.float32)
    for p in range(len(x)):
        u = x[p]*N; v = y[p]*N; i = int(np.floor(u)); j = int(np.floor(v)); f = u-i; g = v-j; o[i % N, j % N] += (1-f)*(1-g); o[(i+1) % N, j % N] += f*(1-g); o[i % N, (j+1) % N] += (1-f)*g; o[(i+1) % N, (j+1) % N] += f*g
    return o
def make(N=4096, L=48., seed=3, sub=2, M=2048):
    g = (np.arange(N*sub)+.5)/(N*sub); x, y = np.meshgrid(g, g, indexing="ij"); r = np.random.default_rng(1); x = (x.ravel()+r.normal(size=x.size)*.3/N).astype(np.float32); y = (y.ravel()+r.normal(size=y.size)*.3/N).astype(np.float32)
    k = 2*np.pi*fftfreq(M, 1/M); kx, ky = np.meshgrid(k, k, indexing="ij"); K2 = kx*kx+ky*ky; K2[0, 0] = 1; lam = 2*np.pi/np.sqrt(K2)*L
    for lm, D, cu in ((.22, .8, .25), (.55, .85, .3), (1.4, .9, .35), (3.4, .9, .4), (8., .75, .5)):        # from the smallest wells to the biggest: every bigger one carries the web of the smaller ones along
        r = np.random.default_rng(int(lm*100)+seed); w = (r.normal(size=(M, M))+1j*r.normal(size=(M, M)))*np.exp(-(np.log(lam/lm)/.42)**2); w[0, 0] = 0; dn = np.real(ifft2(w)).std(); chi = -w/K2/dn; c = (r.normal(size=(M, M))+1j*r.normal(size=(M, M)))*np.exp(-(np.log(lam/lm)/.42)**2); c = c/np.real(ifft2(c)).std()/K2; gx = np.real(ifft2(1j*kx*chi+cu*1j*ky*c)).astype(np.float32); gy = np.real(ifft2(1j*ky*chi-cu*1j*kx*c)).astype(np.float32)
        for _ in range(6): drift(x, y, gx, gy, D/6*1.0, M)
    d = splat(x, y, N); d = cv2.GaussianBlur(np.pad(d, 8, mode="wrap"), (0, 0), 1.1)[8:-8, 8:-8]; np.save(r"C:\Users\Guest\museum_water_cache\water_wave\lace_d.npy", d.astype(np.float16)); s = np.sort(d.ravel()[::17]); return np.interp(d, s, np.linspace(0, 1, len(s))).astype(np.float32)
if __name__ == "__main__":
    nb.set_num_threads(8); T = make(); np.save(r"C:\Users\Guest\museum_water_cache\water_wave\lace.npy", T.astype(np.float16)); cv2.imwrite("tex_lace.png", (T*65535).astype(np.uint16)); r = [np.clip((T[:1400, :1400]-(1-c))/.06, 0, 1) for c in (.15, .3, .5, .75)]; cv2.imwrite("tests/lace.jpg", np.vstack([np.hstack(r[:2]), np.hstack(r[2:])])*255)
