"""O3: cast brass ornament as real geometry: acanthus leaves, Greek key, reeded and swirled turnings."""
import math
import numpy as np
from geo import *


def leaf(P, N, W, lobes=5, thick=None, nu=30, nv=15, cup=.22, vein=.16):
    """Acanthus leaf. P (k, 3) midrib from root to tip, N (k, 3) outward normals, W half width. Closed shell."""
    P, N = np.asarray(P, float), np.asarray(N, float); k = len(P); thick = thick or W * .10
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, s[-1], nu); u = q / s[-1]
    X = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); Nn = np.stack([np.interp(q, s, N[:, i]) for i in range(3)], 1)
    T = np.gradient(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn -= T * (Nn * T).sum(1)[:, None]; Nn /= np.linalg.norm(Nn, axis=1)[:, None]; B = np.cross(T, Nn)
    v = np.linspace(-1, 1, nv); av = np.abs(v)
    prof = np.interp(u, [0, .08, .30, .55, .80, .94, 1], [.55, .62, .92, 1.0, .72, .34, .03])
    ph = u[:, None] * lobes - .55 * av[None]                                     # lobes sweep toward the tip
    saw = .5 + .5 * np.cos(2 * math.pi * ph)
    w = prof[:, None] * W * v[None] * (1 - .40 * saw ** 1.6 * av[None] ** 1.6)
    along = .46 * W * av[None] ** 1.5 * prof[:, None]                            # tips of the lobes reach forward
    h = W * (vein * np.exp(-(v / .10) ** 2)[None] + cup * (1 - av[None] ** 2) * prof[:, None] + .060 * -np.cos(2 * math.pi * ph) * av[None] ** .7 - .02)
    top = X[:, None] + B[:, None] * w[..., None] + T[:, None] * along[..., None] + Nn[:, None] * h[..., None]
    bot = top - Nn[:, None] * thick
    V = np.concatenate([top.reshape(-1, 3), bot.reshape(-1, 3)]); i = np.arange(nu * nv).reshape(nu, nv); o = nu * nv
    a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel()
    F = [tuple(x) for x in np.stack([a, b, c, d], 1)] + [tuple(x) for x in np.stack([d + o, c + o, b + o, a + o], 1)]
    rim = np.r_[i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]
    F += [(int(rim[j]), int(rim[j] + o), int(rim[(j + 1) % len(rim)] + o), int(rim[(j + 1) % len(rim)])) for j in range(len(rim))]
    return V, (F if volume(V, F) > 0 else [tuple(reversed(f)) for f in F])


def leaves_round(m, prof, n, W, phase=0.0, zc=0.0, mat=0, **kw):
    """n leaves standing round the Z axis. prof = [(r, z)] of the midrib from root to tip; normals point away from the axis side."""
    q = np.asarray(prof, float); P, _ = crom(q, 24); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; nr, nz = T[:, 1], -T[:, 0]
    if nr.mean() * 1.0 + 0 < 0 and abs(nr.mean()) > .3: nr, nz = -nr, -nz
    for i in range(n):
        a = phase + 2 * math.pi * i / n; e = np.array([math.cos(a), math.sin(a), 0]); z = np.array([0, 0, 1.0])
        v, f = leaf(P[:, :1] * e + (P[:, 1:] - zc) * z, nr[:, None] * e + nz[:, None] * z, W, **kw); m.add(v, f, mat, True)
    return m


def boxes_on_ring(m, Rm, rects, lift, u0, place):
    """rects = (x0, x1, z0, z1) on the unrolled face of a ring (x along the arc). Raised, slightly bevelled."""
    for x0, x1, z0, z1 in rects:
        b = min(lift * .45, (x1 - x0) * .2, (z1 - z0) * .2); V = []
        for u, d in ((u0 - .001, 0), (u0 + lift - b, 0), (u0 + lift, b)):
            for x, z in ((x0 + d, z0 + d), (x1 - d, z0 + d), (x1 - d, z1 - d), (x0 + d, z1 - d)): V.append(place(Rm, x / Rm, u, z))
        F = [(i + j * 4, (i + 1) % 4 + j * 4, (i + 1) % 4 + (j + 1) * 4, i + (j + 1) * 4) for j in range(2) for i in range(4)] + [(8, 9, 10, 11), (3, 2, 1, 0)]
        V = np.array(V); m.add(V, F if volume(V, F) > 0 else [tuple(reversed(f)) for f in F], 0, False)


def greek_key(p, h, t):
    """One meander of period p, height h, bar width t, as rectangles (x from 0 to p, z from -h/2 to h/2)."""
    z0, z1 = -h / 2, h / 2; a = p - t * 1.15
    return [(0, t, z0, z1), (t, a, z1 - t, z1), (a - t, a, z0 + 2.1 * t, z1 - t), (2.1 * t, a - t, z0 + 2.1 * t, z0 + 3.1 * t), (0 + t, p, z0, z0 + t)]


def swirl(n, depth, turn, power=1.0):
    """Radius modulation for a turned knob: n rounded lobes that twist by `turn` radians per metre."""
    return lambda a, z: 1 - depth * abs(math.sin(n / 2 * (a + turn * z))) ** power * -1 - depth
