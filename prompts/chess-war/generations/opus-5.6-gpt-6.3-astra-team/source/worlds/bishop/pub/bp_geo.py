"""BISHOP world: numbers and geometry (numpy only, no scene). Units: about 1 m. +Y = the diagonal the bishop moves on. The rook stands on (0,0)."""
import numpy as np, math
from math import pi, sin, cos, radians
S = 16.; D = S*math.sqrt(2); H = D/2                       # square edge, its diagonal, half of it
PHI = 38.; KB, KR = 36., 54.; Z0 = .600*KB                 # slope of the blade, piece scales, height of the slit above the floor
U = np.array([cos(radians(PHI)), 0, sin(radians(PHI))]); NRM = np.array([-sin(radians(PHI)), 0, cos(radians(PHI))]); P0 = np.array([0, 0, Z0])
ZS, HC, RC, RT, NR = 27., 25., 12.2, 1.5, 16               # trunk height, crown height, crown radius, trunk radius, ribs
TOP = 61.
def plane_z(x): return Z0+x*math.tan(radians(PHI))
ss = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))

# ------------------------------------------------------------ meshes as (V, T, mat, uv): only triangles, so that slicing is simple
class G:
    def __init__(s): s.V, s.T, s.M, s.UV, s.n = [], [], [], [], 0
    def add(s, V, F, m, uv=None):
        V = np.asarray(V, float); F = np.asarray(F, int); uv = np.zeros((len(V), 3)) if uv is None else np.asarray(uv, float)
        if F.shape[1] == 4: F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        s.V.append(V); s.T.append(F+s.n); s.M.append(np.full(len(F), m, int)); s.UV.append(uv); s.n += len(V); return s
    def out(s): return np.concatenate(s.V), np.concatenate(s.T), np.concatenate(s.M), np.concatenate(s.UV)
def frames(C, up=(0, 0, 1.)):
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-12; A = np.zeros_like(T); a = np.cross(T[0], up)
    if np.linalg.norm(a) < .1: a = np.cross(T[0], (1., 0, 0))
    for i in range(len(C)): a = a-T[i]*(a@T[i]); a /= np.linalg.norm(a)+1e-12; A[i] = a
    return T, A, np.cross(T, A)
def tube(C, r, k, uvid=0.):
    """closed tube with caps. uv = (around 0..1, length, id)"""
    C = np.asarray(C, float); n = len(C); r = np.broadcast_to(np.asarray(r, float), (n,)); T, A, B = frames(C); a = np.arange(k)/k*2*pi
    V = (C[:, None]+r[:, None, None]*(A[:, None]*np.cos(a)[None, :, None]+B[:, None]*np.sin(a)[None, :, None])).reshape(-1, 3); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    i, j = np.meshgrid(np.arange(n-1), np.arange(k), indexing="ij"); i, j = i.ravel(), j.ravel(); l = (j+1) % k
    F = np.concatenate([np.stack([i*k+j, i*k+l, (i+1)*k+l], 1), np.stack([i*k+j, (i+1)*k+l, (i+1)*k+j], 1)]); j = np.arange(k); l = (j+1) % k; b, t = n*k, n*k+1
    F = np.concatenate([F, np.stack([np.full(k, b), l, j], 1), np.stack([np.full(k, t), (n-1)*k+j, (n-1)*k+l], 1)])
    uv = np.stack([np.tile(np.arange(k)/k, n), np.repeat(L, k), np.full(n*k, uvid)], 1); return np.concatenate([V, C[:1], C[-1:]]), F, np.concatenate([uv, [[0, 0, uvid], [0, L[-1], uvid]]])
def ring(z, R, r, k=48, m=10, c=(0, 0)):
    a, b = np.meshgrid(np.arange(k)/k*2*pi, np.arange(m)/m*2*pi, indexing="ij"); V = np.stack([c[0]+(R+r*np.cos(b))*np.cos(a), c[1]+(R+r*np.cos(b))*np.sin(a), z+r*np.sin(b)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k), np.arange(m), indexing="ij"); i, j = i.ravel(), j.ravel(); p, q = (i+1) % k, (j+1) % m; return V, np.stack([i*m+j, p*m+j, p*m+q, i*m+q], 1)

# ------------------------------------------------------------ the tree: a bundle of glass shafts that opens into a fan vault
def crown(t, R=RC):
    """t in degrees 0..100 -> (r, z) of the fan"""
    a = np.radians(t); return RT-.05+(R-RT)*(1-np.cos(a)), ZS+HC*np.sin(a)
def trunk_r(z): return RT+1.9*np.exp(-np.asarray(z, float)/2.3)
def tree(nave=0, seed=0):
    """solid parts. nave = 0 or the direction (+1 / -1) in x where the nave is: arches go there. materials: 0 glass shaft, 1 lead / dark metal, 2 gold, 3 core"""
    g = G(); rnd = np.random.default_rng(seed); zt = np.concatenate([np.linspace(0, 6, 14), np.linspace(7, ZS, 26)]); tt = np.linspace(3, 97, 34); tw = lambda z: .020*np.minimum(z, ZS)
    for i in range(NR):
        th = (i+.5)*2*pi/NR; r = trunk_r(zt)+.06*np.sin(zt*.7+i*2.1); a = th+tw(zt)-tw(ZS); P = np.stack([r*np.cos(a), r*np.sin(a), zt-.4*(zt == 0)], 1)
        rc, zc = crown(tt); P = np.concatenate([P, np.stack([rc*np.cos(th), rc*np.sin(th), zc], 1)]); L = np.linspace(0, 1, len(P)); rad = np.where(P[:, 2] < ZS, .33+.22*np.exp(-P[:, 2]/2.), 0); k = np.clip((np.arange(len(P))-len(zt))/len(tt), 0, 1); rad = np.where(np.arange(len(P)) < len(zt), rad, .33-.23*k)
        g.add(*tube(P, rad, 14)[:2], 0, tube(P, rad, 14, float(i))[2])
        for sg in (-1, 1):                                       # tracery: every rib forks towards its neighbours, pointed arches between them
            t = np.linspace(34, 86, 18); u = (t-34)/52; q = th+sg*pi/NR*np.sin(u*pi/2)**1.1; rc, zc = crown(t); g.add(*tube(np.stack([rc*np.cos(q), rc*np.sin(q), zc], 1), .15-.08*u, 7)[:2], 1)
    z = np.concatenate([np.linspace(-.4, 6, 10), np.linspace(8, ZS-1, 12), np.linspace(ZS, 47, 26)]); sn = np.clip((z-ZS)/HC, 0, .999); r = np.where(z < ZS, trunk_r(np.maximum(z, 0))-.02, (RT+(RC-RT)*(1-np.sqrt(1-sn**2))-.02)*(1-ss(z, 43.2, 47.2))+.04); g.add(*tube(np.stack([0*z, 0*z, z], 1), r, 32)[:2], 3)      # solid glass heart, wide where the blade cuts the right-hand trees
    for z, w in ((.55, .30), (3.2, .17), (9.6, .13), (18.2, .13), (ZS-.3, .24), (ZS+.5, .13)): g.add(*ring(z, float(trunk_r(z))+.30, w), 2)
    for t, w in ((58, .10), (80, .12)): rc, zc = crown(t); g.add(*ring(zc, rc, w, 96, 7), 1)
    if nave:                                                     # pointed arches over the nave, they meet at (0, y, TOP) and in the middle of the bays
        X = 2*H; e = np.linspace(0, 1, 40)
        for dy, w in ((0, .34), (H, .22), (-H, .22)):
            x = X*e; zz = ZS+1+(TOP-ZS-1)*np.sin(np.radians(8+82*e**.9))**.86; g.add(*tube(np.stack([nave*(x+RT*(1-e)), dy*e**1.6, zz], 1), w*(1-.35*e), 9)[:2], 1 if dy else 2)
    return g.out()

def birch():
    """slender column of the inner row: one solid glass rod, lead spirals, small crown"""
    g = G(); z = np.concatenate([np.linspace(-.4, 4, 9), np.linspace(5.5, 33, 22), np.linspace(34, 38, 6)]); r = .92+.95*np.exp(-np.maximum(z, 0)/1.5)-.80*ss(z, 33, 38); g.add(*(lambda t: (t[0], t[1]))(tube(np.stack([0*z, 0*z, z], 1), r, 24)), 0, tube(np.stack([0*z, 0*z, z], 1), r, 24, 40.)[2])
    zz = np.linspace(.2, 33, 90)
    for i in range(6): a = i*pi/3+zz*.11; q = .93+.95*np.exp(-zz/1.5); g.add(*tube(np.stack([q*np.cos(a), q*np.sin(a), zz], 1), .085, 6)[:2], 1)
    for zc, w in ((.35, .20), (2.4, .12), (32.6, .20), (33.3, .10)): g.add(*ring(zc, .95+.95*math.exp(-zc/1.5), w, 36, 8), 2)
    t = np.linspace(0, 1, 16)
    for i in range(8): a = i*pi/4; q = .5+4.6*(1-np.cos(t*pi/2)); g.add(*tube(np.stack([q*cos(a), q*sin(a), 33+8*np.sin(t*pi/2)], 1), .15-.09*t, 7)[:2], 1)
    return g.out()
def birch_frames():
    out = []
    for j, (q, zc, el) in enumerate(((3.0, 39.2, 38), (1.6, 36.4, 58))):
        for i in range(8):
            th = (i+.5*j)*pi/4; e = radians(el); y = np.array([cos(e)*cos(th), cos(e)*sin(th), sin(e)]); x = np.array([-sin(th), cos(th), 0]); out.append((3, np.stack([x, y, np.cross(x, y)], 1), np.array([q*cos(th), q*sin(th), zc])))
    return out

LEAVES = {0: (1.75, 9.6, .55, .8), 1: (3.35, 9.2, .8, 1.0), 2: (4.5, 7.0, .7, -.9), 3: (2.0, 5.0, .4, -.5), 10: (5.0, 9.5, .5, .5), 11: (7.4, 11.5, .9, -1.2), 12: (5.6, 9.5, .7, -1.2), 13: (4.4, 7.0, .5, -.6)}      # kind: width, length, cup, bend
def leaf(kind, nu=8, nv=18):
    """one pane-leaf: base at the origin, +Y = along, X across. mats: 0 glass, 1 lead. uv = (u -1..1, v 0..1, 0)"""
    W, L, cup, bend = LEAVES[kind]; g = G(); v = np.linspace(0, 1, nv+1); wv = W/2*np.sin(pi*v**.78)**.92; wv = W/2*(1-v)*np.sin(np.minimum(v/.10, 1)*pi/2)**.7 if kind == 10 else wv; wv[0] = wv[-1] = 0; u = np.linspace(-1, 1, nu+1)
    f = lambda uu, vv, w: np.stack([uu*w, vv*L, cup*uu**2*(w/(W/2))*.8+bend*(vv**2)], -1); uu, vv = np.meshgrid(u, v); P = f(uu, vv, wv[:, None]*np.ones_like(uu)); i, j = np.meshgrid(np.arange(nv), np.arange(nu), indexing="ij"); i, j = i.ravel(), j.ravel(); n = nu+1
    g.add(P.reshape(-1, 3), np.stack([i*n+j, i*n+j+1, (i+1)*n+j+1, (i+1)*n+j], 1), 0, np.stack([uu, vv, 0*uu], -1).reshape(-1, 3)); lw = .050+.016*W
    for s in (-1, 1): g.add(*tube(P[:, 0 if s < 0 else -1], lw, 6)[:2], 1)
    m = P[:, nu//2]; g.add(*tube(np.concatenate([[m[0]-[0, .7, 0]], m]), np.linspace(lw*1.25, lw*.6, len(m)+1), 6)[:2], 1); return g.out()
def leaf_frames(R=RC):
    """(kind, rotation 3x3, position) of all leaves of one crown, tree at the origin"""
    out = []
    for kind, t0, off, tilt in ((0, 31, 0., 0), (1, 52, .5, 3), (2, 79, 0., -4), (3, 84, .5, -9)):
        for i in range(NR):
            th = (i+off)*2*pi/NR; r, z = crown(t0, R); a = radians(t0+(16 if kind < 2 else 4)); T = np.array([(R-RT)*sin(a), HC*cos(a)]); T /= np.linalg.norm(T); k = radians(tilt); T = np.array([T[0]*cos(k)-T[1]*sin(k), T[0]*sin(k)+T[1]*cos(k)])
            y = np.array([T[0]*cos(th), T[0]*sin(th), T[1]]); x = np.array([-sin(th), cos(th), 0]); out.append((kind, np.stack([x, y, np.cross(x, y)], 1), np.array([r*cos(th), r*sin(th), z+.12])))
    return out

# ------------------------------------------------------------ slicing with real cut faces
def slice_mesh(V, T, M, UV, p, n, cap_lo=None, cap_hi=None, caps=True):
    """-> lo, hi, each (V, T, M, UV, cd, cr): cd = signed distance to the cut at every vertex, cr = 0 centre .. 1 rim on cut faces (-1 elsewhere)"""
    d = (V-p)@n; d = np.where(np.abs(d) < 1e-6, 1e-6, d); up = d > 0; k = up[T].sum(1); res = []; X = np.nonzero((k > 0) & (k < 3))[0]; tx = T[X]; ux = up[tx]
    lone = np.where(ux.sum(1) == 1, ux.argmax(1), (~ux).argmax(1)); a = tx[np.arange(len(X)), lone]; b = tx[np.arange(len(X)), (lone+1) % 3]; c = tx[np.arange(len(X)), (lone+2) % 3]; nv = len(V)
    key = lambda i, j: np.minimum(i, j).astype(np.int64)*nv+np.maximum(i, j); kab, kac = key(a, b), key(a, c); uq, inv = np.unique(np.concatenate([kab, kac]), return_inverse=True); i, j = uq//nv, uq % nv; t = d[i]/(d[i]-d[j])
    NV = V[i]+(V[j]-V[i])*t[:, None]; NU = UV[i]+(UV[j]-UV[i])*t[:, None]; ia, ic = nv+inv[:len(X)], nv+inv[len(X):]; la = up[a] if len(X) else np.zeros(0, bool)
    tri1 = np.stack([a, ia, ic], 1); tri2 = np.concatenate([np.stack([ia, b, c], 1), np.stack([ia, c, ic], 1)]); loops = []
    if caps and len(X):
        nb = {}
        for q, w in zip(inv[:len(X)], inv[len(X):]):
            if q != w: nb.setdefault(int(q), []).append(int(w)); nb.setdefault(int(w), []).append(int(q))
        seen = set()
        for s0 in nb:
            if s0 in seen: continue
            L = [s0]; seen.add(s0); cur = s0; closed = False
            while True:
                nx = [q for q in nb[cur] if q not in seen]
                if not nx: closed = len(L) > 2 and s0 in nb[cur]; break
                cur = nx[0]; seen.add(cur); L.append(cur)
            if closed: loops.append(np.array(L))
    AV = np.concatenate([V, NV]); AU = np.concatenate([UV, NU]); AD = np.concatenate([d, 0*t])
    for side, cm in ((False, cap_lo), (True, cap_hi)):
        full = np.nonzero(k == (3 if side else 0))[0]; m1, m2 = la == side, np.concatenate([la, la]) != side; TT = [T[full], tri1[m1], tri2[m2]]; MM = [M[full], M[X][m1], np.concatenate([M[X], M[X]])[m2]]; ev, eu, ed, er = [], [], [], []; base = len(AV)
        for L in loops:
            P = NV[L]; cen = P.mean(0); e1 = np.cross(n, (0, 1., 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1); x, y = (P-cen)@e1, (P-cen)@e2; area = .5*np.sum(x*np.roll(y, -1)-y*np.roll(x, -1)); q = P if area > 0 else P[::-1]
            q = q if not side else q[::-1]; m = len(q); ev += [*q, cen]; sz = math.sqrt(abs(area)/pi); eu += [((w-cen)@e1, (w-cen)@e2, sz) for w in q]+[(0, 0, sz)]; ed += [0.]*(m+1); er += [1.]*m+[0.]; r = np.arange(m); TT.append(np.stack([base+r, base+(r+1) % m, np.full(m, base+m)], 1)); MM.append(np.full(m, cm if cm is not None else 0)); base += m+1
        W = np.concatenate([AV, np.array(ev).reshape(-1, 3)]); Z = np.concatenate([AU, np.array(eu).reshape(-1, 3)]); Dd = np.concatenate([AD, np.array(ed)]); R = np.concatenate([np.full(len(AV), -1.), np.array(er)]); F = np.concatenate(TT); mt = np.concatenate(MM)
        us = np.unique(F); re = np.full(len(W), -1); re[us] = np.arange(len(us)); res.append((W[us], re[F], mt, Z[us], Dd[us], R[us]) if len(F) else None)
    return res
