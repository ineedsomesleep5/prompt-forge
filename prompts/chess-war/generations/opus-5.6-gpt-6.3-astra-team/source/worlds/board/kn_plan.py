"""which places on the camera path of the night entry get a picture of the sea: margin and size of every picture (no Blender)"""
import numpy as np, math, re
src = open(r"{{FOLDER}}\worlds\board\bk_king.py", encoding="utf-8").read(); a = src.index("CAM = [("); CAM = eval(src[a+6:src.index("(1775", a)]+"]")
K = [(float(k[0]), [*k[1], *k[2]]) for k in CAM]; n = len(K); S = []
for i in range(n):
    a, b = K[max(0, i-1)], K[min(n-1, i+1)]
    if i in (0, n-1): S.append([(y-x)/(b[0]-a[0]) for x, y in zip(a[1], b[1])])
    else: c = K[i]; h0, h1 = c[0]-a[0], b[0]-c[0]; S.append([((m-x)/h0*h1+(y-m)/h1*h0)/(h0+h1) for x, m, y in zip(a[1], c[1], b[1])])
def pose(f):
    i = max(k for k in range(n) if K[k][0] <= f); h = K[i+1][0]-K[i][0]; u = (f-K[i][0])/h; v = [(2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*s+(3*u*u-2*u**3)*q+(u**3-u*u)*h*t for p, q, s, t in zip(K[i][1], K[i+1][1], S[i], S[i+1])]; c, t = np.array(v[:3]), np.array(v[3:]); f_ = (t-c)/np.linalg.norm(t-c); r = np.cross(f_, [0, 0, 1]); r /= np.linalg.norm(r); return c, r, np.cross(r, f_), f_
for f in range(1471, 1544, 4): c, r, u, w = pose(f); print(f, c.round(1), "pitch %.0f" % math.degrees(math.asin(w[2])))
def plan(keys, cuts, NZ, over=2, top=-13.):
    for i, k in enumerate(keys):
        C, R, U, W = pose(k); a = 1471 if i == 0 else cuts[i-1]-over; b = 1542 if i == len(keys)-1 else cuts[i]+over; mu = mv = 0; mag = 0
        for f in range(a, b+1):
            c, r, u, w = pose(f); x, y = np.meshgrid(np.linspace(-.6, .6, 25), np.linspace(-.75, .75, 31)); d = w+x[..., None]*r+y[..., None]*u; l = np.linalg.norm(d, axis=-1); el = np.degrees(np.arcsin(d[..., 2]/l)); ok = el < top
            if not ok.any(): continue
            for z in (NZ, NZ-22):
                t = (z-c[2])/d[..., 2]; P = c+d*t[..., None]; q = P-C; s = q@W; X, Y = (q@R)/s, (q@U)/s; mu = max(mu, np.abs(X[ok]).max()/.6); mv = max(mv, np.abs(Y[ok]).max()/.75); D = np.linalg.norm(P-c, axis=-1)[ok]; E = np.linalg.norm(q, axis=-1)[ok]; mag = max(mag, np.percentile(E/D, 90))
        print("key %d  frames %d-%d  margin x %.2f y %.2f  pixels x%.2f -> %d x %d" % (k, a, b, mu, mv, mag, 1440*mu*mag, 1800*mv*mag))
if __name__ == "__main__": plan([1477, 1489, 1500, 1508, 1514, 1519, 1524, 1534], [1483, 1495, 1504, 1511, 1517, 1522, 1528], -45)
