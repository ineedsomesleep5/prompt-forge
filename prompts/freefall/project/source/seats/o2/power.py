"""O2: the cloth-covered power cable: a coil of slack under the dome that pays out in loops as the chandelier falls, goes tight at frame 418 and tears. Writes cache/power_*/power.npz (one line until the tear, two after it)."""
import numpy as np, time
from table import *
G = fc.G; TT = float(fc.phys(418)); FOOT = np.array([.10, .09, 4.36]); TOP = np.array([.30, .32, 21.2]); K = 420


def main():
    foot = lambda t: FOOT + [0, 0, 12 - float(fc.drop(min(t, fc.T_HIT)))]
    Ltot = np.linalg.norm(TOP - foot(TT)) * .9985; up = TOP - foot(0); coil = Ltot - np.linalg.norm(up) * 1.01; R, n = .19, 9; pitch = .055
    s = np.linspace(0, 1, 4000); a = 2 * np.pi * n * s; c = np.stack([TOP[0] + R * (np.cos(a) - 1) * (1 + .12 * np.sin(3.3 * a)), TOP[1] + R * np.sin(a) * (1 + .1 * np.cos(2.7 * a)), TOP[2] - .55 - pitch * n * s], 1)
    f = foot(0); w = np.linspace(0, 1, 800); lead = c[-1] + (f - c[-1]) * w[:, None] + np.stack([.09 * np.sin(np.pi * w) * np.sin(5 * w), .10 * np.sin(np.pi * w) * np.cos(4 * w), 0 * w], 1); P = np.vstack([TOP[None], c, lead]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, d[-1], K); x = np.stack([np.interp(q, d, P[:, i]) for i in range(3)], 1); l0 = Ltot / (K - 1); print("drawn length %.2f needed %.2f" % (d[-1], Ltot))
    l_now = d[-1] / (K - 1); v = np.zeros_like(x); dt = 4e-4; tk = np.unique(np.round(np.r_[np.arange(-.4, 1.57, .004), np.arange(TT, fc.T_HIT + .0, .001), fc.T_HIT + np.arange(0, .4, .004)], 6)); out = np.empty((len(tk), K, 3), np.float32); cutk = K - 1 - int(.32 / l0); torn = False; rng = np.random.default_rng(2); tie = np.zeros(K, bool); tie[: int(K * coil / Ltot)] = True; hold = x.copy(); t = -.4; rel = np.where(tie, .02 + .78 * (np.arange(K)[::-1] - (K - tie.sum())) / tie.sum(), -1)       # the coil lets go turn by turn, from below
    pairs = [(slice(i, K - 1, 2), slice(i + 1, K, 2)) for i in (0, 1)]
    for ki, tq in enumerate(tk):
        while t < tq - 1e-9:
            h = min(dt, tq - t); t += h; free = rel < t; v[free, 2] -= G * h; v[free] *= 1 - 1.2 * h
            if t >= TT and not torn: torn = True; v[cutk:, 2] -= 7. * np.exp(-np.arange(K - cutk) / 14.); v[cutk - 60:cutk, 2] += 9. * np.exp(-np.arange(60)[::-1] / 25.); v[cutk - 40:] += rng.normal(0, .8, (K - cutk + 40, 3)) * [1, 1, .2]
            p = x.copy(); x = x + v * h; li = l_now + (l0 - l_now) * np.clip((t + .3) / .3, 0, 1); x[~free] = hold[~free]; ft = foot(t) if t > 0 else FOOT + [0, 0, 12]
            for it in range(14):
                x[0] = TOP; x[-1] = ft
                for a_, b_ in pairs:
                    e = x[b_] - x[a_]; l = np.linalg.norm(e, axis=1); c_ = ((l - li) / np.maximum(l, 1e-9) * .5)[:, None] * e * (np.where(l > li, 1, .4)[:, None])
                    if torn: c_[np.arange(K)[a_] == cutk - 1] = 0
                    x[a_] += c_; x[b_] -= c_
                x[0] = TOP; x[-1] = ft; x[~free] = hold[~free]
            v = (x - p) / h; v[1:-1] += .03 * (v[2:] + v[:-2] - 2 * v[1:-1]) * (0 if torn else 1); sp = np.linalg.norm(v, axis=1); v *= np.minimum(1, 45 / np.maximum(sp, 1e-6))[:, None]
        out[ki] = x
    d_ = newdir("power"); np.savez(d_ / "power.npz", t=tk, p=out, tear=TT, cut=cutk); publish("power", d_); i = np.searchsorted(tk, TT); print("tear at", out[i, cutk], "span/len %.4f" % (np.linalg.norm(out[i, 0] - out[i, -1]) / Ltot))
    cz = np.load(ROOT / "seats/o1/camera.npz")
    for fq in (410, 416, 418, 420):
        j = np.argmin(abs(cz["frame"] - fq)); ii = np.searchsorted(tk, float(fc.phys(fq))); q = (out[ii] - cz["pos"][j]) @ cz["rot"][j]; z = -q[:, 2]; k = 2 * cz["lens"][j] / 36; print(fq, "cut on picture", (k * q[cutk, 0] / z[cutk]).round(2), (k * q[cutk, 1] / z[cutk] * 16 / 9).round(2), "| line every 60 nodes", [((k * q[m, 0] / z[m]).round(2).item(), (k * q[m, 1] / z[m] * 16 / 9).round(2).item()) for m in range(0, K, 60)])


main()
