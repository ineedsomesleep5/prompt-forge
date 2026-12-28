"""the open sea round the simulations. One sheet for the whole range: where a simulation stands it dives under it, and between two simulations with different currents the waves of one fade into the waves of the other"""
import numpy as np, cv2, os, time
from mk import *
_foam = {}
def foam_now(t, key):
    """foam in the folds, carried on from the last frame (a fresh start looks 5 s back)"""
    T = T0; s = _foam.get(key); M = 512; ix = np.r_[0:M//2, T.N-M//2:T.N]; g = np.ix_(ix, ix); kx, ky, K = T.kx[g], T.ky[g], T.K[g]; F = lambda a: np.real(ocean.sf.ifft2(a.astype(np.complex64), workers=6))*(M*M/T.N); lo, hi = .30, -.2
    if s and abs(t-s[0]) < 1e-5: return s[1]
    if s and 0 < t-s[0] < .4: tt, A = s; n = max(1, int(round((t-tt)*30)))
    else: tt, A = t-5., np.zeros((M, M), np.float32); n = 100
    dt = (t-tt)/n; sp = 1-.9**(dt/.1)
    for i in range(n): tt += dt; h = T.spec(tt)[g]*T.chop*1j/K*1j; J = (1+F(h*kx*kx))*(1+F(h*ky*ky))-F(h*kx*ky)**2; A = np.maximum(A*np.exp(-.55*dt), np.clip((lo-J)/(lo-hi), 0, 1)); A = (A*(1-sp)+sp*.25*(np.roll(A, 1, 0)+np.roll(A, -1, 0)+np.roll(A, 1, 1)+np.roll(A, -1, 1))).astype(np.float32)
    _foam[key] = (t, A); return A
FT = {}
def foam_tile(t, key):
    """remembered for a few times: the two breakers that stand still ask for the same two moments in every frame, and going back in time means starting the foam from its beginning"""
    k = (round(float(t), 5), key)
    if k not in FT: FT[k] = np.array(foam_now(t, key), copy=True)
    FT[k] = FT.pop(k)
    while len(FT) > 6: FT.pop(next(iter(FT)))
    return wp.array(FT[k], dtype=float, device=DEV)
def ring(f, xy, t, key, wh):
    """the open sea round the funnel at the places xy: position, foam, light (the rim of the simulation is led into it)"""
    import whirl; K = len(xy); L = lambda k, dim, *a: wp.launch(k, dim, list(a), device=DEV); Pw = whirl.P0; xc, yc = xy[:, 0]-Pw["cx"], xy[:, 1]-Pw["cy"]; R_ = np.hypot(xc, yc)+1e-3; a_, b_ = whirl.wind(xc, yc, Pw["T0"]+wh[0], Pw); V = np.concatenate([xy, 0*xy[:, :1]], 1); fo = (whirl.foam0(a_, b_, R_)*np.clip((900-R_)/500, 0, 1)+.2*np.clip((R_-400)/500, 0, 1)).astype(np.float32); z0 = wp.vec3(0., 0., 0.)
    P = wp.array((V-.5).astype(np.float32), dtype=wp.vec3, device=DEV); N = wp.array(np.tile([0, 0, 1.], (K, 1)).astype(np.float32), dtype=wp.vec3, device=DEV); uv = wp.array(np.stack([a_, b_], -1).astype(np.float32), dtype=wp.vec2, device=DEV); foam = wp.array(fo, dtype=float, device=DEV); L(k_foam2, K, uv, P, N, foam_tile(t, key), T0.L, foam, .9, -.09, 0., 1.); X = wp.zeros(K, dtype=wp.vec3, device=DEV); L(k_move, K, P, N, uv, *waves(t), T0.L, T1.L, T2.L, z0, 1., wp.vec4(-1e6, 1e6, -1e6, 1e6), 1., 1., X, 0., 1.)
    X = X.numpy().astype(np.float64); X[:, 2] += whirl.shape(R_, Pw)[0]*wh[1]; fm = foam.numpy(); return X, fm, deep(f, fm)
def level(f, xy, phases):
    """the undisturbed open sea at the places xy (the same sum of waves as in outer): the rim of a simulation is led into it, so that no crack opens at the box"""
    K = len(xy); L = lambda k, dim, *a: wp.launch(k, dim, list(a), device=DEV); V = np.concatenate([xy, 0*xy[:, :1]], 1); P = wp.array((V-.5).astype(np.float32), dtype=wp.vec3, device=DEV); N = wp.array(np.tile([0, 0, 1.], (K, 1)).astype(np.float32), dtype=wp.vec3, device=DEV); D = np.zeros((K, 3)); A = []; S = []
    for w, x0, adv, t, key in phases: uv = wp.array(np.stack([V[:, 1], V[:, 0]-x0+adv+SHEAR*V[:, 1]], -1).astype(np.float32), dtype=wp.vec2, device=DEV); foam = wp.array(np.full(K, .2, np.float32), dtype=float, device=DEV); L(k_foam2, K, uv, P, N, foam_tile(t, key), T0.L, foam, .9, 0., 0., 1.); X = wp.zeros(K, dtype=wp.vec3, device=DEV); L(k_move, K, P, N, uv, *waves(t), T0.L, T1.L, T2.L, wp.vec3(0., 0., 0.), 1., wp.vec4(-1e6, 1e6, -1e6, 1e6), 1., 1., X, 0., 1.); D += w*(X.numpy()-V); A.append(foam.numpy()); S.append(w*w)
    mix = S[1]/(S[0]+S[1]) if len(S) > 1 else 0.; fm = A[0]*(1-mix)+(A[1]*mix if len(S) > 1 else 0.); return V+D, fm, deep(f, fm)
def deep(f, fm):
    d1, E1, d2, E2, SKY = lights.get(f); bb = WAT["b"]*(1+WAT["milk"]*np.clip((fm-.35)/.65, 0, 1)**2)[:, None]; ext = np.array(WAT["a"])+.35*bb; return bb/ext*(.0796*(E1*.5+E2*.5+SKY*1.4))*.55
def outer(f, res, holes, phases, wh=None, tint=None):
    """holes: (box, depth to dive); phases: (weight, x0, way of the current, time, key); wh: (time of the whirl, height factor)"""
    M = cam(f); V, F = polar(M, f); K = len(V); L = lambda k, dim, *a: wp.launch(k, dim, list(a), device=DEV); v3 = lambda q: wp.vec3(*[float(x) for x in q]); dive = np.zeros(K); cut = np.zeros(K, bool)
    for b, s in holes: ex = b[3]-np.hypot(V[:, 0]-b[1], V[:, 1]-b[2]) if b[0] == "disc" else np.minimum.reduce([V[:, 0]-b[0], b[1]-V[:, 0], V[:, 1]-b[2], b[3]-V[:, 1]]); dive = np.maximum(dive, max(s, .5)*np.clip((ex-2.5)/14, 0, 1)); cut |= (ex > 18) & (s >= 6.9)
    if cut.any(): F = F[~cut[F].all(1)]
    P = wp.array((V-.5).astype(np.float32), dtype=wp.vec3, device=DEV); N = wp.array(np.tile([0, 0, 1.], (K, 1)).astype(np.float32), dtype=wp.vec3, device=DEV); D = np.zeros((K, 3)); far = 0.; U = []; A = []; S = []
    for w, x0, adv, t, key in phases:
        uvn = np.stack([V[:, 1], V[:, 0]-x0+adv+SHEAR*V[:, 1]], -1).astype(np.float32); fo = np.full(K, .2, np.float32)
        if wh is not None:                              # round the funnel the sea keeps the old curve and turns with it
            import whirl; Pw = whirl.P0; xc, yc = V[:, 0]-Pw["cx"], V[:, 1]-Pw["cy"]; R_ = np.hypot(xc, yc)+1e-3; a_, b_ = whirl.wind(xc, yc, Pw["T0"]+wh[0], Pw); uvn = np.stack([a_, b_], -1).astype(np.float32); near = R_ < 900; fo[near] = whirl.foam0(a_[near], b_[near], R_[near])*np.clip((900-R_[near])/500, 0, 1)+.2*np.clip((R_[near]-400)/500, 0, 1); far = whirl.shape(R_, Pw)[0]*wh[1]*np.clip((3000-R_)/2000, 0, 1)
        uv = wp.array(uvn, dtype=wp.vec2, device=DEV); foam = wp.array(fo, dtype=float, device=DEV); f0 = foam_tile(t, key); L(k_foam2, K, uv, P, N, f0, T0.L, foam, .9, 0. if wh is None else -.09, 0., 1.); X = wp.zeros(K, dtype=wp.vec3, device=DEV); L(k_move, K, P, N, uv, *waves(t), T0.L, T1.L, T2.L, v3((0, 0, 0)), 1., wp.vec4(-1e6, 1e6, -1e6, 1e6), 1., 1., X, 0., 1.); D += w*(X.numpy()-V); U.append(uvn); A.append(foam.numpy()); S.append(w*w)
    r = np.hypot(V[:, 0]-M[0, 3], V[:, 1]-M[1, 3]); X = V+D; X[:, 2] = X[:, 2]*np.clip((9000-r)/6000, 0, 1)+far-dive; mix = S[1]/(S[0]+S[1]) if len(S) > 1 else 0.; fm = A[0]*(1-mix)+(A[1]*mix if len(S) > 1 else 0.); d1, E1, d2, E2, SKY = lights.get(f)
    a = np.array(WAT["a"]); bb = WAT["b"]*(1+WAT["milk"]*np.clip((fm-.35)/.65, 0, 1)**2)[:, None]; ext = a+.35*bb; Ls = bb/ext*(.0796*(E1*.5+E2*.5+SKY*1.4))*.55; Ls = Ls if tint is None else Ls*tint(V[:, :2]); z3 = lambda u: np.concatenate([u, 0*u[:, :1]], 1); res["sea-out"] = dict(V=X.astype(np.float32), F=F, fcd=z3(U[0]), rcd=z3(U[0]), foam=fm.astype(np.float32), L=Ls.astype(np.float32)/1.78)
    if len(S) > 1: res["sea-out"].update(fcd2=z3(U[1]), fw=np.full(K, mix, np.float32))
    return res
