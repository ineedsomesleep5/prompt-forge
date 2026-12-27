"""how many squares does the camera of world pawn pass per frame, and how far do points on the ground travel in the picture? (no Blender)"""
import re, numpy as np
src = open("worlds/pawn/pub/pn_cam.py", encoding="utf8").read(); ks = eval(src[src.index("KEYS = [")+7:src.index("]\ndef poses")+1]); ks = [k for k in ks if k[1]]
def path(ks):
    K = [(float(k[0]), np.array([*k[1], *k[2], k[3], k[4]], float)) for k in ks]; n = len(K); S = []
    for i in range(n):
        a, b = K[max(0, i-1)], K[min(n-1, i+1)]
        if i in (0, n-1): S.append((b[1]-a[1])/(b[0]-a[0]))
        else: c = K[i]; h0, h1 = c[0]-a[0], b[0]-c[0]; S.append(((c[1]-a[1])/h0*h1+(b[1]-c[1])/h1*h0)/(h0+h1))
    def P(f):
        i = max([k for k in range(n) if K[k][0] <= f] or [0]); i = min(i, n-2); h = K[i+1][0]-K[i][0]; u = (f-K[i][0])/h
        return (2*u**3-3*u*u+1)*K[i][1]+(u**3-2*u*u+u)*h*S[i]+(3*u*u-2*u**3)*K[i+1][1]+(u**3-u*u)*h*S[i+1]
    return P
def cam(v):
    d = v[3:6]-v[:3]; d /= np.linalg.norm(d); r = np.cross(d, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, d); return v[:3], r, u, d, 1800*v[6]/36
def ground(v, x, y, z=6.):
    p, r, u, d, f = cam(v); q = d*f+r*(x-720)-u*(y-900)
    if q[2] >= 0: return None
    t = (z-p[2])/q[2]; return p+q*t if t > 0 else None
def proj(v, X): p, r, u, d, f = cam(v); q = X-p; w = q@d; return np.array([720+f*(q@r)/w, 900-f*(q@u)/w])
if __name__ == "__main__":
    P = path(ks); print("frame  speed x/y/z m   rows/frame | picture point: pixels moved per frame / distance to the next pawn there (ratio, >0.5 = the eye pairs the wrong pawn)")
    for f in list(range(121, 206, 4)):
        a, b = P(f), P(f+1); s = b[:3]-a[:3]; o = []
        for y in (1100, 1400, 1750):
            X = ground(a, 720, y)
            if X is None: o.append("   -   "); continue
            m = np.linalg.norm(proj(b, X)-(720, y)); nb = min(np.linalg.norm(proj(b, X+np.array(e, float))-proj(b, X)) for e in ((10, 0, 0), (0, 10, 0), (-10, 0, 0), (0, -10, 0))); wrong = min(np.linalg.norm(proj(b, X+np.array(e, float))-(720, y)) for e in ((10, 0, 0), (0, 10, 0), (-10, 0, 0), (0, -10, 0), (10, 10, 0), (-10, 10, 0), (10, -10, 0), (-10, -10, 0)))
            o.append("%4.0f/%4.0f %.2f%s" % (m, nb, m/nb, " WRONG" if wrong < m else ""))
        print(f, "%5.1f %5.1f %5.1f" % tuple(s), "%.2f" % (np.hypot(s[0], s[1])/10), "|", "   ".join(o))
