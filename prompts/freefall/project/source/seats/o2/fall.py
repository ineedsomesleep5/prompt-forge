"""O2, first part: hanging, the snap, the fall. Chains of beads in the falling frame, position based, 0.5 ms steps. Writes cache/fall.npz."""
import sys, json, time
import numpy as np
from table import *
rng = np.random.default_rng(11); T_HIT = fc.T_HIT; G = fc.G
TW = [float(fc.phys(f)) for f in (63, 74, 85)]; SH0, SH1 = float(fc.phys(232)), float(fc.phys(261))
def breath(t): return np.sin(np.pi * np.clip((t - SH0) / (SH1 - SH0), 0, 1)) ** 1.5         # the breath of real time, frames 232 to 261: the air rushes in and everything shudders


def tilt_turn(t):
    u = np.clip(t / T_HIT, 0, 1); a = np.radians(2.6) * np.sin(np.pi * u) * u ** .5; b = np.radians(10.) * (u - .06 * (1 - np.exp(-u / .06))); return a, b


AX = unit(np.array([.8, .6, 0.]))
def body(p, t):
    """rest position of anything on the metal -> position in the falling frame (origin = lowest point, no rotation of the frame)"""
    r = np.hypot(p[:, 0], p[:, 1]); q = p.copy()
    if t > 0: q[:, 2] += .011 * (r / 2.1) ** 1.5 * (1 - np.exp(-t / .16) * np.cos(2 * np.pi * 5.5 * t + p[:, 2] * .8)); s = np.exp(-t / .2) * np.sin(2 * np.pi * 4.3 * t) * .004; q[:, 0] += s * (p[:, 2] / 4) ** 2; q[:, 1] -= .7 * s * (p[:, 2] / 4) ** 2
    for i, k in enumerate(TW):
        if t > k:
            s = np.exp(-(t - k) / .035) * np.sin(2 * np.pi * 31 * (t - k)) * (.00025 + .0001 * i) * (.35 + r); q[:, 2] -= s; q[:, 0] += .8 * s; q[:, 1] += .5 * s
    if SH0 < t < SH1: s = breath(t) * (np.sin(2 * np.pi * 15 * (t - SH0) + p[:, 2] * 2.1 + 1.5 * np.arctan2(p[:, 1], p[:, 0])) * .0007 + np.sin(2 * np.pi * 23 * (t - SH0) - p[:, 2] * 3) * .0003) * (.5 + r); q[:, 2] += s; q[:, 0] += .7 * s; q[:, 1] -= .6 * s
    a, b = tilt_turn(t); R = qmul(qaa(AX, a), qaa(np.array([0, 0, 1.]), b)); piv = np.array([0, 0, 2.2 * (1 - np.clip(t / T_HIT, 0, 1) ** 4)])
    return qrot(R, q - piv) + piv, R


def body_file():                     # for O1: world = R @ c + p
    t = np.linspace(0, T_HIT, 400); e = np.eye(3); R, P = [], []
    for k in t:
        a, b = tilt_turn(k); q = qmul(qaa(AX, a), qaa(np.array([0, 0, 1.]), b)); m = np.stack([qrot(q, v) for v in e], 1); piv = np.array([0, 0, 2.2 * (1 - (k / T_HIT) ** 4)]); R.append(m); P.append(piv - m @ piv + [0, 0, 12 - float(fc.drop(k))])
    np.savez(ROOT / "layout/body.npz", t=t, R=np.array(R), p=np.array(P))


def modes(n, lo, hi, seed):          # a smooth, divergence-free gust field as a sum of waves
    g = np.random.default_rng(seed); k = unit(g.normal(size=(n, 3))) * g.uniform(lo, hi, (n, 1)); e = unit(np.cross(k, g.normal(size=(n, 3)))); return k, e, g.uniform(0, 6.28, n), g.uniform(3, 9, n)


MK, ME, MP, MW = modes(9, 2.5, 9., 5)
def gust(x, t): return np.cos(x @ MK.T + MP + MW * t) @ ME * (2 / len(MP)) ** .5


SK_, SE_, SP_, SW_ = modes(8, 1.5, 6., 9); SW_ = np.random.default_rng(3).uniform(38, 66, 8)
def shudder(x, t): return np.cos(x @ SK_.T + SP_ + SW_ * t) @ SE_ * .5


def air(x, t):
    V = G * max(t, 0); r = np.hypot(x[:, 0], x[:, 1]) + 1e-6; z = x[:, 2]
    out = .20 + .30 * np.exp(-((z - 1.0) / .8) ** 2) + .10 * np.clip((z - 2) / 2, 0, 1); w = np.empty_like(x); f = out * V * np.clip(r / .5, 0, 1) / r; w[:, 0] = x[:, 0] * f; w[:, 1] = x[:, 1] * f; w[:, 2] = .8 * V
    return w + gust(x, t) * .16 * V


def main():
    OUT = sync(); T = load(OUT); L = T["loose"]; n = len(L); X0 = T["pos"][L].copy(); st = T["strand"][L]; m = T["mass"][L]; w = 1 / m; h = T["half"][L]
    print("table", T["src"], T["N"], "loose", n, flush=True)
    A = (h[:, 0] * h[:, 1] + h[:, 1] * h[:, 2] + h[:, 0] * h[:, 2]) * 1.07; c = .5 * 1.2 * A / m; c = np.clip(c, 0, .075) * .62
    same = st[1:] == st[:-1]; d0 = np.linalg.norm(np.diff(X0, axis=0), axis=1); first = np.flatnonzero(np.r_[True, ~same]); last = np.flatnonzero(np.r_[~same, True]); ids = st[first]
    up = np.where((last > first)[:, None], X0[first] - X0[np.minimum(first + 1, last)], [[0, 0, .015]]); up = unit(up) * np.minimum(np.linalg.norm(up, axis=1), .03)[:, None] * .5; At = X0[first] + up; dt_ = np.linalg.norm(up, axis=1)
    dn = np.where((last > first)[:, None], X0[last] - X0[np.maximum(last - 1, first)], [[0, 0, -.015]]); dn = unit(dn) * np.minimum(np.linalg.norm(dn, axis=1), .03)[:, None] * .5; Ab = X0[last] + dn; db_ = np.linalg.norm(dn, axis=1)
    B = T["strand_bot"][ids].astype(bool) if "strand_bot" in T else np.zeros(len(ids), bool); Tp = T["strand_top"][ids].astype(bool) if "strand_top" in T else np.ones(len(ids), bool)
    ft, fb = first[Tp], last[B]; At, dt_ = At[Tp], dt_[Tp]; Ab, db_ = Ab[B], db_[B]
    cz = np.load(ROOT / "seats/o1/camera.npz"); fr = cz["frame"]; ok = fr <= 446; CT = fc.phys(fr[ok]); CP = cz["pos"][ok] - np.stack([0 * CT, 0 * CT, 12. - fc.drop(CT)], 1)
    L0 = np.where(same, d0, 1.);
    na, nb = n // 2, (n - 1) // 2; col = [(slice(0, 2 * na, 2), slice(1, 2 * na, 2), slice(0, 2 * na, 2)), (slice(1, 1 + 2 * nb, 2), slice(2, 1 + 2 * nb, 2), slice(1, 1 + 2 * nb, 2))]
    al = same.astype(float); WW = [(w[a] / (w[a] + w[b]), w[b] / (w[a] + w[b])) for a, b, _ in col]
    x = X0.copy(); v = np.zeros_like(x); dt = 5e-4; light = np.clip((.004 / m) ** .3, .45, 1.3)

    def solve(x, L0, at, ab, it=2):
        for _ in range(it):
            e = x[ft] - at; l = np.linalg.norm(e, axis=1); x[ft] = at + e * (np.minimum(l, dt_) / np.maximum(l, 1e-9))[:, None]
            if len(fb): e = x[fb] - ab; l = np.linalg.norm(e, axis=1); x[fb] = ab + e * (np.minimum(l, db_) / np.maximum(l, 1e-9))[:, None]
            for (a, b, k), (wa, wb) in zip(col, WW):
                e = x[b] - x[a]; l = np.sqrt((e * e).sum(1)); r = L0[k]; s = (np.where(l > r, l - r, np.minimum(l - .94 * r, 0)) / np.maximum(l, 1e-9) * al[k])[:, None] * e; x[a] += s * wa[:, None]; x[b] -= s * wb[:, None]

    def smooth(v, k): d = np.diff(v, axis=0) * (k * al)[:, None]; v[:-1] += d; v[1:] -= d

    t0 = time.time(); g = np.array([0, 0, -G])
    for rnd in range(3):             # settle under gravity; rest lengths are chosen so that the stretched strand has O3's lengths
        for i in range(1200):
            v = (v + g * dt) * .985; p = x.copy(); x += v * dt; solve(x, L0, At, Ab); v = (x - p) / dt
        l = np.linalg.norm(np.diff(x, axis=0), axis=1); L0 = np.where(same, L0 * np.clip(d0 / l, .97, 1.02), 1.)
    v[:] = 0; dev = np.linalg.norm(x - X0, axis=1); print("relaxed: moved mean %.4f max %.4f m, stretch %.4f" % (dev.mean(), dev.max(), (l / L0 - 1)[same].mean()), round(time.time() - t0, 1), "s", flush=True)
    XR = x.copy(); tn = lambda x: unit(np.where((np.r_[same, False] & np.r_[False, same])[:, None], np.roll(x, 1, 0) - np.roll(x, -1, 0), np.where(np.r_[False, same][:, None], np.roll(x, 1, 0) - x, x - np.roll(x, -1, 0))))
    single = ~(np.r_[same, False] | np.r_[False, same]); TR = tn(XR); T00 = tn(X0); TR[single] = T00[single] = [0, 0, 1.]
    q = qmul(qmin(T00, TR), T["quat"][L]); Tp_ = TR.copy()
    tk = np.unique(np.round(np.r_[np.arange(-.40, .05, .002), np.arange(.05, T_HIT, .004), T_HIT], 6)); PK = np.empty((len(tk), T["N"], 3), np.float32); QK = np.empty((len(tk), T["N"], 4), np.float32)
    F = T["fixed"]; XF = T["pos"][F]; QF = T["quat"][F]; w1 = rng.normal(0, 1, n); s_ = np.cumsum(w1); kern = np.exp(-.5 * (np.arange(-20, 21) / 7.) ** 2); w1 = np.convolve(w1, kern / np.sqrt((kern ** 2).sum()), "same"); lone = (m > .008); w1 = np.where(lone, rng.normal(0, 1.3, n), w1)
    ph = rng.uniform(0, 6.28, n); t = -.40; steps = 0; ki = 0; tw_old = np.zeros(n)
    LF = None
    for ki, tkey in enumerate(tk):
        while t < tkey - 1e-9:
            hh = min(dt, tkey - t); tm = t + hh; at, _ = body(At, tm); ab, _ = body(Ab, tm) if len(Ab) else (Ab, 0)
            if t < 0: ac = g
            else:
                W = air(x, tm); rel = W - v; ac = c[:, None] * np.sqrt((rel * rel).sum(1))[:, None] * rel
                if SH0 < tm < SH1: ac = ac + shudder(x, tm) * (48 * breath(tm) * light)[:, None]
            v = v + ac * hh
            if t > -.05:
                if steps % 4 == 0 or LF is None:
                    tq = t + np.linspace(0, .30, 13); C = np.stack([np.interp(tq, CT, CP[:, i]) for i in range(3)], 1); RR = .24 * (1 - (np.linspace(0, 1, 13)) ** 2 * .8)
                    best = np.zeros(n); dirn = np.zeros((n, 3)); lo = C.min(0) - .25; hi = C.max(0) + .25; cand = np.flatnonzero(((x > lo) & (x < hi)).all(1))
                    if len(cand):
                        D = x[cand][:, None] - C[None]; dd = np.sqrt((D * D).sum(2)); pen = np.clip(1 - dd / RR, 0, 1); j = pen.argmax(1); pm = pen[np.arange(len(cand)), j]; best[cand] = pm; dirn[cand] = D[np.arange(len(cand)), j] / np.maximum(dd[np.arange(len(cand)), j], 1e-6)[:, None]
                    near = np.flatnonzero(best > 0); LF = (near, dirn[near] * best[near][:, None])
                v[LF[0]] += LF[1] * 45 * hh * np.clip((t + .05) / .1, 0, 1); v[LF[0]] *= 1 - 5 * hh
            p = x.copy(); x = x + v * hh; solve(x, L0, at, ab); v = (x - p) / hh; smooth(v, .03 if t > 0 else .02); v *= 1 - (.6 if t > 0 else 2.) * hh; t = tm; steps += 1
        Tn = tn(x); Tn[single] = Tp_[single]; q = qmul(qmin(Tp_, Tn), q); Tp_ = Tn
        u = max(tkey, 0); tw = w1 * (.02 * np.sin(38 * tkey + ph) * sum(np.exp(-(tkey - k) / .06) * (tkey > k) for k in TW) + np.where(lone, 1.5, .8) * u ** 1.5 / (.12 + u))
        q = unit(qmul(qaa(Tn, tw - tw_old), q)); tw_old = tw
        PK[ki, L] = x; QK[ki, L] = q; xf, R = body(XF, tkey); PK[ki, F] = xf; QK[ki, F] = qmul(np.broadcast_to(R, QF.shape), QF)
        if ki % 100 == 0: print("t %.3f" % tkey, "max speed %.2f  mean lift %.3f max shift %.2f" % (np.linalg.norm(v, axis=1).max(), (x[:, 2] - XR[:, 2]).mean(), np.linalg.norm(x - XR, axis=1).max()), round(time.time() - t0, 1), "s", flush=True)
    np.savez(CACHE / "fall_raw.npz", dir=OUT.name); np.save(CACHE / "raw_p.npy", PK); np.save(CACHE / "raw_q.npy", QK); np.savez(CACHE / "raw.npz", t=tk, XR=XR, L0=L0, x=x, v=v, q=q); finish(T, OUT, tk, PK, QK, XR, L0, x, v, q); print("done", round(time.time() - t0, 1), "s"); body_file(); return
    np.savez(OUT / "fall.npz", t=tk, x=x, v=v, q=q, XR=XR, L0=L0); np.save(OUT / "fall_p.npy", PK); np.save(OUT / "fall_q.npy", QK); publish("fall", OUT); print("done", round(time.time() - t0, 1), "s", PK.nbytes / 1e6, "MB"); body_file()


def finish(T, OUT, tk, PK, QK, XR, L0, x, v, q):       # crystals near the lens, the touch, clear lens, then save
    import guests
    L = T["loose"]; P0 = PK[-1, L].copy(); k0 = int(np.searchsorted(tk, 1e-9)); J = PK[k0] - PK[k0 - 1]; J[np.linalg.norm(J, axis=1) < 6e-4] = 0      # the brass jumped 1 to 2 cm within one step at the snap: now it springs up in .03 s
    for k in range(k0, int(np.searchsorted(tk, .032))): u = np.clip(tk[k] / .03, 0, 1); PK[k] -= J * (1 - u * u * (3 - 2 * u))
    fx = guests.run(T, tk, PK, QK); mv = np.linalg.norm(PK[-1, L] - P0, axis=1) > 1e-4; x, v, q = x.copy(), v.copy(), q.copy(); x[mv] = PK[-1, L[mv]]; v[mv] = (PK[-1, L[mv]] - PK[-3, L[mv]]) / (tk[-1] - tk[-3]); q[mv] = QK[-1, L[mv]]
    ap = H / "approved_081704/fall_081542"; za = np.load(ap / "fall.npz")            # from frame 260 on everything finds its way back into the approved fall, so the approved burst stays the same
    if np.array_equal(za["t"], tk):
        PA, QA = np.load(ap / "fall_p.npy", mmap_mode="r"), np.load(ap / "fall_q.npy", mmap_mode="r")
        for k in np.flatnonzero(tk > .55): u = min((tk[k] - .55) / .50, 1); u = u * u * u * (u * (6 * u - 15) + 10); a = np.asarray(QA[k]); b = QK[k] * np.where((QK[k] * a).sum(1, keepdims=True) < 0, -1, 1); ub = np.full((T["N"], 1), float(u)); w_ = np.clip((tk[k] - .80) / .45, 0, 1); ub[guests.LATE] = w_ * w_ * (3 - 2 * w_); PK[k] = PK[k] * (1 - ub) + np.asarray(PA[k]) * ub; QK[k] = unit(b * (1 - ub) + a * ub)
        guests.clear_lens(T, tk, PK, QK)
        x, v, q = za["x"], za["v"], za["q"]; print("back in the approved fall by t = 1.05")
    e = {"fx_" + k: np.asarray(a) for k, a in (fx or {}).items() if k not in "pq"}; np.savez(OUT / "fall.npz", t=tk, x=x, v=v, q=q, XR=XR, L0=L0, **e); np.save(OUT / "fall_p.npy", PK); np.save(OUT / "fall_q.npy", QK)
    if fx: np.save(OUT / "fx_p.npy", fx["p"]); np.save(OUT / "fx_q.npy", fx["q"])
    publish("fall", OUT)


if __name__ == "__main__":
    if "again" in sys.argv:             # only the last part, on the stored chains
        import shutil
        d0 = cdir("fall"); T = load(d0); z = np.load(CACHE / "raw.npz"); OUT = newdir("fall"); [shutil.copyfile(d0 / a, OUT / a) for a in ("pieces.npz", "kinds.json")]; finish(T, OUT, z["t"], np.load(CACHE / "raw_p.npy"), np.load(CACHE / "raw_q.npy"), z["XR"], z["L0"], z["x"], z["v"], z["q"])
    else: main()
