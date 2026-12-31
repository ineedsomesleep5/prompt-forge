"""O3: every part of the chandelier as a mesh in numpy. K[name] = dict(m=M, cls=main class, slots=[material names], top, bot (attachment z), mass)."""
import math
import numpy as np
from geo import *
import ornament as ORN

RHO = dict(crystal=3000.0, brass=8400.0, lamp_glass=2500.0, lamp_glow=8000.0, steel=7800.0, sleeve=1200.0, cloth_cable=1500.0)
K = {}


def kind(name, m, cls, slots=None, top=None, bot=None, mass=None, recentre=False, hollow=None):
    v = m.verts()
    if recentre:
        c = (v.max(0) + v.min(0)) / 2; m.v = [v - c]; v = v - c
        top = None if top is None else top - c[2]; bot = None if bot is None else bot - c[2]
    if mass is None:
        vol = abs(volume(v, m.f)); mass = vol * RHO['crystal' if cls.startswith('crystal') else cls]
    K[name] = dict(m=m, cls=cls, slots=slots or [cls], top=v[:, 2].max() if top is None else top,
                   bot=v[:, 2].min() if bot is None else bot, mass=float(mass), half=(np.abs(v).max(0)).tolist())
    return K[name]


GAP = 0.0046                     # air between two beads, bridged by a brass ring


def link(m, ztop, big=1.0, seg=(14, 6), side="x"):
    """Small brass ring that joins this bead to the one above it. Its centre sits in the middle of the gap."""
    v, f = torus(.0043 * big, .00058 * big, *seg, axis=side)
    m.add(v + [0, 0, ztop + GAP / 2 * big], f, 1, True)


# ------------------------------------------------------------------ crystals
def octagon(L, t=.42, bevel=0.0):
    h = L / 2; T = L * t / 2; g = L * .055; c8 = 1 / math.cos(R(22.5))
    p = [((math.cos(R(45 * i)), 0, math.sin(R(45 * i))), h) for i in range(8)]
    p += ring(8, 0, h, g, .52 * h, T) + ring(8, R(22.5), h * c8 * .985, g, .52 * h * c8 - .13 * h, T)
    p += [((0, 1, 0), T * .985), ((0, -1, 0), T * .985)]
    return cut(p, L, bevel)


def bead(name, L, cls="crystal", bevel=0.0, seg=(14, 6)):
    m = M().add(*octagon(L, bevel=bevel)); link(m, L / 2, .8 + L * 12, seg)
    g = GAP * (.8 + L * 12)
    kind(name, m, cls, [cls, "brass"], top=L / 2 + g / 2, bot=-L / 2 - g / 2)


def ball(L, n, rows, bevel=0.0):
    r = L / 2; p = []
    for i in range(rows):
        la = -90 + 180 * (i + .5) / rows
        k = max(4, int(round(n * math.cos(R(la)) ** .55 / 2)) * 2) if abs(la) > 50 else n
        for j in range(k):
            a = 2 * math.pi * (j + .5 * (i % 2)) / k
            p.append(((math.cos(a) * math.cos(R(la)), math.sin(a) * math.cos(R(la)), math.sin(R(la))), r))
    p += [((0, 0, 1), r), ((0, 0, -1), r)]
    return cut(p, L, bevel)


def fball(name, L, n, rows, cls="crystal"):
    m = M().add(*ball(L, n, rows)); link(m, L / 2, .8 + L * 12)
    g = GAP * (.8 + L * 12); kind(name, m, cls, [cls, "brass"], top=L / 2 + g / 2, bot=-L / 2 - g / 2)


def pear(W, L, p=2.6):
    """Support function of an almond outline: round belly of width W, pointed top; origin = centre of the belly."""
    Rb = W / 2; zt = L - Rb
    return lambda a: Rb + (zt - Rb) * max(0.0, math.sin(a)) ** p


def drop_planes(W, L, T, n=16, rich=False):
    s = pear(W, L); h = T / 2; g = T * .05
    p = [((math.cos(a), 0, math.sin(a)), s(a)) for a in [2 * math.pi * (i + .5) / n for i in range(n)]]
    f = math.pi / n
    if rich:                                                    # wide table for the picture of the house (A2), three facet rows round it
        p += ring(n, f, 1, g, .84, h * .56, support=s) + ring(n, 0, .955, g + h * .16, .67, h * .86, support=s) + ring(n, f, .80, h * .72, .56, h, support=s)
    else:
        p += ring(n, f, 1, g, .76, h * .60, support=s) + ring(n, 0, .90, g + h * .30, .55, h * .90, support=s)
    p += [((0, 1, 0), h), ((0, -1, 0), h)]
    p += [((0, 0, 1), L - W / 2 - L * .035)]
    return p


def teardrop(name, W, L, T, cls="crystal_near", bevel=0.0, rich=False, n=16):
    v, f = cut(drop_planes(W, L, T, n, rich), L, bevel)
    top = v[:, 2].max(); c = np.array([0, 0, centroid_z(v, f)])
    m = M().add(v - c, f); zt = top - c[2]
    big = .9 + L * 6
    vt, ft = torus(.0034 * big, .00045 * big, 20, 8, axis="x")
    m.add(vt + [0, 0, zt - .0006], ft, 1, True)
    kind(name, m, cls, [cls, "brass"], top=zt + .0034 * big, bot=(v[:, 2].min() - c[2]))


def centroid_z(v, f):
    t = z = 0.0
    for q in f:
        for i in range(1, len(q) - 1):
            a, b, c = v[q[0]], v[q[i]], v[q[i + 1]]; w = np.dot(a, np.cross(b, c)); t += w; z += w * (a + b + c)[2] / 4
    return z / t


def spear(name, L, W=.0185, T=.0150, cls="crystal"):
    p = []; g = R(1.1)
    for sg in (1, -1):
        p.append(((sg * math.cos(g), 0, math.sin(g)), W / 2))
        for sy in (1, -1):
            a = R(58); d = T / 2 * math.sin(a)
            p.append(((sg * math.cos(a) * math.cos(g), sy * math.sin(a) * math.cos(g), math.sin(g)), d))
    for sy in (1, -1):                                          # hairline flats on the ridge and shoulders: they catch the light
        p.append(((0, sy, 0), T / 2 * .955))
        for sg in (1, -1):
            a = R(29); c0 = np.array([W / 2, (T / 2 - W / 2 * math.cos(R(58)) / math.sin(R(58))) * 1.0])
            p.append(((sg * math.cos(a) * math.cos(g), sy * math.sin(a) * math.cos(g), math.sin(g)), c0 @ [math.cos(a), math.sin(a)] - .0004))
    z0, z1 = -L / 2, L / 2
    for a in (0, 180, 58, 122, 238, 302):                      # long point below, short shoulder above
        for be, z, sg in ((24, z0, -1), (47, z1 + .0022, 1)):
            n = np.array([math.cos(R(a)) * math.cos(R(be)), math.sin(R(a)) * math.cos(R(be)), sg * math.sin(R(be))])
            p.append((n, n[2] * z))
    p.append(((0, 0, 1), z1))
    m = M().add(*cut(p, L)); link(m, L / 2, 1.0)
    kind(name, m, cls, [cls, "brass"], top=L / 2 + GAP / 2, bot=-L / 2 - GAP / 2)


def rosette(name, D, petals=8):
    r = D / 2; T = D * .30
    p = [((math.cos(2 * math.pi * i / petals), 0, math.sin(2 * math.pi * i / petals)), r) for i in range(petals)]
    p += ring(petals, 0, r, T * .18, r * .58, T * .72, both=False) + ring(petals, math.pi / petals, r * .93, T * .30, r * .34, T * .92, both=False)
    p += ring(petals, 0, r * .55, T * .80, .0, T * 1.08, both=False) + [((0, 1, 0), T), ((0, -1, 0), 0)]
    v, f = cut(p, D); m = M().add(v, f)
    a, b = sphere(D * .07, 8, 5, (0, T * .97, 0), (1, .6, 1)); m.add(a, b, 1, True)
    kind(name, m, "crystal", ["crystal", "brass"])


def spire(name, L, W):
    p = []
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        for tilt, r in ((4.6, W / 2),):                        # long taper to the point
            n = np.array([math.cos(a) * math.cos(R(tilt)), math.sin(a) * math.cos(R(tilt)), math.sin(R(tilt))])
            p.append((n, r * math.cos(R(tilt)) + n[2] * (-L * .30)))
        n = np.array([math.cos(a) * math.cos(R(38)), math.sin(a) * math.cos(R(38)), -math.sin(R(38))])
        p.append((n, n[2] * -(L * .48) + W * .12))
    for i in range(8):
        a = 2 * math.pi * i / 8
        n = np.array([math.cos(a) * math.cos(R(16)), math.sin(a) * math.cos(R(16)), math.sin(R(16))]); p.append((n, n[2] * L / 2))
    p.append(((0, 0, -1), L / 2))
    v, f = cut(p, L); m = M().add(v, f)
    a, b = lathe([(W * .20, -L / 2 - .012), (W * .34, -L / 2 - .008), (W * .34, -L / 2 - .002), (W * .24, -L / 2 + .003)], 20); m.add(a, b, 1, True)
    kind(name, m, "crystal", ["crystal", "brass"])


def bobeche(name, r=.052):
    """Cut crystal drip pan: 16 flat sides, scalloped rim, a hole hidden by the brass cup."""
    e = r / .072; pr = [(.012, .000), (.030, -.004), (.050, .005), (.066, .019), (.072, .0275), (.071, .0300), (.064, .0225), (.048, .0095), (.030, .0010), (.012, .0045)]
    pr = [(max(a * e, .012), b * e * .85) for a, b in pr] if e > 1.5 else pr
    n = 32; v, f = [], []
    for q, z in pr:
        for i in range(n):
            a = 2 * math.pi * i / n; k = 1 - (.055 if i % 2 else 0) * (q / r) ** 2
            v.append((q * k * math.cos(a), q * k * math.sin(a), z))
    k = len(pr)
    for i in range(k):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n; c, d = ((i + 1) % k) * n + j, ((i + 1) % k) * n + (j + 1) % n
            f += [(a, b, d), (a, d, c)]
    kind(name, M().add(v, f), "crystal", ["crystal_cup"])


# ------------------------------------------------------------------ brass
def arc_seg(name, Rm, nseg, prof, sub=8, orn=None, slots=None):
    """Ring piece. Local: origin on the mean radius in the middle, Y outward, Z up. prof = [(dr, dz)] seen along +X, clockwise order fixed here."""
    da = 2 * math.pi / nseg; S = []
    prof = np.array(prof)
    ar = .5 * np.sum(prof[:, 0] * np.roll(prof[:, 1], -1) - np.roll(prof[:, 0], -1) * prof[:, 1])
    if ar < 0:
        prof = prof[::-1]
    for i in range(sub + 1):
        a = -da / 2 + da * i / sub
        S.append([((Rm + u) * math.sin(a), (Rm + u) * math.cos(a) - Rm, w) for u, w in prof])
    v, f = loft(S); m = M()
    m.add(v, f[:-2], 0, True).add(v, f[-2:], 0, False)
    if orn:
        orn(m, Rm, da)
    kind(name, m, "brass", slots, mass=abs(volume(v, f)) * RHO["brass"] * .45)


def onring(Rm, a, u, w):
    return np.array([(Rm + u) * math.sin(a), (Rm + u) * math.cos(a) - Rm, w])


def beading(count, u, w, r, n=8, mm=5, sq=(1, 1, 1)):
    def go(m, Rm, da):
        for i in range(count):
            a = -da / 2 + da * (i + .5) / count
            v, f = sphere(r, n, mm, sq=sq); m.add(v @ rotz(-a).T + onring(Rm, a, u, w), f, 0, True)
    return go


def tube_path(X, rad, k=10, side=np.array([1.0, 0, 0]), flat=1.0):
    """Sweep a (possibly flattened) circle along X (n, 3) lying in the YZ plane; side = the plane's normal."""
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    S = []
    for p, t, r in zip(X, T, np.broadcast_to(rad, len(X))):
        n = np.cross(t, side); n /= np.linalg.norm(n)
        S.append([p + r * (flat * math.cos(2 * math.pi * j / k) * side + math.sin(2 * math.pi * j / k) * (-n)) for j in range(k)])
    v, f = loft(S)
    if volume(v, f) < 0:
        f = [tuple(reversed(q)) for q in f]
    return v, f


ARMS = {}
ARMPTS = {}
HANG = {}


def tube3(X, rad, k=10):
    """Round tube along any space curve; the section is carried along without twisting."""
    X = np.asarray(X, float); rad = np.broadcast_to(rad, len(X)); T = np.gradient(X, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-12)[:, None]
    u = np.cross(T[0], [.21, .12, .97] if abs(T[0][2]) < .9 else [1.0, 0, 0]); u /= np.linalg.norm(u); a = 2 * np.pi * np.arange(k) / k; S = []
    for p, t, r in zip(X, T, rad):
        u = u - t * (u @ t); u /= np.linalg.norm(u); w = np.cross(t, u); S.append(p + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    v, f = loft(S)
    return (v, f) if volume(v, f) > 0 else (v, [tuple(reversed(q)) for q in f])


def arm(name, pts, nseg, r0, r1, k=12, swirl=0.0, branches=(), leaf=True, every=.10):
    """Curved arm from the stem to the ring, cut into nseg kinds, all in the arm's frame: X sideways, Y outward, Z up; origin of each = its middle.
    branches = (segment, size): two curled twigs, left and right. HANG[name] = (segment, point under the metal) where crystals can hang."""
    ns = 16; P, _ = crom(pts, nseg * ns + 1); rad = np.linspace(r0, r1, len(P)); u = (P[:, 0] - P[0, 0]) / (P[-1, 0] - P[0, 0])
    X = np.stack([swirl * np.sin(math.pi * np.clip(u, 0, 1)) ** 1.2, P[:, 0], P[:, 1]], 1); T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    up = np.array([0, 0, 1.0]) - T * T[:, 2:]; up /= np.linalg.norm(up, axis=1)[:, None]; ARMS[name] = []; HANG[name] = []; allp = [X[::3]]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; nxt = every * 1.2
    for s in range(nseg):
        i0, i1 = s * ns, (s + 1) * ns; c = X[(i0 + i1) // 2]; m = M(); v, f = tube3(X[i0:i1 + 1] - c, rad[i0:i1 + 1], k); m.add(v, f[:-2], 0, True).add(v, f[-2:], 0, False); vol = abs(volume(v, f))
        for i in range(i0, i1):
            if L[i] >= nxt and L[-1] - L[i] > .05: HANG[name].append((s, X[i] - up[i] * rad[i])); nxt = L[i] + every
        if s:
            q = rad[i0]; a, b = lathe([(q * .9, -.008), (q * 1.4, -.0062), (q * 1.75, -.002), (q * 1.75, .002), (q * 1.4, .0062), (q * .9, .008)], 16); t = T[i0]; e = np.cross(up[i0], t)
            m.add(a @ np.stack([e, np.cross(t, e), t], 1).T + X[i0] - c, b, 0, True)
        for sg, size in branches:
            if sg != s: continue
            j = i0 + 3; t = T[j] * [1, 1, 0]; t /= np.linalg.norm(t); e = np.cross(t, [0, 0, 1.0])
            for side in (1, -1):
                q = np.array([(0, 0, 0), (.035, .055, -.004), (.095, .110, .016), (.160, .125, .026), (.215, .090, .006), (.215, .045, -.014), (.180, .038, -.010), (.172, .058, .004)]) * size
                B3 = X[j] + q[:, :1] * side * e + q[:, 1:2] * t + q[:, 2:] * [0, 0, 1.0]; Q, _ = crom(B3, 44); rr = np.linspace(rad[j] * .78, r1 * .42, 44); a, b = tube3(Q - c, rr, 8); m.add(a, b, 0, True); allp.append(Q[::3])
                a, b = sphere(r1 * .95, 10, 7, Q[-1] - c); m.add(a, b, 0, True)
                for jj in (14, 24, 33): HANG[name].append((s, Q[jj] - [0, 0, rr[jj]]))
                tq = np.gradient(Q, axis=0); tq /= np.linalg.norm(tq, axis=1)[:, None]; uq = np.array([0, 0, 1.0]) - tq * tq[:, 2:]; uq /= np.linalg.norm(uq, axis=1)[:, None]; js = np.arange(4, 26); w = np.linspace(0, 1, len(js))
                a, b = ORN.leaf(Q[js] + uq[js] * (rr[js] + .012 * size * w ** 2.6)[:, None] - c, uq[js], .0135 * size, lobes=5, cup=.35, nu=26, nv=11, thick=.0010); m.add(a, b, 0, True)
        if leaf:
            for j0, sg, ln in (((i0, 1, 10), (i0, -1, 8)) if s else ((i0 + 4, 1, 10),)):
                js = np.arange(j0, min(j0 + ln, len(X))); w = np.linspace(0, 1, len(js)); off = rad[js] * .98 + rad[js[0]] * 1.6 * w ** 2.6
                a, b = ORN.leaf(X[js] + sg * up[js] * off[:, None] - c, sg * up[js], rad[js[0]] * 1.75, lobes=5, cup=.42, nu=36, nv=15); m.add(a, b, 0, True)
        kind(f"{name}_{s}", m, "brass", mass=vol * RHO["brass"] * .8); ARMS[name].append((f"{name}_{s}", c, float(X[i0][2])))
    ARMPTS[name] = np.concatenate(allp)


STEM = []
CUTS = []


def turned(prof, fine=.006):
    """Round the turned profile between its corners, so that knobs are round and small mouldings stay crisp."""
    prof = np.array(prof, float); big, _ = crom(prof, 40); out = [prof[0]]
    P = np.vstack([2 * prof[0] - prof[1], prof, 2 * prof[-1] - prof[-2]])
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; n = int(np.clip(np.linalg.norm(c - b) / fine, 1, 9)); lim = sorted((b[0], c[0]))
        for t in np.linspace(0, 1, n + 1)[1:]:
            q = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
            if c[1] - b[1] < .012: q = b + (c - b) * t
            z = max(q[1], out[-1][1] + 1e-5); out.append(np.array([max(q[0], lim[0] * .9), z]))
    return np.array(out)


def drum(h, r, n=12):
    """Cut glass drum of the column: tall flats round the middle, two rows of lozenge cuts above and below."""
    P = [((math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0), r) for i in range(n)]
    for tilt, rr in ((.62, r * .985), (1.35, r * .80)):
        for i in range(n):
            a = 2 * math.pi * (i + (.5 if tilt < 1 else 0)) / n; c, s_ = math.cos(tilt), math.sin(tilt); hh = (h / 2 - .003) * (.56 if tilt < 1 else .93); P += [((math.cos(a) * c, math.sin(a) * c, sg * s_), rr * c + hh * s_) for sg in (1, -1)]
    return cut(P + [((0, 0, 1), h / 2 - .003), ((0, 0, -1), h / 2 - .003)], r * 2, .0002)


def stem(prof, cuts, n=96, glass=()):
    """Turned stem profile [(r, z)] cut at the given heights into kinds stem_00..; shafts are fluted, knobs have swirled lobes."""
    prof = turned(prof)
    for i, (a, b) in enumerate(zip(cuts[:-1], cuts[1:])):
        z = prof[:, 1]; mid = prof[(z > a + 1e-6) & (z < b - 1e-6)]
        q = np.vstack([[np.interp(a, z, prof[:, 0]), a], mid, [np.interp(b, z, prof[:, 0]), b]]); c = (a + b) / 2

        def wob(an, zl, c=c):
            r = float(np.interp(zl + c, z, prof[:, 0])); fl = np.clip((.0325 - r) / .003, 0, 1); kn = np.clip((r - .044) / .012, 0, 1); kn = kn * kn * (3 - 2 * kn)
            return 1 - .115 * fl * abs(math.cos(6 * an)) ** 2.2 - .085 * kn * (1 - abs(math.sin(8 * an + 26 * (zl + c))) ** .75)
        v, f = lathe([tuple(x) for x in q], n, c, wob=wob)
        m = M().add(v, f[:-2], 0, True).add(v, f[-2:], 0, False)
        gl = [g for g in glass if a <= g[0] < b]
        for zc, h, r in gl:
            v2, f2 = drum(h, r); m.add(v2 + [0, 0, zc - c], f2, 1)
            for zz in (zc - h / 2, zc + h / 2):
                v2, f2 = lathe([(.012, -.0032), (r * .86, -.0032), (r * .93, -.0016), (r * .93, .0016), (r * .86, .0032), (.012, .0032)], 36); m.add(v2 + [0, 0, zz - c], f2, 0, True)
                for j in range(20): v2, f2 = sphere(.0030, 8, 5); m.add(v2 + [r * .95 * math.cos(j * math.pi / 10), r * .95 * math.sin(j * math.pi / 10), zz - c], f2, 0, True)
        kind(f"stem_{i:02d}", m, "brass", ["brass", "crystal_near"] if gl else None, mass=abs(volume(v, f)) * RHO["brass"] * .35); STEM.append((f"stem_{i:02d}", c)); CUTS.append((a, b))


def lathed(name, prof, cls, n=28, slots=None, wob=None, mass=None, extra=None):
    z = [p[1] for p in prof]; c = (min(z) + max(z)) / 2
    v, f = lathe(prof, n, c, wob=wob)
    m = M(); nc = len(f) - (2 if prof[0][0] > 1e-7 and prof[-1][0] > 1e-7 else 1 if prof[0][0] > 1e-7 or prof[-1][0] > 1e-7 else 0)
    m.add(v, f[:nc], 0, True)
    if nc < len(f):
        m.add(v, f[nc:], 0, False)
    if extra:
        extra(m, c)
    k = kind(name, m, cls, slots, mass=mass); k["zc"] = c
    return k
