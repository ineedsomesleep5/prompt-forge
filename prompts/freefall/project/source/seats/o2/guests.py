"""O2: loose crystals near the lens in the fall (frames 183 to 240), the two that touch at frame 209, and a last check that nothing cuts the lens.
Works on the finished fall (falling frame). Shaken loose at the snap, they drift with a constant slow speed and turn slowly."""
import json
import numpy as np
from table import *
G = fc.G; T_HIT = fc.T_HIT


_sp = ROOT / "layout/subjects.json"; SUB = {int(d["row"]) for d in json.loads(_sp.read_text()) if d.get("row") is not None} if _sp.exists() else set()      # what O1's focus follows stays where it hangs


LATE = [30321]                        # falls along with the camera in the breath, goes home later than the rest


def camera():
    z = np.load(ROOT / "seats/o1/camera.npz"); ok = z["frame"] <= 447; f = z["frame"][ok]; t = fc.phys(f); return f, t, z["pos"][ok] - np.stack([0 * t, 0 * t, 12 - fc.drop(t)], 1), z["rot"][ok], z["lens"][ok]


def run(T, tk, PK, QK, seed=5, want=14):
    rng = np.random.default_rng(seed); f, tc, C, R, le = camera(); K = len(tk); n0 = int(np.searchsorted(tk, 0)); L = T["loose"]; st = T["strand"][L]; first = np.flatnonzero(np.r_[True, st[1:] != st[:-1]]); last = np.r_[first[1:] - 1, len(L) - 1]; nm = T["name"]; CK = np.stack([np.interp(tk, tc, C[:, i]) for i in range(3)], 1)
    good = ("drop_l", "drop_m", "spear90", "spear115", "spear140", "drop_s", "ball34"); cand = [(a, b) for a, b, s in zip(first, last, st[first]) if nm[L[b]] in good and not T["strand_bot"][s] and nm[L[b]] != "hero_drop" and b > a and not SUB & set(L[a:b + 1].tolist())]; cb = np.array([c[1] for c in cand]); wgt = np.array([{"drop_l": -.35, "drop_m": -.30, "ball34": -.3, "spear140": -.05, "drop_s": .12}.get(nm[L[b]], 0.) for b in cb]); used = set(); info = []

    def ramp(tb, tf): w = np.clip((tk - tb) / .14, 0, 1) * np.where(tk > tf + .08, np.exp(-(tk - tf - .08) / .3), 1.); g = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2 * np.diff(tk))]; return g / np.interp(tf, tk, g)
    # ---------------------------------------------------------------- weightless: four big drops with curling bead tails beside the lens that floats almost still (frames 171 to 228)
    pos_of = {int(L[b]): (a, b) for a, b in zip(first, last)}; sm = lambda u: (lambda u: u * u * (3 - 2 * u))(np.clip(u, 0, 1)); tF = float(fc.phys(206.)); iF = int(np.argmin(abs(f - 206))); CF, RF, hF = C[iF], R[iF], 18 / le[iF]; Vc = (np.array([np.interp(tF + .03, tc, C[:, k]) for k in range(3)]) - np.array([np.interp(tF - .03, tc, C[:, k]) for k in range(3)])) / .06
    at_ = lambda x, y, d: CF + RF @ np.array([x * hF * d, y * hF * .5625 * d, -d]); FL_ = [(30321, -.66, .36, .25, 5, .35, 4.2, 1., 6.), (30975, .74, -.40, .33, 2, -.5, -3.6, -1., 5.), (30290, -.60, -.86, .21, 3, .9, 3.2, -1., 8.), (30294, .52, .88, .40, 3, -.8, -4.6, 1., 7.)]; floats = {}
    from scipy.spatial.transform import Rotation as Ro
    m2q = lambda M: Ro.from_matrix(M).as_quat()[[3, 0, 1, 2]]; rt, up_, bk = RF[:, 0], RF[:, 1], RF[:, 2]; base = m2q(np.stack([rt, np.cross(up_, rt), up_], 1))
    T_ = lambda F_: float(fc.phys(F_)); ta, tb_, tc_, td_ = T_(211), T_(228), T_(249), T_(260); i4 = int(np.argmin(abs(f - 243))); R4 = R[i4]; q4 = m2q(np.stack([R4[:, 0], np.cross(R4[:, 1], R4[:, 0]), R4[:, 1]], 1)); Rk = np.stack([np.interp(tk, tc, R[:, i, j]) for i in range(3) for j in range(3)], 1).reshape(-1, 3, 3)

    te_ = T_(257)

    def breathe(k, p, q):
        if tk[k] <= te_: return follow(tk[k], p, q)
        a_, qa_ = follow(te_, p, q); b_, qb_ = follow(te_ - .004, p, q); s = tk[k] - te_; h_ = .16 * (1 - np.exp(-s / .16)); dq = qmul(qa_, qb_ * [1, -1, -1, -1]); dq = dq * (np.sign(dq[0]) or 1.)      # from here on it drifts on by itself, slower and slower
        return a_ + (a_ - b_) / .004 * h_, unit(qmul(qvec(2 * dq[1:] / .004 * h_), qa_))

    def follow(t, p, q):              # O1's wish: one drop stays with the lens while everything rushes past (frames 226 to 256), trembles, then stays behind
        g = sm((t - ta) / (tb_ - ta)); ck_ = np.array([np.interp(t, tc, C[:, i]) for i in range(3)]); rk_ = np.array([np.interp(t, tc, R[:, i, j]) for i in range(3) for j in range(3)]).reshape(3, 3)
        if g <= 0: return p, q
        lag = max(t - tc_, 0) / (td_ - tc_); d = .45 + .10 * min(lag, 1.5) ** 2; h_ = hF * 0 + 18 / float(np.interp(t, tc, le)); o = rk_ @ np.array([-.20 * h_ * d, .16 * h_ * .5625 * d, -d]) + np.array([0, 0, .42 * min(lag, 1.6) ** 2]); br = np.sin(np.pi * np.clip((t - T_(229)) / (T_(262) - T_(229)), 0, 1)) ** .7; s_ = t - T_(229)
        o = o + br * (R4[:, 0] * .006 * np.sin(2 * np.pi * 6.1 * s_) + np.array([0, 0, .007]) * np.sin(2 * np.pi * 4.3 * s_ + 1)); qb = qmul(qaa(np.array([0, 0, 1.]), np.array(.35 + 1.1 * s_ + br * .13 * np.sin(2 * np.pi * 9 * s_))), qmul(qaa(R4[:, 2], np.array(br * .10 * np.sin(2 * np.pi * 7.3 * s_ + .6) - .12)), q4)); qb = qb * (np.sign((qb * q).sum()) or 1.)
        return p * (1 - g) + (ck_ + o) * g, unit(q * (1 - g) + qb * g)
    for num, (row, x_, y_, d_, nb, tilt, w_, sg_, kap) in enumerate(FL_):
        a, b = pos_of[row]; nb = min(nb, b - a); rows = L[b - nb:b + 1]; P = at_(x_, y_, d_); u_ = Vc * .62 + up_ * .10 + rt * (-.10 if x_ > 0 else .10); sp = np.linalg.norm(np.diff(PK[int(np.searchsorted(tk, 0)), rows].astype(float), axis=0), axis=1)[::-1]; hh = T["half"][row]; tz = T["half"][row][2]
        for k in range(K):
            t = tk[k]; w = sm((t - .01) / .15)
            if w <= 0: continue
            s = t - tF; q = qmul(qaa(unit(bk * .75 + up_ * .55 + rt * .2 * sg_), np.array(tilt + w_ * s)), base); p = P + u_ * s; p, q = breathe(k, p, q) if row in LATE else (p, q); e = qrot(q, np.array([0, 0, 1.])); th0 = np.arctan2(e @ rt, e @ up_); pts, qs_ = [p], [q]; c = p + e * (tz + .3 * (sp[0] - tz) if len(sp) else tz); arc = 0.; prev = p; dep = e @ bk
            for j, l in enumerate(sp):
                arc += l; th = th0 + sg_ * (kap * arc + .55 * np.sin(24 * arc - 15 * s + num)); tan = unit(np.sin(th) * rt + np.cos(th) * up_ + bk * (dep * np.exp(-arc / .1) + .35 * np.sin(9 * arc + num) - .25)); prev = prev + (e if j == 0 else tan) * l; pts.append(prev); qs_.append(qmin(np.array([0, 0, 1.]), tan if j else e))
            pts, qs_ = np.array(pts)[::-1], np.array(qs_)[::-1]; q0 = QK[k, rows].astype(float); qs_ = qs_ * np.where((qs_ * q0).sum(1, keepdims=True) < 0, -1, 1); PK[k, rows] = PK[k, rows] * (1 - w) + pts * w; QK[k, rows] = unit(q0 * (1 - w) + qs_ * w)
        floats[row] = "float_breath" if row in LATE else "float_%d" % (num + 1); used |= {j for j in range(len(cb)) if cand[j][1] == b}
    tries = 0
    while len(info) < want and tries < 1500:
        tries += 1; fq = rng.uniform(170, 184) if rng.random() < .35 else rng.uniform(229, 246); i = int(np.argmin(abs(f - fq))); d = rng.uniform(.22, .75) if rng.random() < .75 else rng.uniform(.75, 1.2); h = 18 / le[i]; P = C[i] + R[i] @ np.array([rng.uniform(-.85, .85) * h * d, rng.uniform(-.85, .85) * h * .5625 * d, -d]); tf = tc[i]; k = int(np.searchsorted(tk, tf)); X = PK[k, L[cb]]; dist = np.linalg.norm(X - P, axis=1) + wgt; dist[[j in used for j in range(len(cb))]] = 9; j = int(dist.argmin())
        if dist[j] > .85 or np.hypot(P[0], P[1]) < .15: continue
        a, b = cand[j]; nb = int(min(rng.integers(1, 6), b - a)); rows = L[b - nb + 1:b + 1]; tb = rng.uniform(.0, .05); g = ramp(tb, tf); off = (P - X[j]); tr = PK[:, rows] + off * g[:, None, None]; ce = tr[:, -1:]; ax = unit(rng.normal(size=3)); an = rng.uniform(.8, 2.4) * rng.choice([-1, 1]) * g * tf; q = qaa(np.broadcast_to(ax, (K, 3)), an); tr = ce + qrot(np.broadcast_to(q[:, None], (K, nb, 4)), tr - ce)
        m = tk > 0; dc = np.linalg.norm(tr[m] - CK[m][:, None], axis=2).min(); rad = np.hypot(tr[m][..., 0], tr[m][..., 1]).min()
        if dc < .085 + T["half"][rows[-1]].max() * .5 or rad < .12: continue
        if any(np.linalg.norm(P - p) < .10 for p, _ in info): continue
        PK[:, rows] = tr; QK[:, rows] = qmul(np.broadcast_to(q[:, None], (K, nb, 4)), QK[:, rows].astype(float)); used.add(j); info.append((P, fq))
    print("loose crystals near the lens:", len(info), "after", tries, "tries; frames", sorted(round(x[1]) for x in info))
    # ---------------------------------------------------------------- the touch
    fT = 206.; i = int(np.argmin(abs(f - fT))); tT = float(fc.phys(fT)); P = C[i] + R[i] @ np.array([.018, .0, -.295]); right, upv, back = R[i][:, 0], R[i][:, 1], R[i][:, 2]; kT = int(np.searchsorted(tk, tT)); A, B = 30193, 30347; ja = jb = -1
    if np.linalg.norm(PK[kT, A] - P) + 0 > 9: return None
    h = T["half"][A]; sA = T["scale"][A]; hb = T["half"][B]
    co = np.array([h[0] * .50, 0, -h[2] * .30]); M = np.stack([right, back, upv], 1)                         # A: its corner side looks at B, flat side to the lens
    from scipy.spatial.transform import Rotation as Ro
    m2q = lambda M: Ro.from_matrix(M).as_quat()[[3, 0, 1, 2]]
    M = np.stack([right, np.cross(upv, right), upv], 1); qA = qmul(qaa(back, np.array(.22)), m2q(M)); qB = qmul(qaa(back, np.array(-.75)), m2q(M)); pA = P - right * h[0] * .8; pB = pA + qrot(qA, co) + right * (hb[0] * .92) - upv * .010; Vt = Vc * .86; uA = right * .38 + upv * .05 + Vt; uB = -right * .62 + upv * .08 + Vt; wA, wB = right * -.10 + upv * .13 - back * .04 + Vt, right * .24 + upv * .02 + back * .04 + Vt

    def fly(row, p, u, w, q1, spin0, spin1):
        tb = .01; k0 = int(np.searchsorted(tk, tb)); x0 = PK[k0, row].astype(float); v0 = (PK[k0 + 1, row] - PK[k0 - 1, row]) / (tk[k0 + 1] - tk[k0 - 1]); q0 = QK[k0, row].astype(float); D = tT - tk[k0]; sg = np.sign((q0 * q1).sum()) or 1.
        qp = qmul(qaa(unit(spin0), np.array(-np.linalg.norm(spin0) * D)), q1); sg = np.sign((q0 * qp).sum()) or 1.
        for k in range(k0, K):
            if tk[k] <= tT: u_ = (tk[k] - tk[k0]) / D; a, b, c, d = 2 * u_ ** 3 - 3 * u_ ** 2 + 1, u_ ** 3 - 2 * u_ ** 2 + u_, 3 * u_ ** 2 - 2 * u_ ** 3, u_ ** 3 - u_ ** 2; PK[k, row] = a * x0 + b * D * v0 + c * p + d * D * u; qe = qmul(qaa(unit(spin0), np.array(-np.linalg.norm(spin0) * (tT - tk[k]))), q1); e = np.clip(u_ / .8, 0, 1); e = e * e * (3 - 2 * e); qe = qe * (np.sign((q0 * qe).sum()) or 1.); QK[k, row] = unit(q0 * (1 - e) + qe * e)
            else: s = tk[k] - tT; PK[k, row] = p + w * s; QK[k, row] = qmul(qaa(unit(spin1), np.array(np.linalg.norm(spin1) * s)), q1)
    fly(A, pA, uA, wA, qA, back * 1.2, back * -2.6 + right * 1.5); fly(B, pB, uB, wB, qB, back * -1.5, back * 3.4 + upv * 1.2); 
    for row in (A, B):                 # the little bead above goes along, a hand's breadth behind
        a, b = pos_of[row]
        for r_ in L[a:b]:
            d0 = np.linalg.norm(PK[0, r_].astype(float) - PK[0, row])
            for k in range(K):
                w = sm((tk[k] - .01) / .15)
                if w > 0: e = unit(qrot(QK[k, row].astype(float), np.array([0, 0, 1.])) + .5 * back * np.sin(18 * (tk[k] - tT))); qe = qmin(np.array([0, 0, 1.]), e); q0 = QK[k, r_].astype(float); qe = qe * (1 if (qe * q0).sum() >= 0 else -1); PK[k, r_] = PK[k, r_] * (1 - w) + (PK[k, row] + e * d0) * w; QK[k, r_] = unit(q0 * (1 - w) + qe * w)
    # broken corner and splinters: own rows
    SJ = json.loads((H / "shards.json").read_text()); id_ = lambda s: [i for i, d in enumerate(SJ) if d["src"] == s]; body_, corner = id_("touch_drop_l"); sp = id_("splinter"); gr = id_("grain"); nsp, ngr = 22, 26; kind = np.r_[body_, corner, rng.choice(sp, nsp), rng.choice(gr, ngr)]; sc = np.r_[sA, sA, rng.uniform(.25, .8, nsp), rng.uniform(.35, 1.0, ngr)]; m = len(kind); fp = np.zeros((K, m, 3), np.float32); fq_ = np.zeros((K, m, 4), np.float32); fq_[..., 0] = 1
    o0, o1 = np.array(SJ[body_]["off"]) * sA, np.array(SJ[corner]["off"]) * sA; hit = pA + qrot(qA, co); out = unit(qrot(qA, np.array([.55, .2, -.75]))); vc = wA + out * .55 + back * .10; ns = m - 2; dv = unit(out[None] * 1. + rng.normal(0, .75, (ns, 3))); vs = wA + dv * (rng.uniform(.15, 1.9, ns) ** 1.0)[:, None]; wr = rng.normal(0, 9, (ns, 3)); qs = unit(rng.normal(size=(ns, 4))); ps = hit + rng.normal(0, .003, (ns, 3))
    for k in range(K):
        s = max(tk[k] - tT, 0); qa = QK[k, A].astype(float); fp[k, 0] = PK[k, A] + qrot(qa, o0); fq_[k, 0] = qa; fp[k, 1] = PK[k, A] + qrot(qa, o1) if s == 0 else pA + qrot(qA, o1) + vc * s; fq_[k, 1] = qa if s == 0 else qmul(qaa(unit(right * .5 + back), np.array(9. * s)), qA)
        fp[k, 2:] = ps + vs * (1 - np.exp(-1.2 * s)) / 1.2; fq_[k, 2:] = qmul(qvec(wr * s), qs)
    floats.update({A: "touch_a", B: "touch_b"}); out_ = []                                # for O1's focus
    for row, nam in floats.items():
        e = dict(name=nam, row=int(row), kind=str(nm[row]), frames=[])
        for F_ in range(166, 332, 2):
            t = float(fc.phys(F_)); k = int(np.clip(np.searchsorted(tk, t), 1, K - 1)); w = (t - tk[k - 1]) / (tk[k] - tk[k - 1]); p = PK[k - 1, row] * (1 - w) + PK[k, row] * w; i_ = int(np.argmin(abs(f - F_))); c = (p - C[i_]) @ R[i_]; z_ = -c[2]; h_ = 18 / le[i_]; e["frames"].append([F_, round(float(z_), 4), round(float(c[0] / h_ / max(z_, .01)), 2), round(float(c[1] / h_ / .5625 / max(z_, .01)), 2), round(float(np.linalg.norm(c)), 3)])
        out_.append(e); print(nam, row, nm[row], [x for x in e["frames"] if x[0] in (190, 206, 214, 222, 228, 234, 240, 246, 252, 256, 260, 266, 272, 280, 290, 300, 310, 320)], "nearest %.3f" % min(x[4] for x in e["frames"]))
    (H / "floaters.json").write_text(json.dumps(dict(frames="film frame, distance along the view (m), place in the picture x and y (-1 to 1, y up), distance to the lens (m)", touch_frame=fT, pieces=out_)))
    print("touch at frame", fT, "rows", A, B, "| drift needed %.2f %.2f m" % (np.linalg.norm(PK[n0, A] - P), np.linalg.norm(PK[n0, B] - P))); shade = np.array([d["half"] for d in SJ])[kind] * sc[:, None]
    return dict(p=fp, q=fq_, kind=kind, scale=sc, half=shade, t=tT, row=A)


def clear_lens(T, tk, PK, QK):      # nothing nearer than 5 cm to the lens, 11.5 cm in frames 183 to 330 (true length of long pieces); the way aside is smoothed in time
    from scipy.ndimage import gaussian_filter1d
    f, tc, C, R, le = camera(); L = T["loose"]; H_ = np.sort(T["half"][L], 1); rad, hl = H_[:, 1], H_[:, 2] - H_[:, 1]; la = np.eye(3)[T["half"][L].argmax(1)]; J_ = json.loads((H / 'floaters.json').read_text()); calm = np.isin(L, [e['row'] for e in J_['pieces']]); off = np.linspace(-.05, .05, 11)
    cam = lambda t: np.array([np.interp(t, tc, C[:, i]) for i in range(3)]); keys = np.flatnonzero(tk > -.30); near = np.zeros(len(L), bool)
    for k in keys: c = np.array([cam(tk[k] + dt) for dt in off]); near |= ((PK[k, L] > c.min(0) - .32) & (PK[k, L] < c.max(0) + .32)).all(1)
    n_ = np.flatnonzero(near & ~calm); G_ = L[n_]; rad, hl, la = rad[n_], hl[n_], la[n_]

    def gap(X, Q, c): a = qrot(Q, la); w = X - c; s = np.clip((w * a).sum(1), -hl, hl); d = w - s[:, None] * a; l = np.linalg.norm(d, axis=1); return d, l
    for rnd in range(3):
        D = np.zeros((len(tk), len(n_), 3), np.float32); worst = [9, 0]; low = [9, 0]
        for k in keys:
            t = tk[k]; wide = np.clip((t - .20) / .05, 0, 1) * np.clip((1.12 - t) / .05, 0, 1); end = np.clip((T_HIT - t) / .08, 0, 1); X = PK[k, G_].astype(float); Q = QK[k, G_].astype(float); best = np.zeros(len(X)); d0, l0 = gap(X, Q, cam(t)); g = (l0 - rad).min(); worst = min(worst, [g, t])
            if .4221 < t < 1.0724: low = min(low, [g, t])
            for dt in off:
                d, l = gap(X, Q, cam(t + dt)); pen = np.maximum((.055 + .062 * wide + rad) * end * (1 - (dt / .055) ** 2) - l, 0); m = pen > best; best[m] = pen[m]; D[k, m] = (d[m] / np.maximum(l[m], 1e-4)[:, None] * pen[m][:, None])
        print("lens round", rnd, "nearest surface %.3f m at t %.3f" % tuple(worst), "| frames 229 to 330: %.3f at %.3f" % tuple(low), "| rows moved", int((abs(D).max((0, 2)) > 0).sum()))
        if rnd < 2: PK[:, G_] += gaussian_filter1d(D, 2.5, axis=0, mode="nearest") * (np.clip((T_HIT - tk) / .08, 0, 1)[:, None, None] > 0)
