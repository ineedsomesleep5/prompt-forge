import numpy as np
def interp_keys(keys, f):
    """monotone cubic through keys, close to Blender's auto-clamped bezier"""
    x = np.array([k[0] for k in keys], float); y = np.array([k[1] for k in keys], float); h = np.diff(x); d = np.diff(y)/h; m = np.zeros_like(y); m[1:-1] = np.where(d[:-1]*d[1:] > 0, 2/(1/np.where(d[:-1] == 0, 1e-9, d[:-1])+1/np.where(d[1:] == 0, 1e-9, d[1:])), 0); f = np.clip(f, x[0], x[-1]); i = np.clip(np.searchsorted(x, f, "right")-1, 0, len(x)-2); t = (f-x[i])/h[i]
    return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*y[i+1]+(t**3-t*t)*h[i]*m[i+1]
def PchipInterpolator(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); g = lambda q, f: interp_keys(list(zip(x, q)), np.asarray(f, float))
    return lambda f: g(y, f) if y.ndim == 1 else np.stack([g(y[:, i], f) for i in range(y.shape[1])], -1)
def CubicSpline(x, y):
    """natural cubic spline"""
    x, y = np.asarray(x, float), np.asarray(y, float); one = y.ndim == 1; y = y[:, None] if one else y; n = len(x); h = np.diff(x); A = np.zeros((n, n)); B = np.zeros_like(y); A[0, 0] = A[-1, -1] = 1
    for i in range(1, n-1): A[i, i-1], A[i, i], A[i, i+1] = h[i-1], 2*(h[i-1]+h[i]), h[i]; B[i] = 6*((y[i+1]-y[i])/h[i]-(y[i]-y[i-1])/h[i-1])
    M = np.linalg.solve(A, B)
    def f(q):
        q = np.asarray(q, float); s = q.shape; q = np.atleast_1d(q).ravel(); i = np.clip(np.searchsorted(x, q, "right")-1, 0, n-2); a = (x[i+1]-q)[:, None]; b = (q-x[i])[:, None]; H = h[i][:, None]
        r = (M[i]*a**3+M[i+1]*b**3)/(6*H)+(y[i]/H-M[i]*H/6)*a+(y[i+1]/H-M[i+1]*H/6)*b; r = r[:, 0] if one else r; return r.reshape(s if one else s+(y.shape[1],))
    return f
