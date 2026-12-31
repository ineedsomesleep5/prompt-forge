"""O2, second part: the hit, the burst, everything falling and coming to rest. Pieces fly under gravity and air drag, bounce and slide on the boards;
bits of strand stay joined until they tear. Writes cache/burst.npz + burst_p/q.npy (all rows of the table) and cache/shards.npz + shards_p/q.npy."""
import json, sys, time
import numpy as np
from table import *
import metal
T_HIT = fc.T_HIT; V0 = fc.G * T_HIT; G = fc.G; rng = np.random.default_rng(21); TK = metal.TK
wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi


def coherent(n, L, seed):            # noise that changes slowly from bead to bead
    g = np.random.default_rng(seed).normal(size=n + 8 * L); k = np.exp(-.5 * (np.arange(-3 * L, 3 * L + 1) / L) ** 2); return np.convolve(g, k / np.sqrt((k ** 2).sum()), "same")[4 * L:4 * L + n]


# the fingers as they hang at t = 1.90, drawn for the camera on the stage side: azimuth, elevation (deg), reach, share, sideways bend (rad at 4 m), sag. Long low ones to both sides, tall ones behind, short ones towards the lens
FING = np.array([(-16, 9, 1.06, 1.5, -.08, .010), (8, 29, 1.02, 1.3, .10, .032), (32, 47, .90, .9, .14, .055), (74, 30, .72, .5, .12, .03), (106, 50, .78, .5, -.1, .05), (138, 50, 1.02, 1.1, -.14, .055), (158, 34, 1.20, 1.6, -.10, .034), (174, 20, 1.26, 1.5, .10, .020),
                 (191, 6, 1.24, 1.6, .08, .005), (219, 13, .92, .9, .12, .015), (254, 7, .46, .45, 0, .02), (290, 6, .56, .5, -.1, .015), (318, 15, .80, .7, .1, .02)], float)
PLUME = np.array([(-4, 52, .95, 1.1, .30, 0), (60, 74, .95, .7, -.2, 0), (150, 72, 1.10, 1.1, .2, 0), (178, 57, 1.05, 1.2, -.30, 0), (250, 66, .75, .4, .2, 0)], float)
FA = np.radians(FING[:, 0]); PA = np.radians(PLUME[:, 0]); T_PIC = metal.T_PIC; TL = metal.TL      # seconds after the hit for which the picture is drawn


def tidy(P, link, L0):
    """every joined bit of strand keeps its place and its curve in the picture, but gets its real bead spacing back"""
    n = len(P); fid = np.r_[0, np.cumsum(~link)]; k = np.bincount(fid); d = np.linalg.norm(np.diff(P, axis=0), axis=1); arc = np.bincount(fid[:-1], d * link, len(k)); want = np.bincount(fid[:-1], L0 * link, len(k)); ratio = np.clip(want / np.maximum(arc, 1e-6), .15, 4.); ratio[k == 1] = 1
    C = np.stack([np.bincount(fid, P[:, i], len(k)) / k for i in range(3)], 1)[fid]; Q = C + (P - C) * ratio[fid][:, None]; Q[:, 2] = np.maximum(Q[:, 2], .02); return Q


def aim(x, ts, r, az, u, j, jp, pl, Vh, off, big, frag=None, z0=None):
    """velocity that brings a piece onto its finger at the time of the picture (ballistic, drag allowed for by a small extra)"""
    tau = np.maximum(T_PIC - ts, .05); rho = r + Vh * tau; F_ = FING[j]; late = np.clip((u - .3) / .55, 0, 1); el = np.radians(np.minimum(F_[:, 1] + 9 * late, 66)); A = np.radians(F_[:, 0]) + F_[:, 4] * (rho / 4) ** 2; wd = .035 + .040 * np.minimum(rho, 1.7)
    k = np.clip(rho / 1.6, 0, 1); A = az + wrap(A - az) * (.35 + .62 * k); P = np.stack([rho * np.cos(A), rho * np.sin(A), .16 + np.maximum(rho - .25, 0) * np.tan(el) * np.where(el > .9, .8, 1.) - F_[:, 5] * rho ** 2], 1) + off * wd[:, None]
    G_ = PLUME[jp]; l = Vh * 1.12 * tau * G_[:, 2]; Ap = np.radians(G_[:, 0]) + G_[:, 4] * (l / 3); ep = np.radians(G_[:, 1]); P2 = np.stack([l * np.cos(ep) * np.cos(Ap) + .35 * x[:, 0], l * np.cos(ep) * np.sin(Ap) + .35 * x[:, 1], .15 + l * np.sin(ep)], 1) + off * (.04 + .036 * l)[:, None]
    P = np.where(pl[:, None], P2, P); P[:, 2] = np.maximum(P[:, 2], .03)
    if frag is not None: P = tidy(P, *frag)
    x0 = x.copy(); x0[:, 2] = pile_h(r) if z0 is None else z0; v = (P - x0) / tau[:, None] * (1 + .10 * tau / .3)[:, None]; v[:, 2] += .5 * G * tau; sp = np.linalg.norm(v, axis=1); return v * (17.5 * np.tanh(sp / 17.5) / np.maximum(sp, 1e-6) * .06 + .94 * np.minimum(1, 17. / sp))[:, None]


def ball_front(X, HB, C):            # three large pieces of the ball whose way out crosses the picture left and right of the middle
    a = wrap(np.arctan2(X[:, 1], X[:, 0]) - np.arctan2(C[1], C[0])); size = np.sort(HB, 1)[:, 1]; out = []
    for want in (-1.15, 1.05, -.45):
        sc = size / size.max() - 1.1 * abs(wrap(a - want)) - 2. * abs(X[:, 2] - .11); sc[out] = -9; out.append(int(sc.argmax()))
    return np.array(out)


GHOST = np.array([2.85, -3.2])
def steer(p, k, half=None, brass=None):                     # a fixed bend of space round two places, so nothing jumps: distance d becomes (d^4 + r^4)^(1/4)
    import hero as he
    if "poly" not in steer.__dict__: q = np.vstack([he.PP[1:], he._B[::25], he.END]); steer.poly = np.vstack([q, he.END + [.013, -.20]])
    P = p.copy(); hit = np.zeros(len(p), bool); m = np.flatnonzero((abs(p[:, 0] - GHOST[0]) < 1.2) & (abs(p[:, 1] - GHOST[1]) < 1.2) & (p[:, 2] < 2.2))
    if len(m): r0 = np.where(p[m, 2] < .5, .05 + (.21 if brass is None else np.where(brass[m], .54, .21)) * k * np.clip((.5 - p[m, 2]) / .3, 0, 1), .05); d = p[m, :2] - GHOST; l = np.maximum(np.linalg.norm(d, axis=1), 1e-4); P[m, :2] = GHOST + d / l[:, None] * ((l ** 4 + r0 ** 4) ** .25)[:, None]; hit[m] = True
    if k > 0:
        m = np.flatnonzero((p[:, 0] > -.2) & (p[:, 0] < 1.7) & (p[:, 1] < -4.7) & (p[:, 2] < .5))
        if len(m):
            A, B = steer.poly[:-1], steer.poly[1:]; best = np.full(len(m), 9.); dr = np.zeros((len(m), 2))
            for a, b in zip(A, B - A):
                w = P[m, :2] - a; s = np.clip(w @ b / max(b @ b, 1e-12), 0, 1); d = w - s[:, None] * b; l = np.linalg.norm(d, axis=1); q = l < best; best[q] = l[q]; dr[q] = d[q]
            r0 = (.155 if half is None else np.where(half[m] > .008, .275 + half[m], .155)) * k * np.clip((.5 - P[m, 2]) / .25, 0, 1); l = np.maximum(best, 1e-4); P[m, :2] += dr / l[:, None] * ((l ** 4 + r0 ** 4) ** .25 - l)[:, None]; hit[m] = True
    m = np.flatnonzero(hit); return m, P[m]


def lens_targets():                  # O3's list, kept until O1's camera file changes
    import hashlib; p = ROOT / "seats/o1/camera.npz"; h = hashlib.md5(p.read_bytes() + repr(T_PIC).encode()).hexdigest()[:10]; c = CACHE / ("lens_%s.json" % h)
    if not c.exists():
        sys.path.insert(0, str(ROOT / "seats/o3")); from burst_lens import targets
        c.write_text(json.dumps([dict(cls=g["cls"], kinds=list(g["kinds"]), pos=[float(a) for a in g["pos"]], quat=[float(a) for a in g["quat"]]) for g in targets(reach=None)]))
    return json.loads(c.read_text())


def pile_h(r): return .04 + .30 * np.exp(-(r / .8) ** 2)


def main(quick=False):
    t0 = time.time(); T = load(); kind_ = "burstq" if quick else "burst"; OUT = newdir(kind_); f = np.load(cdir("fall") / "fall.npz"); L = T["loose"]; F = T["fixed"]; n = len(L); st = T["strand"][L]; same = st[1:] == st[:-1]; N = T["N"]
    M = np.load(cdir("metal") / "metal.npz"); MP, MQ = M["p"], M["q"]; ids, sid = np.unique(st, return_inverse=True); ns = len(ids); ln = np.bincount(sid); fi = np.r_[0, np.cumsum(ln)[:-1]]; pos_in = (np.arange(n) - fi[sid]) / np.maximum(ln[sid] - 1, 1)
    x = f["x"].copy(); v = f["v"].copy(); v[:, 2] -= V0; q = f["q"].copy(); mass, half = T["mass"], T["half"]; name = T["name"]
    # ------------------------------------------------------------- when and how every loose piece is thrown
    r = np.hypot(x[:, 0], x[:, 1]); az = np.arctan2(x[:, 1], x[:, 0]); z = x[:, 2]; zp = pile_h(r) * rng.uniform(.6, 1.3, n); ts = np.maximum(z - zp, .01) / V0; u = np.clip(ts / .28, 0, 1)
    sr = np.full(ns, 0.); np.maximum.at(sr, sid, r); smz = np.full(ns, 9.); np.minimum.at(smz, sid, z); isbowl = (sr[sid] > 1.2) & (smz[sid] < .6) & (ln[sid] > 20); inner = (r < 1.05) & (u < .28) & (np.random.default_rng(31).random(ns)[sid] < .36)
    ge = np.random.default_rng(41); early = (smz[sid] > .9) & (r < 1.9) & (ge.random(ns)[sid] < .80) & ~inner; ts = np.where(early, np.minimum(ts, .040 + .085 * ge.random(ns)[sid] + .012 * pos_in + .012 * np.clip(z - 1.5, 0, 2)), ts); u = np.clip(ts / .28, 0, 1); z0 = np.where(early, np.maximum(z - V0 * ts, pile_h(r)), pile_h(r))      # what hangs on the upper rings is torn off sideways when they stop, not left hanging in rows
    s1, s2, s3 = (rng.normal(size=ns)[sid] for _ in range(3)); c1, c2, c3 = coherent(n, 34, 1), coherent(n, 34, 2), coherent(n, 30, 3); big = np.clip(np.log10(mass[L] / .0019), 0, 2)
    lng = ln[sid] > 20; sa = np.arctan2(np.bincount(sid, x[:, 1]), np.bincount(sid, x[:, 0]))[sid]; D = abs(wrap(sa[:, None] + .07 * s1[:, None] - FA)) / FING[:, 3]; j = D.argmin(1); Dp = abs(wrap(sa[:, None] + .4 * s1[:, None] - PA)); jp = Dp.argmin(1); u1 = rng.random(ns)[sid]
    fac = np.where(lng, .42 + .58 * u1 ** 1.2, .24 + .84 * u1 ** 1.35); spear = np.char.startswith(name[L].astype(str), 'spear') & (ge.random(n) < .55); fac = np.where(spear, .78 + .30 * ge.random(n), fac); big = np.where(spear, 0, big)      # long pieces lead at the tips                       # short strands fill the finger from root to tip, long ones lie along it
    Vh = (12.6 * (1 - u) ** .7 + 2.4) * (1 - .12 * np.clip((r - .9) / 1.2, 0, 1)) * np.where(inner, 1., FING[j, 2]) * fac * (1 + .03 * c3) * (1 - .10 * big); Vh = np.where(inner, Vh * (.95 + .30 * u1), Vh)
    tail = np.where(rng.random(ns) < .04, 2.2, .72)[sid][:, None]; off = (np.stack([rng.normal(size=ns)[sid], rng.normal(size=ns)[sid], .8 * rng.normal(size=ns)[sid]], 1) + .35 * np.stack([c1, c2, c3], 1)) * tail; zone = lng & (coherent(n, 16, 8) > 1.45); solo = rng.random(n) < np.where(lng, np.where(zone, .45, .002), .02); off = np.where(solo[:, None], rng.normal(0, 2.2, (n, 3)), off); Vh = np.where(solo, Vh * rng.uniform(.6, 1.12, n), Vh)
    GLASS = {d["name"] for d in T["kinds"] if str(d["material"]).startswith(("crystal", "lamp_glass"))}
    pb = dict(oct14=.0, oct20=.03, ball20=.12, drop_s=.25, drop_m=.18, drop_l=.18, spear90=.40, spear115=.40, spear140=.35, bobeche=.62, rosette=.5, rosette_s=.4, spire=.4, spire_s=.35, finial=1., bulb=1., bulbcap=0, filament=0, sleeve=.0)
    nmL = name[L]; hero = int(np.flatnonzero(nmL == "hero_drop")[0]); brk = rng.random(n) < np.array([pb.get(k, .3 if k in GLASS else 0) for k in T["names"]])[T["kind"][L]]; brk = np.where(lng, rng.random(n) < np.where(zone, .22, .006), brk); brk[hero] = False
    cut = rng.random(n - 1) < np.where(lng[1:], np.where(rng.random(ns)[sid[1:]] < .4, .03, .075), .10); alive = same & ~cut & (np.linalg.norm(np.diff(x, axis=0), axis=1) < 1.5 * f["L0"]) & ~brk[1:] & ~brk[:-1] & ~solo[1:] & ~solo[:-1]; L0 = np.minimum(f["L0"], np.linalg.norm(np.diff(x, axis=0), axis=1) * 1.02)
    vs = aim(x, ts, r, az, u, j, jp, inner, Vh, off, big, (alive, L0), z0); ts = ts + T_HIT
    if 'dbg' in sys.argv: np.savez(CACHE / 'dbg.npz', x=x, ts=ts, vs=vs, r=r, lng=lng, sid=sid, j=j, inner=inner, solo=solo, u=u); return  # DBG
    cull = np.zeros(n, bool); bead_ = np.isin(nmL, ("oct14", "oct20")); fr_ = np.r_[0, np.cumsum(~alive)]; fk = np.bincount(fr_); u2 = rng.random(len(fk))
    cull = bead_ & (u2[fr_] < np.where(fk[fr_] < 4, .72, np.where(inner, .66, .30)))                       # whole bits of strand, short bits first
    # big whole pieces that hang near the lens in the frozen picture
    cz_ = np.load(ROOT / "seats/o1/camera.npz"); block = 0; LH = {d['name']: max(np.ravel(d.get('half', d.get('half_size', d.get('half_size_m', .05))))) for d in T['kinds']}; LT = lens_targets(); okb = np.isin(nmL, ("drop_l", "drop_m", "drop_k", "ball50", "ball34", "spear200", "spear140", "spear115", "spear90")) & ~brk & (ts - T_HIT < .12) & (np.arange(n) != hero); used, tq_ = [], np.zeros((n, 4)); isT = np.zeros(n, bool); mis = 0
    for g_ in LT:                                                                                          # O3's list: place, kind and attitude of every big whole piece the lens passes
        P_ = np.asarray(g_["pos"], float); az_ = np.arctan2(P_[1], P_[0]); i_ = -1; bad = 0
        for ci in range(int(np.searchsorted(cz_["frame"], 536)), int(np.searchsorted(cz_["frame"], 610)), 4):      # nothing huge may slide across the middle of the picture
            c3 = (P_ - cz_["pos"][ci]) @ cz_["rot"][ci]; z3 = -c3[2]; hx = 18 / cz_["lens"][ci]; H3 = LH.get(g_['kinds'][0], .05); bad |= .02 < z3 < .62 and abs(c3[0]) - H3 < .55 * hx * z3 and abs(c3[1]) - H3 < .6 * hx * .5625 * z3
        if bad: block += 1; continue
        for k_ in g_["kinds"]:
            c_ = np.flatnonzero(okb & (nmL == k_)); 
            if not len(c_): continue
            d_ = np.linalg.norm(P_ - np.stack([x[c_, 0], x[c_, 1], pile_h(r[c_])], 1), axis=1) / np.maximum(T_PIC + T_HIT - ts[c_], .05); c_ = c_[d_ < 16.5]; d_ = d_[d_ < 16.5]
            if len(c_): i_ = int(c_[np.argmin(abs(wrap(az[c_] - az_)) + .06 * d_)]); break
        if i_ < 0: mis += 1; continue
        x0_ = np.r_[x[i_, :2], max(pile_h(r[i_]), .02)]; tau_ = T_PIC + T_HIT - ts[i_]; H_ = half[L[i_]]; cd_ = .8 * min(.6 * (H_[0] * H_[1] + H_[1] * H_[2] + H_[0] * H_[2]) * 1.07 / mass[L[i_]], .28); aim_ = P_.copy()
        for _ in range(5):                                                                                 # shoot, look where it comes out with air drag, correct
            v_ = (aim_ - x0_) / tau_; v_[2] += .5 * G * tau_; w_ = v_.copy(); y_ = x0_.copy(); m_ = int(tau_ / 1e-3); h_ = tau_ / m_
            for _k in range(m_): w_ /= 1 + cd_ * np.sqrt(w_ @ w_) * h_; w_[2] -= G * h_; y_ += w_ * h_
            aim_ += P_ - y_
        used.append(i_); vs[i_] = v_; isT[i_] = True; tq_[i_] = g_["quat"]; okb[i_] = False; alive[max(i_ - 1, 0)] = False; alive[min(i_, n - 2)] = False
    cull[isT] = False; print("not placed", mis, "in the way", block, "fastest", np.linalg.norm(vs[used], axis=1).max().round(1))
    print("big ones near the lens:", len(used), "| ground to powder:", int(cull.sum()))
    # ------------------------------------------------------------- what breaks
    FLm = np.isin(name[F], list(GLASS) + ["filament"]) | (np.isin(name[F], ("sleeve", "socket", "lampcup")) & (rng.random(len(F)) < .16)); fl = np.flatnonzero(FLm); FL = F[fl]
    X1 = np.load(cdir("fall") / "fall_p.npy", mmap_mode="r")[-1][FL].astype(float); rf = np.hypot(X1[:, 0], X1[:, 1]); af = np.arctan2(X1[:, 1], X1[:, 0]); tf = np.maximum(X1[:, 2] - rng.uniform(.15, .45, len(FL)), .004) / V0; bulb = np.isin(name[FL], ("bulb", "filament")); lam = T["lamp"][FL]; nlamp = max(int(T["lamp"].max()) + 1, 60)
    tier = np.clip(np.searchsorted([1.8, 2.7, 3.5], X1[:, 2]), 0, 3); lamp_t = np.array([(a0 + (b0 - a0) * w) for a0, b0, w in zip(np.array([.012, .07, .125, .165])[np.minimum(np.searchsorted([24, 40, 52], np.arange(nlamp) % 60, side="right"), 3)], np.array([.09, .14, .180, .200])[np.minimum(np.searchsorted([24, 40, 52], np.arange(nlamp) % 60, side="right"), 3)], rng.random(nlamp) ** .8)]); lamp_t[60:] = rng.uniform(.004, .010, nlamp - 60) if nlamp > 60 else []
    late_l = np.random.default_rng(9).choice(np.arange(18, 60), 9, replace=False); shell = np.full(nlamp, -1.); shell[late_l] = np.linspace(T_PIC - .024, T_PIC + .006, 9); tf = np.where(bulb, np.maximum(lamp_t[lam] + .002, tf * .75), tf); m_ = bulb & np.isin(lam, late_l); tf[m_] = shell[lam[m_]]; tf[name[FL] == "finial"] = .0004; uf = np.clip(tf / .28, 0, 1); Df = abs(wrap(af[:, None] - FA)).argmin(1); a = af + .7 * wrap(FA[Df] - af) + rng.normal(0, .1, len(FL)); a = np.where(rf < .2, rng.uniform(0, 6.28, len(FL)), a); e = np.radians(FING[Df, 1]) + rng.normal(.1, .15, len(FL)) + .3 * uf; V = (10.5 * (1 - uf) ** .7 + 2.5) * (1 - .3 * np.clip(rf - .9, 0, 1)) * rng.uniform(.6, 1.05, len(FL)); e = np.clip(e, .05, 1.45)
    vf = np.stack([np.cos(a) * np.cos(e) * V, np.sin(a) * np.cos(e) * V, np.sin(e) * V], 1); tf = tf + T_HIT; fin = name[FL] == "finial"; vf[fin] = [0, 0, -4.]; bf = rng.random(len(FL)) < np.array([pb.get(k, .4 if k in GLASS else 0) for k in name[FL]])
    # ------------------------------------------------------------- shards
    SJ = json.loads((H / "shards.json").read_text()); by = {}
    for i, d in enumerate(SJ): by.setdefault(d["src"], []).append(i)
    so = np.array([d["off"] for d in SJ]); sh = np.array([d["half"] for d in SJ]); sv = np.array([d["vol"] for d in SJ]); par, kid, isf = [], [], []
    for rows, fr, br in ((L, 0, brk), (FL, 1, bf)):
        for k in by:
            m = np.flatnonzero((name[rows] == k) & br)
            if len(m): c = by[k]; par.append(np.repeat(m, len(c))); kid.append(np.tile(c, len(m))); isf.append(np.full(len(m) * len(c), fr))
    par, kid, isf = map(np.concatenate, (par, kid, isf)); nS = len(par); prow = np.where(isf == 1, FL[np.minimum(par, len(FL) - 1)], L[par]); ps = T["scale"][prow]; bulbS = name[prow] == "bulb"
    toff = np.full(N, 1e9); toff[L[brk]] = ts[brk]; toff[FL[bf]] = tf[bf]
    son = np.where(isf == 1, tf[np.minimum(par, len(FL) - 1)], ts[par]); sV = np.where((isf == 1)[:, None], vf[np.minimum(par, len(FL) - 1)], vs[par]); so_, sh_ = so[kid] * ps[:, None], sh[kid] * ps[:, None]; sm = np.where(bulbS, .10, 1.) * sv[kid] * ps ** 3 * 3000.
    size = np.sort(sh_, 1)[:, 1]; quick_ = np.clip((.006 / np.maximum(size, .0012)) ** .35, .75, 1.5); out = unit(so_ + rng.normal(0, .002, so_.shape)); finS = name[prow] == "finial"
    # loose splinters, glass grains, wood
    nsp, ngr, nwo = 3600, 3000, 700; kS, kG, kW = by["splinter"], by["grain"], by["wood"]; src = rng.integers(0, n, nsp + ngr); pm = rng.random(n) < 1; w = np.clip(mass[L], .0015, .05) ** .5 * (1.4 - u); src = rng.choice(n, nsp + ngr, p=(w * np.where(inner, .35, 1)) / (w * np.where(inner, .35, 1)).sum()); low = rng.random(nsp + ngr) < .30; stray = rng.random(nsp + ngr) < .07
    pvv = vs[src] * np.where(low, rng.uniform(.8, 1.45, len(src)), rng.uniform(.55, 1.22, len(src)))[:, None] + rng.normal(0, 1, (len(src), 3)) * np.where(stray, 2.2, .28)[:, None]; pvv[:, 2] = np.where(low, abs(rng.normal(.02, .06, len(src))) * np.linalg.norm(pvv, axis=1) + .12, pvv[:, 2])
    px = np.stack([x[src, 0], x[src, 1], pile_h(r[src]) * rng.uniform(.2, 1.3, len(src))], 1) + rng.normal(0, .015, (len(src), 3)); pv = pvv; pt = ts[src] + rng.uniform(0, .004, len(src)); pk = np.r_[rng.choice(kS, nsp), rng.choice(kG, ngr)]; pscale = np.r_[np.exp(rng.normal(-.1, .5, nsp)), np.exp(rng.normal(0, .4, ngr))]
    wa_ = rng.uniform(0, 6.28, nwo); wr = np.where(rng.random(nwo) < .6, .10, 1.0) * rng.uniform(.3, 2.0, nwo); we = np.radians(rng.uniform(25, 82, nwo)); wv = rng.uniform(1.5, 9.5, nwo); wx = np.stack([wr * np.cos(wa_), wr * np.sin(wa_), 0 * wa_ + .01], 1); wvv = np.stack([np.cos(wa_) * np.cos(we) * wv, np.sin(wa_) * np.cos(we) * wv, np.sin(we) * wv], 1); wt = T_HIT + np.where(wr < .25, rng.uniform(.012, .05, nwo), rng.uniform(.06, .22, nwo)); wk = rng.choice(kW, nwo); ws = np.exp(rng.normal(-.5, .5, nwo))
    # ------------------------------------------------------------- one big set of flying bodies: loose | freed from the metal | shards | splinters, grains, wood
    nf = len(FL); a0, a1_, a2_, a3 = n, n + nf, n + nf + nS, n + nf + nS + nsp + ngr + nwo; Mx = a3; X = np.zeros((Mx, 3)); Vv = np.zeros((Mx, 3)); Q = np.tile([1., 0, 0, 0], (Mx, 1)); X[:n] = x; Vv[:n] = v; Q[:n] = q
    ton = np.r_[ts, tf, son, pt, wt]; Vs = np.vstack([vs, vf, np.zeros((nS, 3)), pv, wvv]); X[a2_:] = np.vstack([px, wx]); HB = np.vstack([half[L], half[FL], sh_, sh[pk] * pscale[:, None], sh[wk] * ws[:, None]]); mm = np.r_[mass[L], mass[FL], sm, sv[pk] * pscale ** 3 * 2900, sv[wk] * ws ** 3 * 600]
    ar = (HB[:, 0] * HB[:, 1] + HB[:, 1] * HB[:, 2] + HB[:, 0] * HB[:, 2]) * 1.07; cd = np.clip(.6 * ar / np.maximum(mm, 1e-8), 0, .28); cd[:n] *= .8; thin = HB.argmin(1); hz = HB.min(1); ball_ = HB.min(1) / HB.max(1) > .7
    om = rng.normal(0, 1, (Mx, 3)) * np.clip(.035 / np.maximum(HB.max(1), .002), 2.5, 16)[:, None]; om[:n] *= .6; om0 = om.copy(); longa = HB.argmax(1); isl = HB.max(1) > 1.35 * np.sort(HB, 1)[:, 1]; ebounce = rng.uniform(.22, .5, Mx); prank = rng.random(Mx) ** 1.5; mu = np.where(ball_, .15, .50) * rng.uniform(.75, 1.3, Mx)
    wI = 1 / mass[L]; na, nb = n // 2, (n - 1) // 2; col = [(slice(0, 2 * na, 2), slice(1, 2 * na, 2), slice(0, 2 * na, 2)), (slice(1, 1 + 2 * nb, 2), slice(2, 1 + 2 * nb, 2), slice(1, 1 + 2 * nb, 2))]; WW = [(wI[p] / (wI[p] + wI[p2]), wI[p2] / (wI[p] + wI[p2])) for p, p2, _ in col]
    notT = np.ones(Mx, bool); notT[:n] = ~isT; burstball = False; g5 = np.random.default_rng(55); ftr = np.full(a2_ - a1_, 9.); frontp = np.zeros(0, int); act = np.zeros(Mx, bool); act[:n] = True; launched = np.zeros(Mx, bool); rest = np.zeros(Mx, bool); mt = M["t"]; cz = np.load(ROOT / "seats/o1/camera.npz"); cfr, cpos = cz["frame"], cz["pos"]; tcam = fc.phys(cfr); keep = np.ones(Mx, bool)
    kp = len(TK) if not quick else int(np.searchsorted(TK, TL + .004)); PB = np.lib.format.open_memmap(OUT / "burst_p.npy", "w+", np.float32, (kp, N, 3)); QB = np.lib.format.open_memmap(OUT / "burst_q.npy", "w+", np.float32, (kp, N, 4)); nx = Mx - a1_; PS = np.lib.format.open_memmap(OUT / "shards_p.npy", "w+", np.float32, (kp, nx, 3)); QS = np.lib.format.open_memmap(OUT / "shards_q.npy", "w+", np.int16, (kp, nx, 4))
    axT = np.eye(3); t = T_HIT; Tprev = None; tn_of = lambda: unit(np.where(np.r_[alive, False][:, None], X[:n] - np.roll(X[:n], -1, 0), np.roll(X[:n], 1, 0) - X[:n])); Tn0 = tn_of(); events = []; nrm = np.zeros((Mx, 1)); steps = 0; tprev = t
    print("bodies", Mx, "loose", n, "freed", nf, "shards", nS, round(time.time() - t0, 1), "s", flush=True)

    def on_metal(t):
        i = int(np.clip(np.searchsorted(mt, t, side="right") - 1, 0, len(mt) - 2)); u = (t - mt[i]) / (mt[i + 1] - mt[i]); p = MP[i][fl] * (1 - u) + MP[i + 1][fl] * u; vv = (MP[i + 1][fl] - MP[i][fl]) / (mt[i + 1] - mt[i]); return p, vv, MQ[i][fl]
    for ki in range(kp):
        tk = TK[ki]
        while t < tk - 1e-9:
            dt = min(5e-4 if t < TL + .01 else 1.6e-3, tk - t); t += dt; steps += 1; new = (~launched) & (ton <= t)
            if new.any():
                i = np.flatnonzero(new); c = i[i < n]; Vv[c] = Vs[c]; X[c, 2] = np.maximum(X[c, 2], .02)
                c = i[(i >= n) & (i < a1_)]
                if len(c): p, vv, qq = on_metal(t); X[c] = p[c - n]; Vv[c] = Vs[c] + vv[c - n] * .15; Q[c] = qq[c - n]; X[c, 2] = np.maximum(X[c, 2], .02)
                c = i[(i >= a1_) & (i < a2_)]
                if len(c):
                    k = c - a1_; pr = np.where(isf[k] == 1, a0 + par[k], par[k]); Q[c] = Q[pr]; o = qrot(Q[c], so_[k]); X[c] = X[pr] + o; X[c, 2] = np.maximum(X[c, 2], .004); sp = np.where(finS[k], rng.uniform(3, 11, len(c)), np.where(bulbS[k], rng.uniform(2.2, 4.0, len(c)), rng.uniform(.15, 1.0, len(c)) ** 1.5 * 1.15)) * quick_[k]
                    Vv[c] = sV[k] * (np.where(finS[k], 0, 1) * rng.uniform(.80, 1.05, len(c)) * quick_[k] ** .35)[:, None] + qrot(Q[c], out[k]) * sp[:, None] + rng.normal(0, .22, (len(c), 3)); c = c[finS[k]]
                    rng.normal(0, .5, (len(c), 2)); rng.normal(0, .3, len(c))          # (keeps the random numbers of the approved burst 081704 in step)
                    if len(c): rl = X[c]; d_ = unit(rl[:, :2] + g5.normal(0, .01, (len(c), 2))); Vv[c, 2] = -V0 * g5.uniform(.86, 1., len(c)); Vv[c, :2] = d_ * (g5.uniform(.2, 2.6, len(c)) * np.clip(np.linalg.norm(rl[:, :2], axis=1) / .06, .2, 1))[:, None]; om[c] = g5.normal(0, 9, (len(c), 3)); ftr[c - a1_] = np.clip((X[c, 2] - .5 * HB[c].min(1)) / V0 * g5.uniform(.45, 1., len(c)), .0012, .016) + .0004; big3 = ball_front(X[c], HB[c], cpos[int(np.searchsorted(cfr, 449))]); ftr[c[big3] - a1_] = np.linspace(.0011, .0021, len(big3)); frontp = c[big3]
                c = i[i >= a2_]; Vv[c] = Vs[c]; launched[new] = True; act[new] = True
                c = i[isl[i]]
                g_ = i[i < n]; g_ = g_[isT[g_]]
                if len(g_): qd = qmul(tq_[g_], Q[g_] * [1, -1, -1, -1]); qd *= np.where(qd[:, :1] < 0, -1, 1); om[g_] = unit(qd[:, 1:]) * (2 * np.arccos(np.clip(qd[:, 0], -1, 1)) / np.maximum(T_PIC + T_HIT - t, .03))[:, None]
                c = c[~np.r_[isT, np.zeros(Mx - n, bool)][c]]
                if len(c) and t < T_HIT + T_PIC - .012:
                    va = Vv[c].copy(); tq = np.maximum(T_PIC + T_HIT - t, .03); va[:, 2] -= G * tq; ax = qrot(Q[c], np.eye(3)[longa[c]]); vd = unit(va); vd *= np.where((ax * vd).sum(1, keepdims=True) < 0, -1, 1); vd = unit(vd + rng.normal(0, .16, (len(c), 3))); qd = qmin(ax, vd); an = 2 * np.arccos(np.clip(qd[:, 0], -1, 1)); om[c] = unit(qd[:, 1:]) * np.minimum(an / tq, 45)[:, None] + vd * rng.normal(0, 3.5, (len(c), 1))
            if not burstball and t > T_HIT + .0062: burstball = True; nf_ = int(finS.sum()); rng.normal(0, .012, (nf_, 2)); rng.uniform(5, 16.5, nf_); rng.random(nf_); rng.uniform(.03, .35, nf_); rng.uniform(.5, 1.2, nf_)
            if t < T_HIT + .02:           # glass does not flatten: every piece of the ball drives down stiff until it meets the boards, then jumps out sideways, one after the other; three big ones on the lens side go first
                c = a1_ + np.flatnonzero(finS & launched[a1_:a2_] & (ftr < t - T_HIT))
                if len(c):
                    ftr[c - a1_] = 9.; d_ = unit(X[c, :2] + g5.normal(0, .016, (len(c), 2))); s_z = quick_[c - a1_]; vr = g5.uniform(5, 16.5, len(c)) * np.clip(s_z, .7, 1.3); el_ = np.where(g5.random(len(c)) < .75, g5.uniform(.03, .35, len(c)), g5.uniform(.5, 1.2, len(c))); fr3 = np.isin(c, frontp); vr = np.where(fr3, g5.uniform(14.5, 18, len(c)), vr); el_ = np.where(fr3, g5.uniform(-.1, .22, len(c)), el_)
                    Vv[c, :2] = d_ * (vr * np.cos(el_))[:, None]; Vv[c, 2] = vr * np.sin(el_); om[c] = g5.normal(0, 1, (len(c), 3)) * np.clip(.8 / np.maximum(HB[c].max(1), .01), 12, 60)[:, None]
            # air drag (exact for the speed at hand), gravity
            sp = np.sqrt((Vv * Vv).sum(1)); Vv /= (1 + cd * sp * dt)[:, None]; Vv[act, 2] -= G * dt
            if TL - .004 < t < TL + .05: Vv *= np.exp(-dt * 17)                 # time lets go: the burst has spent itself, from here it is mostly falling
            if t < TL and steps % 2 == 0:       # leave the lens its lane: the air it needs, no more
                fnow = np.interp(t, tcam, cfr); C = np.stack([np.interp(fnow + np.arange(0, 100, 4), cfr, cpos[:, i]) for i in range(3)], 1); C = C[: int(np.searchsorted(fnow + np.arange(0, 100, 4), 622)) + 1]; lo, hi = C.min(0) - .56, C.max(0) + .56; cand = np.flatnonzero(((X > lo) & (X < hi)).all(1) & act & notT)
                if len(cand):
                    A, B = C[:-1], C[1:]; AB = B - A; best = np.full(len(cand), 9.); dr = np.zeros((len(cand), 3))
                    for a_, b_ in zip(A, AB):
                        w_ = X[cand] - a_; s = np.clip(w_ @ b_ / max(b_ @ b_, 1e-9), 0, 1); d = w_ - s[:, None] * b_; l = np.sqrt((d * d).sum(1)); m = l < best; best[m] = l[m]; dr[m] = d[m] / np.maximum(l[m], 1e-6)[:, None]
                    Rl = .55 if fnow > 0 else .35; m = best < Rl; Vv[cand[m]] += dr[m] * ((1 - best[m] / Rl) * 900 * dt * 2)[:, None]
            Vv[~act] = 0; X = X + Vv * dt
            if t < 3.6:
                lac = alive & (launched[:n - 1] == launched[1:n]) & act[:n - 1] & act[1:n]
                for (a_, b_, k), (wa, wb) in zip(col, WW):        # a joined pair may not fly apart: takes the opening speed away (never adds any) and closes the gap gently
                    al = lac[k]; e_ = X[:n][b_] - X[:n][a_]; l = np.sqrt((e_ * e_).sum(1)); nn = e_ / np.maximum(l, 1e-9)[:, None]; ex = np.where(l > 1.04 * L0[k], l - 1.04 * L0[k], np.minimum(l - .75 * L0[k], 0)) * al
                    vr = ((Vv[:n][b_] - Vv[:n][a_]) * nn).sum(1); dv = np.where(ex > 0, np.maximum(vr, 0), np.where(ex < 0, np.minimum(vr, 0), 0)); s = (dv * dt + np.clip(ex * .25, -2 * dt, 2 * dt))[:, None] * nn; dv = dv[:, None] * nn
                    X[:n][a_] += s * wa[:, None]; X[:n][b_] -= s * wb[:, None]; Vv[:n][a_] += dv * wa[:, None]; Vv[:n][b_] -= dv * wb[:, None]
                l = np.sqrt(((X[1:n] - X[:n - 1]) ** 2).sum(1)); alive &= (l < 1.8 * L0 + .01) | ~lac
            # boards
            hgt = hz * min(1, .15 + (t - T_HIT) / .03) + .24 * min(max(t - 1.72, 0) / .6, 1) * np.exp(-(X[:, 0] ** 2 + X[:, 1] ** 2) / 1.1) * prank; c = np.flatnonzero((X[:, 2] < hgt) & act & launched)
            if len(c):
                vz = Vv[c, 2]; hit = vz < -.25; X[c, 2] = np.where(hit, np.maximum(X[c, 2], hgt[c]), hgt[c] - (hgt[c] - X[c, 2]) * np.exp(-dt / .02)); h_ = c[hit]
                if len(h_):
                    vn = -Vv[h_, 2]; th = np.linalg.norm(Vv[h_, :2], axis=1); Vv[h_, 2] = vn * ebounce[h_] * np.where(vn < 1., vn, 1.); Vv[h_, :2] *= (1 - np.minimum(mu[h_] * 1.3 * vn / np.maximum(th, .05), .45))[:, None]; Vv[h_, :2] += rng.normal(0, .12, (len(h_), 2)) * vn[:, None]; om[h_] = om[h_] * .45 + rng.normal(0, 1, (len(h_), 3)) * np.minimum(vn * .35 / np.maximum(HB[h_].max(1), .004), 32)[:, None] * .5
                    if t > TL + .01: m = (vn > .6) & (mm[h_] > .004); events += [(t, float(X[i, 0]), float(w * mm[i])) for i, w in zip(h_[m], vn[m])]
                s_ = c[~hit]; th = np.linalg.norm(Vv[s_, :2], axis=1); Vv[s_, :2] *= np.maximum(1 - mu[s_] * G * dt / np.maximum(th, 1e-6), 0)[:, None]; Vv[s_, 2] = np.maximum(Vv[s_, 2], 0); om[s_] *= max(1 - 14 * dt, 0)
        # orientation, once per key
        h_ = tk - tprev; tprev = tk
        if h_ > 0:
            ang = om * h_; free = act.copy(); lk = np.r_[alive, False] | np.r_[False, alive]; free[:n] &= ~lk; i = np.flatnonzero(free & launched); Q[i] = qmul(qvec(ang[i]), Q[i])
            Tn = tn_of(); i = np.flatnonzero(lk); Q[i] = qmul(qmin(Tn0[i], Tn[i]), Q[i]); Tn0 = Tn
            c = np.flatnonzero((X[:, 2] < hz * 1.6 + .02 + .24 * prank * np.exp(-(X[:, 0] ** 2 + X[:, 1] ** 2) / 1.1)) & launched & (abs(Vv[:, 2]) < .5) & (np.linalg.norm(Vv, axis=1) < 1.6) & ~ball_)
            if len(c) and tk > TL + .01: ax = qrot(Q[c], axT[thin[c]]); tg = np.where(ax[:, 2:] < 0, [[0, 0, -1.]], [[0, 0, 1.]]); full = qmin(ax, tg); k_ = 1 - np.exp(-h_ / .035); w = np.r_[1., 0, 0, 0] * (1 - k_) + full * k_; Q[c] = qmul(unit(w), Q[c])
            Q = unit(Q)
        p_, vv, qq = on_metal(tk); PB[ki, F] = M["p"][ki]; QB[ki, F] = M["q"][ki]; on = ~launched[a0:a1_]; X[a0:a1_][on] = p_[on]; Q[a0:a1_][on] = qq[on]; PB[ki, L] = X[:n]; QB[ki, L] = Q[:n]; PB[ki, FL] = X[a0:a1_]; QB[ki, FL] = Q[a0:a1_]
        ns_ = ~launched[a1_:a2_]
        if ns_.any(): k = np.flatnonzero(ns_); pr = np.where(isf[k] == 1, a0 + par[k], par[k]); Q[a1_ + k] = Q[pr]; X[a1_ + k] = X[pr] + qrot(Q[pr], so_[k])
        PS[ki] = X[a1_:]; QS[ki] = np.round(Q[a1_:] * 32767).astype(np.int16)
        if ki % 80 == 0: print("t %.3f" % tk, "moving", int((np.linalg.norm(Vv[act], axis=1) > .05).sum()), "links", int(alive.sum()), round(time.time() - t0, 1), "s", flush=True)
    import hero as hero_
    for ki in range(kp):                                     # the way of the last crystal and the ghost light stay clear: everything near them passes and lies a little further out
        k_ = np.clip((TK[ki] - TL) / .3, 0, 1); k_ = k_ * k_ * (3 - 2 * k_)
        for A_, h_, b_ in ((PB, half.max(1), T["strand"] < 0), (PS, HB[a1_:].max(1), None)): p_ = np.array(A_[ki], float); m, w_ = steer(p_, k_, h_, b_); A_[ki, m] = w_
    hp, hv = hero_.path(np.r_[x[hero, :2], pile_h(r[hero])], float(ts[hero]), q[hero]); print("hero leaves at t %.3f with" % ts[hero], hv.round(2)); toff[L[hero]] = 1e9
    toff[L[cull]] = ts[cull]; m = np.flatnonzero((isf == 0) & (size < .0065)); g2 = np.random.default_rng(5).random(len(m)); ton[a1_ + m[(g2 < np.where(inner[par[m]], .7, .35))]] = 1e9       # less snow, most of all over the crown
    for ki in range(kp):
        if TK[ki] >= ts[hero]: PB[ki, L[hero]], QB[ki, L[hero]] = hp(float(TK[ki]))
    c_ = np.flatnonzero((nmL == "ball20") & ~brk & (x[:, 1] < -.2) & (x[:, 0] > -.3) & (z < 3)); g_ = int(c_[np.argmin(abs(x[c_, 0] - .4) + abs(x[c_, 1] + 1))]); bp, be = hero_.bead(np.r_[x[g_, :2], pile_h(r[g_])], float(ts[g_]), q[g_]); toff[L[g_]] = 1e9; print("bead row", L[g_], "rests at", be)
    for ki in range(kp):
        if TK[ki] >= ts[g_]: PB[ki, L[g_]], QB[ki, L[g_]] = bp(float(TK[ki]))
    for a_ in (PB, QB, PS, QS): a_.flush()
    np.savez(OUT / "burst.npz", t=TK[:kp], toff=toff, lamp_t=lamp_t + T_HIT, launch=np.r_[ts, tf], ev=np.array(events)); np.savez(OUT / "shards.npz", t=TK[:kp], kind=np.r_[kid, pk, wk], ton=ton[a1_:], scale=np.r_[ps, pscale, ws], names=np.array([d["name"] for d in SJ]), half=HB[a1_:], src=np.r_[prow, np.full(nx - nS, -1)]); publish(kind_, OUT); print("done", round(time.time() - t0, 1), "s")


if __name__ == "__main__": main("quick" in sys.argv)
