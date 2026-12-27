"""KING of the common set. build(side, lod, name) -> one joined object, side "w"/"b", foot centre on the origin, z = 0, +Y forward, height 1.0. Owner: board."""
import os, sys, math, numpy as np
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import army
from math import pi, sin, cos
H, R = 1.0, .21
Z0, Z1 = .648, .836          # the head cup

def outline(n):
    """cross pattee in x/z, centre (0, 0), arms 1 long, concave flared sides"""
    P = []
    for q in range(4):
        a = q*pi/2; c, s = cos(a), sin(a); arm = []
        for i in range(n+1):                                   # right side of the arm, going outwards
            t = i/n; arm.append((.20+.26*t**2.1, .20+.70*t))
        for i in range(1, n): t = i/n; arm.append((.46*(1-2*t), .90+.10*math.sin(pi*t)))
        for i in range(n+1): t = 1-i/n; arm.append((-.20-.26*t**2.1, .20+.70*t))
        P += [(x*c-y*s, x*s+y*c) for x, y in arm[:-1]]
    return np.array(P)
def inset(P, d):
    a, b = np.roll(P, 1, 0), np.roll(P, -1, 0); u, v = P-a, b-P; u /= np.linalg.norm(u, axis=1)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]
    n = np.stack([-(u+v)[:, 1], (u+v)[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]; k = np.clip((n*np.stack([-u[:, 1], u[:, 0]], 1)).sum(1), .5, 1); return P+n*(d/k)[:, None]
def cross(side, lod, size, thick, zc):
    from mathutils import Vector, geometry
    n = {0: 14, 1: 6, 2: 2}[lod]; O = outline(n)*size; m = len(O); area = (O[:, 0]*np.roll(O[:, 1], -1)-np.roll(O[:, 0], -1)*O[:, 1]).sum(); O = O if area > 0 else O[::-1]
    b = size*.055; t = thick/2; rings = [(b, t, 0), (b*.29, t-b*.29, 0), (0, t-b, 0), (0, -t+b, 0), (b*.29, -t+b*.29, 0), (b, -t, 0)]
    if lod < 2: g = size*.10; rings = [(g*1.25, t-.0030, 1), (g*1.25, t, 0), (b, t, 0)]+rings[1:-1]+[(b, -t, 0), (g*1.25, -t, 0), (g*1.25, -t+.0030, 0)]
    V, Q, M = [], [], []
    for d, y, k in rings: q = inset(O, d) if d else O; V.append(np.stack([q[:, 0], np.full(m, -y), q[:, 1]+zc], 1))
    j = np.arange(m)
    for r in range(len(rings)-1): a = r*m; Q.append(np.stack([a+j, a+m+j, a+m+(j+1) % m, a+(j+1) % m], -1)); M += [0]*m
    T = []
    for r, flip in ((0, 0), (len(rings)-1, 1)):
        tri = geometry.tessellate_polygon([[Vector((p[0], p[2], 0)) for p in V[r]]]); tri = np.array([x for x in tri]); e = V[r][tri]; nn = np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0])[:, 1]; bad = nn > 0 if not flip else nn < 0; tri[bad] = tri[bad][:, ::-1]
        T.append(tri+r*m); M += [1 if lod < 2 else 0]*len(tri)
    return army.mesh("king_cross", np.concatenate(V), [np.concatenate(Q), np.concatenate(T)], army.slots(side, lod), M, sharp=28)

def profile():
    p = army.base(R, .0735, .40); p.curve(.0735, .47, .078, .53, .092, .578, n=24); army.collar(p, .074, .136)          # ends at z ~ .630
    z = p.end[1]; p.line(.074, Z0); p.curve(.080, .705, .108, .775, .1285, Z1, n=40)                               # the cup
    p.line(.1325, Z1+.004, bev=.0015).line(.1325, Z1+.010, bev=.0012).line(.129, Z1+.011).line(.129, Z1+.0165, 1).line(.1325, Z1+.0175, bev=.0012).line(.1325, Z1+.024, bev=.0025).line(.119, Z1+.026, bev=.001)
    p.curve(.112, Z1+.046, .070, Z1+.058, .036, Z1+.062, n=26); p.bulge(Z1+.080, .010, .024); p.line(.0, Z1+.081); return p

def build(side="w", lod=0, name="king"):
    p = profile(); V, F, T, mi = army.lathe_data(p, lod, seg={0: 384, 1: 108, 2: 20}[lod]); mi = mi.copy(); K = 12
    if lod < 2:
        a = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]); z = V[:, 2]; w = np.clip((z-Z0-.006)/.035, 0, 1)*np.clip((Z1-.004-z)/.014, 0, 1); w = w*w*(3-2*w)
        lobe = 1-np.abs(np.cos(a*K/2))**.55; k = 1-w*lobe*.115; V[:, 0] *= k; V[:, 1] *= k                       # twelve lobes on the cup
        c = V[F].mean(1); fa = np.arctan2(c[:, 1], c[:, 0]); fz = c[:, 2]; mi[:len(F)][(np.abs(np.cos(fa*K/2)) < (.055 if lod == 0 else .10)) & (fz > Z0+.022) & (fz < Z1-.012)] = 1
        army.chip(V, [(R, .175*R), (R, .175*R), (R, .035*R), (.952*R, .26*R), (.80*R, .60*R), (.1325, Z1+.024)], 46 if lod == 0 else 10, 7, (.003, .0105) if lod == 0 else (.012, .024))
    body = army.mesh(name+"_body", V, [F, T], army.slots(side, lod), mi); zc = 1-.0475
    me = army.join([body, cross(side, lod, .0475*1., .026, zc)], name, side, lod, 30)
    import bpy
    for x in [m for m in bpy.data.meshes if m.name.startswith(("king_cross", name+"_body")) and not m.users]: bpy.data.meshes.remove(x)
    return army.obj(name, me)
