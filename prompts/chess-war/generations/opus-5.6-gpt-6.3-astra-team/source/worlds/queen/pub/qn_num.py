"""World queen: heavy numeric geometry, run with the system python (numba, scipy). Writes geo/*.npz, which build.py reads.
python qn_num.py clouds | corona | gown | drops | all        world units: queen 100 high, foot at the origin, clouds around z = 0"""
import os, sys, math, time
os.environ.setdefault("NUMBA_NUM_THREADS", "4"); os.environ.setdefault("OMP_NUM_THREADS", "4")
import numpy as np, numba as nb
from scipy import ndimage as ndi
if sys.platform == "win32":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = os.path.dirname(os.path.abspath(__file__)); GEO = os.path.join(HERE, "geo"); TAU = 2*math.pi; T0 = time.time()
def log(*a): print("%.1fs" % (time.time()-T0), *a, flush=True)

# ------------------------------------------------------------------ noise
@nb.njit(cache=True, fastmath=True)
def h3(x, y, z, s):
    h = (x*374761393+y*668265263+z*1440662683+s*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; h = ((h ^ (h >> 16))*2654435769) & 0xffffffff
    return ((h ^ (h >> 15)) & 0xffffff)/16777215.
@nb.njit(cache=True, fastmath=True)
def gn(x, y, z, s):
    """gradient noise about -1..1"""
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x-ix, y-iy, z-iz; ix, iy, iz = int(ix), int(iy), int(iz); r = 0.
    for a in (0, 1):
        u = fx-a; wu = 1-abs(u); wu = wu*wu*wu*(wu*(wu*6-15)+10)
        for b in (0, 1):
            v = fy-b; wv = 1-abs(v); wv = wv*wv*wv*(wv*(wv*6-15)+10)
            for c in (0, 1):
                w = fz-c; ww = 1-abs(w); ww = ww*ww*ww*(ww*(ww*6-15)+10)
                t = h3(ix+a, iy+b, iz+c, s)*TAU; p = h3(ix+a, iy+b, iz+c, s+7)*2-1; q = math.sqrt(1-p*p)
                r += wu*wv*ww*(u*q*math.cos(t)+v*q*math.sin(t)+w*p)
    return r*1.7
@nb.njit(cache=True, fastmath=True)
def fbm(x, y, z, o, s):
    r = 0.; a = 1.
    for i in range(o): r += a*gn(x, y, z, s+i*13); x *= 2.03; y *= 2.03; z *= 2.03; a *= .5
    return r
@nb.njit(cache=True, fastmath=True)
def puff(x, y, z, s):
    """0..1: round bump in every cell, smooth union: cauliflower"""
    ix, iy, iz = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); acc = 0.
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                i, j, k = ix+a, iy+b, iz+c; dx = i+h3(i, j, k, s)-x; dy = j+h3(i, j, k, s+1)-y; dz = k+h3(i, j, k, s+2)-z; R = .72+.36*h3(i, j, k, s+3)
                d = 1-(dx*dx+dy*dy+dz*dz)/(R*R)
                if d > 0: acc += math.exp(9*math.sqrt(d))-1
    return math.log(1+acc)/9

# ------------------------------------------------------------------ the sea of clouds: one height field, then pushed out along its own normal
@nb.njit(cache=True, fastmath=True, parallel=True)
def cloud_h(X, Y, H):
    n, m = X.shape
    for i in nb.prange(n):
        for j in range(m):
            x, y = X[i, j], Y[i, j]; r = math.sqrt(x*x+y*y)
            wx = x+26*fbm(x/140, y/140, 3.1, 3, 5); wy = y+26*fbm(x/140, y/140, 9.7, 3, 6)
            far = min(1., max(0., (r-420)/900)); far = far*far*(3-2*far); near = min(1., max(0., (r-60)/170)); near = near*near*(3-2*near)
            big = fbm(x/520, y/520, .5, 4, 11); tower = max(0., fbm(x/900, y/900, 4.5, 4, 31)-.02)
            az = abs(math.atan2(x, y)); side = min(1., max(0., (az-.42)/.5)); side = side*side*(3-2*side); h = -9+near*(16*big)+far*(30*big+34*puff(wx/330, wy/330, .2, 61)+side*tower**1.15*(45+70*puff(wx/280, wy/280, .4, 62)))
            a = .30+.70*near; h += a*(15+20*far)*puff(wx/92, wy/92, .3, 41)+a*(9+8*far)*puff(wx/41, wy/41, .7+h/60, 42)
            if far > .3: h += far*34*puff(wx/210, wy/210, h/260, 47)
            road = min(abs(x), abs(y), abs(x-y)*.7071, abs(x+y)*.7071); v = min(1., max(0., (road-34)/60)); v = v*v*(3-2*v); inner = 1-min(1., max(0., (r-760)/500))
            low = h-24; dip = min(h-24, -7+.12*h); h = h*(1-inner)+inner*(low*v+dip*(1-v)); H[i, j] = h
@nb.njit(cache=True, fastmath=True, parallel=True)
def cloud_d(P, Nn, S, D):
    n, m = D.shape
    for i in nb.prange(n):
        for j in range(m):
            x, y, z = P[i, j]; sp = S[i, j]; d = 0.; r = math.sqrt(x*x+y*y); a = min(1., max(.22, (r-40)/150))
            for k in range(6):
                L = (30., 15., 7.6, 3.9, 2., 1.)[k]
                if L < 2.2*sp: break
                w = min(1., (L/sp-2.2)/2.); q = 1/L; wx = .35*gn(x*q*.7, y*q*.7, z*q*.7, 70+k); d += a*w*L*(.24 if k > 2 else .34)*(puff(x*q+wx, y*q-wx, z*q+wx, 50+4*k)-.35)
            D[i, j] = d
@nb.njit(cache=True, parallel=True)
def relax(P, N, sg, it):
    """folded cells would show as dark threads in the volume: average them with their neighbours until they lie flat"""
    n, m = P.shape[:2]; bad = np.zeros((n, m), np.uint8); c0 = 0; c = 0
    for t in range(it):
        for i in nb.prange(2, n-2):
            for j in range(2, m-2):
                a0, a1, a2 = P[i+1, j, 0]-P[i-1, j, 0], P[i+1, j, 1]-P[i-1, j, 1], P[i+1, j, 2]-P[i-1, j, 2]; b0, b1, b2 = P[i, j+1, 0]-P[i, j-1, 0], P[i, j+1, 1]-P[i, j-1, 1], P[i, j+1, 2]-P[i, j-1, 2]
                x, y, z = a1*b2-a2*b1, a2*b0-a0*b2, a0*b1-a1*b0; d = (x*N[i, j, 0]+y*N[i, j, 1]+z*N[i, j, 2])*sg; bad[i, j] = d < .22*math.sqrt(x*x+y*y+z*z)
        c = int(bad.sum())
        if t == 0: c0 = c
        if c == 0: break
        Q = P.copy()
        for i in nb.prange(2, n-2):
            for j in range(2, m-2):
                h = False
                for a in range(-2, 3):
                    for b in range(-2, 3): h = h or bad[i+a, j+b] > 0
                if h:
                    for k in range(3): P[i, j, k] = (Q[i-1, j, k]+Q[i+1, j, k]+Q[i, j-1, k]+Q[i, j+1, k])*.25
    return c0, c
def grid_faces(n, m):
    i, j = np.meshgrid(np.arange(n-1), np.arange(m-1), indexing="ij"); a = (i*m+j).ravel(); return np.stack([a, a+m, a+m+1, a+1], 1).astype(np.int32)
def normals(P):
    a = np.gradient(P, axis=0); b = np.gradient(P, axis=1); n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True)+1e-9; return n
def clouds(N=1400):
    u = np.linspace(-1, 1, N); k = 5.2; g = 7600*np.sinh(k*u)/math.sinh(k); X, Y = np.meshgrid(g, g, indexing="ij"); H = np.zeros_like(X); cloud_h(X, Y, H); log("height", H.min(), H.max())
    P = np.stack([X, Y, H], 2); n = normals(P); n *= np.sign(n[..., 2:3]); s = np.gradient(g); S = np.maximum.outer(s, s); D = np.zeros_like(X); cloud_d(P, n, S, D)
    P2 = P+n*D[..., None]
    log("folded before / after", relax(P2, n, np.sign((normals(P2)*n).sum(-1).mean()), 40))
    P2[..., 2] -= (np.hypot(X, Y)/7600)**2*520                                     # the horizon falls away a little
    np.savez(os.path.join(GEO, "clouds.npz"), P=P2.reshape(-1, 3).astype(np.float32), n=N); log("clouds", N*N, "verts, finest spacing", s.min())

# ------------------------------------------------------------------ mountains that stand in the sea of clouds
@nb.njit(cache=True, fastmath=True, parallel=True)
def ridge(X, Y, H, R):
    n, m = H.shape
    for i in nb.prange(n):
        for j in range(m):
            x, y = X[i, j], Y[i, j]; r = math.sqrt(x*x+y*y); wx = x+190*fbm(x/900, y/900, 1.7, 4, 201); wy = y+190*fbm(x/900, y/900, 5.1, 4, 202); s = 0.; a = 1.; w = 1.; q = 1/980.
            for k in range(8):
                v = 1-abs(gn(wx*q, wy*q, .31*k, 210+k))*1.25; v = max(0., v); v = v*v*w; w = min(1., max(0., v*1.9)); s += a*v; a *= .47; q *= 2.07
            big = min(1., max(0., .5+1.25*gn(x/1500, y/1500, 8.8, 231))); az = abs(math.atan2(x, y)); side = min(1., max(0., (az-.36)/.30)); side = side*side*(3-2*side)
            a1 = min(1., max(0., (r-950)/800)); a2 = 1-min(1., max(0., (r-3900)/900)); H[i, j] = R[i, j] = (s/1.75)**1.7*(.35+.9*big)*side*a1*a2*(.185*r+120)
@nb.njit(cache=True, fastmath=True)
def droplets(H, cell, num, seed):
    """rain that carves gullies (Beyer's droplet erosion)"""
    n, m = H.shape; np.random.seed(seed)
    for k in range(num):
        x, y = np.random.random()*(n-3)+1, np.random.random()*(m-3)+1
        if H[int(x), int(y)] < 25: continue
        dx = dy = 0.; sp = 1.; wt = 1.; sd = 0.
        for t in range(46):
            i, j = int(x), int(y); u, v = x-i, y-j; a, b, c, d = H[i, j], H[i+1, j], H[i, j+1], H[i+1, j+1]; gx = (b-a)*(1-v)+(d-c)*v; gy = (c-a)*(1-u)+(d-b)*u; h = a*(1-u)*(1-v)+b*u*(1-v)+c*(1-u)*v+d*u*v
            dx = dx*.12-gx*.88; dy = dy*.12-gy*.88; l = math.sqrt(dx*dx+dy*dy)
            if l < 1e-6: break
            dx /= l; dy /= l; x2, y2 = x+dx, y+dy
            if x2 < 1 or y2 < 1 or x2 >= n-2 or y2 >= m-2: break
            i2, j2 = int(x2), int(y2); u2, v2 = x2-i2, y2-j2; h2 = H[i2, j2]*(1-u2)*(1-v2)+H[i2+1, j2]*u2*(1-v2)+H[i2, j2+1]*(1-u2)*v2+H[i2+1, j2+1]*u2*v2; dh = h2-h; cap = max(-dh, .05*cell)*sp*wt*4.
            if sd > cap or dh > 0:
                q = min(dh, sd) if dh > 0 else (sd-cap)*.25; sd -= q
                H[i, j] += q*(1-u)*(1-v); H[i+1, j] += q*u*(1-v); H[i, j+1] += q*(1-u)*v; H[i+1, j+1] += q*u*v
            else:
                q = min((cap-sd)*.22, -dh); sd += q
                for a_ in (-1, 0, 1, 2):
                    for b_ in (-1, 0, 1, 2):
                        ii, jj = i+a_, j+b_
                        if 0 <= ii < n and 0 <= jj < m: H[ii, jj] -= q*max(0., 1.6-math.sqrt((ii-x)**2+(jj-y)**2))/6.3
            sp = math.sqrt(max(0., sp*sp-dh*.08))+.02; wt *= .975; x, y = x2, y2
            if wt < .05: break
def mountains(N=1360, W=4700.):
    g = np.linspace(-W, W, N); X, Y = np.meshgrid(g, g, indexing="ij"); H = np.zeros_like(X); R = np.zeros_like(X); ridge(X, Y, H, R); log("ridges, highest", H.max()); droplets(H, 2*W/N, 900000, 3); log("eroded"); H = ndi.gaussian_filter(H, .6)
    r = np.hypot(X, Y); el = np.degrees(np.arctan2(H-70-(r/7600)**2*520, r)); log("elevation of the peaks, degrees: max", el.max(), "99.9 %", np.percentile(el[H > 30], 99.9)); keep = H > 26; Z = H-88-(r/7600)**2*520; c = keep[:-1, :-1] | keep[1:, :-1] | keep[:-1, 1:] | keep[1:, 1:]; idx = np.arange(N*N).reshape(N, N)
    Q = np.stack([idx[:-1, :-1][c], idx[1:, :-1][c], idx[1:, 1:][c], idx[:-1, 1:][c]], 1); u = np.unique(Q); re = np.full(N*N, -1, np.int64); re[u] = np.arange(len(u)); V = np.stack([X.ravel()[u], Y.ravel()[u], Z.ravel()[u]], 1).astype(np.float32); np.savez(os.path.join(GEO, "mountains.npz"), V=V, Q=re[Q].astype(np.int32)); log("mountains", len(V), "verts")
    import cv2; gx, gy = np.gradient(H, 2*W/N); s = np.clip(.5+.5*(gx*-.6+gy*.6), 0, 1)*(.3+.7*(H > 26)); cv2.imwrite(os.path.join(HERE, "work", "mountains.png"), cv2.resize((s*255).astype(np.uint8), (1000, 1000), interpolation=cv2.INTER_AREA))

# ------------------------------------------------------------------ liquid sheets: a 2D field (positive = metal) -> closed skin with round rims
@nb.njit(cache=True, fastmath=True, parallel=True)
def screened(M, H, lam2, wrap, it):
    """bubble inflation: H - lam2 * laplace(H) = lam2 inside, 0 outside"""
    n, m = M.shape; A = H.copy()
    for t in range(it):
        for i in nb.prange(1, n-1):
            for j in range(m):
                if M[i, j] > 0:
                    a = j-1 if j > 0 else (m-1 if wrap else 0); b = j+1 if j < m-1 else (0 if wrap else m-1)
                    A[i, j] = (H[i-1, j]+H[i+1, j]+H[i, a]+H[i, b]+1.)/(4.+1./lam2)
        H, A = A, H
    return H
def sheet_mesh(F, embed, px, wrap=False, lam=5., thick=1., ripple=None):
    """F (rows, cols) in pixels, positive inside. embed(i, j) -> position, normal (float arrays of row / column coordinates).
    px = world size of a pixel. Vertices next to the edge slide onto the edge, so rims are smooth. Returns V, quads+tris as quads (repeated index = triangle)."""
    n, m = F.shape; M = (F > 0).astype(np.uint8); M[0] = M[-1] = 0
    if not wrap: M[:, 0] = M[:, -1] = 0
    H = screened(M, np.zeros(F.shape, np.float64), lam*lam, wrap, int(lam*lam*3.2+40)); h = np.sqrt(np.maximum(2*H, 0))*thick            # half thickness in pixels: round ligaments, flat sheets
    ii, jj = np.nonzero(M)
    # faces: every cell with >= 3 inside corners, or cut cells through moved vertices: keep all outside vertices that touch an inside one and slide them to the zero line
    roll = lambda a, s: np.roll(a, s, 1) if wrap else np.pad(a, ((0, 0), (max(s, 0), max(-s, 0))))[:, (0 if s > 0 else -s):(a.shape[1] if s > 0 else None)]
    P = np.pad(M, 1)[1:-1, 1:-1]; near = np.zeros_like(M, bool)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): near |= roll(np.roll(M, a, 0), b).astype(bool) if (a or b) else M.astype(bool)
    near[0] = near[-1] = False
    if not wrap: near[:, 0] = near[:, -1] = False
    edge = near & (M == 0); gy = np.gradient(F, axis=0); gx = (np.roll(F, -1, 1)-np.roll(F, 1, 1))/2 if wrap else np.gradient(F, axis=1)
    y, x = np.meshgrid(np.arange(n, dtype=np.float32), np.arange(m, dtype=np.float32), indexing="ij"); g2 = gx*gx+gy*gy+1e-6
    sh = np.where(edge, np.clip(-F/g2, 0, 4), 0); L = np.sqrt(g2)*sh; sh = np.where(L > 1.45, sh*1.45/np.maximum(L, 1e-6), sh); y = y+gy*sh; x = x+gx*sh; h[edge] = 0
    idx = np.full(F.shape, -1, np.int64); k = np.nonzero(near.ravel())[0]; idx.ravel()[k] = np.arange(len(k)); nv = len(k)
    a = idx[:-1]; b = idx[1:]; r = (lambda q: np.roll(q, -1, 1)) if wrap else (lambda q: np.pad(q[:, 1:], ((0, 0), (0, 1)), constant_values=-1)); c0, c1, c2, c3 = a, b, r(b), r(a)
    mi = M.astype(int); ins = mi[:-1]+mi[1:]+(r(mi[1:])+r(mi[:-1])).clip(0); ok = (c0 >= 0) & (c1 >= 0) & (c2 >= 0) & (c3 >= 0) & (ins > 0)
    Q = np.stack([c0[ok], c1[ok], c2[ok], c3[ok]], 1); pos, nor = embed(y.ravel()[k], x.ravel()[k]); hh = h.ravel()[k]*px
    if ripple is not None: pos = pos+nor*ripple(pos)[:, None]
    on = edge.ravel()[k]; V = np.concatenate([pos+nor*hh[:, None], pos-nor*hh[:, None]]); Q2 = Q[:, ::-1]+nv
    w = np.arange(2*nv); w[nv:][on] = np.nonzero(on)[0]                                                # weld the two sides on the rim
    Q = w[np.concatenate([Q, Q2])]; used = np.zeros(2*nv, bool); used[Q.ravel()] = True; re = np.cumsum(used)-1; return V[used].astype(np.float32), re[Q].astype(np.int32)
def smooth_min(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)

@nb.njit(cache=True, fastmath=True, parallel=True)
def nfield(Y, X, sy, sx, oct, seed, period, out):
    """fbm over a sheet; x wraps around when period > 0 (pixels)"""
    n, m = out.shape
    for i in nb.prange(n):
        for j in range(m):
            y, x = Y[i, j], X[i, j]
            if period > 0: t = x/period*TAU; R = period/TAU; out[i, j] = fbm(R*math.cos(t)*sx, R*math.sin(t)*sx, y*sy, oct, seed)
            else: out[i, j] = fbm(x*sx, y*sy, .37, oct, seed)
def nf(Y, X, sy, sx, o, seed, period=0.): r = np.zeros(Y.shape); nfield(Y.astype(np.float64), X.astype(np.float64), sy, sx, o, seed, float(period), r); return r

@nb.njit(cache=True, fastmath=True)
def stamp_strip(F, py, px, w, wrap):
    """union of discs along a polyline: F = max(F, w - distance)"""
    n, m = F.shape
    for k in range(len(py)-1):
        y0, x0, y1, x1, a, b = py[k], px[k], py[k+1], px[k+1], w[k], w[k+1]; R = max(a, b)+3; dy, dx = y1-y0, x1-x0; L = dy*dy+dx*dx+1e-9
        for i in range(max(0, int(min(y0, y1)-R)), min(n, int(max(y0, y1)+R)+2)):
            for j in range(int(min(x0, x1)-R), int(max(x0, x1)+R)+2):
                jj = j % m if wrap else j
                if jj < 0 or jj >= m: continue
                t = max(0., min(1., ((i-y0)*dy+(j-x0)*dx)/L)); d = math.sqrt((i-y0-dy*t)**2+(j-x0-dx*t)**2); v = a+(b-a)*t-d
                if v > F[i, jj]: F[i, jj] = v
@nb.njit(cache=True, fastmath=True)
def stamp_holes(G, cy, cx, r, ec, ang, wrap):
    """G = smooth union of elliptic holes (positive inside a hole)"""
    n, m = G.shape
    for k in range(len(cy)):
        R = r[k]*1.6+6; ca, sa = math.cos(ang[k]), math.sin(ang[k])
        for i in range(max(0, int(cy[k]-R)), min(n, int(cy[k]+R)+1)):
            for j in range(int(cx[k]-R), int(cx[k]+R)+1):
                jj = j % m if wrap else j
                if jj < 0 or jj >= m: continue
                u, v = i-cy[k], j-cx[k]; a, b = (u*ca+v*sa)/ec[k], (-u*sa+v*ca)*ec[k]; q = r[k]-math.sqrt(a*a+b*b); g = G[i, jj]; K = 3.; h = max(0., min(1., .5+.5*(q-g)/K)); G[i, jj] = g+(q-g)*h+K*h*(1-h)

@nb.njit(cache=True, fastmath=True)
def pick_holes(cy, cx, r, w, line, per, want):
    out = np.zeros(want, np.int64); c = 0
    for i in range(len(cy)):
        if cy[i]+r[i]+w[i] > line[i]-2 or r[i] < 2.2: continue
        ok = True
        for q in range(c):
            j = out[q]; dx = abs(cx[i]-cx[j])
            if per > 0: dx = min(dx, per-dx)
            d = math.sqrt(dx*dx+(cy[i]-cy[j])**2)
            if d < (r[i]+r[j])*.93+w[i]: ok = False; break
        if ok:
            out[c] = i; c += 1
            if c == want: break
    return out[:c]
def sheet_field(n, m, rng, wrap, rim, amp, fingers, flen, fw, holes, hr, root=.0, lobes=0, crown=0.):
    """splash sheet in pixels: row 0 = root, rim at rim*n, scalloped between fingers, fingers that bead up, holes that open towards the rim"""
    Y, X = np.meshgrid(np.arange(n, dtype=np.float32), np.arange(m, dtype=np.float32), indexing="ij"); per = m if wrap else 0
    fx = (np.arange(fingers)+rng.uniform(-.32, .32, fingers))*m/fingers; prom = rng.uniform(.35, 1., fingers)**1.5; big = rng.random(fingers) < .22; prom[big] = rng.uniform(1., 1.7, big.sum())
    col = np.arange(m); d = np.abs(col[:, None]-fx[None]); d = np.minimum(d, m-d) if wrap else d; sp = m/fingers; low = nf(np.zeros((1, m)), X[:1], 0, 2.2/m*TAU if wrap else 3./m, 3, int(rng.integers(1e5)), per)[0]
    line = rim*n+amp*n*low+(amp*n*.55*np.cos(lobes*col/m*TAU) if lobes else 0); cusp = (prom[None]*np.maximum(0, 1-d/(sp*.62))**2.6).max(1); line = line+cusp*sp*.95*(.45 if crown else 1)
    if crown: line = line+crown*n*((.5+.5*np.cos(8*(col/m*TAU+.10*nf(np.zeros((1, m)), X[:1], 0, 5./m*TAU, 2, 77, per)[0])))**1.05)*(1+.05*low)
    F = np.repeat(line[None], n, 0)-Y; slope = np.gradient(line); F = F/np.sqrt(1+np.clip(slope, -4, 4)**2)[None]
    if root: F = np.minimum(F, Y-root*n)
    if not wrap: e = nf(Y[:, :1], X[:, :1], 3.1/n, 0, 3, int(rng.integers(1e5)))[:, 0]*m*.10; e2 = nf(Y[:, :1]+999, X[:, :1], 3.1/n, 0, 3, int(rng.integers(1e5)))[:, 0]*m*.10; q = (np.arange(n)/n); half = m*(.10+.38*np.sin(np.pi*np.clip(q/max(rim, .1)*.62, 0, 1))**.8); F = smooth_min(F, np.minimum(X-(m/2-half+e)[:, None], (m/2+half+e2)[:, None]-X), 14.)
    if holes:                                                                                  # holes never touch each other or the rim: strings of metal stay between them
        T = 40000; cx = rng.uniform(0, m, T); cy = np.interp(cx, col, line)*(.10+(.66 if crown else .92)*rng.beta(2.2, 1.2, T)); f = np.clip(cy/np.interp(cx, col, line), 0, 1.2); r = hr*rng.lognormal(-.1, .5, T)*(.10+.95*f**2.4); ec = rng.uniform(1., 1.35, T); lig = fw*(.42+.35*rng.random(T))
        o = np.argsort(-r*(1+.35*rng.random(T))); k = pick_holes(cy[o], cx[o], (r*ec)[o], lig[o], np.interp(cx[o], col, line), float(m) if wrap else 0., holes); k = o[k]
        G = np.full(F.shape, -60., np.float32); stamp_holes(G, cy[k], cx[k], r[k]*np.sqrt(ec[k]), ec[k], rng.normal(0, .5, len(k)), wrap); F = smooth_min(F, -G, 5.)
    beads = []
    for k in range(fingers):
        y0 = np.interp(fx[k] % m, col, line)-sp*.25; L = flen*n*prom[k]*rng.uniform(.6, 1.25); N = max(8, int(L/3)); t = np.linspace(0, 1, N); bend = rng.normal(0, .10)*L; w0 = fw*rng.uniform(.75, 1.35)
        cut = rng.uniform(.45, 1.); lam = rng.uniform(5.5, 8.)*w0; ph = rng.uniform(0, TAU); yy = y0+L*t; xx = fx[k]+bend*t*t+rng.normal(0, .02)*L*np.sin(t*5+ph); s = yy-y0
        w = w0*(1.25-.72*t)*(1+(.06+.75*t**1.6)*np.cos(s/lam*TAU+ph)); w = np.where(t < cut, w, w-(t-cut)*w0*3.2); tip = int(min(cut, 1)*(N-1)); w = np.maximum(w, w0*1.5*np.sqrt(np.maximum(0, 1-((s-s[tip])/(w0*1.6))**2)))
        ok = yy < n-6; on = w > .55
        a = 0
        while a < N:                                                                          # separate runs = detached drops
            if not (on[a] and ok[a]): a += 1; continue
            b = a
            while b+1 < N and on[b+1] and ok[b+1]: b += 1
            if b > a: stamp_strip(F, yy[a:b+1].astype(float), xx[a:b+1].astype(float), w[a:b+1].astype(float), wrap)
            a = b+1
        for q in range(int(rng.integers(1, 5))): beads.append((min(n*1.35, y0+L*(1.02+.16*q+rng.uniform(0, .1))), fx[k]+bend*(1.05+.16*q)**2, w0*rng.uniform(.5, 1.7)))
    F = F+nf(Y, X, .02, .02, 2, int(rng.integers(1e5)), per)*1.3; F = ndi.gaussian_filter(F.astype(np.float32), 1.1, mode=("nearest", "wrap" if wrap else "nearest")); return F, beads

def bent(profile_deg, r0, L, n):
    """a curve in the (r, z) plane from its angle (degrees over the horizon) along the length: [(s 0..1, degrees)]"""
    s = np.linspace(0, 1, n); a = np.radians(np.interp(s, *zip(*profile_deg))); ds = L/(n-1); r = r0+np.r_[0, np.cumsum(np.cos(a[:-1]+a[1:])*0+np.cos((a[:-1]+a[1:])/2)*ds)]; z = np.r_[0, np.cumsum(np.sin((a[:-1]+a[1:])/2)*ds)]; return r, z, a

def corona(name, seed, r0, L, prof, z0, nth, rows, rim, amp, fingers, flen, fw, holes, hr, lobes, wob, hole_path=None, lam=5., thick=1., crown=0., top=False):
    """a splash crown: closed ring of metal. px = L / rows"""
    rng = np.random.default_rng(seed); F, beads = sheet_field(rows, nth, rng, True, rim, amp, fingers, flen, fw, holes, hr, 0., lobes, crown); px = L/rows; r, z, a = bent(prof, r0, L, rows); s1, s2 = int(rng.integers(1e5)), int(rng.integers(1e5))
    def embed(i, j):
        t = j/nth*TAU; R = np.interp(i, np.arange(rows), r); Z = np.interp(i, np.arange(rows), z); A = np.interp(i, np.arange(rows), a); f = np.clip(i/rows, 0, 1.4); c, s = np.cos(t), np.sin(t)
        n1 = nv(c*2.1, s*2.1, f*2.2, 3, s1); n2 = nv(c*5.5, s*5.5, f*5., 2, s2); w = wob*(f**1.2)*(n1*.8+n2*.25); tw = .10*f*nv(c*1.6+5, s*1.6, f*1.5, 2, s1+3); c, s = np.cos(t+tw), np.sin(t+tw)
        Nr, Nz = -np.sin(A), np.cos(A); R, Z = R+Nr*w, Z+Nz*w+z0; return np.stack([R*c, R*s, Z], 1), np.stack([Nr*c, Nr*s, Nz], 1)
    F[:3] = -5; TIP = []
    if crown:
        for k in range(8):                                                                                    # the ball on every point
            c0 = int((k+.5)*nth/8) if False else int(k*nth/8); w = [(c0+q) % nth for q in range(-nth//18, nth//18)]; top_ = [(np.nonzero(F[:, c] > 6)[0].max() if (F[:, c] > 6).any() else 0) for c in w]; j = w[int(np.argmax(ndi.gaussian_filter1d(np.array(top_, float), 9)))]; i = int(np.median(top_[max(0, int(np.argmax(ndi.gaussian_filter1d(np.array(top_, float), 9)))-6):][:12])); q, _ = embed(np.array([float(min(rows-1, i))]), np.array([float(j)])); TIP.append(q[0])
    if hole_path is not None:                                                                                 # the lens flies through: open real holes in the metal there
        ii, jj = np.meshgrid(np.arange(0, rows, 4), np.arange(0, nth, 4), indexing="ij"); p, _ = embed(ii.ravel().astype(float), jj.ravel().astype(float)); q, R = hole_path; best = np.full(len(p), 1e9)
        for k in range(len(q)): best = np.minimum(best, np.linalg.norm(p-q[k], axis=1)-R[k])
        B = ndi.zoom(best.reshape(ii.shape), 4, order=1)[:rows, :nth]; B = np.pad(B, ((0, rows-B.shape[0]), (0, nth-B.shape[1])), mode="edge"); jit = nf(*np.meshgrid(np.arange(rows, dtype=np.float32), np.arange(nth, dtype=np.float32), indexing="ij"), .012, .012, 3, seed+5, nth)
        F = smooth_min(F, (np.clip(B, -90, 90)/px+jit*9).astype(np.float32), 6.)
    V, Q = sheet_mesh(F, embed, px, True, lam, thick, lambda p: .28*nv(p[:, 0]*.09, p[:, 1]*.09, p[:, 2]*.09, 2, s2+9)*1.6)
    if TIP:
        for k, c in enumerate(TIP):
            R_ = 8.6*(1+.10*math.sin(k*2.4)); th, ph = np.meshgrid(np.linspace(.001, math.pi-.001, 64), np.arange(128)/128*TAU, indexing="ij"); D_ = np.stack([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)], 2).reshape(-1, 3); w = nv(D_[:, 0]*1.3+k*3, D_[:, 1]*1.3, D_[:, 2]*1.3, 2, 91); v = c+np.array([0, 0, 3.])+D_*(R_*(1+.05*w))[:, None]
            i, j = np.meshgrid(np.arange(63), np.arange(128), indexing="ij"); a_ = (i*128+j).ravel(); b_ = (i*128+(j+1) % 128).ravel(); Q = np.concatenate([Q, np.stack([a_, a_+128, b_+128, b_], 1).astype(np.int32)+len(V)]); V = np.concatenate([V, v.astype(np.float32)])
    bi = np.array([b[0] for b in beads]); bj = np.array([b[1] for b in beads]); bp, _ = embed(np.minimum(bi, rows-1), bj % nth); k = np.maximum(bi-(rows-1), 0)*px; d = bp/np.linalg.norm(bp, axis=1, keepdims=True); bp = bp+d*k[:, None]
    np.savez(os.path.join(GEO, name+".npz"), V=V, Q=Q, B=bp.astype(np.float32), R=(np.array([b[2] for b in beads])*px).astype(np.float32)); log(name, len(V), "verts", len(Q), "faces, px", round(px, 3), "r at the end", round(r[-1]), "z", round(z[-1]+z0)); preview(F, name)
def jet():
    """the tall jet in the middle with the ball on top (Worthington jet = the finial of the crown)"""
    nt, L = 420, 900; z = np.linspace(0, 1, L); zz = 262*z; r = 15*np.exp(-zz/14)+10*(1-z)**1.1+4.6+2.6*np.sin(zz/11.5+.8*np.sin(zz/31))*(z**1.2)+1.2*np.sin(zz/5.3)*z
    c, R = 246., 20.; ball = np.sqrt(np.maximum(0, R*R-(zz-c)**2)); r = np.where(zz > c, ball, np.logaddexp(r*1.1, ball*1.1)/1.1); r[-1] = 0; r = np.where(zz > c+R, 0, r); k = zz <= c+R; zz, r = zz[k], r[k]; L = len(zz)
    # finer rows near the top of the ball
    s = np.r_[0, np.cumsum(np.hypot(np.diff(zz), np.diff(r)))]; q = np.linspace(0, s[-1], 760); zz, r = np.interp(q, s, zz), np.interp(q, s, r); L = len(q); t = np.arange(nt)/nt*TAU; T, Z = np.meshgrid(t, zz); RR = np.repeat(r[:, None], nt, 1)
    d = nv((np.cos(T)*1.3).ravel(), (np.sin(T)*1.3).ravel(), (Z/34).ravel(), 3, 5).reshape(T.shape); d2 = nv((np.cos(T)*3).ravel(), (np.sin(T)*3).ravel(), (Z/13).ravel(), 2, 9).reshape(T.shape); RR = RR*(1+.16*d+.05*d2); ox = 5*np.sin(Z/63)*np.minimum(1, Z/90); oy = 4*np.cos(Z/51)*np.minimum(1, Z/90)
    V = np.stack([RR*np.cos(T)+ox, RR*np.sin(T)+oy, Z], 2).reshape(-1, 3); i, j = np.meshgrid(np.arange(L-1), np.arange(nt), indexing="ij"); a = (i*nt+j).ravel(); b = (i*nt+(j+1) % nt).ravel(); Q = np.stack([a, b, b+nt, a+nt], 1)
    np.savez(os.path.join(GEO, "gold_b.npz"), V=V.astype(np.float32), Q=Q.astype(np.int32), B=np.zeros((0, 3), np.float32), R=np.zeros(0, np.float32)); log("jet", len(V))
def gown(name="gown", ext=168):
    """liquid gold that runs down over the marble and spreads over the clouds: hugs the turned profile, then a wide train"""
    import types
    for n in ("bpy", "mathutils"): sys.modules.setdefault(n, types.ModuleType(n))
    sys.path[:0] = [os.path.join(HERE, "..", "..", "shared"), os.path.join(HERE, "..", "..", "shared", "pieces")]; import queen; S = 100/.9
    p = np.array([q[:2] for q in queen.body_profile()])*S; z = np.linspace(1.2, 61.5, 500); r = np.array([max(np.interp(h, [a[1], b[1]], [a[0], b[0]]) for a, b in zip(p, p[1:]) if a[1] <= h <= b[1] and b[1] > a[1]) for h in z]); hull = ndi.maximum_filter1d(r, 21); hull = ndi.gaussian_filter1d(np.maximum(hull, r+.1), 9); hull = np.maximum(ndi.gaussian_filter1d(np.maximum(hull, r+.35), 3), r+.3)
    rr = list(hull[::-1]); zz = list(z[::-1]); R0 = rr[-1]; t = np.linspace(0, 1, 60)[1:]; rr += list(R0+9*t**1.6); zz += list(1.2*(1-t)**1.5+.55); q = np.linspace(0, 1, 500)[1:]; rr += list(R0+9+ext*q); zz += list(.55+0*q); rr, zz = np.array(rr), np.array(zz)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(rr), np.diff(zz)))]; L = s[-1]; rows, nth, q_ = (720, 2664, .8) if ext > 100 else (450, 2048, .8); px = L/rows; g = np.linspace(0, L, rows); r, z = np.interp(g, s, rr), np.interp(g, s, zz); a = np.arctan2(np.gradient(z), np.gradient(r)); a = ndi.gaussian_filter1d(np.unwrap(a), 2); foot = np.interp(R0+4, rr[500:], s[500:])/L; log("gown length", L, "foot at", foot)
    rng = np.random.default_rng(8); F, _ = sheet_field(rows, nth, rng, True, .80, .05, 60, .16, 9.*q_, 0, 0, 0., 8); Y, X = np.meshgrid(np.arange(rows, dtype=np.float32), np.arange(nth, dtype=np.float32), indexing="ij")
    # top edge: it wells out under the collar in tongues; tall windows of marble between the streams
    e = nf(Y*0, X, 0, 11./nth*TAU, 3, 3, nth)*26*q_+16*q_; F = smooth_min(F, Y-e, 8.*q_); st = np.abs(nf(Y*.16, X, 5./rows*3, 13./nth*TAU, 2, 21, nth)); lim = np.clip((foot*rows*.93-Y)/(foot*rows*.55), -1, 1); F = smooth_min(F, (st-.37*lim)*42*q_, 5.*q_)
    T = 9000; cy = rows*rng.uniform(foot+.10, .86, T); cx = rng.uniform(0, nth, T); rad = 34*q_*rng.lognormal(-.2, .5, T)*np.clip((cy/rows-foot)/.4, .15, 1.2); ec = rng.uniform(1.1, 1.9, T); line = np.full(nth, .80*rows); o = np.argsort(-rad); k = o[pick_holes(cy[o], cx[o], (rad*ec)[o], np.full(T, 9.*q_), line, float(nth), 150)]
    G = np.full(F.shape, -60., np.float32); stamp_holes(G, cy[k], cx[k], rad[k]*np.sqrt(ec[k]), ec[k], rng.normal(0, .25, len(k)), True); F = smooth_min(F, -G, 7.*q_); F = ndi.gaussian_filter(F, 1.2, mode=("nearest", "wrap"))
    def embed(i, j):
        t = j/nth*TAU; f = i/rows; ix = np.arange(rows); R, Z, A = np.interp(i, ix, r), np.interp(i, ix, z), np.interp(i, ix, a); c, s_ = np.cos(t), np.sin(t); out = np.clip((f-foot)/(1-foot), 0, 1); body = 1-np.clip((f-foot*.80)/(foot*.2), 0, 1)
        n1 = nv(c*5.2, s_*5.2, f*2.2, 2, 31); n2 = nv(c*12, s_*12, f*3.5, 2, 32); pl = (1-np.abs(n1)*1.9); w = body*(.25+.55*(.5+.5*n2))+(1-body)*(1.2+pl*(1.4+7.5*out**.8)+n2*1.3-8.5*out**1.5+3.4*nv(c*2.5, s_*2.5, f*7, 2, 35)*out)
        tw = .16*out*nv(c*2+4, s_*2, f*3, 2, 36); c, s_ = np.cos(t+tw), np.sin(t+tw); Nr, Nz = -np.sin(A), np.cos(A); sg = np.where(Nr*1+Nz*.6 < 0, -1, 1); Nr, Nz = Nr*sg, Nz*sg; R, Z = R+Nr*w, Z+Nz*w; return np.stack([R*c, R*s_, Z], 1), np.stack([Nr*c, Nr*s_, Nz], 1)
    V, Q = sheet_mesh(F, embed, px, True, 6.*q_, 1.); R_ = np.hypot(V[:, 0], V[:, 1]); flow = np.stack([V[:, 0]/np.maximum(R_, 1)*22, V[:, 1]/np.maximum(R_, 1)*22, np.where(R_ > R0+6, R_-R0+62, 62-V[:, 2])], 1); np.savez(os.path.join(GEO, name+".npz"), V=V, Q=Q, flow=flow.astype(np.float32)); log(name, len(V), "verts", "z", V[:, 2].min(), V[:, 2].max()); preview(F, name)
@nb.njit(cache=True, fastmath=True, parallel=True)
def nv(x, y, z, o, s):
    r = np.empty(len(x))
    for i in nb.prange(len(x)): r[i] = fbm(x[i], y[i], z[i], o, s)
    return r
def preview(F, name):
    """plan of the 2D field as a small picture (a diagram, not a render)"""
    import cv2; g = np.clip(F*24+110, 0, 255).astype(np.uint8); g = np.where(F > 0, np.maximum(g, 120), 20).astype(np.uint8); cv2.imwrite(os.path.join(HERE, "work", name+"_field.png"), cv2.resize(g, (1600, max(200, int(1600*F.shape[0]/F.shape[1]))), interpolation=cv2.INTER_AREA))

if __name__ == "__main__":
    os.makedirs(GEO, exist_ok=True); w = sys.argv[1:] or ["all"]; al = "all" in w
    if al or "clouds" in w: clouds()
    if al or "mountains" in w: mountains()
    if al or "corona" in w:
        import qn_path
        #        name      seed r0   L    angle profile (s, deg)                       z0  nth   rows rim  amp fing flen fw holes hr lobes wob
        P = [k for k in ("a", "c") if k in w] or ["a", "c", "jet"]
        if "a" in P: corona("gold_a", 11, 24, 270, [(0, 82), (.3, 68), (.65, 60), (1, 45)], 6, 2624, 674, .44, .02, 56, .17, 5.5, 46, 18.2, 0, 8, crown=.40, hole_path=qn_path.local(0), lam=15.5, thick=.92)
        if "c" in P: corona("gold_c", 37, 19, 315, [(0, 4), (.3, 8), (.7, 15), (1, 20)], 3, 2560, 580, .54, .07, 44, .36, 5.8, 170, 27, 8, 12, hole_path=qn_path.local(2), lam=5.1)
        if "jet" in P: jet()
    if al or "gown" in w: gown()
    if al or "gown2" in w: gown("gown2", 40)
