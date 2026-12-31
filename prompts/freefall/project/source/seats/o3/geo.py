"""O3: pure numpy geometry. Convex crystals are cut from half-spaces, so every facet is truly flat and watertight.
Local frame of every kind: +Z toward the top of the strand, +Y outward, metres."""
import math
import numpy as np

R = math.radians


class M:
    """Mesh being built: verts, faces, material slot per face, smooth flag per face."""
    def __init__(s):
        s.v, s.f, s.m, s.s, s.n = [], [], [], [], 0

    def add(s, v, f, mat=0, smooth=False):
        v = np.asarray(v, float).reshape(-1, 3)
        s.v.append(v); s.f += [[int(i) + s.n for i in q] for q in f]
        s.m += [mat] * len(f); s.s += [smooth] * len(f); s.n += len(v)
        return s

    def join(s, o, rot=None, loc=(0, 0, 0), scale=1.0, mat=None):
        v = o.verts() * scale
        if rot is not None:
            v = v @ np.asarray(rot).T
        v = v + np.asarray(loc)
        s.v.append(v); s.f += [[i + s.n for i in q] for q in o.f]
        s.m += o.m if mat is None else [mat] * len(o.m); s.s += o.s; s.n += len(v)
        return s

    def verts(s):
        return np.concatenate(s.v) if s.v else np.zeros((0, 3))


def rotz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def rotx(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def roty(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1.0, 0], [-s, 0, c]])


# ---------------------------------------------------------------- convex cutting
def _clip(P, n, d, eps):
    out, hit = [], False
    for q in P:
        s = q @ n - d
        if (s <= eps).all():
            out.append(q); continue
        hit = True
        if (s >= -eps).all():
            continue
        k = len(q); r = []
        for i in range(k):
            a, b, sa, sb = q[i], q[(i + 1) % k], s[i], s[(i + 1) % k]
            if sa <= eps:
                r.append(a)
            if (sa < -eps and sb > eps) or (sa > eps and sb < -eps):
                # same end order both ways, so neighbours get the identical point
                if tuple(a) > tuple(b):
                    a, b, sa, sb = b, a, sb, sa
                r.append(a + (b - a) * (sa / (sa - sb)))
        if len(r) >= 3:
            out.append(np.array(r))
    if hit and out:
        A = np.concatenate(out); A = A[np.abs(A @ n - d) <= eps * 3]
        u = []
        for p in A:
            if not any(np.abs(p - x).max() < eps * 20 for x in u):
                u.append(p)
        if len(u) >= 3:
            u = np.array(u); c = u.mean(0)
            e = np.cross(n, [0, 0, 1.0] if abs(n[2]) < .9 else [1.0, 0, 0]); e /= np.linalg.norm(e)
            w = np.cross(n, e)
            out.append(u[np.argsort(np.arctan2((u - c) @ w, (u - c) @ e))])
    return out


def weld(P, tol):
    A = np.concatenate(P); idx = -np.ones(len(A), int); V = []
    for i in range(len(A)):
        if idx[i] >= 0:
            continue
        near = (np.abs(A - A[i]).max(1) < tol) & (idx < 0)
        idx[near] = len(V); V.append(A[near].mean(0))
    F, k = [], 0
    for q in P:
        r = idx[k:k + len(q)]; k += len(q)
        r = [int(r[j]) for j in range(len(r)) if r[j] != r[j - 1]]
        if len(set(r)) >= 3:
            F.append(r)
    return np.array(V), F


def newell(v):
    w = np.roll(v, -1, 0)
    n = np.cross(v, w).sum(0)
    return n / max(np.linalg.norm(n), 1e-30)


def cut(planes, size, bevel=0.0, tol=None):
    """planes = [(normal, distance)]; returns verts, faces of the solid they enclose. bevel = chamfer width in m."""
    b = size * 3
    c = np.array([[x, y, z] for x in (-b, b) for y in (-b, b) for z in (-b, b)], float)
    P0 = [c[i] for i in ([0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3])]
    eps = size * 1e-7
    pl = [(np.asarray(n, float) / np.linalg.norm(n), float(d) / np.linalg.norm(n)) for n, d in planes]

    def solve(pl):
        P = P0
        for n, d in pl:
            P = _clip(P, n, d, eps)
        return weld(P, tol or size * 4e-5)
    V, F = solve(pl)
    if bevel:
        N = [newell(V[f]) for f in F]; ed = {}
        for i, f in enumerate(F):
            for a, b2 in zip(f, f[1:] + f[:1]):
                ed.setdefault((min(a, b2), max(a, b2)), []).append(i)
        extra = []
        for (a, b2), fs in ed.items():
            if len(fs) == 2:
                m = N[fs[0]] + N[fs[1]]; l = np.linalg.norm(m)
                ca = np.clip(N[fs[0]] @ N[fs[1]], -1, 1)
                if ca < .995 and l > 1e-6:
                    m /= l
                    extra.append((m, m @ V[a] - bevel / 2 * math.tan(math.acos(ca) / 2)))
        V, F = solve(pl + extra)
    return V, F


def ring(n, phase, h1, y1, h2, y2, both=True, support=None):
    """Facet ring round the Y axis: each plane goes through (h1, y1) and (h2, y2) in its (radial, y) section.
    support(angle) scales the radius for outlines that are not round (angle from +X toward +Z)."""
    out = []
    for i in range(n):
        a = phase + 2 * math.pi * i / n
        k = support(a) if support else 1.0
        r1, r2 = h1 * k, h2 * k
        nr, ny = y2 - y1, r1 - r2
        l = math.hypot(nr, ny); nr /= l; ny /= l
        d = nr * r1 + ny * y1
        for sg in ((1, -1) if both else (1,)):
            out.append(((nr * math.cos(a), sg * ny, nr * math.sin(a)), d))
    return out


# ---------------------------------------------------------------- brass helpers
def torus(r, t, nr=10, nt=5, axis="x"):
    v, f = [], []
    for i in range(nr):
        a = 2 * math.pi * i / nr
        for j in range(nt):
            b = 2 * math.pi * j / nt
            q = (r + t * math.cos(b))
            v.append((q * math.cos(a), t * math.sin(b), q * math.sin(a)))
    for i in range(nr):
        for j in range(nt):
            a, b = i * nt + j, i * nt + (j + 1) % nt
            c, d = ((i + 1) % nr) * nt + j, ((i + 1) % nr) * nt + (j + 1) % nt
            f.append((a, b, d, c))
    v = np.array(v)
    if axis == "x":
        v = v @ rotz(math.pi / 2).T
    return v, f


def lathe(prof, n=32, z0=0.0, caps=True, wob=None):
    """prof = [(r, z)] from bottom to top, outer surface; closed with flat caps. Outward normals."""
    prof = [(max(r, 0), z - z0) for r, z in prof]
    v, f, rows = [], [], []
    for r, z in prof:
        if r < 1e-7:
            rows.append([len(v)]); v.append((0, 0, z))
        else:
            rows.append(list(range(len(v), len(v) + n)))
            for i in range(n):
                a = 2 * math.pi * i / n
                q = r * (wob(a, z) if wob else 1)
                v.append((q * math.cos(a), q * math.sin(a), z))
    for A, B in zip(rows[:-1], rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(A) == 1 and len(B) == 1:
                continue
            if len(A) == 1:
                f.append((A[0], B[j], B[i]))
            elif len(B) == 1:
                f.append((A[i], A[j], B[0]))
            else:
                f.append((A[i], A[j], B[j], B[i]))
    if caps:
        if len(rows[0]) > 1:
            f.append(tuple(reversed(rows[0])))
        if len(rows[-1]) > 1:
            f.append(tuple(rows[-1]))
    return np.array(v), f


def loft(sections, closed_ends=True):
    """sections (S, K, 3): rings of points, each counter-clockwise seen from the end it runs toward."""
    S = np.asarray(sections); s, k, _ = S.shape
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(s - 1) for j in range(k)]
    if closed_ends:
        f.append(tuple(reversed(range(k)))); f.append(tuple(range((s - 1) * k, s * k)))
    return S.reshape(-1, 3), f


def sphere(r, n=8, m=5, loc=(0, 0, 0), sq=(1, 1, 1)):
    p = [(r * math.sin(math.pi * i / m), -r * math.cos(math.pi * i / m)) for i in range(m + 1)]
    p[0] = (0, -r); p[-1] = (0, r)
    v, f = lathe(p, n, caps=False)
    return v * np.asarray(sq) + np.asarray(loc), f


def crom(pts, n):
    """Catmull-Rom through pts, n samples evenly spaced by arc length. Returns points and unit tangents."""
    P = np.asarray(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, 60, endpoint=False):
            a, b, c, d = P[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2]); out = np.array(out)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]
    q = np.linspace(0, s[-1], n)
    X = np.stack([np.interp(q, s, out[:, k]) for k in range(out.shape[1])], 1)
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    return X, T


def quat(X, Y, Z):
    """Rotation matrix with columns X, Y, Z to wxyz."""
    m = np.stack([X, Y, Z], 1); t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = (s / 4, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s)
    else:
        i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1 + m[i, i] - m[j, j] - m[k, k], 1e-12)) * 2
        q = [0, 0, 0, 0]; q[0] = (m[k, j] - m[j, k]) / s; q[i + 1] = s / 4
        q[j + 1] = (m[j, i] + m[i, j]) / s; q[k + 1] = (m[k, i] + m[i, k]) / s
    q = np.array(q); return q / np.linalg.norm(q)


def _tris(f):
    by = {}
    for q in f: by.setdefault(len(q), []).append(q)
    return np.concatenate([np.stack([a[:, 0], a[:, i], a[:, i + 1]], 1) for a in (np.asarray(x) for x in by.values()) for i in range(1, a.shape[1] - 1)])


def volume(v, f):
    t = np.asarray(v)[_tris(f)]; a, b, c = t[:, 0], t[:, 1], t[:, 2]
    return float((a[:, 0] * (b[:, 1] * c[:, 2] - b[:, 2] * c[:, 1]) + a[:, 1] * (b[:, 2] * c[:, 0] - b[:, 0] * c[:, 2]) + a[:, 2] * (b[:, 0] * c[:, 1] - b[:, 1] * c[:, 0])).sum() / 6)


def open_edges(f):
    e = {}
    for q in f:
        for a, b in zip(q, list(q[1:]) + [q[0]]):
            e[(a, b)] = e.get((a, b), 0) + 1
    return sum(1 for (a, b), c in e.items() if c != 1 or e.get((b, a), 0) != 1)


class Catenary:
    """Hangs from p0 to p1 with length L. at(s) = point and downward tangent, s measured from p0."""
    def __init__(s, p0, p1, L):
        s.p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        d = p1 - s.p0; s.dx = math.hypot(d[0], d[1]); s.dz = d[2]; ch = np.linalg.norm(d)
        s.L = max(L, ch * 1.0004)
        s.h = np.array([d[0], d[1], 0]) / max(s.dx, 1e-9)
        s.vert = s.dx < 1e-4
        if s.vert:
            return
        Q = math.sqrt(s.L ** 2 - s.dz ** 2) / s.dx          # sinh(u)/u = Q, u = dx/2a
        lo, hi = 1e-6, 60.0
        for _ in range(80):
            u = (lo + hi) / 2
            lo, hi = (u, hi) if math.sinh(u) / u < Q else (lo, u)
        s.a = s.dx / (2 * u); s.xv = s.dx / 2 - s.a * math.atanh(s.dz / s.L)
        s.s0 = s.a * math.sinh(-s.xv / s.a); s.c = s.a * math.cosh(-s.xv / s.a)

    def at(s, q):
        if s.vert:
            return s.p0 + np.array([0, 0, -q]), np.array([0, 0, -1.0])
        r = s.s0 + q; x = s.xv + s.a * math.asinh(r / s.a); z = math.hypot(s.a, r) - s.c
        t = s.h * s.a + np.array([0, 0, r])
        return s.p0 + s.h * x + np.array([0, 0, z]), t / np.linalg.norm(t)
