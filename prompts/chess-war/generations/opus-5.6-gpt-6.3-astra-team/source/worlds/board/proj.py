"""quick look at the opening camera without Blender: where the flying pawn's head / roots and the horizon sit in the picture (y: 0 bottom .. 1 top)"""
import numpy as np, sys, re, math
src = open(r"{{FOLDER}}\worlds\board\bk_board.py", encoding="utf-8").read(); ns = dict(np=np, math=math); from math import sin, cos, pi
sm = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)**2*(3-2*np.clip((x-a)/(b-a), 0, 1))
def ease(x, p=2.): x = np.clip(x, 0, 1); return x**p/(x**p+(1-x)**p)
ns.update(sin=sin, cos=cos, pi=pi, ease=ease, sm=sm); a = src.index("def pawn_path"); b = src.index("def shock"); exec(src[a:b], ns); a = src.index("CAM = ["); b = src.index("VD = "); exec(src[a:b], ns); CAM = ns["CAM"]
def path(K):
    F = np.array([k[0] for k in K], float); V = np.array([[*k[1], *k[2], k[3], k[4]] for k in K], float); n = len(K); D = np.zeros_like(V)
    for i in range(n):
        if i in (0, n-1): j = min(i, n-2); D[i] = (V[j+1]-V[j])/(F[j+1]-F[j])
        else: h0, h1 = F[i]-F[i-1], F[i+1]-F[i]; D[i] = ((V[i]-V[i-1])/h0*h1+(V[i+1]-V[i])/h1*h0)/(h0+h1)
    def p(f):
        i = int(np.clip(np.searchsorted(F, f, "right")-1, 0, n-2)); h = F[i+1]-F[i]; u = (f-F[i])/h; return (2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*D[i]+(3*u*u-2*u**3)*V[i+1]+(u**3-u*u)*h*D[i+1]
    return p
pose = path(CAM); sq = lambda n: np.array([("abcdefgh".index(n[0])-3.5)*10, (int(n[1])-4.5)*10, 0.])
def project(f, P):
    v = pose(f); c, t = v[:3], v[3:6]; fw = (t-c)/np.linalg.norm(t-c); rt = np.cross(fw, [0, 0, 1]); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); r = math.radians(v[7]); rt, up = rt*cos(r)+up*sin(r), up*cos(r)-rt*sin(r); d = np.asarray(P, float)-c; z = d@fw; k = v[6]/36
    return .5+(d@rt)/z*k*1.25, .5+(d@up)/z*k, z
print("frame  camera              pawn: roots(x,y) head(x,y) dist | horizon y | camera height")
for f in range(20, 101, 4):
    a, _ = ns["pawn_path"](f, sq("e2"), sq("e4"), 12, 36, 72); lo = project(f, a+[0, 0, -2.4 if f < 71 else 0]); hi = project(f, a+[0, 0, 9.8]); c = pose(f); d = (c[3:6]-c[:3])*[1, 1, 0]; ho = project(f, c[:3]+d*1e4)
    print("%4d  (%5.1f %5.1f %5.1f)  %.2f %.2f   %.2f %.2f  %5.1f | %.2f | %s" % (f, *c[:3], lo[0], lo[1], hi[0], hi[1], hi[2], ho[1], "" if hi[1] < .97 else "HEAD CUT"))
