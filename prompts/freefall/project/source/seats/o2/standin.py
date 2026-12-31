"""Stand-in table in the contract's format (O2 only, until O3's layout/pieces.npz exists)."""
import json, math
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent
rng = np.random.default_rng(3)
K = [("ball", 1.4, (.11, .11, .11), "crystal"), ("bead", .0016, (.008, .008, .005), "crystal"), ("octagon", .014, (.018, .018, .006), "crystal"),
     ("drop", .035, (.016, .010, .031), "crystal"), ("prism", .075, (.012, .012, .10), "crystal"), ("hero_drop", .035, (.016, .010, .031), "crystal"),
     ("stem_seg", 1.2, (.045, .045, .2), "brass"), ("ring_seg", .9, (.13, .03, .03), "brass"), ("arm_seg", .5, (.13, .012, .012), "brass"),
     ("cup", .15, (.035, .035, .03), "brass"), ("lamp", .02, (.014, .014, .04), "lamp_glow"), ("shackle", 2., (.05, .02, .08), "steel")]
KI = {k[0]: i for i, k in enumerate(K)}
rows = []


def quat(X, Z):                      # frame with local X and Z along the given directions
    X = np.asarray(X, float); X = X / np.linalg.norm(X); Z = np.asarray(Z, float); Z = Z - X * (Z @ X); Z /= np.linalg.norm(Z); Y = np.cross(Z, X)
    from scipy.spatial.transform import Rotation as R
    q = R.from_matrix(np.stack([X, Y, Z], 1)).as_quat(); return (q[3], q[0], q[1], q[2])


def add(kind, p, q=(1, 0, 0, 0), s=1., strand=-1, idx=0, tier=-1, lamp=-1): rows.append((KI[kind], *p, *q, s, strand, idx, tier, lamp))


def zq(t):                           # local Z along t
    t = np.asarray(t, float) / np.linalg.norm(t); a = np.array([1., 0, 0]) if abs(t[0]) < .9 else np.array([0, 1., 0]); X = a - t * (a @ t); return quat(X, t)


ns = [0]; top, bot = [], []


def strand(P, end=None, tier=-1, free=True, pitch=.0175):
    """beads along polyline P (top to bottom)"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; n = max(int(L / pitch), 1); s = (np.arange(n) + .5) * L / n
    X = np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1); T = np.gradient(X, axis=0) if n > 1 else np.array([[0, 0, -1.]])
    for i in range(n): add("octagon" if i % 12 == 6 else "bead", X[i], zq(-T[i]), 1., ns[0], i, tier)
    if end:
        k, hl = end; add(k, X[-1] + np.array([0, 0, -hl - .012]), zq((0, 0, 1)), 1., ns[0], n, tier)
    top.append(1); bot.append(0 if free else 1); ns[0] += 1


def pol(r, a, z): return np.array([r * math.cos(a), r * math.sin(a), z])


add("ball", (0, 0, .11), tier=0)
for i in range(11): add("stem_seg", (0, 0, .45 + i * .4), tier=0)
add("shackle", (0, 0, 4.62), tier=5)
rings = [(2.1, 1.35, 24, 48, 12, 1), (1.5, 2.2, 16, 36, 8, 2), (.95, 3.0, 12, 24, 6, 3), (.5, 3.8, 8, 16, 4, 4)]; lamp = 0
for r, z, nl, ns_, na, ti in rings:
    for i in range(ns_):
        a = (i + .5) * 2 * math.pi / ns_; add("ring_seg", pol(r, a, z), quat((-math.sin(a), math.cos(a), 0), (0, 0, 1)), 2 * math.pi * r / ns_ / .26, tier=ti)
    for i in range(na):
        a = i * 2 * math.pi / na; m = max(int(r / .24), 2)
        for j in range(m): add("arm_seg", pol((j + .5) * r / m, a, z - .1 * math.sin(math.pi * (j + .5) / m)), quat((math.cos(a), math.sin(a), 0), (0, 0, 1)), r / m / .26, tier=ti)
    for i in range(nl):
        a = (i + .5) * 2 * math.pi / nl; add("cup", pol(r, a, z + .06), tier=ti, lamp=lamp); add("lamp", pol(r, a, z + .13), tier=ti, lamp=lamp); lamp += 1
for i in range(48):                  # tent
    a = i * 2 * math.pi / 48 + .02; u = np.linspace(0, 1, 40); strand(np.stack([pol(.14 + 1.93 * k ** 1.5, a, 4.3 - 2.93 * k ** .75) for k in u]), tier=1, free=False)
for i in range(168):                 # curtain
    a = i * 2 * math.pi / 168; strand([pol(2.1, a, 1.32), pol(2.1, a, 1.25)], ("prism", .1), 1)
for i in range(48):                  # bowl
    a = i * 2 * math.pi / 48; u = np.linspace(0, 1, 40); strand(np.stack([pol(2.05 - 1.9 * k ** 1.15, a, 1.32 - 1.07 * k ** .62) for k in u]), tier=1, free=False)
for r, z, n, ti in ((1.5, 2.17, 60, 2), (.95, 2.97, 40, 3), (.5, 3.77, 24, 4)):
    for i in range(n):
        a = i * 2 * math.pi / n; strand([pol(r, a, z), pol(r, a, z - .16 - .05 * (i % 2))], ("drop", .031), ti)
strand([pol(1.2, -1.45, 2.15), pol(1.2, -1.45, 1.95)], ("hero_drop", .031), 2)
R = np.array(rows, float)
np.savez(H / "standin_pieces.npz", kind=R[:, 0].astype(int), pos=R[:, 1:4], quat=R[:, 4:8], scale=R[:, 8], strand=R[:, 9].astype(int), idx=R[:, 10].astype(int), tier=R[:, 11].astype(int), lamp=R[:, 12].astype(int), strand_top=np.array(top), strand_bot=np.array(bot))
(H / "standin_kinds.json").write_text(json.dumps([dict(name=k[0], object="", mass=k[1], half=k[2], material=k[3]) for k in K]))
print(len(R), "rows", ns[0], "strands", {k: int((R[:, 0] == i).sum()) for k, i in KI.items()})
