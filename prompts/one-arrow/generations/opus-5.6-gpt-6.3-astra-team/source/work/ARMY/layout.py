"""ARMY layout: where every man, spear, banner stands. venv/Scripts/python.exe work/ARMY/layout.py  ->  core/army_layout.npz (read by core/army.py, same in every section)
Everything seeded. Facing: model looks +X at yaw 0. Units m, rad."""
import sys, os, json, math, numpy as np; sys.path.insert(0, 'core'); import path as PA; from ground import ground_z as GZ; import firetable as FT
FIR0 = dict(FT.FIRES); FT.FIRES.clear()      # the ranks were approved while FIRE still had a torch T5: its bearer keeps his place in the count (so nobody else changes) and is taken out at the end
for k, v in FIR0.items():
    FT.FIRES[k] = v
    if k == "T4" and "T5" not in FIR0: FT.FIRES["T5"] = dict(kind="torch", at=(15.5, -3.0, round(float(GZ(15.5, -3.0)) + 2.4, 3)), ghost=1)
R = np.random.default_rng; ST = 1; D_ = 'work/ARMY/stage/' if ST else 'core/'; meta = json.load(open(D_ + 'army_meta.json')); SOL = meta["soldiers"]; SPE = [dict(kind="spear") | s for s in meta["spears"]]; FLG = meta["flags"]
try:
    d = d_film = json.load(open('core/cams/FILM.json')); C = np.array([e["loc"] for e in sorted(d["f"], key=lambda e: e["n"])], float); FR = np.array(sorted(e["n"] for e in d["f"])); print("camera from FILM.json", len(C))
except Exception as e: print("no camera file, using the arrow path", e); FR = np.arange(1, 865); C = np.array([PA.tip(f) for f in FR]) + [-.35, 0, .12]
assert os.path.exists('publish/world/feet.npz'), 'WORLD is rebuilding the ground: wait'      # without it ground_z silently falls back to the raw terrain, 2-3 cm off
A_ = np.array([PA.tip(f) for f in range(1, 865)]); ARR = np.concatenate([A_, A_ - [.9, 0, 0]])
def noise2(p, seed, f):
    r = R(seed); g = r.random((64, 64)); q = np.asarray(p) * f + 100; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); a = lambda x, y: g[(i[:, 0] + x) % 64, (i[:, 1] + y) % 64]
    return (a(0, 0) * (1 - t[:, 0]) + a(1, 0) * t[:, 0]) * (1 - t[:, 1]) + (a(0, 1) * (1 - t[:, 0]) + a(1, 1) * t[:, 0]) * t[:, 1]
def dart(lo, hi, n, rad, seed, keep=None):
    """random points with a local minimum distance rad(p); no grid"""
    r = R(seed); P = r.uniform(lo, hi, (n, 2)); rd = rad(P); 
    if keep is not None: k = keep(P, r); P, rd = P[k], rd[k]
    cell = {}; out = []; s = 1.2
    for p, q in zip(P, rd):
        i = (int(p[0] // s), int(p[1] // s)); ok = True
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for w in cell.get((i[0] + a, i[1] + b), ()):
                    if (w[0] - p[0]) ** 2 + (w[1] - p[1]) ** 2 < max(q, w[2]) ** 2: ok = False; break
                if not ok: break
            if not ok: break
        if ok: cell.setdefault(i, []).append((p[0], p[1], q)); out.append(p)
    return np.array(out)
def rot(yaw): c, s = np.cos(yaw), np.sin(yaw); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
def seg_dist(a, b, Q):
    """smallest distance of points Q to segment ab"""
    d = b - a; t = np.clip(((Q - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(Q - a - t[:, None] * d, axis=1)
men, spears, flags = [], [], []      # rows
# who is seen in f60-160 (behind B, beside the string, first ranks): only dark dull men stand there
_W = [e for e in d_film["f"] if 60 <= e["n"] <= 118 and e["n"] % 6 == 0]; _WR = []
for e in _W: w, x, y, z = e["quat"]; _WR.append((np.array(e["loc"]), np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]), e["lens"]))
def early(p):
    if p[0] > 24: return False
    for c, M_, ln in _WR:
        q = (np.array([p[0], p[1], 1.4]) - c) @ M_
        if q[2] < -.3 and abs(q[0] / q[2]) * ln / 18 < 1.15 and -q[2] < 45: return True
    return False
DARK = [max(s["outfit"].get("c1", [0])) < .068 or (s["outfit"].get("back") == "mino" and max(s["outfit"].get("c1", [0])) < .08) for s in SOL]; _E = {}; HT = {}      # HT: hats already hung, 1 m cells
SIGHT = []; SWEEP = []      # (foot, direction, free from, to, men keep, shafts keep) of the spears that lie across the lane
KSP = [i for i, s in enumerate(SPE) if s['kind'] == 'spear']; KTO = [i for i, s in enumerate(SPE) if s['kind'] == 'torch']; KSA = {sd: [i for i, s in enumerate(SPE) if s['kind'] == 'sashi' and s['side'] == sd] for sd in 'AB'}
def near_twin(p, v, d=4.2): return any(m[4] == v and (m[0] - p[0]) ** 2 + (m[1] - p[1]) ** 2 < d * d for m in men[-900:] if m[0] < 27)
import glob
HU = np.zeros((len(SOL), 40, 72)); [HU.__setitem__(slice(int(q["a"]), int(q["a"]) + len(q["H"])), q["H"]) for q in (np.load(f) for f in sorted(glob.glob("work/ARMY/data/hull_*.npz"))) if int(q["a"]) < len(SOL)]; HU = np.maximum(HU, .5 * (np.roll(HU, 1, 2) + np.roll(HU, -1, 2)))
def gap(v, p, yaw, h, Q):
    """smallest free distance between the real outline of man v and the points Q (m); Q above him counts from above"""
    g = float(GZ(p[0], p[1])); d = Q[:, :2] - np.asarray(p)[:2]; k = np.hypot(*d.T) < 1.6; d, z = d[k], (Q[k, 2] - g) / h
    if not len(d): return 9.
    r_ = np.hypot(*d.T) / h; t = ((np.arctan2(d[:, 1], d[:, 0]) - yaw + 5 * np.pi) % (2 * np.pi) / (2 * np.pi) * 72); zc = .915 + .03 * np.arange(40); out = 9.
    for q, tt, zz in zip(r_, t, z):
        a_ = (int(tt) + np.arange(-14, 15)) % 72; R_ = HU[v][:, a_]; an = (np.arange(-14, 15) + .5 - (tt - int(tt))) * 2 * np.pi / 72; dz = np.maximum(np.abs(zc - zz) - .015, 0)[:, None]; near_ = np.sqrt(R_ ** 2 + q * q - 2 * R_ * q * np.cos(an)); near_ = np.where((R_ >= q * np.cos(an)) & (np.abs(an) < .05), 0., near_); dd = np.where(R_ > 0, np.hypot(near_, dz), 9.); out = min(out, float(dd.min()) * h)
    return out
def by_pose(names, side): return [i for i, s in enumerate(SOL) if s["pose"] in names and s["side"] in (side, "*")]
def put(p, yaw, v, r, h=None, spear=None, clear=(.34, .15, .30, .15), amp=1., b_=None, sashi=None, turn=None):
    """try to place soldier variant v; False if he or his spear would touch the camera or the arrow. clear = body-cam, body-arrow, spear-cam, spear-arrow"""
    s = SOL[v]; A_ = s['side'] == 'A'; h = h or r.normal(1.0, .045 if not A_ else .062); h = float(np.clip(h, .90 if not A_ else .86, 1.10 if not A_ else 1.13)); M = rot(yaw); near = abs(p[1]) < 5; ek = (round(p[0] * 2), round(p[1] * 2)); _E.setdefault(ek, early(p) if s['side'] == 'B' else False); g0 = np.array([p[0], p[1], float(GZ(p[0], p[1]))]); new = []
    if _E[ek] and not DARK[v] and any(DARK[i] for i in by_pose([s['pose']], 'B')): return False
    hp = M @ (np.array(s.get("hat", (0, 0, 1.76))) * h) + g0; ck = (int(np.floor(hp[0])), int(np.floor(hp[1])))
    if any(abs(q[2] - hp[2]) < .16 and (q[0] - hp[0]) ** 2 + (q[1] - hp[1]) ** 2 < (.47 if near else .40) ** 2 for a_ in (-1, 0, 1) for b__ in (-1, 0, 1) for q in HT.get((ck[0] + a_, ck[1] + b__), ())): return False      # no hat inside another hat
    if near:
        hd = M @ (np.array(s.get("hat", (0, 0, 1.76))) * h) + g0; lean = hd[2] - .02
        for Q, m in ((C, clear[0]), (ARR, clear[1])):
            q = np.linalg.norm(Q[:, :2] - hd[:2], axis=1); dz = Q[:, 2] - lean; dist = np.where(dz > .08, np.hypot(np.maximum(q - .20, 0), dz - .08), np.maximum(q - .30, 0))
            if dist.min() < m: return False
            low = dz < .10
            if low.any() and q[low].min() < (.63 if Q is C else .44) + (.05 if s.get('outfit', {}).get('back') == 'mino' else 0): return False      # shoulders and capes are wider than the hat
    for a_, b__, w_ in (SIGHT if near else ()):      # the lens must see the man who looks up
        if a_[0] - .1 < hd[0] < b__[0] - .25 and abs((hd[1] - a_[1]) - (b__[1] - a_[1]) * (hd[0] - a_[0]) / (b__[0] - a_[0])) < w_ + (.14 if s['pose'] == 'SHOUT' else 0): return False
    for a_, u_, t0_, t1_, mk_, sk_ in (SWEEP if near else ()):
        v_ = hd[:2] - a_; t_ = v_ @ u_; e_ = abs(v_[0] * u_[1] - v_[1] * u_[0])
        if t0_ < t_ < t1_ and e_ < mk_: return False
    def add(g, d, k, bb, tn, cl):
        L = SPE[k]["len"]; w = g0 + g
        for a_, u_, t0_, t1_, mk_, sk_ in (SWEEP if near else ()):
            Z_ = (w - d * bb)[None] + d[None] * np.linspace(.8, L, 24)[:, None]; v_ = Z_[:, :2] - a_; t_ = v_ @ u_; e_ = v_[:, 0] * u_[1] - v_[:, 1] * u_[0]; on = (t_ > t0_ - .05) & (t_ < t1_ - .05)
            if on.any() and (np.abs(e_[on]).min() < sk_ or (e_[on].min() < 0 < e_[on].max())): return False
        if near:
            a0, a1 = w - d * bb, w + d * (L - bb); pad = 1.9 if SPE[k]["kind"] == "sashi" else 0
            if seg_dist(a0, a1, C).min() < cl[0] + pad or seg_dist(a0, a1, ARR).min() < cl[1] + min(pad, .4): return False
        new.append((p[0], p[1], *g, *d, bb, k, tn)); return True
    if s.get("spear"):
        d = M @ np.array(s["spear"]["dir"]); d = d + r.normal(0, .03 if not A_ else (.05 if r.random() < .7 else .16), 3) * [1, 1, 0] * (b_ is None); d /= np.linalg.norm(d); k = spear if spear is not None else int(KSP[r.integers(len(KSP))])
        if not add(M @ np.array(s["spear"]["grip"]) * h, d, k, b_ if b_ is not None else s["spear"]["b"] * h, r.random() * 6.283 if turn is None else turn, clear[2:]): return False
    ks = KSA[s["side"]]
    if ks and (r.random() < .13 if sashi is None else sashi) and s["pose"] not in ("FALL", "BLOCK", "DRAW", "NOCK", "DOWN", "CRAWL"): d = M @ np.array(s["back"]["d"]); add(M @ np.array(s["back"]["p"]) * h, d / np.linalg.norm(d), int(ks[r.integers(len(ks))]), .34, 100 + r.normal(0, .45), (.05, .05))
    HT.setdefault(ck, []).append(hp); m = len(men); men.append((p[0], p[1], yaw, h, v, r.random() * 6.283, r.uniform(.5, 1.5) * amp, r.uniform(1.6, 4.2), r.random(), 0 if s["side"] == "B" else 1)); spears.extend((*x, m) for x in new)
    return True
taken = []      # men placed by hand; the crowd keeps .55 m away
def free(P): 
    for q in taken: P = P[np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) > .56]
    return P
def by_hand(target, yaw, pose, side, r, off=(0, 0), **k):
    """man whose shaft passes exactly through the world point target"""
    v = [i for i in by_pose([pose], side)]; v = [i for i in v if not near_twin(target, i)] or v; v = int(v[r.integers(len(v))]); s = SOL[v]; M = rot(yaw); h = 1.; g = M @ np.array(s["spear"]["grip"]); d = M @ np.array(s["spear"]["dir"]); z = float(GZ(target[0], target[1])); t = (target[2] - z - g[2]) / d[2]; p = np.array(target[:2]) - (g + d * t)[:2]
    ok = put(p, yaw, v, r, h=h, **k); 
    if ok: taken.append(p)
    return ok, p, t
def crowd(P, face, mix, side, seed, amp=1., spread=.17):
    r = R(seed); names = list(mix); pr = np.array([mix[n] for n in names], float); pr /= pr.sum(); last = {}
    for p in P[np.argsort(np.hypot(P[:, 1], 0))]:
        for _ in range(11):
            nm = names[r.choice(len(names), p=pr)]; vs = by_pose([nm], side)
            if not vs: continue
            v = int(vs[r.integers(len(vs))]); key = (int(p[0] // 1.6), int(p[1] // 1.6))
            if _ < 9 and abs(p[1]) < 4 and 3 < p[0] < 26 and near_twin(p, v, 3.4): continue
            of = SOL[v]["outfit"]; nb = [w for a in (-1, 0, 1) for b in (-1, 0, 1) for w in last.get((key[0] + a, key[1] + b), ())]
            if _ < 7 and any(w == v or (of["back"] == "mino" and SOL[w]["outfit"]["back"] == "mino" and r.random() < .85) or (of["hat"], of["back"]) == (SOL[w]["outfit"]["hat"], SOL[w]["outfit"]["back"]) for w in nb): continue      # no twins next to each other
            if put(p, face + r.normal(0, spread) + (r.uniform(-1.1, 1.1) if r.random() < .06 else 0), v, r, amp=amp): last.setdefault(key, []).append(v); break
near = lambda P, a, b, w: np.interp(np.hypot(P[:, 1], 0), [0, w], [a, b])
# ------------------------------------------------ actors: men near the lens who move (work/ARMY/soldier.py ACT, core/army.py actors)
#   name, place of the feet, yaw, film frame of every key pose, which spear
ACTORS = [dict(name="TURNER", at=(14.62, .74), yaw=.10, f=(194, 209, 221, 231, 240, 253), spear=1), dict(name="LOWER", at=(16.98, -1.02), yaw=math.radians(47), f=(214, 234, 249, 261.5, 269, 281), spear=6), dict(name="LISTEN", at=(12.95, -.80), yaw=.12, f=(182, 195, 206, 216, 227, 240), spear=4), dict(name="WATCHER", at=(17.35, .80), yaw=-1.75, f=(218, 229, 238, 247, 256, 265), spear=2)]
for a in ACTORS:
    J = json.load(open(f"work/ARMY/data/act_{a['name']}.json")); a["keys"] = J["keys"]; US = J.get("u", list(range(6))); FS = a["f"]; a["f"] = [round(float(np.interp(u_, range(len(FS)), FS)), 2) for u_ in US]; k4 = int(np.argmin(np.abs(np.array(US) - 4))); M = rot(a["yaw"]); g0 = np.array([*a["at"], float(GZ(*a["at"]))]); a["z"] = float(g0[2]); taken += [np.array(a["at"])]; L = SPE[a["spear"]]["len"]
    for k_, f_ in zip(J["keys"], a["f"]): hd = M @ np.array(k_["hat"]) + g0; HT.setdefault((int(np.floor(hd[0])), int(np.floor(hd[1]))), []).append(hd); d = M @ np.array(k_["dir"]); w = M @ np.array(k_["grip"]) + g0; e0, e1 = w - d * k_["b"], w + d * (L - k_["b"]); c = C[int(np.argmin(np.abs(FR - f_)))]; print("actor", a["name"], "f", f_, "hat to lens %.2f" % np.linalg.norm(c - hd), "shaft to lens %.2f" % seg_dist(e0, e1, c[None])[0], "shaft to arrow %.2f" % seg_dist(e0, e1, np.linspace(PA.tip(f_), np.array(PA.tip(f_)) - [.9, 0, 0], 12)).min())
    if a["name"] == "LOWER":       # height of the shaft where it crosses the lane, frame by frame
        d = M @ np.array(J["keys"][k4]["dir"]); u = d[:2] / np.linalg.norm(d[:2]); SWEEP.append(((M @ np.array(J["keys"][k4]["grip"]) + g0)[:2] - u * .1, u, .2, 3.25, .30, .06)); out_ = []
        for f_ in range(236, 276, 3):
            t = float(np.interp(f_, a["f"], range(len(US)))); i_ = min(int(t), len(US) - 2); q_ = t - i_; mix = lambda n: np.array(J["keys"][i_][n]) * (1 - q_) + np.array(J["keys"][i_ + 1][n]) * q_; d = M @ mix("dir"); w = M @ mix("grip") + g0; h_ = -w[1] / d[1]; x_ = w + d * h_; F_ = int(np.argmin(np.abs(FR - f_))); tx = np.array(PA.tip(f_)); out_.append((f_, round(float(x_[0]), 2), round(float(x_[2]), 2), "tip", round(tx[0], 2), round(tx[2], 2), "lens", round(C[F_][0], 2), round(C[F_][2], 2)))
        print("lowered spear crosses the lane at (frame, x, z):", *out_, sep="\n   ")
SIGHT += [(C[int(np.argmin(np.abs(FR - f_)))][:2], np.array([17.25, .60]), .40) for f_ in range(228, 255, 3)]
json.dump(ACTORS, open(('work/ARMY/stage/' if ST else 'core/') + 'army_actors.json', 'w'))
def still(p, yaw, v, h, shaft=True, d=None, g=None):
    """places a man who does not move at all (amp 0: army.py gives him no sway) without any test; the caller has measured"""
    s = SOL[v]; M = rot(yaw); g0 = np.array([p[0], p[1], float(GZ(p[0], p[1]))]); hp = M @ (np.array(s["hat"]) * h) + g0; HT.setdefault((int(np.floor(hp[0])), int(np.floor(hp[1]))), []).append(hp); m = len(men); men.append((p[0], p[1], yaw, h, v, 1., 0., 2., .43, 0)); taken.append(np.asarray(p)[:2])
    if shaft: d = M @ np.array(s["spear"]["dir"]) if d is None else d; spears.append((p[0], p[1], *(M @ np.array(s["spear"]["grip"]) * h), *d, s["spear"]["b"] * h, KSP[3], 1., m))
kC, kA = (FR > 150) & (FR < 330), slice(149, 330); LC, AR = C[kC], np.concatenate([A_[kA], A_[kA] - [.45, 0, 0], A_[kA] - [.9, 0, 0]])
# 1) the shaft we duck under at f185: man on the left, rising to the right over the lane at x 7.55
T0 = np.array([7.55, 0., 2.085]); T1 = np.array([7.55, -.15, 2.172]); bst = None
for v in by_pose(["SLANT"], "B"):
    s = SOL[v]; d0 = np.array(s["spear"]["dir"]); yaw = -math.pi / 2 - math.atan2(d0[1], d0[0]); M = rot(yaw); d = M @ d0; h = .98; g = M @ np.array(s["spear"]["grip"]) * h; T = (T0 + T1) / 2; p = None
    zg = float(GZ(7.55, 1.6))
    for up in np.arange(0, .09, .005):
        T = (T0 + T1) / 2 + [0, 0, up]; t = (T[2] - zg - g[2]) / d[2]; p = T[:2] - (g + d * t)[:2]; a0 = np.array([*p, float(GZ(*p))]) + g; sl, sa = seg_dist(a0, a0 + d * 2.9, LC).min(), seg_dist(a0, a0 + d * 2.9, AR).min()
        if sl > .075 and sa > .062: break
    body = min(gap(v, p, yaw, h, LC), gap(v, p, yaw, h, AR)); print("near miss", v, SOL[v]["outfit"]["hat"], "at", p.round(2), "rises %.0f deg" % math.degrees(math.asin(d[2])), "shaft-lens %.3f shaft-arrow %.3f body %.2f" % (sl, sa, body))
    sc = min(sl, .08) + min(sa, .08)
    if bst is None or sc > bst[0]: bst = (sc, v, p, yaw, h, d, a0)
_, v, p, yaw, h, d, a0 = bst; still(p, yaw, v, h); u = d[:2] / np.linalg.norm(d[:2]); SWEEP.append((a0[:2] - u * .2, u, .1, 2.7, .42, .42))
# 2) under the brim, f205-215: two big straw hats reach over the lens
for X, sd, lab in ((10.90, 1, "left"), (10.50, -1, "right")):
    bst = None
    for v in [i for i in by_pose(["COLD", "LEAN", "BRACE", "TURN", "PORT"], "B") if SOL[i]["outfit"]["hat"] in ("straw", "wide", "cone")]:
        ht = np.array(SOL[v]["hat"]); Rz = HU[v]
        for yaw in np.arange(-sd * 2.0, sd * .61, sd * .2):
            M = rot(yaw); hw = M @ ht
            for ov in (.08, .13, .18, .23, .28, .34):        # hat centre this far beside the lens
                for zb in (1.68, 1.70, 1.72, 1.74, 1.77):
                    x_ = X; c = LC[np.argmin(np.abs(LC[:, 0] - x_))]; h = float((zb - GZ(x_, c[1] + sd * .4)) / ht[2])
                    if not .95 <= h <= 1.20: continue
                    p = np.array([x_, c[1] + sd * ov]) - (hw * h)[:2]
                    if any(np.hypot(*(q - p)) < .5 for q in taken): continue
                    gl = gap(v, p, yaw, h, LC); 
                    if gl < .085: continue
                    ga = gap(v, p, yaw, h, AR)
                    if ga < .055: continue
                    d = M @ np.array(SOL[v]["spear"]["dir"]); a1 = np.array([*p, float(GZ(*p))]) + M @ np.array(SOL[v]["spear"]["grip"]) * h; b_ = SOL[v]["spear"]["b"] * h; sl, sa = seg_dist(a1 - d * b_, a1 + d * 2.6, LC).min(), seg_dist(a1 - d * b_, a1 + d * 2.6, AR).min()
                    if sl < .14 or sa < .08: continue
                    sc = -ov - abs(gl - .11) * 2 - abs(zb - 1.71) * .8 + .15 * (SOL[v]["outfit"]["hat"] == "straw") + .05 * (SOL[v]["outfit"]["back"] == "mino")
                    if bst is None or sc > bst[0]: bst = (sc, v, p, yaw, h, gl, ga, sl, sa, ov, zb)
    if bst is None: print("under the brim", lab, "!! no place"); continue
    sc, v, p, yaw, h, gl, ga, sl, sa, ov, zb = bst; still(p, yaw, v, h); print("under the brim", lab, v, SOL[v]["pose"], SOL[v]["outfit"]["hat"], SOL[v]["outfit"]["back"], "feet", p.round(2), "yaw %.0f" % math.degrees(yaw), "h %.2f" % h, "hat centre %.2f beside the lens, rim z %.2f, lens clear %.3f arrow %.3f, shaft %.2f %.2f" % (ov, zb, gl, ga, sl, sa))
# men beside the corridor (lens 1.6 m high between them, x 10.5-16.5): faces, straw, wet leather at 40-60 cm. x, side, distance of the feet from the lens path, yaw, pose, back
r = R(77)
for X, sd, dist, yaw, pose, bk in ((10.7, 1, .74, -.35, "COLD", "mino"), (11.55, -1, .76, .75, "BRACE", None), (12.1, 1, .78, -.15, "TURN", None), (13.4, 1, .80, .05, "LEAN", "roll"), (13.95, -1, .76, .95, "COLD", "mino"), (15.05, -1, .78, .30, "TURN", None), (15.75, 1, .90, -.5, "LEAN", None), (16.05, -1, .80, .55, "LEAN", "bag")):
    c = C[int(np.argmin(np.abs(C[:, 0] - X) + (FR > 330) * 99))]; vs = [i for i in by_pose([pose], "B")]; r.shuffle(vs); vs.sort(key=lambda i: bk is not None and SOL[i]["outfit"]["back"] != bk); done = False
    for dd in (0, .05, .10, .16, .24):
        for v in [i for i in vs if not near_twin((X, 0), i)] or vs:
            for dx in (0, .12, -.12, .25):
                p = np.array([X + dx, c[1] + sd * (dist + dd)])
                if min(np.hypot(*(q - p)) for q in taken) < .60: continue
                if put(p, yaw + r.normal(0, .08), int(v), r, h=float(r.uniform(.96, 1.05)), clear=(.13, .10, .20, .10), sashi=False): done = True; taken.append(p); break
            if done: break
        if done: break
    print("corridor x", X, "left" if sd > 0 else "right", pose, SOL[v]["outfit"]["hat"], SOL[v]["outfit"]["back"], round(dist + dd, 2) if done else "!! no place")
# ------------------------------------------------ shafts that pass the lens on purpose (frame, side +1 = +Y = left, distance), and the torch bearers
r = R(7); cam = lambda f: C[int(np.argmin(np.abs(FR - f)))]
atx = lambda X: C[int(np.argmin(np.abs(C[:, 0] - X) + (FR > 330) * 99))]
for X, sd, dist, pose, yaw, tilt in ((7.5, 1, .30, "COLD", -.2, 0), (9.2, -1, .40, "TURN", .15, 0), (10.1, -1, .28, "LEAN", .2, 0), (11.1, 1, .15, "SLANT", .9, 1), (12.35, -1, .30, "BRACE", .3, 0), (13.6, 1, .34, "COLD", .2, 0), (14.5, -1, .27, "BRACE", .6, 0), (16.3, 1, .31, "PORT", -.2, 0), (19.0, 1, .26, "BRACE", .3, 0), (20.3, -1, .38, "SHOUT", -.1, 0), (21.5, -1, .28, "SLANT", -.8, 1), (22.7, 1, .46, "COLD", .25, 0)):
    c = atx(X); done = False
    for dd in (0, .03, .06, .10):
        for dx in (0, .15, -.15, .3, -.3, .5):
            for ya in (yaw, yaw + .4, yaw - .4, yaw + .8, yaw - .8, yaw + 1.2, yaw - 1.2):
                ok, p, t = by_hand(c + [dx, sd * (dist + dd), .03], ya, pose, "B", r, clear=(.13, .10, dist - .04, .10), sashi=False)
                if ok: done = True; break
            if done: break
        if done: break
    print("pass x", X, "f", int(FR[int(np.argmin(np.abs(C[:, 0] - X)))]), "left" if sd > 0 else "right", round(dist + dd, 2), pose, "ok" if done else "!! no place")
LATE, DEAD = [], set()
for n in [k for k in FT.FIRES if FT.FIRES[k]["kind"] == "torch"]:
    T = np.array(FT.FIRES[n]["at"], float); sd = "A" if T[0] > 60 else "B"; yaw = math.pi if sd == "A" else 0.; done = False
    for pose in (("PORT", "TURN", "COLD") if len(KTO) else ()):
        for ya in np.linspace(-.9, .9, 7):
            v = int(by_pose([pose], sd)[0]); s = SOL[v]; M = rot(yaw + ya); g = M @ np.array(s["spear"]["grip"]); d = M @ np.array(s["spear"]["dir"]); z = float(GZ(T[0], T[1])); t = (T[2] + .03 - z - g[2]) / d[2]; L = SPE[KTO[0]]["len"]
            m0, s0, H0 = len(men), len(spears), {k_: list(q_) for k_, q_ in HT.items()}
            if put(T[:2] - (g + d * t)[:2], yaw + ya, v, r, h=1., spear=int(KTO[int(n[1]) % len(KTO)]), b_=L - t, sashi=False, clear=(.2, .15, .25, .15)):
                done = True
                if n in ("T9", "T10"): LATE.append((men[m0:], spears[s0:], m0)); del men[m0:], spears[s0:]; HT.clear(); HT.update(H0)      # came in when the ranks were approved: they step in afterwards, nobody else changes
                else: taken.append(T[:2] - (g + d * t)[:2])
                if FT.FIRES[n].get("ghost"): DEAD.add(m0)
                break
        if done: break
    print("torch", n, T.round(2), "ok" if done else "!! no man")
# ------------------------------------------------ riders: officers above the hats (B, silhouettes against the fire) and before A's line
r = R(171)
for side, pts in (("B", ((13.4, 6.9), (14.9, 8.3), (19.6, -7.6), (21.3, 9.8), (22.2, -11.5), (9.5, -12.5), (17.0, 15.5), (12.0, 21.), (20.5, -21.), (-13.5, 9.5), (-15.2, 11.))), ("A", ((84.9, 7.1), (86.2, -7.8), (78.5, 16.2), (77.6, 19.), (79.2, -20.6), (81.2, 9.4), (80.1, 11.8), (82.0, 14.1), (81.0, -12.2), (79.6, -14.6), (82.4, 23.), (81.5, -26.), (80.8, -28.5), (90., 7.5), (93., -9.), (97., 14.), (101., -16.), (88., 33.), (91., -36.), (104., 9.)))):
    last = -1
    for x, y in pts:
        vs = [v for v in by_pose(["RIDE", "RIDE2"], side) if v != last]
        if not vs: continue
        v = int(vs[r.integers(len(vs))]); last = v
        if put(np.array([x, y]) + r.normal(0, .3, 2), (0 if side == "B" else math.pi) + r.normal(0, .28), v, r, amp=.5, sashi=r.random() < .5): taken += [np.array([x + d, y + e]) for d in (-.75, -.25, .25, .75) for e in (-.25, .25)]
# ------------------------------------------------ B's army, backs to us
def keepB(P, r):
    g = noise2(P, 5, .16); g2 = noise2(P, 9, .055); lane = np.interp(P[:, 0], [3, 8, 11, 23, 24.6], [1.0, .75, .0, .0, 1.3]); back = 3.0 + np.interp(np.abs(P[:, 1]), [2, 6], [0, 1]) * 4.2 * noise2(np.c_[P[:, 1], P[:, 1] * 0], 8, .26); front = 23.9 + 1.7 * (noise2(np.c_[P[:, 1], P[:, 1] * 0], 3, .22) - .5) * 2; front = np.where(np.abs(P[:, 1]) < 3, np.minimum(front, 23.4), front)
    y = np.abs(P[:, 1]); return (y > lane) & (P[:, 0] < front) & (P[:, 0] > back) & (r.random(len(P)) < np.where(y < 5, .97, np.clip((g - .22) * 5, 0, 1) * np.clip((g2 - .20) * 7, 0, 1)))
PB = dart((3.0, -64), (25.6, 64), 60000, lambda P: np.interp(np.abs(P[:, 1]), [0, 6, 64], [.66, .72, .95]), 11, keepB)
crowd(free(PB), 0., dict(BRACE=.22, LEAN=.12, TURN=.10, SHOUT=.13, STEP=.13, COLD=.12, PORT=.12, SLANT=.06), "B", 21)
nB0 = len(men)
for mm, ss, m0 in LATE:
    q = np.array(mm[0][:2]); DEAD |= {i for i in range(nB0) if math.hypot(men[i][0] - q[0], men[i][1] - q[1]) < .60}; k = len(men); men.extend(mm); spears.extend((*z_[:-1], z_[-1] - m0 + k) for z_ in ss)
print("late torch bearers", [tuple(np.round(l[0][0][:2], 2)) for l in LATE], "take the place of", [(int(i), tuple(np.round(men[i][:2], 2)), int(men[i][4])) for i in DEAD])
nB = len(men)
# front rank lowers its spears
# ------------------------------------------------ archers beside and behind B
r = R(31); P = dart((-9, -34), (2.4, 34), 900, lambda P: np.full(len(P), 1.5), 32, lambda P, r: (np.abs(P[:, 1]) > np.interp(P[:, 0], [-9, -3, 2.4], [1.3, 2.4, 3.4])) & (r.random(len(P)) < .5))
crowd(free(P), 0., dict(DRAW=.6, NOCK=.4), "B", 33)
P = dart((-28, -40), (-9, 40), 500, lambda P: np.full(len(P), 2.2), 34, lambda P, r: r.random(len(P)) < .6 * noise2(P, 35, .1)); crowd(free(P), 0., dict(NOCK=.2, TURN=.3, COLD=.3, LEAN=.2, STEP=.2), "B", 36, spread=.6)
nB2 = len(men)
# ------------------------------------------------ the melee behind the hero fighters: pairs
P = dart((26.5, -62), (46.5, 62), 5000, lambda P: np.interp(np.abs(P[:, 1]), [5, 30, 62], [2.3, 2.1, 2.3]), 41, lambda P, r: (np.abs(P[:, 1]) > np.interp(P[:, 0], [26, 30, 44, 47], [6., 6.4, 6.4, 5.])) & (r.random(len(P)) < np.clip((noise2(P, 42, .12) - .12) * 4, 0, 1)))
r = R(43); PR = [("CUT", "GUARD", 1.35), ("CUT", "BLOCK", 1.3), ("THRUST", "GUARD", 2.3), ("THRUST", "FALL", 2.2), ("BEAT", "SLANT", 3.0), ("CHARGE", "SLANT", 3.2), ("GUARD", "GUARD", 1.5), ("CUT", "FALL", 1.4), ("BEAT", "BLOCK", 2.4), ("CHARGE", "FALL", 2.4)]
for p in P:
    a, b, dist = PR[r.integers(len(PR))]; s = "B" if r.random() < .5 else "A"; o = "A" if s == "B" else "B"; yaw = (0 if s == "B" else math.pi) + r.normal(0, .55); d = np.array([math.cos(yaw), math.sin(yaw)]) * dist * r.uniform(.9, 1.1) / 2
    va, vb = by_pose([a], s), by_pose([b], o)
    if va: put(p - d, yaw, int(r.choice(va)), r, amp=2.5)
    if vb: put(p + d, yaw + math.pi + r.normal(0, .2), int(r.choice(vb)), r, amp=2.5)
# the ring round the hero fighters, |y| 1.8..10.5: pairs that face each other across the lane, runners, men down. Nothing within 1 m of the path.
FG = json.load(open('core/fighters.json'))["groups"]; HERO = np.array([[G["x"] + m[3] * math.cos(math.radians(G["rot"])) - m[4] * math.sin(math.radians(G["rot"])), G["y"] + m[3] * math.sin(math.radians(G["rot"])) + m[4] * math.cos(math.radians(G["rot"]))] for G in FG.values() for m in G["members"].values()] + [[31., -2.1], [31.2, 1.2]])
FIR = np.array([v["at"][:2] for v in FT.FIRES.values() if v["kind"] == "wood"]); here = []; reach = dict(THRUST=2.6, CHARGE=2.6, SLANT=2.6, RUN=2.4, CUT=1.5, GUARD=1.5, BEAT=1.6, KNEE=1.1)
def ok_at(p, yaw, pose, gap=1.0):
    q = p + np.array([math.cos(yaw), math.sin(yaw)]) * reach.get(pose, .9)
    return abs(p[1]) > (2.1 if 38.5 < p[0] < 46.5 else 1.55) and (min(abs(p[1]), abs(q[1])) > 1.05 and p[1] * q[1] > 0) and np.hypot(*(HERO - p).T).min() > gap and np.hypot(*(HERO - (p + q) / 2).T).min() > .75 and np.hypot(*(FIR - p).T).min() > 1.7 and (not here or np.hypot(*(np.array(here) - p).T).min() > .85)
def one(p, yaw, pose, side, r):
    vs = by_pose([pose], side)
    if vs and ok_at(p, yaw, pose) and put(p, yaw, int(r.choice(vs)), r, amp=2.5, clear=(.5, .5, .45, .45), sashi=r.random() < .18): here.append(p); return True
    return False
PR2 = PR + [("CUT", "DOWN", 1.35), ("THRUST", "DOWN", 2.1), ("DASH", "GUARD", 1.9), ("CUT", "KNEE", 1.3), ("DASH", "BLOCK", 1.8), ("BEAT", "DOWN", 2.2)]
r = R(143); n2 = 0
for (lo, hi, dm, sd) in (((25.6, -10.5), (47, 10.5), 2.15, 141),):
    P = dart(lo, hi, 2500, lambda P: np.interp(np.abs(P[:, 1]), [2, 5, 10], [1.8, 2.0, 2.3]), sd, lambda P, r: np.abs(P[:, 1]) > np.interp(P[:, 0], [25, 27, 44, 47], [3.2, 2.0, 2.0, 5.0]))
    for p in P[np.argsort(np.abs(P[:, 1]))]:
        for _ in range(14):
            a, b, dist = PR2[r.integers(len(PR2))]; s = "B" if r.random() < .5 else "A"; o = "A" if s == "B" else "B"; yaw = math.pi / 2 * (1 if r.random() < .5 else -1) + r.uniform(-.95, .95) if r.random() < .75 else (0 if s == "B" else math.pi) + r.normal(0, .5); d = np.array([math.cos(yaw), math.sin(yaw)]) * dist * r.uniform(.9, 1.1) / 2; y2 = yaw + math.pi + r.normal(0, .2)
            if not (by_pose([a], s) and by_pose([b], o) and ok_at(p - d, yaw, a) and ok_at(p + d, y2, b)): continue
            if one(p - d, yaw, a, s, r): one(p + d, y2, b, o, r); n2 += 1; break
# men still running in from both sides, thinner with distance; a few down or on one knee between them
P = dart((24.4, -40), (59.5, 40), 6000, lambda P: np.interp(np.abs(P[:, 1]), [2, 12, 40], [1.5, 1.9, 2.4]), 151, lambda P, r: (np.abs(P[:, 1]) > np.interp(P[:, 0], [24, 27, 47, 52, 60], [2.6, 2.4, 3.5, 7, 9])) & (r.random(len(P)) < np.where(P[:, 0] < 47, .55, np.interp(P[:, 0], [47, 60], [.42, .08])))); n3 = 0; HAVE = np.array([m[:2] for m in men[nB2:]])
for p in P:
    if np.hypot(*(HAVE - p).T).min() < 1.0: continue
    s = "B" if r.random() < np.interp(p[0], [26, 34, 46, 50], [.95, .6, .25, 0]) else "A"; pose = ("RUN", "DASH", "CHARGE", "KNEE", "DOWN", "CRAWL")[r.choice(6, p=(.30, .27, .19, .09, .08, .07) if p[0] < 47 else (.42, .36, .20, .02, 0, 0))]; n3 += one(p, (0 if s == "B" else math.pi) + (r.normal(0, .35) if pose not in ("DOWN", "CRAWL", "KNEE") else r.uniform(-2, 2)), pose, s, r)
print("melee ring: pairs", n2, "runners and fallen", n3)
nM = len(men)
# ------------------------------------------------ A's army behind him, faces to us
# units with gaps: every one has its own front, depth, density, arms and mood
r = R(251); UN = []
LANES = ((-23.5, 2.3), (14.5, 1.9), (-44., 3.), (37., 2.6))      # snow seen between the units, all the way back
for row, (x0, x1, y0) in enumerate(((79.5, 90., -66.), (92., 99.5, -70.), (102., 109., -72.))):
    y = y0 + r.uniform(0, 5)
    while y < -y0:
        w = r.uniform(5.5, 13.5); cx = r.uniform(x0, x1); mid = abs(y + w / 2) < 8
        if row == 0 and not mid: cx = (x0, x1)[len(UN) % 2] + r.uniform(-1.5, 1.5) * (1 if len(UN) % 2 else 1.) + (r.uniform(0, 3.5) if len(UN) % 2 == 0 else -r.uniform(0, 3.5))      # near, far, near ..
        if row == 0 and mid: cx = r.uniform(84.4, 86.)      # behind A: the closed dark ranks he stands against
        UN.append(dict(y0=y, y1=y + w, x=cx, dep=r.uniform(3.2, 8.5), sk=r.uniform(-.22, .22), den=r.uniform(.80, 1.) if mid else r.uniform(.55, 1.), kind=int(r.integers(5)) if not (row == 0 and mid) else 0, yaw=math.pi + r.normal(0, .10) + np.clip(y / 66, -1, 1) * .28, wob=r.uniform(.5, 1.6), sd=int(r.integers(1e6)))); y += w + (r.uniform(1.1, 3.6) if not mid else r.uniform(.5, 1.))
MIX = (dict(BRACE=.24, LEAN=.08, TURN=.06, SHOUT=.18, STEP=.12, COLD=.06, PORT=.14, SLANT=.12), dict(SHOUT=.4, BRACE=.35, STEP=.25), dict(SLANT=.3, STEP=.3, PORT=.25, SHOUT=.15), dict(COLD=.35, LEAN=.25, TURN=.15, BRACE=.25), dict(BRACE=.6, PORT=.4))
for u in UN:
    yc = (u["y0"] + u["y1"]) / 2; fx = lambda q: u["x"] + (q[:, 1] - yc) * u["sk"] + u["wob"] * (noise2(np.c_[q[:, 1], q[:, 1] * 0], u["sd"] % 997, .45) - .5) * 2
    P = dart((u["x"] - 3.5, u["y0"]), (u["x"] + u["dep"] + 3.5, u["y1"]), 2600, lambda P: np.full(len(P), (.72, .75, .79, .85, .74)[u["kind"]]), u["sd"], lambda P, r: (P[:, 0] > fx(P)) & (P[:, 0] < fx(P) + u["dep"] + 1.5 * (r.random(len(P)) - .5)) & (r.random(len(P)) < u["den"])); P = free(P)
    for ly, lw in LANES: P = P[np.abs(P[:, 1] - ly - (P[:, 0] - 85) * ly / 60) > lw * (1 + .25 * np.sin(P[:, 0] * 1.3 + ly))]
    P = P[(P[:, 0] < 89) | (np.abs(P[:, 1] - 2.5) > .75 + .25 * np.sin(P[:, 0]))]      # a loose gap: the gate house shows through
    if len(P):      # men stand in twos and threes, shoulder to shoulder, with gaps between: never one every 80 cm
        rw = R(u["sd"] + 5); la = rw.uniform(2.1, 3.1); ph = 6.283 * noise2(np.c_[P[:, 0], P[:, 1]], u["sd"] % 991, .22) * 1.6; P[:, 1] += .33 * np.sin(P[:, 1] * 6.283 / la + ph); P[:, 0] += rw.normal(0, .16, len(P)) - .75 * (rw.random(len(P)) < .10); keep = []
        for i in range(len(P)):
            if all((P[i, 0] - P[j, 0]) ** 2 + (P[i, 1] - P[j, 1]) ** 2 > .56 ** 2 for j in keep): keep.append(i)
        P = P[keep]
    if len(men) > nM and len(P): H_ = np.array([m[:2] for m in men[nM:]]); P = P[[np.hypot(*(H_ - p).T).min() > .7 for p in P]]
    if not len(P): continue
    front = P[:, 0] < fx(P) + .8
    if u["kind"] in (0, 1, 3):      # every third or fourth man of the first row is down on one knee or crouches behind his spear
        rk = R(u["sd"] + 7); lo = front & (rk.random(len(P)) < .30); vs = by_pose(["KNEE", "KNEE", "KBOW", "SLANT"], "A"); [put(p + np.array([-.25, 0]), u["yaw"] + rk.normal(0, .22), int(vs[rk.integers(len(vs))]), rk) for p in P[lo]]; P = P[~lo]; front = front[~lo]
    if u["kind"] in (2, 4) and front.sum() > 4:      # first row on one knee, spears up or levelled
        rk = R(u["sd"] + 1); vs = by_pose(["KNEE", "SLANT", "BLOCK"], "A"); [put(p, u["yaw"] + rk.normal(0, .15), int(vs[rk.integers(len(vs))]), rk) for p in P[front]]; P = P[~front]
    crowd(P, u["yaw"], MIX[u["kind"]], "A", u["sd"] + 2, amp=1.4, spread=.17 + .16 * (abs(yc) < 26))
# archers of A: loose groups before the line, most on one knee, a few standing between them
ra = R(263)
for yc, n_, x_, wd in ((6.6, 7, 82.6, 3.6), (-6.2, 6, 82.9, 3.2), (13.5, 6, 78.0, 4.4), (-15.0, 7, 78.8, 5.0), (26., 7, 79.5, 6.), (-29., 6, 78.5, 6.)):
    for k in range(n_):
        for _ in range(8):
            p = np.array([x_ + ra.normal(0, .55) + .10 * abs(k - n_ / 2), yc + (k - n_ / 2 + .5) * wd * 2 / n_ + ra.normal(0, .22)]); pose = ("KBOW", "KBOW", "KBOW", "NOCK", "DRAW", "KNEE")[ra.integers(6)]; vs = by_pose([pose], "A"); HV_ = np.array([m[:2] for m in men[nM:]] + [[0, 0]])
            if vs and np.hypot(*(HV_ - p).T).min() > .85 and abs(p[1]) > 2.6 and put(p, math.pi + ra.normal(0, .14) + np.clip(p[1] / 60, -.4, .4), int(vs[ra.integers(len(vs))]), ra): break
# single men between and before the units: messengers, men falling in, a few on one knee
P = dart((70, -60), (92, 60), 900, lambda P: np.full(len(P), 2.6), 257, lambda P, r: (np.abs(P[:, 1]) > np.interp(P[:, 0], [70, 80, 84], [22, 8, 8])) & (r.random(len(P)) < .16)); HAVE = np.array([m[:2] for m in men[nM:]])
rk = R(258); P = free(P)
for p in P:
    if np.hypot(*(HAVE - p).T).min() < .9: continue
    pose = ("RUN", "DASH", "TURN", "SHOUT", "KNEE", "STEP")[rk.integers(6)]; vs = by_pose([pose], "A"); put(p, math.pi + rk.normal(0, .5), int(vs[rk.integers(len(vs))]), rk)
P = dart((113, -105), (130, 105), 20000, lambda P: np.full(len(P), 1.4), 61, lambda P, r: (np.abs(P[:, 1]) > 7) & ((P[:, 0] < 117.5) | (P[:, 0] > 123.5)) & (r.random(len(P)) < np.clip((noise2(P, 62, .05) - .42) * 7, 0, 1))); crowd(free(P), math.pi, dict(BRACE=.4, SHOUT=.3, PORT=.3), "A", 63)
SKY = [(*C[int(np.argmin(np.abs(FR - f)))][:2], 80.0, 0.) for f in range(690, 768, 6)]
# ------------------------------------------------ tall war banners (nobori): cloth to leeward (+Y)
for lo, hi, n, sd, side, dmin in (((4, -60), (23, 60), 70, 71, 0, 3.4), ((84.5, -64), (110, 64), 56, 72, 1, 1.7), ((-24, -34), (-8, 34), 7, 73, 0, 6), ((113, -90), (118, 90), 16, 74, 1, 4)):
    P = dart(lo, hi, n * 14, lambda P: np.full(len(P), dmin), sd, lambda P, r: noise2(P, 75, .11) > .52); r = R(sd); vs = [i for i, f in enumerate(FLG) if f["side"] in (side, 2)]; P = P[r.permutation(len(P))[:n]]
    for p in P:
        k = int(vs[r.integers(len(vs))]); h = r.uniform(.74, 1.16); a, b = np.array([p[0], p[1], 0]), np.array([p[0], p[1], 5.2 * h])
        if abs(p[1]) < 4 and (seg_dist(a, b, C).min() < 1.1 or seg_dist(a, b + [0, .8, 0], C).min() < .9): continue
        if side == 1 and any(-1.2 < (cy + (ay - cy) * (p[0] + 0 - cx) / (ax - cx)) - p[1] < 1.9 for cx, cy, ax, ay in SKY): continue      # the sky behind A's helmet stays clear, seen from the lens in f690-790
        if side == 1: h = r.choice([r.uniform(.55, .8), r.uniform(.8, 1.05), r.uniform(1.05, 1.3)], p=(.4, .4, .2))
        lean = r.random() < .22; flags.append((p[0], p[1], r.normal(.15, .50), h, k, r.random() * 6.283, r.normal(0, .16 if lean else .05), r.normal(.03, .17 if lean else .06)))
OUT = ((-.59, 3.34), (2.18, 3.66), (-1.04, 5.06))      # DIRECTOR 21:47: the men with folded arms right behind B (f91-115) go; two spearmen in lamellar further back, half turned away
gone = [i for i in range(nB, nB2) if any(math.hypot(men[i][0] - x, men[i][1] - y) < .03 for x, y in OUT)]; DEAD |= set(gone); print("behind B: out", len(gone), "of", len(OUT))
for x, y, yaw, v, ks in ((-1.45, 6.05, .75, 2, 2), (2.35, 6.75, .55, 8, 5)):
    s = SOL[v]; M = rot(yaw); print("behind B: in", v, s["pose"], s["outfit"]["hat"], s["outfit"]["back"], "nearest", round(min(math.hypot(m_[0] - x, m_[1] - y) for i, m_ in enumerate(men) if i not in DEAD), 2)); men.append((x, y, yaw, 1.0, v, 1.7 * x, .8, 2.6, .31, 0)); spears.append((x, y, *(M @ np.array(s["spear"]["grip"])), *(M @ np.array(s["spear"]["dir"])), s["spear"]["b"], KSP[ks], 1., len(men) - 1))
# side A beside the warlord (f711-760, left of him): the man bowed under a hat like a boulder and the hooded one behind him give way to a kneeling archer and a standing spearman who show their faces
gone = [i for i in range(nM, len(men)) if any(math.hypot(men[i][0] - x, men[i][1] - y) < .03 for x, y in ((84.70, 1.74), (85.32, 1.71)))]; DEAD |= set(gone); print("beside A: out", len(gone), "of 2")
for x, y, yaw, v, ks in ((84.78, 1.86, math.pi - .12, 64, None), (85.42, 1.52, math.pi + .10, 24, 4)):
    s = SOL[v]; M = rot(yaw); print("beside A: in", v, s["pose"], s["outfit"]["hat"], s["outfit"]["back"], "nearest", round(min(math.hypot(m_[0] - x, m_[1] - y) for i, m_ in enumerate(men) if i not in DEAD), 2)); men.append((x, y, yaw, .99, v, 2.3 + x, .8, 2.9, .62, 1))
    if ks is not None and s.get("spear"): spears.append((x, y, *(M @ np.array(s["spear"]["grip"])), *(M @ np.array(s["spear"]["dir"])), s["spear"]["b"], KSP[ks], 1., len(men) - 1))
if DEAD: nw = np.cumsum([i not in DEAD for i in range(len(men))]) - 1; spears = [(*z_[:-1], int(nw[int(z_[-1])]) if z_[-1] >= 0 else z_[-1]) for z_ in spears if int(z_[-1]) not in DEAD]; men = [m for i, m in enumerate(men) if i not in DEAD]; nB, nB2, nM = (n_ - len(DEAD) for n_ in (nB, nB2, nM))
men = np.array(men, np.float32); spears = np.array(spears, np.float32); flags = np.array(flags, np.float32); np.savez_compressed(D_ + 'army_layout.npz', men=men, spears=spears, flags=flags)
print("B", nB, "archers", nB2 - nB, "melee", nM - nB2, "A", len(men) - nM, "spears", len(spears), "flags", len(flags))
# passes: spears close to the camera in B3 (for SOUND and CAM)
S0, S1 = spears[:, 2:5] + np.c_[spears[:, :2], GZ(spears[:, 0], spears[:, 1])], spears[:, 5:8]; k = (FR >= 140) & (FR <= 330); out = []
for i in np.where((np.abs(spears[:, 1]) < 4) & (spears[:, 0] < 30) & (spears[:, 0] > 2))[0]:
    L = SPE[int(spears[i, 9])]["len"]; a = S0[i] - S1[i] * spears[i, 8]; b = S0[i] + S1[i] * (L - spears[i, 8]); d_ = seg_dist(a, b, C[k]); j = d_.argmin()
    if d_[j] < 1.1: c = C[k][j]; t = np.clip((c - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); q = a + t * (b - a); out.append((int(FR[k][j]), round(float(d_[j]), 2), "left" if q[1] > c[1] else "right", round(float(q[0]), 2)))
out.sort(); json.dump(out, open('work/ARMY/stage/passes.json' if ST else 'work/ARMY/data/passes.json', 'w')); print("close spears", len(out), out)

# who is ever closer than 2.6 m (core/army.py TABLE[0], same rule as S.lod): merge.py keeps the heavy level 0 only for these. Order: layout.py, then merge.py
try:
    q = np.array([e["quat"] for e in sorted(d_film["f"], key=lambda e: e["n"])]); w, x, y, z = q.T; FW = -np.stack([2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)], 1); PM = np.c_[men[:, :2], GZ(men[:, 0], men[:, 1]) + 1.5]; dm = np.empty(len(PM))
    for i in range(0, len(PM), 1500): v = PM[i:i + 1500, None] - C[None]; dd = np.maximum(np.linalg.norm(v, axis=2) - .5, .02); dm[i:i + 1500] = np.where((v * FW[None]).sum(2) < -.8, dd * 6, dd).min(1)
    u0 = sorted({int(v) for v in men[dm < 2.85, 4]}); ua = sorted({int(v) for v in men[men[:, 0] >= 60, 4]}); u0a = sorted({int(v) for v in men[(dm < 2.85) & (men[:, 0] >= 60), 4]}); json.dump(dict(l0=u0, late=ua, late_l0=u0a), open('work/ARMY/data/l0_used.json', 'w')); print("level 0 needed by", len(u0), "of", len(SOL), "soldiers")
except NameError: pass
