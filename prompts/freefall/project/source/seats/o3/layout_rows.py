# ==== table v2 ====  metal -----------------------------------------------------------------------------------
TAU = 2 * math.pi
I3 = np.eye(3)
stem_row = {}
for n, c in STEM:
    stem_row[n] = add(n, (0, 0, c), I3, tier=6)
add("canopy", (0, 0, K["canopy"]["zc"]), I3, tier=6); COLLAR = add("collar", (0, 0, K["collar"]["zc"]), I3); add("finial_cap", (0, 0, K["finial_cap"]["zc"]), I3)
add("finial", (0, 0, .11), rotz(.12))
for n in ("stem_eye", "shackle", "thimble"): add(n, K[n]["off"], I3, tier=6)


def stem_at(z): return stem_row[min(STEM, key=lambda s: abs(s[1] - z))[0]]


def ring_row(kname, R_, z, n, tier, phase):
    return [add(kname, er(phase + TAU * (i + .5) / n) * R_ + UP * z, frame(phase + TAU * (i + .5) / n), tier=tier) for i in range(n)]


RL = .115                                                        # how far the lamps stand outside the ring
lampno = 0
order = ["A", "B", "C", "D"]
BIG = []                                                         # spheres of big things, so that nothing hangs through anything
METALP = []
for t in order:
    d = TIERS[t]; tr = d["tier"]; na = d["arms"]; name = "arm" + t
    cl, ph = best_phase(ARMPTS[name], na)
    if t in PIN.get("phase", {}): ph = PIN["phase"][t]
    d["ph"] = ph; print(f"arms {t}: clearance to the lane {cl:.3f}")
    d["rows"] = ring_row("ring" + t, d["R"], d["z"], d["n"], tr, ph); d["armang"] = [ph + TAU * i / na for i in range(na)]
    for a in d["armang"]:
        par = stem_at(ARMS[name][0][2])
        for kn, c, _z in ARMS[name]: par = add(kn, frame(a) @ c, frame(a), tier=tr, parent=par)
        METALP.append(arm_world(ARMPTS[name], a))
    # lamps stand clear of the lane, and on ring C of the hero crystal
    def lamp_score(o):
        an = np.array([ph + TAU * (i + o) / d["lamps"] for i in range(d["lamps"])]); P = np.concatenate([np.stack([np.cos(an) * (d["R"] + RL), np.sin(an) * (d["R"] + RL), np.full(len(an), d["z"] + h)], 1) for h in (.04, .12, .20, .28)])
        h_ = min(abs((x + math.pi / 2 + math.pi) % TAU - math.pi) for x in an) * .95 if t == "C" else 9
        return min(float(lane_dist(P).min()), .26) + min(h_, .20)
    off = PIN.get("phase", {}).get("off" + t, max(np.linspace(0, 1, 12, endpoint=False), key=lamp_score)); TIERS["off" + t] = dict(ph=float(off))
    d["lampang"] = [ph + TAU * (i + off) / d["lamps"] for i in range(d["lamps"])]; q = d["q"]; d["zl"] = d["z"] + .046; d["Rl"] = d["R"] + RL
    for i, a in enumerate(d["lampang"]):
        F = frame(a, rng.normal(0, .006) + (.032 if (t, i) == ("B", 5) else -.024 if (t, i) == ("A", 17) else 0)); base = er(a) * d["R"] + UP * d["z"]
        nm, bc = ARMS["bracket"][0][0], ARMS["bracket"][0][1]; loc = lambda x, y, z: base + F @ np.array([x, y, z])
        br = add(nm, loc(*bc), F, tier=tr, parent=d["rows"][int((a - ph) / TAU * d["n"]) % d["n"]])
        for kn in ("lampcup", "socket", "sleeve", "bulbcap", "bulb"): add(kn, loc(0, RL, .046 + K[kn]["zc"]), F @ rotz(rng.uniform(0, TAU)), tier=tr, lamp=lampno, parent=br)
        add("filament", loc(0, RL, .046 + .190), F @ rotz(rng.uniform(0, TAU)), tier=tr, lamp=lampno, parent=br)
        add("bobeche", loc(0, RL, .046 + .0265), F @ rotz(rng.uniform(0, .3)), tier=tr, lamp=lampno, parent=br)
        for j in range(10):                                      # a ring of little prisms round the glass dish; a few were lost over the years
            if (lampno * 10 + j) in (37, 190, 191, 402, 555): continue
            b = TAU * (j + .5) / 10; lay(loc(.0685 * math.sin(b), RL + .0685 * math.cos(b), .046 + .0265 + .026), None, [("spear60", 1.0)], tr, "lamp_drops")
        lampno += 1
    for i, a in enumerate(d["lampang"]):                          # rosettes between the lamps, cut knobs under the ring
        b = a + math.pi / d["lamps"]; add("rosette" if t in "AB" else "rosette_s", er(b) * (d["R"] + .017 * q) + UP * (d["z"] - .003 * q), frame(b), scale=.95 if t in "AB" else 1.15, tier=tr)
        add("boss", er(a) * (d["R"] + .002) + UP * (d["z"] - .050 * q - K["boss"]["top"] * q * .62), frame(a), scale=q, tier=tr)
phA = TIERS["A"]["ph"]; NR = 8; ribc, RP = best_phase(ARMPTS["rib"], NR); RP = PIN.get("phase", {}).get("rib", RP); TIERS["rib"] = dict(ph=RP); print(f"ribs: clearance to the lane {ribc:.3f}")
for hn, Rh, zh, nh in BOWL: ring_row(hn, Rh, zh, nh, 0, phA)
for a in [RP + TAU * i / NR for i in range(NR)]:
    par = -1
    for kn, c, _z in ARMS["rib"]: par = add(kn, frame(a) @ c, frame(a), tier=0, parent=par)
for a in TIERS["A"]["armang"]:                                    # the bowl hangs from the arms
    w = arm_world(ARMPTS["armA"], a); j = int(np.argmin(np.abs(np.hypot(w[:, 0], w[:, 1]) - 1.20) + (w[:, 2] < 1.2) * 9)); zt = w[j, 2]; b = math.atan2(w[j, 1], w[j, 0])
    add("pin", er(b) * 1.20 + UP * (zt + 1.105) / 2, frame(b), scale=zt - 1.105, tier=0); add("boss", er(b) * 1.20 + UP * (1.10 - K["boss"]["top"] * .7), frame(b), scale=1.1, tier=0)
TW = []                                                          # twigs and plumes that carry crystals
for t in order:                                                  # rings and lamps are in the way too
    d = TIERS[t]; an = np.linspace(0, TAU, int(d["R"] * 160)); METALP += [np.stack([np.cos(an) * (d["R"] + u), np.sin(an) * (d["R"] + u), np.full(len(an), d["z"] + w)], 1) for u, w in ((-.02, 0), (.03, .04))]
    METALP += [np.stack([np.cos(d["lampang"]) * (d["R"] + RL + u), np.sin(d["lampang"]) * (d["R"] + RL + u), np.full(d["lamps"], d["z"] + w)], 1) for u in (-.05, 0, .05) for w in (.05, .09, .14, .19, .24, .29)]
plc, plp = max((float(lane_dist(np.concatenate([arm_world(ARMPTS["plume"], p + TAU * i / 6) for i in range(6)])).min()), p) for p in np.linspace(0, TAU / 6, 60, endpoint=False)); plp = PIN.get("phase", {}).get("plume", plp); TIERS["plume"] = dict(ph=float(plp)); print(f"plumes: clearance to the lane {plc:.3f}")
CANOPY = next(i for i, k_ in enumerate(ROW["kind"]) if k_ == KI["canopy"])
for i in range(6):
    a = plp + TAU * i / 6; F = frame(a); add("plume", F @ K["plume"]["at"], F, tier=6, parent=CANOPY); w = arm_world(ARMPTS["plume"], a); METALP.append(w); TW.append(("P", [arm_world(p, a)[0] for _, p in HANG["plume"]]))
for t, n, s_, h_, io in (("A", 24, 1.10, -.030, 0), ("B", 16, 1.15, -.030, 0), ("C", 12, .80, -.024, 0), ("D", 8, .85, -.030, 1), ("C", 12, .80, -.034, 1)):       # io 1 = outward
    d = TIERS[t]
    for i in range(n):
        best = None
        for o in (.5, .35, .65, .2, .8):                          # turn a twig aside if the lane or an arm is in its way
            a = d["ph"] + TAU * (i + o) / n if not io else d["lampang"][i] + TAU * o / n; F = frame(a) @ (rotz(math.pi) if io else I3); w = er(a) * (d["R"] + .036 * io) + UP * (d["z"] + h_ * d["q"]) + ARMPTS["twig"] * s_ @ F.T
            c1 = float(lane_dist(w).min()); c2 = float(np.linalg.norm(w[:, None] - np.concatenate(METALP)[None], axis=2).min()); sc = min(c1, .175) + .5 * min(c2, .03)
            if best is None or sc > best[0] + 1e-6: best = (sc, a, F, w, c1)
        if best[4] < .165: continue
        a, F, w = best[1:4]; org = er(a) * (d["R"] + .036 * io) + UP * (d["z"] + h_ * d["q"]); add("twig", org + F @ (K["twig"]["at"] * s_), F, scale=s_, tier=d["tier"], parent=d["rows"][int(((a - d["ph"]) % TAU) / TAU * d["n"]) % d["n"]])
        TW.append((t, [org + F @ (p * s_) for _, p in HANG["twig"]])); METALP.append(w)
BL = []
for i in range(12):
    a = phA + TAU * (i + .5) / 12; w = er(a) * .795 + UP * .585
    for o in (0, .12, -.12, .24, -.24):                           # step aside if the lane is close
        a = phA + TAU * (i + .5) / 12 + o; w = er(a) * .795 + UP * .585
        if lane_dist(np.stack([w + UP * h for h in (0, .06, .12)])).min() > .15: break
    F = frame(a) @ rotz(rng.uniform(0, TAU)); base = w - UP * .115; cup = add("lampcup", w + UP * (K["lampcup"]["zc"]), F, tier=0, lamp=60 + i)
    for kn in ("bulbcap", "bulb"): add(kn, base + UP * K[kn]["zc"], F, tier=0, lamp=60 + i, parent=cup)
    add("filament", base + UP * .190, F, tier=0, lamp=60 + i, parent=cup); METALP.append(np.stack([w + UP * h for h in (0, .05, .1, .14)]))
METALP = np.concatenate(METALP); print("twigs and plumes", len(TW))

# ---- strands ------------------------------------------------------------------------------------------------
MIX = (("oct26", 1.0), ("oct14", 1.0), ("oct20", 1.0), ("oct14", 1.0))


def mix(s=1.0, swell=0.0, mid=None):
    """Octagons of three sizes in turn; swell = bigger toward the middle; mid = one special piece at the lowest point."""
    done = []

    def go(u, i):
        if i == 0: done.clear()
        if mid and u >= .47 and not done: done.append(1); return mid
        k, a = MIX[i % 4]; return k, a * (s + swell * math.sin(math.pi * u))
    return go


def part(a, c=-1.536, w=.25):
    """Drawn aside like a curtain where the camera climbs."""
    dlt = (a - c + math.pi) % TAU - math.pi
    return a if abs(dlt) > w * 2 else c + math.copysign(w + abs(dlt) * .5, dlt)


def drape(Ra, za, Rb, zb, n, twist, slack, seq, tier, what, ph=0.0, open_=True):
    """n garlands from the upper ring to the lower one; each lands `twist` nodes further round."""
    for i in range(n):
        a = phA + TAU * (i + ph) / n; b = a + TAU * twist / n
        if open_: a, b = part(a), part(b, w=.135)
        swag(er(a) * Ra + UP * za, er(b) * Rb + UP * zb, slack, seq, tier, what)


D_, C_, B_, A_ = (TIERS[t] for t in "DCBA")
low = lambda d: d["z"] - .052 * d["q"]
top_ = lambda d: d["z"] + .052 * d["q"]
# crown to ring D, D to C, C to B, B to A: three depths of garlands that cross, never a straight line
drape(.180, 4.272, D_["R"] - .010, top_(D_), 24, 1.0, .10, mix(.80), 5, "tent"); drape(.170, 4.268, D_["R"] - .012, top_(D_), 24, -1.5, .30, mix(.85), 5, "tent", .5)
drape(D_["R"] - .012, low(D_), C_["R"] - .015, top_(C_), 24, 1.0, .10, mix(.90), 5, "tent"); drape(D_["R"] - .014, low(D_), C_["R"] - .018, top_(C_), 16, -1.5, .30, mix(.95, .15), 5, "tent", .5)
drape(C_["R"] - .014, low(C_), B_["R"] - .018, top_(B_), 32, 1.0, .09, mix(.95), 5, "tent"); drape(C_["R"] - .016, low(C_), B_["R"] - .020, top_(B_), 24, -1.5, .30, mix(1.0, .15), 5, "tent", .5)
drape(B_["R"] - .016, low(B_), A_["R"] - .020, top_(A_), 48, 1.0, .10, mix(1.0), 5, "tent"); drape(B_["R"] - .018, low(B_), A_["R"] - .022, top_(A_), 24, -1.5, .34, mix(1.05, .2, ("ball34", 1.0)), 5, "tent", .5)
for i in range(6):                                               # garlands from tip to tip make the plumes one crown
    TIPA = [arm_world(t_, plp + TAU * i / 6)[0] for t_ in K["plume"]["tips"]]; TIPB = [arm_world(t_, plp + TAU * (i + 1) / 6)[0] for t_ in K["plume"]["tips"]]
    far = sorted(TIPA + TIPB, key=lambda w: (math.atan2(w[1], w[0]) - plp - TAU * (i - .2) / 6) % TAU)[1:5]
    for a_, b_ in zip(far[:-1], far[1:]):
        for sl, s_ in ((.10, .72), (.34, .85)): swag(a_, b_, sl, mix(s_, .2), 6, "crown")
# deep loops inside the rings, and from ring A over to the bowl
for d, n, sl in ((A_, 24, .75), (B_, 16, .75), (C_, 12, .70), (D_, 8, .60)):
    for i in range(n):
        a, b = phA + TAU * i / n, phA + TAU * (i + 1) / n; r_ = d["R"] - .024 * d["q"]
        swag(er(a) * r_ + UP * low(d), er(b) * r_ + UP * low(d), sl, mix(.9, .25, ("ball34", 1.0)), d["tier"], "loops")
for i in range(32):
    a = phA + TAU * i / 32; w = (1.5 if i % 2 else -1.5) * TAU / 32
    swag(er(a) * 2.070 + UP * 1.298, er(a + w) * 1.215 + UP * 1.112, .16 + .20 * (i % 2), mix(1.0, .25, ("ball50", .8)), 0, "canopy_low")


def curtain(R_, z, pitch_, seqs, tier, what, drop=(), ph=0.0, tw=.10):
    n = int(round(TAU * R_ / pitch_))
    for i in range(n):
        if i not in drop: a = phA + TAU * (i + .5 + ph) / n; lay(er(a) * R_ + UP * z, None, seqs(i, n), tier, what, twist=tw)


def scal(i, n, k): return abs(math.sin(math.pi * k * (i + .5) / n))          # 0..1, k waves round the ring, 1 = lowest


def chain(n, s=1.0, start=1): return [(MIX[(start + j) % 4][0], s) for j in range(n)]


curtain(2.114, 1.302, .0325, lambda i, n: [("oct20", 1.0)] * (1 + round(8 * scal(i, n, 24) ** .9)) + [("spear200", .95) if scal(i, n, 24) > .55 else ("spear140", 1.0)], 1, "curtain_A", drop=(31, 188, 189, 402))
curtain(2.082, 1.300, .0340, lambda i, n: chain(1 + round(4 * (1 - scal(i, n, 24))), 1.0) + [("spear140", 1.0)], 1, "curtain_A2")
for d, w in ((B_, "curtain_B"), (C_, "curtain_C"), (D_, "curtain_D")):
    q = d["q"]; curtain(d["R"] + .012 * q, d["z"] - .048 * q, .0300, lambda i, n, d=d: [("oct20", .9)] * (1 + round(3 * scal(i, n, d["lamps"]))) + [("spear115" if d is not D_ else "spear90", .95)], d["tier"], w, drop=(12, 101))
# the bowl: four tiers of long prisms, each one's points touch the next hoop, with teardrops as accents
BT = [("hoop2", 1.208, 1.092, .0330, chain(2, 1.0, 0), "spear200"), ("bowl1", 1.056, .870, .0330, chain(1, 1.0, 0), "spear200"), ("bowl2", .896, .690, .0330, chain(1, 1.0, 2), "spear200"),
      ("bowl3", .726, .545, .0330, chain(1, 1.0, 1), "spear200"), ("bowl4", .526, .415, .0310, chain(1, 1.0, 0), "spear140")]
for hn, r_, z_, p_, head, sp in BT:
    curtain(r_, z_, p_, lambda i, n: head[: len(head) - (i % 2 if len(head) > 1 else 0)] + ([(sp, 1.0)] if i % 6 else [("ball34", .9), ("drop_l" if r_ > .6 else "drop_k", 1.0)]), 0, "bowl", tw=.16)
curtain(.126, .262, .0400, lambda i, n: [("oct14", 1.0), ("drop_k", .85)] if i % 2 else [("drop_l", .85)], 0, "bowl")
for hn, r_, z_, n_, sl in (("hoop2", 1.224, 1.090, 24, .42), ("bowl1", 1.070, .868, 24, .36), ("bowl2", .910, .688, 20, .34), ("bowl3", .740, .543, 16, .34), ("bowl4", .540, .413, 12, .30)):
    for i in range(n_):
        a, b = phA + TAU * i / n_, phA + TAU * (i + 1) / n_; swag(er(a) * r_ + UP * z_, er(b) * r_ + UP * z_, sl, mix(.85, .25), 0, "festoon")
for i in range(28):                                              # loops that close the mouth between the last hoop and the ball
    a = phA + TAU * i / 28; w = (3 if i % 2 else -2.5) * TAU / 28; swag(er(a) * .512 + UP * .418, er(a + w) * .128 + UP * .268, .10 + .14 * (i % 2), mix(1.05, .2, ("ball34", 1.0)), 0, "bowl")
# glass dishes with drops round the stem inside the bowl, one above the other: a small chandelier inside the big one
add("dish", (0, 0, .300), I3, tier=0)
for z_, s_, n_, sq_ in ((.985, 1.0, 16, lambda i: chain(1 + 2 * (i % 2), 1.0) + [("spear140" if i % 2 else "drop_l", 1.0)]), (.655, .80, 14, lambda i: chain(i % 2, 1.0) + [("drop_l" if i % 2 else "drop_k", .95)]), (.300, 1.0, 0, None)):
    if n_: add("dish", (0, 0, z_), I3, scale=s_, tier=0)
    for i in range(n_): a = TAU * (i + .3) / n_; lay(er(a) * .160 * s_ + UP * (z_ + .058 * s_), None, sq_(i), 0, "stem_drops", twist=.5)
# garlands from lamp to lamp, a teardrop in the middle
for t in order:
    d = TIERS[t]; L = d["lampang"]; n = d["lamps"]
    for i in range(n):
        a, b = L[i], L[i] + TAU / n; p, q2 = er(a) * (d["Rl"] - .02) + UP * (d["zl"] - .012), er(b) * (d["Rl"] - .02) + UP * (d["zl"] - .012)
        for sl, s in ((.12, .85), (.42, .95)): swag(p, q2, sl, mix(s, .25), d["tier"], "garland_" + t)
        m = (a + b) / 2; lay(er(m) * (d["R"] + .046) + UP * (d["z"] + .040 * d["q"]), None, [("oct14", 1.0), ("ball20", 1.0), ("drop_m" if t != "A" else "drop_l", 1.0)], d["tier"], "pendant_" + t)
# crown: standing spires in two rows, short falls under the canopy
for i in range(8):
    a = -math.pi / 2 + TAU * (i + .5) / 8; add("spire", er(a) * .150 + UP * (4.300 + .150), frame(a, .30), tier=6)
    a = D_["lampang"][i] + math.pi / 8; add("spire_s", er(a) * D_["R"] + UP * (D_["z"] + .05 * D_["q"] + .083 * 1.25), frame(a, .10), scale=1.25, tier=4)
for i in range(24):
    a = phA + TAU * (i + .5) / 24; lay(er(a) * .190 + UP * 4.268, None, chain(1 + (i % 2) * 2, .9) + [("drop_k" if i % 2 else "drop_m", .9)], 6, "crown_fall")
for t in "BC":
    d = TIERS[t]
    for i in range(d["lamps"]): a = d["lampang"][i] + math.pi / d["lamps"]; add("spire_s", er(a) * d["R"] + UP * (d["z"] + .05 * d["q"] + .083), frame(a), tier=d["tier"])

# ---- the big hanging things inside, close to the lane ---------------------------------------------------------
BIGK = {"drop_l": (.24, 3), "drop_k": (.20, 2), "spear200": (.20, 6), "ball50": (.10, 1), "drop_m": (.12, 2), "spear140": (.08, 5), "hung2": (.06, 3)}


def spheres(k, top, s=1.0):
    """A few spheres that cover a hanging piece whose upper joint is at `top`."""
    h = K[k]["half"]; r = max(h[0], h[1]) * s; L = pitch(k) * s; n = max(1, int(round(L / (1.7 * r)))); return [(top - UP * L * (j + .5) / n, r) for j in range(n)]


NEARM = METALP


def free(sp, tree):
    c = np.array([x[0] for x in sp]); r = np.array([x[1] for x in sp])
    if tree:
        T_ = np.array([x[0] for x in tree]); q = np.array([x[1] for x in tree])
        if (np.linalg.norm(c[:, None] - T_[None], axis=2) < r[:, None] + q[None] + .008).any(): return False
    return bool((np.linalg.norm(c[:, None] - NEARM[None], axis=2).min(1) > r + .022).all())


hx, hy, hz = HERO["hang"]; g2 = np.random.default_rng(385); made = 0; near_ = []
HP = [(t, arm_world(p, a)[0]) for t in order for a in TIERS[t]["armang"] for seg, p in HANG["arm" + t]] + [(t, p) for t, ps in TW for p in ps]
HP = [HP[i] for i in sorted(range(len(HP)), key=lambda i: float(lane_dist(HP[i][1])[0]))]          # the places nearest the lane choose first
TIERS["P"] = dict(tier=6, ph=0.0)
for t, P0 in HP:
    if 1:
        if 1:
            P0 = P0 - UP * .002; NEARM = METALP[(np.hypot(METALP[:, 0] - P0[0], METALP[:, 1] - P0[1]) < .12) & (METALP[:, 2] < P0[2] + .05)]; NEARM = NEARM if len(NEARM) else METALP[:1] + 99; near_big = [x for x in BIG if np.hypot(x[0][0] - P0[0], x[0][1] - P0[1]) < .14]
            if np.hypot(*(P0[:2] - [hx, hy])) < .26: continue
            best = None; kinds_ = list(g2.choice(list(BIGK), 3, replace=False, p=np.array([v[0] for v in BIGK.values()]) / sum(v[0] for v in BIGK.values())))
            for k in kinds_:
                for n in range(0, 10 if t in "PD" else 13):
                    ch = chain(n, 1.0, int(g2.integers(4))); last = [("ball34", 1.0), ("drop_m", 1.0)] if k == "hung2" else [(k, 1.0)]; z_ = P0 - UP * sum(pitch(x) * s for x, s in ch); sp = []
                    for x, s in last: sp += spheres(x, z_, s); z_ = z_ - UP * pitch(x) * s
                    if z_[2] < .30 + .55 * max(0, np.hypot(*P0[:2]) - .35): break                         # stay above the bowl's prisms
                    c = np.array([x[0] for x in sp]); dl_ = float((lane_dist(c) - [x[1] for x in sp]).min())
                    if dl_ < .045 or not free(sp, near_big): continue
                    sc = abs(dl_ - .10) * (1 if dl_ < .45 else .25) + .010 * n + g2.random() * .10
                    if best is None or sc < best[0]: best = (sc, ch + last, sp, dl_)
            if best and len(best[1]) > 0: lay(P0, None, best[1], TIERS[t]["tier"], "cluster", twist=.8); BIG += best[2]; made += 1; near_.append(best[3])
print("hanging clusters:", made, "| nearer than 0.25 m to the lane:", sum(x < .25 for x in near_))

# the hero: under ring C where O1's camera wants it
hk = K["hero_drop"]; hv = hk["m"].verts(); hmid = (hv[[q for f, m_ in zip(hk["m"].f, hk["m"].m) if m_ == 0 for q in f]]); hmid = (hmid[:, 2].max() + hmid[:, 2].min()) / 2
ztop = low(C_) + .001; zh = hz - hmid + hk["top"]; Lc = ztop - zh; sq_ = [("oct14", 1.0)] * 2 + [("ball20", .8)] + [("oct14", 1.0)] * 3; f_ = Lc / sum(pitch(k) * s_ for k, s_ in sq_)
lay((hx, hy, ztop), None, [(k, s_ * f_) for k, s_ in sq_] + [("hero_drop", 1.0)], 3, "hero", twist=0.0)
