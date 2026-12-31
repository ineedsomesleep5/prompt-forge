"""O2: the brass after the hit. Stem: drives through the boards, kinks, rocks, tips over (integrated). Rings and arms: a truss of nodes with plastic links.
Every metal row follows the nodes around it (best-fit rotation). Writes cache/metal.npz with t, p, q for the rows that hang on no strand."""
import json, time
import numpy as np
from table import *
from fall import body
T_HIT = fc.T_HIT; V0 = fc.G * T_HIT; G = fc.G
TL = float(fc.phys(612)); DL = TL - T_HIT; T_PIC = float(fc.phys(572)) - T_HIT          # time lets go; the frozen picture (seconds after the hit)
TK = np.unique(np.round(np.r_[np.arange(T_HIT, T_HIT + .09, .001), np.arange(T_HIT + .09, TL + .01, .002), np.arange(TL + .01, 6.25, 1 / 160)], 6))
TIP = np.array([.93, .36, 0.]); TIP /= np.linalg.norm(TIP); KP = unit(np.array([.966, -.26, 0.]))        # it falls that way; the plane of the kink
# tip-over angle: rocks back once, then goes
_t = np.arange(0, 5, .001); _a = np.zeros_like(_t); w = 0.; a = 0.; 
for i in range(len(_t)):
    t = _t[i]
    if DL <= t < DL + .001: w = -.50
    if DL + .001 <= t < DL + .287: w += -120 * (a - .105) * .001                        # rocks once on the wreck under it
    elif t >= DL + .287: w += (8.6 * np.sin(a) + (-60 * (a - 1.05) - 7 * w if a > 1.05 else 0)) * .001      # and goes over, as fast as gravity takes it
    if t < DL: w = np.radians(46.) * (t / DL)
    w *= 1 - (0 if t < DL + .287 else .0004); a += w * .001; _a[i] = a
LEAN = _a
SK, HK = np.array([.95, 1.80, 3.15]), np.radians([-11., 37., -8.])        # snapped at ring B: all above it leans to the right and slides off


def stem(s, t):
    """point and direction of the stem at height s (chandelier frame) at time t"""
    d = t - T_HIT; s = np.atleast_1d(np.asarray(s, float)); dep = .62; ac = V0 ** 2 / (2 * dep); ti = .0163; u = np.clip(d - ti, 0, V0 / ac); go = V0 * min(d, ti) + V0 * u - .5 * ac * u * u
    k = 1 - np.exp(-max(d - .02, 0) / .075); S = np.linspace(0., 4.75, 96); ang = sum(h * k * np.clip((S - c) / .10 + .5, 0, 1) for c, h in zip(SK, HK)); D = np.cos(ang)[:, None] * [0, 0, 1.] + np.sin(ang)[:, None] * KP; h = S[1] - S[0]
    P = np.vstack([[0, 0, 0], np.cumsum((D[1:] + D[:-1]) / 2 * h, 0)]) + [0, 0, - go]
    a = np.interp(d, _t, LEAN); q = qaa(np.cross([0, 0, 1.], TIP), a); P = qrot(np.broadcast_to(q, (len(P), 4)), P); D = qrot(np.broadcast_to(q, (len(D), 4)), D)
    return np.stack([np.interp(s, S, P[:, i]) for i in range(3)], 1), unit(np.stack([np.interp(s, S, D[:, i]) for i in range(3)], 1))


def lumps(x, y, seed=2):
    g = np.random.default_rng(seed); k = g.normal(size=(7, 2)) * 1.7; p = g.uniform(0, 6.28, 7); return .5 + .5 * np.sin(x[:, None] * k[:, 0] + y[:, None] * k[:, 1] + p).mean(1) * 2


def main():
    T = load(); F = T["fixed"]; X = T["pos"][F]; rng = np.random.default_rng(4); met = dict(rings=[], stack=[.48, 1.22, 2.02, 2.80])
    for c, r, z in (("A", 2.1, 1.35), ("B", 1.5, 2.2), ("C", .95, 3.0), ("D", .5, 3.8)):
        m = T["name"][F] == "arm%s_1" % c; met["rings"].append((r, z, int(m.sum()), float(np.arctan2(X[m][0, 1], X[m][0, 0]))))
    N, E, tier, kin = [], [], [], []; nid = lambda: len(N)
    link = lambda a, b, s=1.: E.append((a, b, s))
    for ti, (r, z, na, a0) in enumerate(met["rings"]):
        n = max(na * max(round(48 * r / 2.1 / na), 1), 12); b0 = nid()
        for i in range(n):
            a = a0 + i * 2 * np.pi / n
            for dr, dz in ((-.035, -.03), (.035, -.03), (0, .045)): N.append(((r + dr) * np.cos(a), (r + dr) * np.sin(a), z + dz)); tier.append(ti); kin.append(-1)
        for i in range(n):
            j = (i + 1) % n; A = [b0 + 3 * i + k for k in range(3)]; B = [b0 + 3 * j + k for k in range(3)]
            for k in range(3):
                link(A[k], A[(k + 1) % 3])
                for l in range(3): link(A[k], B[l])
        ns = max(int(r / .2), 3)
        for m in range(na):
            a = a0 + m * 2 * np.pi / na; u = np.array([np.cos(a), np.sin(a)]); prev = None
            for j in range(ns + 1):
                rr = .06 + (r - .10) * j / ns; now = []
                for sd, dz in ((-.03, -.03), (.03, -.03), (0, .05)): N.append((rr * u[0] - sd * u[1], rr * u[1] + sd * u[0], z + dz)); tier.append(ti); kin.append(ti if j == 0 else -1); now.append(nid() - 1)
                for k in range(3): link(now[k], now[(k + 1) % 3])
                if prev:
                    for k in range(3):
                        for l in range(3): link(prev[k], now[l])
                prev = now
            i = m * (n // na)
            for k in range(3):
                for l in range(3): link(prev[k], b0 + 3 * i + l)
    for r, z in ((1.62, 1.22), (1.20, 1.11)):                  # the two hoops of ring A hang on its arms
        b0 = nid(); NA = np.array(N); ta = np.array(tier) == 0; rr = np.hypot(NA[:, 0], NA[:, 1])
        for i in range(48):
            a = met["rings"][0][3] + i * 2 * np.pi / 48
            for dr, dz in ((-.015, -.012), (.015, -.012), (0, .02)): N.append(((r + dr) * np.cos(a), (r + dr) * np.sin(a), z + dz)); tier.append(0); kin.append(-1)
        for i in range(48):
            j = (i + 1) % 48; A = [b0 + 3 * i + k for k in range(3)]; B = [b0 + 3 * j + k for k in range(3)]
            for k in range(3):
                link(A[k], A[(k + 1) % 3])
                for l in range(3): link(A[k], B[l])
            if i % 4 == 0:
                c = np.flatnonzero(ta); c = c[np.argsort(((NA[c] - np.array(N[A[2]])) ** 2).sum(1))[:3]]
                for k in range(3):
                    for l in c: link(A[k], int(l))
    N = body(np.array(N, float), T_HIT)[0]; E_ = np.array([(a, b) for a, b, _ in E]); tier = np.array(tier); kin = np.array(kin); hub = kin >= 0; nn = len(N); L = np.linalg.norm(N[E_[:, 0]] - N[E_[:, 1]], axis=1); Lo = L.copy()
    wi = np.where(hub, 0, 1.); wa, wb = wi[E_[:, 0]], wi[E_[:, 1]]; cnt = np.bincount(E_.ravel(), minlength=nn)
    used = [set() for _ in range(64)]; col = np.zeros(len(E_), int)
    for i, (p_, q_) in enumerate(E_.tolist()):
        c = next(c for c in range(64) if p_ not in used[c] and q_ not in used[c]); used[c] |= {p_, q_}; col[i] = c
    COL = [(E_[k, 0], E_[k, 1], (wa[k] / np.maximum(wa[k] + wb[k], 1e-9))[:, None], (wb[k] / np.maximum(wa[k] + wb[k], 1e-9))[:, None], k) for k in (np.flatnonzero(col == c) for c in range(col.max() + 1))]
    print("truss", len(COL), "colours", nn, "nodes", len(E_), "links")
    zf = np.array(met.get("stack", [.42, .80, 1.35, 2.0])); zh = np.array([q[1] for q in met["rings"]]); tilt = np.array([.10, .24, .38, .34]); taz = rng.uniform(0, 6.28, 4); taz[1:] = [2.2, .25, 1.31]; tilt[1:] = [.09, .98, .30]; slide = np.array([0, .10, .24, .06])        # B nearly flat, C on edge like a coin and open to the lens, crown with the stem
    x = N.copy(); v = np.tile([0, 0, -V0], (nn, 1)); pile = np.array([.04, .20, .40, .7])[tier] + np.array([.50, .62, .55, .4])[tier] * np.clip(1.5 * lumps(N[:, 0], N[:, 1]) - .35, 0, 1.1); out = np.empty((len(TK), nn, 3)); t = T_HIT; t0 = time.time()

    def hubs(t):
        d = t - T_HIT; y = x.copy()
        for ti in range(4):
            m = kin == ti; h0, h1 = zh[ti], zf[ti]; brk = [.45, .42, .36, .30][ti]; tb = (h0 - h1 - brk) / V0; z = h0 - V0 * d if d < tb else h1 + brk * np.exp(-V0 * (d - tb) / brk); lean = np.interp(d, _t, LEAN)
            S = np.linspace(.3, 4.6, 80); P, D = stem(S, t); al = d / .4; hgt = P[:, 2]; s = np.interp(z, hgt, S) if d > .0 else h0
            if d > DL: s0 = sfix.setdefault(ti, float(np.ravel(s)[0])); e_ = max(d - DL - .04 * ti, 0); lo_ = s0 - [0, .45, .80, 1.05][ti]; s = max(s0 - (.35 * e_ + .5 * 7.5 * e_ * e_), lo_)          # let go: they clatter down the stem
            p, D = stem(s, t); D = unit(D * [.2, .25, .6, 1.][ti] + np.array([0, 0, [.8, .75, .4, 0.][ti]])); q = qmin(np.array([[0, 0, 1.]]), D); k = min(d / .22, 1.); q = qmul(qaa(np.array([[np.cos(taz[ti]), np.sin(taz[ti]), 0.]]), np.array([tilt[ti] * k])), q); y[m] = p + KP * slide[ti] * k * (1 - np.clip((d - DL) / .5, 0, 1)) + qrot(np.broadcast_to(q, (m.sum(), 4)), N[m] - [0, 0, h0])
        return y
    sfix = {}; TM = [np.flatnonzero(tier == k) for k in range(4)]
    for ki, tk in enumerate(TK):
        while t < tk - 1e-9:
            dt = min(5e-4 if t < TL + .02 else 1.2e-3, tk - t); t += dt; v[:, 2] -= G * dt; p = x.copy(); x = x + v * dt; Y = hubs(t); x[hub] = Y[hub]
            if t > TL: rx = np.hypot(x[:, 0], x[:, 1]); ke = min((t - TL) / .25, 1); pe = pile + ke * ((.03 + np.maximum(pile - .03, 0) * np.clip(1.45 - rx / 1.5, 0, 1)) - pile)      # the heap of broken glass and brass is only in the middle
            else: pe = pile
            for it in range(3):
                for ea, eb, wA, wB, k in COL:
                    e = x[eb] - x[ea]; l = np.sqrt((e * e).sum(1)); c = ((l - L[k]) / np.maximum(l, 1e-9))[:, None] * e; x[ea] += c * wA; x[eb] -= c * wB
                x[:, 2] = np.where(hub, x[:, 2], np.maximum(x[:, 2], pe))
            l = np.linalg.norm(x[E_[:, 1]] - x[E_[:, 0]], axis=1); s = l / L - 1; y = .02; L = np.where(abs(s) > y, L * (1 + np.sign(s) * (abs(s) - y) * .35), L) if t < TL + 1.6 else L; L = np.clip(L, .55 * Lo, 1.35 * Lo)
            v = (x - p) / dt; g = x[:, 2] < pe + .004; v[g, :2] *= max(1 - 14 * dt, 0) if t < TL + .02 else max(1 - 9 * dt, 0); v *= 1 - .8 * dt
            if t > TL:                    # brass does not ring on: whatever is not the motion of a ring as a whole dies within a few hundredths
                kd = np.exp(-dt * 70 * min((t - TL) / .03, 1))
                for m in TM:
                    c_ = x[m].mean(0); y_ = x[m] - c_; vm = v[m].mean(0); I_ = np.eye(3) * (y_ * y_).sum() - y_.T @ y_; w_ = np.linalg.solve(I_, np.cross(y_, v[m]).sum(0)); vr = vm + np.cross(w_, y_); v[m] = vr + (v[m] - vr) * kd
        out[ki] = x
    from scipy.ndimage import gaussian_filter1d
    tq = TK; tu = np.arange(T_HIT, TL + .06, .001); ii = np.clip(np.searchsorted(tq, tu, side="right") - 1, 0, len(tq) - 2); w_ = ((tu - tq[ii]) / (tq[ii + 1] - tq[ii]))[:, None, None]; U = gaussian_filter1d(out[ii] * (1 - w_) + out[ii + 1] * w_, 5, axis=0, mode="nearest")
    for ki in range(int(np.searchsorted(TK, T_HIT + .02)), int(np.searchsorted(TK, TL + .055))): f_ = (TK[ki] - T_HIT) / .001; j_ = min(int(f_), len(tu) - 2); f_ -= j_; k_ = np.clip((TK[ki] - T_HIT - .02) / .03, 0, 1); out[ki] = out[ki] * (1 - k_) + (U[j_] * (1 - f_) + U[j_ + 1] * f_) * k_      # no ringing in the frozen picture
    i0 = int(np.searchsorted(TK, TL - .03)); tq = TK[i0:]; tu = np.arange(tq[0], TK[-1], .005); U = np.empty((len(tu), nn, 3)); ii = np.clip(np.searchsorted(tq, tu, side="right") - 1, 0, len(tq) - 2); w_ = ((tu - tq[ii]) / (tq[ii + 1] - tq[ii]))[:, None, None]; U = out[i0 + ii] * (1 - w_) + out[i0 + ii + 1] * w_
    U1, U2 = gaussian_filter1d(U, 4, axis=0, mode="nearest"), gaussian_filter1d(U, 14, axis=0, mode="nearest"); a_, b_ = TL + 1.35, TL + 2.15             # after the tip-over it creaks to a stop and then stays
    for ki in range(i0, len(TK)):
        t_ = TK[ki]; k_ = np.clip((t_ - TL) / .05, 0, 1); d_ = t_ - a_; te = t_ if d_ < 0 else a_ + (b_ - a_) * (1 - np.exp(-d_ / (b_ - a_) * 1.0)) if t_ < b_ + 9 else b_; f_ = np.clip((te - tu[0]) / .005, 0, len(tu) - 1.001); j_ = int(f_); f_ -= j_; m2 = np.clip(d_ / .5 + .5, 0, 1); V_ = (U1[j_] * (1 - f_) + U1[j_ + 1] * f_) * (1 - m2) + (U2[j_] * (1 - f_) + U2[j_ + 1] * f_) * m2; out[ki] = out[ki] * (1 - k_) + V_ * k_
    print("truss done", round(time.time() - t0, 1), "s")
    # bind the rows
    P = np.empty((len(TK), len(F), 3), np.float32); Q = np.empty((len(TK), len(F), 4), np.float32); r = np.hypot(X[:, 0], X[:, 1]); on = r < .085; _, R1 = body(X[:1], T_HIT)
    XH = body(X, T_HIT)[0]; nl = np.argmin(abs(X[:, None, 2] - zh[None]) + .4 * np.maximum(r[:, None] - np.array([q[0] for q in met["rings"]])[None] - .15, 0), 1); idx = np.empty((len(F), 9), int)
    for i in range(len(F)): c = np.flatnonzero(tier == nl[i]); idx[i] = c[np.argsort(((N[c] - XH[i]) ** 2).sum(1))[:9]]
    W = np.exp(-((N[idx] - XH[:, None]) ** 2).sum(2) / (2 * .12 ** 2)) + 1e-6; W /= W.sum(1, keepdims=True); c0 = (N[idx] * W[..., None]).sum(1); D0 = (N[idx] - c0[:, None]) * W[..., None]; Rq = np.broadcast_to(R1, (len(F), 4)); q0 = qmul(Rq, T["quat"][F]); X1 = body(X, T_HIT)[0]
    from scipy.spatial.transform import Rotation as Ro
    for ki, tk in enumerate(TK):
        n = out[ki]; c1 = (n[idx] * W[..., None]).sum(1); M = np.einsum("nki,nkj->nij", n[idx] - c1[:, None], D0); U, S, Vt = np.linalg.svd(M); d = np.sign(np.linalg.det(U @ Vt)); U[:, :, 2] *= d[:, None]; R = U @ Vt
        P[ki] = c1 + np.einsum("nij,nj->ni", R, X1 - c0); qq = Ro.from_matrix(R).as_quat()[:, [3, 0, 1, 2]]; Q[ki] = qmul(qq, q0)
        zf_ = .025 + .13 * np.clip(lumps(P[ki][:, 0], P[ki][:, 1], 6), 0, 1.4); zf_ = np.where(X[:, 2] < 1.15, zf_, .03); P[ki][:, 2] = np.maximum(P[ki][:, 2], zf_)       # the hoops of the bowl are pressed flat on the boards
        p, D = stem(X[on][:, 2], tk); q = qmin(np.broadcast_to([0, 0, 1.], D.shape), D); P[ki, on] = p + qrot(q, X[on] * [1, 1, 0]); Q[ki, on] = qmul(q, q0[on])
    i0 = int(np.searchsorted(TK, TL + .012)); k_ = np.clip((TK[i0:] - TL - .012) / .06, 0, 1)[:, None, None]; nz = ~on        # single parts follow their piece of ring softly: no part flips over inside one frame
    PP = P[i0:].astype(float); QQ = Q[i0:].astype(float); sg = np.sign((QQ[1:] * QQ[:-1]).sum(2)); sg[sg == 0] = 1; QQ[1:] *= np.cumprod(sg, 0)[:, :, None]; Q[i0:] = QQ
    PP[:, nz] = PP[:, nz] * (1 - k_) + gaussian_filter1d(PP[:, nz], 4, axis=0, mode="nearest") * k_; QQ[:, nz] = QQ[:, nz] * (1 - k_) + gaussian_filter1d(QQ[:, nz], 5, axis=0, mode="nearest") * k_; P[i0:] = PP; Q[i0:] = unit(QQ)
    OUT = newdir("metal"); np.savez(OUT / "metal.npz", t=TK, p=P, q=Q, nodes=out.astype(np.float32), rest=N, edges=E_, tier=tier); publish("metal", OUT); print("bound", round(time.time() - t0, 1), "s")


if __name__ == "__main__": main()
