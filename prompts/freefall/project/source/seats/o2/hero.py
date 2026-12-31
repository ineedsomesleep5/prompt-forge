"""O2: the last crystal and the bead it leans on. One flight out of the burst (ballistic, with air), four hops, a skid while it spins on its edge like a coin, stop at frame 685 on O1's mark.
It stands leaning back against a 20 mm bead that rolls up behind it, so its flat face looks into the lens. Heights come from the real mesh, so it always touches the boards."""
import json
import numpy as np
from table import *
HJ = json.loads((ROOT / "layout/hero.json").read_text()); REST = np.array(HJ["rest"], float); G = fc.G; T1 = float(fc.phys(685)); END = REST[:2]; HV = np.load(CACHE / "hero_v.npy").astype(float); HV = HV[::1]
TT = T1 - np.array([1.607, 1.127, .837, .682, .597]); PP = np.array([[1.10, -4.10], [.905, -5.45], [.805, -6.22], [.762, -6.60], [.745, -6.785]]); Ts = float(fc.phys(684.4)); CTRL = np.array([.725, -7.385])
LEAN = np.radians(24.); YAW = np.radians(-9.); BR = .0105
c, s = np.cos(LEAN), np.sin(LEAN); _M = np.stack([[0, s, c], [0, -c, s], [1., 0, 0]], 1)


def m2q(M):
    w = np.sqrt(max(1 + np.trace(M), 1e-12)) / 2
    if w > .05: return np.array([w, (M[2, 1] - M[1, 2]) / (4 * w), (M[0, 2] - M[2, 0]) / (4 * w), (M[1, 0] - M[0, 1]) / (4 * w)])
    from scipy.spatial.transform import Rotation as R; return R.from_matrix(M).as_quat()[[3, 0, 1, 2]]


FACE = unit(m2q(_M)); ZUP = np.array([0, 0, 1.]); ax_ = lambda *a: unit(np.array(a, float))
low = lambda q: -qrot(np.broadcast_to(q, (len(HV), 4)), HV)[:, 2].min()       # how high the middle must be for the lowest point to touch the boards
_b = np.linspace(0, 1, 400); _B = (1 - _b)[:, None] ** 2 * PP[-1] + 2 * (_b * (1 - _b))[:, None] * CTRL + _b[:, None] ** 2 * END; _L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_B, axis=0), axis=1))]
TIP = [(TT[0], TT[1], 9.5, ax_(.8, .5, .1)), (TT[1], TT[2], -7., ax_(.3, .9, .2)), (TT[2], TT[3], 6., ax_(.9, -.3, .1)), (TT[3], TT[4], -4., ax_(.5, .8, 0))]


def turn(t):
    D = T1 - TT[-1]; w0 = 19.; tau = max(T1 - t, 0.); yaw = YAW + (.5 * w0 * tau ** 2 / D if tau < D else .5 * w0 * D + w0 * .45 * (tau - D)); k = np.clip((t - TT[-1]) / D, 0, 1); amp = np.radians(15) * (1 - k) ** 1.3; ph = 30 * k * D * (1 + 1.1 * k)
    q = qmul(qaa(ZUP, np.array(yaw)), FACE); q = qmul(qaa(np.array([np.cos(ph), np.sin(ph), 0.]), np.array(amp)), q)
    for a, b, w, ax in reversed(TIP):
        if t < b: q = qmul(qaa(ax, np.array(w * (b - max(t, a)))), q)
    return unit(q)


def after(t):
    q = turn(t); h = low(q)
    if t < TT[-1]: i = int(np.clip(np.searchsorted(TT, t, side="right") - 1, 0, 3)); u = (t - TT[i]) / (TT[i + 1] - TT[i]); return np.r_[PP[i] + (PP[i + 1] - PP[i]) * u, h + .5 * G * (t - TT[i]) * (TT[i + 1] - t)], q
    u = np.clip((t - TT[-1]) / (Ts - TT[-1]), 0, 1); d = _L[-1] * (1 - (1 - u) ** 2); return np.r_[np.interp(d, _L, _B[:, 0]), np.interp(d, _L, _B[:, 1]), h], q


def shoot(p0, t0, tgt, t1, kd):
    T = t1 - t0; v = (tgt - p0) / T; v[2] += .5 * G * T; n = 700; h = T / n
    for _ in range(12):
        x, w = p0.copy(), v.copy(); X = [x.copy()]
        for i in range(n): w = w + (np.array([0, 0, -G]) - kd * np.linalg.norm(w) * w) * h; x = x + w * h; X.append(x.copy())
        v = v + (tgt - x) / T
    return t0 + np.arange(n + 1) * h, np.array(X), v


def path(p0, t0, q0):
    """callable: position and quaternion of the hero crystal from its launch on"""
    q1 = after(TT[0])[1]; tb, X, v = shoot(np.asarray(p0, float), t0, np.r_[PP[0], low(q1)], TT[0], .012); ax = ax_(.8, .3, .5)

    def at(t):
        if t >= TT[0]: return after(t)
        p = np.array([np.interp(t, tb, X[:, i]) for i in range(3)]); q = qmul(qaa(ax, np.array(-7.0 * (TT[0] - t))), q1); k = np.clip((t - t0) / .05, 0, 1)
        if k < 1: qa = q0 if (q0 * q).sum() > 0 else -q0; q = unit(qa * (1 - k) + q * k)
        return p, q
    return at, v


def bead(p0, t0, q0):
    """the bead that rolls up behind it: flight, one bounce, then rolling (0.6 m/s2 slows it), stops as the crystal leans on it"""
    p1, q1 = after(T1 + 1); back = -np.array(qrot(q1, np.array([0, 1., 0]))); X_ = qrot(q1, np.array([1., 0, 0])); o = p1 + back * (.011 + BR); u = (BR - o[2]) / X_[2]; end = o + X_ * u + np.array([-.27, .24, 0.]); end[2] = BR; d = ax_(-.10, 1., 0); a = .6; tr = T1 - 1.68; tf_ = T1 - 2.03; Te = T1 + .01
    pos = lambda t: end + d * .5 * a * max(Te - t, 0.) ** 2
    tb, X, v = shoot(np.asarray(p0, float), t0, pos(tr) + d * .55, tf_, .03); roll = ax_(d[1], -d[0], 0)

    def at(t):
        if t < tf_: p = np.array([np.interp(t, tb, X[:, i]) for i in range(3)]); return p, unit(qmul(qaa(ax_(.4, .6, .7), np.array(14. * (t - t0))), q0))
        if t < tr: u = (t - tf_) / (tr - tf_); p = pos(tr) + d * .55 * (1 - u); p[2] = BR + .5 * G * (t - tf_) * (tr - t); return p, unit(qmul(qaa(roll, np.array(9. * (t - tf_))), qmul(qaa(ax_(.4, .6, .7), np.array(14. * (tf_ - t0))), q0)))
        p = pos(t); dist = np.linalg.norm(pos(tr) - p); return p, unit(qmul(qaa(roll, np.array(9. * (tr - tf_) + dist / BR)), qmul(qaa(ax_(.4, .6, .7), np.array(14. * (tf_ - t0))), q0)))
    return at, end


if __name__ == "__main__":
    b, e = bead(np.array([.2, -1., .3]), 1.72, np.array([1., 0, 0, 0])); C = np.array(HJ["cam_rest"])
    for f in (640, 650, 655, 660, 665, 668, 670, 673, 676, 679, 681, 683, 685, 700):
        t = float(fc.phys(f)); p, q = after(max(t, TT[0])); print(f, round(t, 3), p.round(3), "long", qrot(q, ZUP).round(2), "flat", qrot(q, np.array([0, 1., 0])).round(2), "faces lens %.2f" % (qrot(q, np.array([0, 1., 0])) @ unit(C - p)), "bead", b(t)[0].round(3), "gap %.3f" % np.linalg.norm(b(t)[0] - p))
    print("final middle height", after(9.)[0], "bead", e)
