"""the great wave: start shape and start speed from Hokusai's outline; from then on only the solver"""
import numpy as np, cv2
from wv_num import Breaker, smooth, vnoise, profile
def section(H, curl, x0, D):
    u = np.linspace(0, 1, 900); p = profile(u, curl); return np.stack([x0+p[:, 0]*H, np.maximum(p[:, 1]*H, 0)], -1)
def solid2(poly, X0, Z0, nx, nz, h, D, ss=4):
    """signed distance (m) of the water under the outline, sea level 0, on cell centres"""
    q = np.concatenate([[[X0-900, -D-50], [X0-900, 0.]], poly, [[X0+nx*h+900, 0.], [X0+nx*h+900, -D-50]]]); pad = 40
    im = np.zeros(((nz+2*pad)*ss, (nx+2*pad)*ss), np.uint8); a = np.round(np.stack([(q[:, 0]-X0)/h+pad, (q[:, 1]-Z0)/h+pad], -1)*ss*16-8).astype(np.int64); a = np.clip(a, -2**20, 2**20).astype(np.int32)
    cv2.fillPoly(im, [a], 1, shift=4); d = cv2.distanceTransform(1-im, cv2.DIST_L2, 5)-cv2.distanceTransform(im, cv2.DIST_L2, 5); d = cv2.resize(d, (nx+2*pad, nz+2*pad), interpolation=cv2.INTER_AREA); return d[pad:-pad, pad:-pad].T*h/ss
def speed2(phi, h, D, X0, Z0, p, H):
    """solitary-wave flow in the frame of the wave (slow in the thick crest, fast in the trough), plus the throw of the lip. speeds in the frame of the film"""
    from scipy.ndimage import gaussian_filter1d as G1, gaussian_filter as G2
    c, cf = p["c"], p["cf"]; nx, nz = phi.shape; w = phi < 0; z = Z0+(np.arange(nz)+.5)*h; x = X0+(np.arange(nx)+.5)*h; top = nz-np.argmax(w[:, ::-1], axis=1); low = np.argmax(~w, axis=1); low[w.all(1)] = nz; eta = G1(low*h, 7./h, mode="nearest"); ur = -c*D/np.maximum(eta, D); du = np.gradient(ur, h)
    U = np.repeat(ur[:, None], nz, 1); W = -du[:, None]*np.clip(np.minimum(z[None]+D, eta[:, None]), 0, None); xc = x[np.argmax(G1(top*1., 5./h))]; k = smooth(p.get("za", .30), p.get("zb", .80), z/H)[None]*smooth(p.get("xa", -.75), p.get("xb", .10), (x-xc)/H)[:, None]
    W = np.clip(W, -c, p.get("wmax", 30.)); U = U*(1-k)+cf+p["thr"]*k; W = W*(1-k)+(p["up"]-p.get("dn", 0.)*smooth(.02, .42, (x-xc)/H)[:, None])*k; return U, W
def dense(p, ds=.5):
    """the same line with a point every ds metres"""
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); k = np.concatenate([[True], np.diff(l) > 1e-6]); u = np.linspace(0, l[-1], int(l[-1]/ds)+2); return np.stack([np.interp(u, l[k], p[k, 0]), np.interp(u, l[k], p[k, 1])], -1)

def turb3(arrs, h, amp, sizes, seed=5):
    """adds eddies of several sizes to the speeds, on the card. amp = strength (m/s) per height cell; sizes = ((L m, share), ...)"""
    import warp as wp; from flip import DEV; n = arrs[0].shape; A = wp.array(np.asarray(amp, np.float32), dtype=float, device=DEV)
    for c, a in enumerate(arrs):
        g = wp.array(a, dtype=float, device=DEV)
        for i, (L, w) in enumerate(sizes): wp.launch(_kturb(), n, [g, A, h/L, w*2.3, seed*10+c*3+i], device=DEV)
        a[...] = g.numpy(); del g
_T = {}
def _kturb():
    if not _T:
        import warp as wp
        @wp.kernel
        def k_turb(g: wp.array3d(dtype=float), A: wp.array(dtype=float), k: float, w: float, seed: int):
            i, j, l = wp.tid(); g[i, j, l] = g[i, j, l]+A[l]*w*wp.noise(wp.uint32(seed), wp.vec3(float(i)*k+3.1*float(seed), float(j)*k, float(l)*k))
        _T["k"] = k_turb
    return _T["k"]
_S = {}
def _ksdf():
    if not _S:
        import warp as wp
        @wp.kernel
        def k_sdf(P: wp.array2d(dtype=wp.vec2), N: int, closed: int, x0: float, z0: float, h: float, out: wp.array3d(dtype=float), idx: wp.array3d(dtype=float)):
            c, i, l = wp.tid(); p = wp.vec2(x0+(float(i)+0.5)*h, z0+(float(l)+0.5)*h); best = float(1.0e18); at = float(0.0); s = float(1.0)
            for k in range(N-1):
                a = P[c, k]; b = P[c, k+1]; e = b-a; w = p-a; q = wp.clamp(wp.dot(w, e)/wp.max(wp.dot(e, e), 1.0e-9), 0.0, 1.0); d = wp.length_sq(w-e*q)
                if d < best: best = d; at = float(k)+q
                if (a[1] <= p[1]) != (b[1] <= p[1]):
                    if (p[0] < a[0]+(p[1]-a[1])/(b[1]-a[1])*(b[0]-a[0])): s = -s
            out[c, i, l] = wp.sqrt(best)*wp.where(closed == 1, s, 1.0); idx[c, i, l] = at
        _S["k"] = k_sdf
    return _S["k"]
def thin(p, n):
    """n points along the line, corners kept as well as possible"""
    l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); k = np.concatenate([[True], np.diff(l) > 1e-6]); u = np.linspace(0, l[-1], n); return np.stack([np.interp(u, l[k], p[k, 0]), np.interp(u, l[k], p[k, 1])], -1)
def sdfs(polys, X0, Z0, nx, nz, h, closed=True):
    """signed distance (m, < 0 inside) of many closed outlines [each n x 2, same n] on the card, and the place on the line that is nearest (index, float)"""
    import warp as wp; from flip import DEV; A = np.stack(polys).astype(np.float32); C, N = A.shape[:2]; o = wp.zeros((C, nx, nz), dtype=float, device=DEV); i = wp.zeros((C, nx, nz), dtype=float, device=DEV); wp.launch(_ksdf(), (C, nx, nz), [wp.array(A, dtype=wp.vec2, device=DEV), N, int(closed), float(X0), float(Z0), float(h), o, i], device=DEV); return o.numpy(), i.numpy()
def sea(poly, X0, x1, D):
    """outline of the wave -> closed outline of the water: far left, wave, far right, deep"""
    return np.concatenate([[[X0-300, 0.]], poly, [[x1+300, 0.], [x1+300, -D-80], [X0-300, -D-80], [X0-300, 0.]]])
