import numpy as np
S = 7.; TOP = 5.4; Q = 3.2; PK = 10.                       # board spacing, width of a summit, horse scale, piece scale
SUN = np.array([.92, -.36, .15]); SUN /= np.linalg.norm(SUN)
def ss(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def sun_el(f): return 8.6+35.*float(ss(508, 544, f))+2.*float(ss(560, 600, f))
def sun_dir(f): e = np.radians(sun_el(f)); return np.array([.9312*np.cos(e), -.3644*np.cos(e), np.sin(e)])
C3 = np.array([0, 0, 0.]); C4 = np.array([0, 7, -3.]); C5 = np.array([0, 14, -.8])
SX0, SZ0, SG = -13., -5.5, .42                             # slope: z = SZ0+(x-SX0)*SG
EDGE = -84.; LAKE = -54.; PAWN = np.array([-103., 14., LAKE]); TILE = 2.5; DX, DZ = EDGE+50, LAKE+40; DS = np.array([DX, 0, DZ])     # DS: shift of the lake part against the first staging
def slope(x): return SZ0+(np.asarray(x)-SX0)*SG
def herm(keys):
    """C1 interpolation through (frame, vector)"""
    K = sorted(keys, key=lambda k: k[0]); X = np.array([k[0] for k in K], float); Y = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in K]); n = len(X); M = np.zeros_like(Y); d = np.diff(Y, axis=0)/np.diff(X)[:, None]; h = np.diff(X)[:, None]
    M[0], M[-1] = d[0], d[-1]; M[1:-1] = (d[:-1]*h[1:]+d[1:]*h[:-1])/(h[:-1]+h[1:])
    def f(x):
        if x <= X[0]: return Y[0].copy()
        if x >= X[-1]: return Y[-1].copy()
        i = int(np.searchsorted(X, x, "right")-1); H = X[i+1]-X[i]; u = (x-X[i])/H
        return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*H*M[i]+(3*u*u-2*u**3)*Y[i+1]+(u**3-u*u)*H*M[i+1]
    return f
