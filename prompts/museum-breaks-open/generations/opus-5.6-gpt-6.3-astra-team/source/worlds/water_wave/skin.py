"""simulation frame -> surface mesh for Cycles: smooth surface from the particles, fine triangles where the lens looks, real wave spectrum on top, foam cover, flow coordinates,
and the light that comes out of the water (single scattering of the sun along the refracted ray + light of the sky), worked out per vertex"""
import numpy as np, warp as wp, os, time
from flip import samp, A3, DEV
V3 = wp.array(dtype=wp.vec3); F1 = wp.array(dtype=float); A2 = wp.array2d(dtype=float)
@wp.kernel
def k_zb(x: V3, W: A3, S: wp.array3d(dtype=wp.vec3), R: float):
    p = x[wp.tid()]; i = int(p[0]); j = int(p[1]); k = int(p[2])
    for a in range(-2, 3):
        for b in range(-2, 3):
            for c in range(-2, 3):
                I = i+a; J = j+b; K = k+c
                if I >= 0 and J >= 0 and K >= 0 and I < W.shape[0] and J < W.shape[1] and K < W.shape[2]:
                    d = p-wp.vec3(float(I)+0.5, float(J)+0.5, float(K)+0.5); q = 1.0-wp.dot(d, d)/(R*R)
                    if q > 0.0: w = q*q*q; wp.atomic_add(W, I, J, K, w); wp.atomic_add(S, I, J, K, d*w)
@wp.kernel
def k_zb2(W: A3, S: wp.array3d(dtype=wp.vec3), g: A3, out: A3, rad: float, wmin: float):
    i, j, k = wp.tid(); w = W[i, j, k]; f = 2.5
    if w > 1.0e-5: f = wp.length(S[i, j, k]/w)-rad+1.2*wp.clamp((wmin-w)/wmin, 0.0, 1.0)
    d = g[i, j, k]
    if d < -1.6: f = wp.min(f, d+0.5)
    out[i, j, k] = wp.clamp(f, -4.0, 2.5)
@wp.kernel
def k_blur(a: A3, b: A3, ax: int):
    i, j, k = wp.tid(); s = 0.0
    for q in range(-2, 3):
        I = i; J = j; K = k
        if ax == 0: I = wp.clamp(i+q, 0, a.shape[0]-1)
        elif ax == 1: J = wp.clamp(j+q, 0, a.shape[1]-1)
        else: K = wp.clamp(k+q, 0, a.shape[2]-1)
        w = wp.where(q == 0, 0.375, wp.where(q == 1 or q == -1, 0.25, 0.0625)); s = s+w*a[I, J, K]
    b[i, j, k] = s
@wp.kernel
def k_blend(a: A3, b: A3, out: A3, t0: float, t1: float):
    """smooth where the water is smooth, the true shape where it is torn"""
    i, j, k = wp.tid(); d = wp.abs(a[i, j, k]-b[i, j, k]); w = wp.smoothstep(t0, t1, d); out[i, j, k] = b[i, j, k]*(1.0-w)+a[i, j, k]*w
@wp.func
def grd(phi: wp.array3d(dtype=float), p: wp.vec3, e: float):
    return wp.vec3(samp(phi, p[0]+e, p[1], p[2])-samp(phi, p[0]-e, p[1], p[2]), samp(phi, p[0], p[1]+e, p[2])-samp(phi, p[0], p[1]-e, p[2]), samp(phi, p[0], p[1], p[2]+e)-samp(phi, p[0], p[1], p[2]-e))/(2.0*e)
@wp.kernel
def k_newton(P: V3, phi: A3, N: V3, it: int):
    t = wp.tid(); p = P[t]; p0 = p
    for a in range(it):
        g = grd(phi, p, 0.7); l = wp.dot(g, g)
        if l > 0.02: s = samp(phi, p[0], p[1], p[2])/l; p = p-g*wp.clamp(s, -0.5, 0.5)
    if wp.length(p-p0) > 1.0: p = p0
    P[t] = p; N[t] = wp.normalize(grd(phi, p, 1.1)+wp.vec3(0.0, 0.0, 1.0e-6))
@wp.func
def tile(h: wp.array2d(dtype=float), u: float, v: float):
    n = h.shape[0]; x = (u-wp.floor(u))*float(n); y = (v-wp.floor(v))*float(n); i = int(x); j = int(y); fx = x-float(i); fy = y-float(j); i = i % n; j = j % n; i1 = (i+1) % n; j1 = (j+1) % n
    return (h[i, j]*(1.0-fx)+h[i1, j]*fx)*(1.0-fy)+(h[i, j1]*(1.0-fx)+h[i1, j1]*fx)*fy
@wp.kernel
def k_sundepth(phi: A3, out: A3, d: wp.vec3, h: float, n: int, step: float, solid: float):
    """metres of water between a point (every second cell) and the sun"""
    i, j, k = wp.tid(); p = wp.vec3(float(i)*2.0+0.5, float(j)*2.0+0.5, float(k)*2.0+0.5); s = float(0.0); w = float(step)
    for a in range(n):
        q = p+d*(w*0.5+0.0); p = p+d*w
        if q[0] < 0.0 or q[1] < 0.0 or q[2] < 0.0 or q[0] >= float(phi.shape[0]) or q[1] >= float(phi.shape[1]) or q[2] >= float(phi.shape[2]): break
        s = s+w*h*wp.clamp(0.5-samp(phi, q[0], q[1], q[2])*0.7, 0.0, 1.0); w = w*1.05
    out[i, j, k] = s
@wp.func
def phase(c: float, g: float): return (1.0-g*g)/wp.pow(1.0+g*g-2.0*g*c, 1.5)*0.0795775
@wp.kernel
def k_light(P: V3, N: V3, foam: F1, phi: A3, s1: A3, s2: A3, d1: wp.vec3, d2: wp.vec3, E1: wp.vec3, E2: wp.vec3, sky: wp.vec3, eye: wp.vec3, h: float, a: wp.vec3, b: float, out: V3, thick: F1, milk: float, sk0: wp.vec3, sk1: wp.vec3, soft: int):
    """what the eye sees inside the water at this spot (before the mirror of the surface is taken off)"""
    t = wp.tid(); p = P[t]; n = N[t]; v = wp.normalize(p-eye); c = -wp.dot(v, n)
    if c < 0.03: v = wp.normalize(v-n*(0.03+wp.dot(v, n)*1.0)); c = wp.max(-wp.dot(v, n), 0.03)
    e = 1.0/1.333; r = v*e+n*(e*c-wp.sqrt(wp.max(0.0, 1.0-e*e*(1.0-c*c)))); r = wp.normalize(r)
    bb = b*(1.0+milk*wp.smoothstep(0.35, 1.0, foam[t])); ext = a+wp.vec3(1.0, 1.0, 1.0)*(bb*0.35); T = wp.vec3(1.0, 1.0, 1.0); L = wp.vec3(0.0, 0.0, 0.0); w = float(0.6); s = float(0.0); q = p; Te = T; Le = L; qe = q; ex = int(0)
    f1 = phase(wp.dot(r, d1)*1.0, 0.45)*0.75+0.25*0.0795775; f2 = phase(wp.dot(r, d2)*1.0, 0.45)*0.75+0.25*0.0795775
    for i in range(26):
        q = q+r*w; in_ = wp.clamp(0.5-samp(phi, q[0], q[1], q[2])*0.8, 0.0, 1.0); ds = w*h*in_
        if q[2] < 0.5: ds = w*h
        x1 = samp(s1, (q[0]-0.5)*0.5, (q[1]-0.5)*0.5, (q[2]-0.5)*0.5); x2 = samp(s2, (q[0]-0.5)*0.5, (q[1]-0.5)*0.5, (q[2]-0.5)*0.5); dp = wp.max(-samp(phi, q[0], q[1], q[2]), 0.0)*h
        if dp > 3.8*h: dp = 3.8*h+s*0.5
        Ls = wp.vec3(0.0, 0.0, 0.0); Tn = wp.vec3(0.0, 0.0, 0.0)
        for m in range(3):
            Ls[m] = E1[m]*wp.exp(-ext[m]*x1)*f1+E2[m]*wp.exp(-ext[m]*x2)*f2+sky[m]*wp.exp(-ext[m]*dp*0.9)*0.0795775*1.9; Tn[m] = T[m]*wp.exp(-ext[m]*ds)
        for m in range(3): L[m] = L[m]+Ls[m]*bb*(T[m]-Tn[m])/ext[m]
        T = Tn; s = s+ds; w = w*1.17
        if soft == 1 and ex == 0 and (s > 0.25*h or i > 3) and in_ < 0.05: ex = 1; Te = T; Le = L; qe = q
    if ex == 1 and Te[2] > 0.02 and qe[2] > 1.0:       # thin water spreads what stands behind it: a bundle of 20 looks, each sees sky or the dark of the next water, softly
        u = wp.normalize(wp.cross(r, wp.vec3(0.3, 0.1, 0.95))); vv = wp.cross(r, u); op = float(0.0); up = float(0.0)
        for i in range(20):
            a1 = (float(i)+0.5)/20.0; ph = float(i)*2.399963; rr = 0.52*wp.sqrt(a1); d = wp.normalize(r+u*(rr*wp.cos(ph))+vv*(rr*wp.sin(ph))); q = qe; w = 1.3; tr = float(1.0)
            for j in range(13):
                q = q+d*w; tr = tr*wp.exp(-0.22*w*wp.clamp(0.5-samp(phi, q[0], q[1], q[2])*0.45, 0.0, 1.0)); w = w*1.33
                if q[2] < 0.5: tr = 0.0
            op = op+tr*0.05; up = up+tr*0.05*wp.smoothstep(-0.05, 0.55, d[2])
        tn = wp.vec3(0.42, 0.86, 0.95); L0 = 0.33*(sk0[0]+sk0[1]+sk0[2])*(op-up)+0.33*(sk1[0]+sk1[1]+sk1[2])*up
        for m in range(3): L[m] = Le[m]+Te[m]*((0.5*(sk0[m]*(op-up)+sk1[m]*up)+0.5*L0)*tn[m]*0.95)+(1.0-op)*wp.max(L[m]-Le[m], Te[m]*b/ext[m]*(0.0796*(E1[m]*0.35+E2[m]*0.5+sky[m]*1.4))*1.5)
    elif soft == 0 and samp(phi, q[0], q[1], q[2]) > 0.3 and q[2] > 1.0:              # the look goes right through the thin water: the sky behind it shines through
        e = wp.smoothstep(-0.05, 0.55, r[2])
        tn = wp.vec3(0.42, 0.86, 0.95); lu = 0.33*(sk0[0]+sk0[1]+sk0[2])*(1.0-e)+0.33*(sk1[0]+sk1[1]+sk1[2])*e      # even thin water full of tiny bubbles glows green-blue, never tan
        for m in range(3): L[m] = L[m]+T[m]*(0.5*(sk0[m]*(1.0-e)+sk1[m]*e)+0.5*lu)*tn[m]*0.95
    out[t] = L; thick[t] = s
@wp.kernel
def k_attr(P: V3, U: A3, Vf: A3, A: A3, uv: wp.array(dtype=wp.vec2), foam: F1):
    t = wp.tid(); p = P[t]; x = (p[0]-0.5)*0.5; y = (p[1]-0.5)*0.5; z = (p[2]-0.5)*0.5; uv[t] = wp.vec2(samp(U, x, y, z), samp(Vf, x, y, z)); foam[t] = samp(A, x, y, z)
@wp.kernel
def k_churn(P: V3, N: V3, uv: wp.array(dtype=wp.vec2), foam: F1, h: float, amp: float, time: float):
    """thick foam is never smooth: lumps and holes of many sizes, carried with the water"""
    t = wp.tid(); f = wp.smoothstep(0.55, 1.0, foam[t]); s = wp.uint32(77)
    if f > 0.0:
        q = wp.vec3(uv[t][0], uv[t][1], time*0.8); a = 0.0; k = 0.22; w = 1.0
        for o in range(5): e = 1.0-2.0*wp.abs(wp.noise(s, q*k+wp.vec3(float(o)*7.3, 1.7, 0.0))); a = a+w*e*e; k = k*2.1; w = w*0.52
        P[t] = P[t]+N[t]*((a-0.75)*amp*f/h)
    st = (1.0-wp.smoothstep(0.55, 0.97, N[t][2]))*(1.0-0.7*f)
    if st > 0.0:                                       # fine ribs along the flow where the water climbs
        a = 0.0; k = 0.24; w = 0.10; u = uv[t][0]; v = uv[t][1]
        for o in range(5): e = wp.noise(s, wp.vec3((u+0.8*wp.noise(s, wp.vec3(u*0.05, v*0.05, 3.0)))*k, v*k*0.09, float(o)*5.1+time*0.25)); a = a+w*(0.55-wp.abs(e)*2.0); k = k*2.15; w = w*0.44
        P[t] = P[t]+N[t]*(a*st/h)
@wp.kernel
def k_move(P: V3, N: V3, uv: wp.array(dtype=wp.vec2), h0x: A2, h0y: A2, h0z: A2, h1x: A2, h1y: A2, h1z: A2, h2: A2, L0: float, L1: float, L2: float, o: wp.vec3, h: float, box: wp.vec4, k1: float, k2: float, out: V3, ks: float, sv: float):
    """world place + the waves that ride on it: swell where the sea lies flat, short waves everywhere along the normal"""
    t = wp.tid(); p = o+(P[t]+wp.vec3(0.5, 0.5, 0.5))*h; n = N[t]; q = uv[t]; fl = wp.smoothstep(0.80, 0.985, n[2])*(1.0-wp.smoothstep(4.0, 16.0, p[2]))
    ex = wp.min(wp.min(p[0]-box[0], box[1]-p[0]), wp.min(p[1]-box[2], box[3]-p[1])); u0 = q[0]/L0; v0 = q[1]/L0; u1 = q[0]/L1; v1 = q[1]*sv/L1
    d = wp.vec3(tile(h0x, v0, u0), tile(h0y, v0, u0), tile(h0z, v0, u0))*fl
    d = d+(wp.vec3(tile(h1x, v1, u1), tile(h1y, v1, u1), 0.0)*fl+n*tile(h1z, v1, u1))*(k1+(1.0-k1)*fl)+n*(tile(h2, q[1]*sv/L2, q[0]/L2)*k2)
    if ks > 0.0: d = d+n*(tile(h0z, v0*1.9, u0*1.9)*ks*(1.0-fl)*(1.0-wp.smoothstep(30.0, 60.0, p[2])))      # real chop on the slopes as well
    out[t] = p+d-wp.vec3(0.0, 0.0, 0.5*(1.0-wp.smoothstep(0.0, 16.0, ex)))
def warr(a, ty=float): return wp.array(np.ascontiguousarray(a, np.float32), dtype=ty, device=DEV)
def smooth_field(d, R=2., rad=.78, wmin=.35, heavy=3):
    """d = store.load(...). clean distance field on the grid of the solver, in cells"""
    n = d["n"]; z = lambda: wp.zeros(n, dtype=float, device=DEV); W = z(); S = wp.zeros(n, dtype=wp.vec3, device=DEV); g = warr(d["phi"].astype(np.float32)/31.); x = wp.array(d["x"], dtype=wp.vec3, device=DEV); L = lambda k, *a: wp.launch(k, n, list(a), device=DEV)
    wp.launch(k_zb, len(d["x"]), [x, W, S, R], device=DEV); a = z(); L(k_zb2, W, S, g, a, rad, wmin); del S, W; b = g
    for ax in range(3): L(k_blur, a, b, ax); a, b = b, a
    c = z(); wp.copy(c, a); e = z()
    for _ in range(heavy):
        for ax in range(3): L(k_blur, c, e, ax); c, e = e, c
    L(k_blend, a, c, b, .10, .32); return b
def cam(f, _c={}):
    if not _c: z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cam.npz")); _c.update({k: z[k] for k in z.files})
    return _c["M"][int(f)-int(_c["f"][0])]
def view(P, M, lens=24.):
    """picture place in pixels of 1440 x 1800 and depth"""
    q = (P-M[:3, 3])@M[:3, :3]; z = -q[..., 2]; k = lens/36.*1800/np.maximum(z, 1e-3); return np.stack([720+q[..., 0]*k, 900-q[..., 1]*k], -1), z
@wp.kernel
def k_flag(k: wp.array(dtype=wp.int64), f: wp.array(dtype=int)):
    i = wp.tid(); f[i] = 1
    if i == 0: f[i] = 0
    elif k[i] == k[i-1]: f[i] = 0
@wp.kernel
def k_inv(idx: wp.array(dtype=int), u: wp.array(dtype=int), k: wp.array(dtype=wp.int64), inv: wp.array(dtype=int), uk: wp.array(dtype=wp.int64)):
    i = wp.tid(); inv[idx[i]] = u[i]; uk[u[i]] = k[i]
def weld(key):
    """np.unique(key, return_inverse=True) on the card"""
    n = len(key); k = wp.zeros(2*n, dtype=wp.int64, device=DEV); wp.copy(k, wp.array(key.astype(np.int64), dtype=wp.int64, device=DEV), count=n); q = wp.zeros(2*n, dtype=int, device=DEV); wp.copy(q, wp.array(np.arange(n, dtype=np.int32), dtype=int, device=DEV), count=n); wp.utils.radix_sort_pairs(k, q, n); f = wp.zeros(n, dtype=int, device=DEV); u = wp.zeros(n, dtype=int, device=DEV); wp.launch(k_flag, n, [k, f], device=DEV); wp.utils.array_scan(f, u, inclusive=True); m = int(u[n-1:n].numpy()[0])+1; inv = wp.zeros(n, dtype=int, device=DEV); uk = wp.zeros(m, dtype=wp.int64, device=DEV); wp.launch(k_inv, n, [q, u, k, inv, uk], device=DEV); return uk.numpy(), inv.numpy()
def fine(V, F, N, M, org, h, m=4, pad=60):
    """splits the triangles the lens can see into m x m; the others stay coarse. returns vertices (cells), faces, how many are old"""
    P = org+(V+.5)*h; px, z = view(P, M); vis = (z > .5) & (px[:, 0] > -pad) & (px[:, 0] < 1440+pad) & (px[:, 1] > -pad) & (px[:, 1] < 1800+pad); e = P-M[:3, 3]; e /= np.linalg.norm(e, axis=1, keepdims=True); vis &= (e*N).sum(1) < .25; v = vis[F].any(1); A, B = F[v], F[~v]
    if m == 1 or not len(A): return V, F
    nv = len(V); E = np.concatenate([A[:, [0, 1]], A[:, [1, 2]], A[:, [2, 0]]]); lo = E.min(1).astype(np.int64); hi = E.max(1).astype(np.int64); key = lo*nv+hi; uk, inv = weld(key); ne = len(uk); a, b = uk//nv, uk % nv; t = (np.arange(1, m)/m)[None, :, None]; EV = (V[a][:, None]*(1-t)+V[b][:, None]*t).reshape(-1, 3); na = len(A); inv = inv.reshape(3, na); flip = (E[:, 0] > E[:, 1]).reshape(3, na)
    idx = np.zeros((na, m+1, m+1), np.int32); idx[:, 0, 0] = A[:, 0]; idx[:, m, 0] = A[:, 1]; idx[:, 0, m] = A[:, 2]      # idx[i, j]: weights 1-(i+j)/m, i/m, j/m
    for s in range(1, m):
        e_ = lambda k, s_: nv+inv[k]*(m-1)+np.where(flip[k], m-s_, s_)-1; idx[:, s, 0] = e_(0, s); idx[:, m-s, s] = e_(1, s); idx[:, 0, m-s] = e_(2, s)
    I = [(i, j) for i in range(1, m) for j in range(1, m-i)]; IV = np.concatenate([(V[A[:, 0]]*(1-(i+j)/m)+V[A[:, 1]]*(i/m)+V[A[:, 2]]*(j/m))[:, None] for i, j in I], 1).reshape(-1, 3) if I else np.zeros((0, 3)); base = nv+ne*(m-1)
    for k, (i, j) in enumerate(I): idx[:, i, j] = base+np.arange(na)*len(I)+k
    T = [np.stack([idx[:, i, j], idx[:, i+1, j], idx[:, i, j+1]], -1) for i in range(m) for j in range(m-i)]+[np.stack([idx[:, i+1, j], idx[:, i+1, j+1], idx[:, i, j+1]], -1) for i in range(m) for j in range(m-i-1)]
    return np.concatenate([V, EV, IV]).astype(np.float32), np.concatenate([B]+T).astype(np.int32)

class XF:
    """shows a simulation bigger and at another place: world = s * Rz(a) * (p mirrored if m = -1) + t"""
    def __init__(x, s=1., a=0., t=(0., 0., 0.), m=1.): c, d = np.cos(a), np.sin(a); x.s, x.R, x.t = s, np.array([[c, -d, 0], [d, c, 0], [0, 0, 1.]])@np.diag([m, 1., 1.]), np.array(t, float)
    def cam(x, M): Q = np.array(M, float); Q[:3, 3] = x.R.T @ (Q[:3, 3]-x.t)/x.s; Q[:3, :3] = x.R.T @ Q[:3, :3]; return Q
    def dir(x, d): return x.R.T @ np.asarray(d, float)
    def out(x, P): return ((P @ x.R.T)*x.s+x.t).astype(np.float32)
