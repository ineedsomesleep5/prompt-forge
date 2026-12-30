"""Build dressed soldiers. tools/q.py cpu -- --python work/ARMY/soldier.py -- i0,i1,..  [nosim]   -> work/ARMY/data/sol_<iii>.blend (4 levels) + .json"""
import sys, time, json; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np, parts as Q, apose as A, armour_kit as K, amats
from parts import *
S90 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])
# ---- who exists: (side, pose, seed)
RUN_ = ["RUN", "DASH", "KNEE", "DOWN", "CRAWL"]; RANK = ["BRACE", "LEAN", "TURN", "SHOUT", "STEP", "COLD", "SLANT", "PORT"]; MEL = ["THRUST", "BEAT", "CHARGE", "FALL", "CUT", "BLOCK", "GUARD"]
WHO = [("B", p, 100 + i + 40 * j) for j in range(2) for i, p in enumerate(RANK)] + [("B", p, 200 + i) for i, p in enumerate(["DRAW", "NOCK", "DRAW"])] + [("A", p, 300 + i) for i, p in enumerate(RANK)] + [("B", p, 400 + i) for i, p in enumerate(MEL)] + [("A", p, 500 + i) for i, p in enumerate(MEL)] + [("B", p, 181 + i) for i, p in enumerate(RANK)] + [("B", p, 411 + i) for i, p in enumerate(RUN_)] + [("A", p, 511 + i) for i, p in enumerate(RUN_)] + [("A", "RIDE", 601), ("A", "RIDE2", 602), ("A", "RIDE", 603), ("B", "RIDE", 604), ("B", "RIDE2", 605)] + [("A", "KBOW", 701), ("A", "KBOW", 703), ("A", "DRAW", 704), ("A", "NOCK", 706)]
CLO = dict(B=[(.072, .036, .027), (.070, .042, .029), (.056, .040, .030), (.066, .062, .058), (.118, .100, .078), (.056, .030, .026), (.040, .034, .031)], A=[(.030, .036, .050), (.054, .062, .076), (.030, .033, .040), (.17, .145, .115), (.026, .030, .041), (.066, .064, .064), (.040, .050, .074)])
ARM = dict(B=[(.020, .017, .017), (.060, .015, .011), (.040, .025, .017), (.024, .021, .021), (.052, .030, .018)], A=[(.020, .020, .023), (.021, .024, .034), (.032, .024, .019), (.024, .023, .024), (.040, .030, .024)])
# the men close to the lens in B3, chosen by hand: what one sees between hat and shoulders (parts.head)
HV = {0: "b", 1: "a", 2: "d", 3: "d", 5: "a", 6: "b", 8: "d", 9: "b", 10: "a", 11: "b", 12: "a", 13: "b", 14: "a", 15: "d", 41: "b", 42: "a", 43: "a", 44: "a", 45: "a", 48: "d"}
HATS = {7: "helm", 46: "helm", 12: "none", 44: "none"}
def outfit(i):
    side, pose, seed = WHO[i]; r = rng(seed); pick = lambda L: L[r.integers(len(L))]; u = r.random
    hk = ["cone", "bowl", "straw", "cone", "fuji", "straw", "wide", "cone", "helm", "bowl", "straw", "cone"][(i * 5 + (seed > 150)) % 12]; ar = u() < .82; o = dict(side=side, pose=pose, seed=seed, hat=hk, armour=ar, c1=pick(CLO[side]), c2=pick(CLO[side]), c3=pick(CLO[side]), a1=pick(ARM[side]), a2=pick(ARM[side]))
    o["tilt"] = (float(r.normal(4, 5)), float(r.normal(0, 5))); o["flap"] = u() < (.25 if seed % 5 in (3, 4) else .50); back = "quiver" if pose in ("DRAW", "NOCK", "KBOW") else ["mino", "roll", "none", "mino", "roll", "bag", "none"][(i * 3 + seed) % 7]; o["back"] = back; o["bag"] = back in ("bag",) or (back in ("none", "roll") and u() < .45); o["sword"] = u() < .75; o["gourd"] = u() < .35; o["fat"] = float(r.uniform(.95, 1.15)); o["snow"] = float(r.uniform(.35, .95)); o["lames"] = int(r.integers(4, 8)); o["ribs"] = u() < .25
    if i < 16 or 41 <= i < 49: o["armour"] = True      # ranks near the lens: lamellar or straw, no bare jackets
    if i in (17, 18): o.update(armour=True, ribs=True, c1=(.030, .033, .040), c2=(.036, .034, .036), c3=(.050, .046, .042), a1=(.024, .021, .021), a2=(.020, .017, .017))      # the archers behind B in f60-125: lacquered lamellar over blue-black cloth (a brown jacket read as bare skin)
    if i in HV: o["snow"] = float(r.uniform(.28, .62))
    if i in HATS: o["hat"] = HATS[i]
    if o["hat"] == "helm": o["flap"] = False
    o["flap"] = o["flap"] and i not in HV and r.random() < .35
    o["hv"] = "c" if o["hat"] == "helm" else HV.get(i, ("d" if r.random() < .6 else "b") if back == "mino" else "ab"[int(r.random() < .45)])
    if pose[:4] == "RIDE": o.update(hv="c" if seed in (601, 603, 605) else "b", hat=("helm", "bowl", "helm", "fuji", "helm")[seed - 601], armour=True, flap=True, back="none", bag=False, gourd=False, fat=1.1, snow=.6)
    return o
def assemble(o, m, q):
    mb = PB(); s = o["seed"]; r = rng(s + 7); c = o; info = {}
    jacket(mb, m, c["c1"], s, q, lo=.66 if not c["armour"] else .70, loose=not c["armour"]); sleeves(mb, m, c["c1"], s, c["fat"], q); legs(mb, m, c["c2"], s, q, c2=np.array(c["c3"]) * .7)
    if c["armour"]: do(mb, m, c["a1"], s, c["lames"], c["ribs"], q); kusazuri(mb, m, c["a1"], s, q=q, lace=tuple(np.array(c["c3"]) * .8)); splints(mb, m, c["a2"], s, q, lace=tuple(np.array(c["c3"]) * .7))
    if s % 3: splints(mb, m, c["a2"], s + 1, q, leg=True, lace=tuple(np.array(c["c3"]) * .7))
    sash(mb, m, c["c3"], s, q); head(mb, m, c["c3"] if s % 2 else c["c2"], s, q, gaze=c.get("gaze", (0, 0)), hat_=c["hat"] != "helm", hv=c.get("hv", "a"), c2=c["c1"], bare=c["hat"] == "none", mask_=c.get("mask")); h = hat(mb, m, c["hat"], (.185, .155, .112) if c["hat"] == "straw" else c["a2"], s, c["tilt"], q); info.update(h)
    if c["flap"] and c["hat"] not in ("helm", "none"): flap(mb, m, c["c2"], s, q, h["R"], c["tilt"], L=r.uniform(.15, .22))
    st = (.200, .168, .124) if s % 2 else (.150, .128, .098)
    if c["back"] == "mino": mino(mb, m, st, s, q, c["armour"], lo=r.uniform(.90, 1.06))
    if c["back"] == "roll": roll(mb, m, st if s % 2 else c["c2"], s, q, bool(s % 2), c["armour"], z=r.uniform(1.17, 1.25), tilt=r.normal(0, .12))
    if c["back"] == "quiver": quiver(mb, m, (.035, .022, .016), s, q)
    if c["bag"]: ricebag(mb, m, CLO[c["side"]][4] if s % 2 else c["c1"], s, q, 1 if s % 4 < 2 else -1, c["armour"])
    if c["sword"]: sword(mb, m, c["a1"], s, q)
    if c["gourd"]: gourd(mb, m, s, q)
    return mb, info
def held(o, H, Wp, m, q):
    """gloves, sword, bow: already in pose space -> list of (V, F, mat, col)"""
    out = []; r = rng(o["seed"] + 3); g = np.array([.055, .038, .025]) * r.uniform(.6, 1.6)
    for s in "RL": h = np.array(H[s]); t = HANDS[s + 't']; v = HANDS[s + 'v']; out.append((v @ h[:3, :3].T + h[:3, 3], np.c_[t, t[:, 2]], m['leather'], g))
    if "sword" in Wp:
        p, d, sp = Wp["sword"]; p, d = np.array(p), np.array(d); e = nz(np.cross(d, [.3, .9, .1])); f = np.cross(d, e); t = np.linspace(0, 1, 24 if q == 0 else 5); C = p + d * (.10 + .70 * t)[:, None] + f * (.022 * (2 * t - 1) ** 2 - .022)[:, None]; w = np.interp(t, [0, .93, 1], [.0155, .0115, .001])[:, None]
        P = np.stack([C + f * w, C + e * .0034 + f * w * .3, C - f * w, C - e * .0034 + f * w * .3], 1); i = np.arange(P.shape[0] * 4).reshape(-1, 4); i = np.c_[i, i[:, :1]]; out.append((P.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m['iron'], np.array([.42, .43, .45])))
        a = np.arange(12) / 12 * 6.2832
        for (z0, z1, R1, mt, cc) in ((-.20, .085, .0165, 'cloth', (.028, .025, .026)), (.088, .096, .038, 'iron', (.06, .05, .042))):
            P = np.stack([p + d * z + (e * np.cos(a)[:, None] * .75 + f * np.sin(a)[:, None]) * R for z, R in ((z0, .001), (z0, R1), (z1, R1), (z1, .001))]); i = np.arange(48).reshape(4, 12); i = np.c_[i, i[:, :1]]; out.append((P.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m[mt], np.array(cc)))
    if "bow" in Wp:
        p, d, sp = Wp["bow"]; p, d = np.array(p), np.array(d); drawn = o["pose"] == "DRAW"; RH = np.array(H["R"]); pull = RH[:3, :3] @ [0, -.02, -.07] + RH[:3, 3]; b = nz((pull if drawn else p + np.array([-.1, .5, 0])) - p); b = nz(b - d * b.dot(d)); t = np.linspace(-1, 1, 60 if q == 0 else 9); up = np.where(t > 0, 1.35, .76); k = .42 if drawn else .20; z = t * up * (.93 if drawn else 1); x = k * np.abs(t) ** 2.0 - (.10 if not drawn else .14) * sst(.72, 1, np.abs(t)); C = p + d * z[:, None] + b * x[:, None]; mb = K.MB(); K.tube(mb, m['wood'], C, .0135, k=8 if q == 0 else 4, step=.03 if q == 0 else .3)
        n0 = pull if drawn else (C[0] + C[-1]) / 2 + b * .01; K.tube(mb, m['cord'], [C[0], C[0] * .5 + n0 * .5, n0], .0016, k=4, step=.2, sm=0); K.tube(mb, m['cord'], [n0, C[-1] * .5 + n0 * .5, C[-1]], .0016, k=4, step=.2, sm=0)
        if drawn: K.tube(mb, m['wood'], [pull, p - b * .06], .004, k=5, step=.2)
        off = 0
        for v, f, mi in zip(mb.v, mb.f, mb.m): out.append((v, f - off, mb.mats[mi[0]], np.array([.055, .028, .018] if mi[0] == 0 else [.3, .27, .22]))); off += len(v)
    return out
def simulate(X, F, pin, body, frames=20):
    """Blender cloth: a little too much cloth, gravity, body inside. X posed start"""
    s = bpy.context.scene; me = bpy.data.meshes.new("c"); me.from_pydata(X.tolist(), [], [list(dict.fromkeys(f)) for f in F.tolist()]); o = bpy.data.objects.new("c", me); s.collection.objects.link(o); g = o.vertex_groups.new(name="pin"); w = np.round(pin, 2)
    for x in np.unique(w):
        if x > 0: g.add(np.nonzero(w == x)[0].tolist(), float(x), 'REPLACE')
    bm = bpy.data.meshes.new("b"); bm.from_pydata(body[0].tolist(), [], body[1].tolist()); bo = bpy.data.objects.new("b", bm); s.collection.objects.link(bo); d = bo.modifiers.new("d", 'DECIMATE'); d.ratio = .18; bo.modifiers.new("c", 'COLLISION'); bo.collision.thickness_outer = .006; bo.collision.cloth_friction = 12
    c = o.modifiers.new("cl", 'CLOTH'); z = c.settings; z.quality = 5; z.mass = .35; z.tension_stiffness = 12; z.compression_stiffness = 6; z.shear_stiffness = 3; z.bending_stiffness = .6; z.vertex_group_mass = "pin"; z.pin_stiffness = 1; z.shrink_min = -.07; z.shrink_max = -.07; z.air_damping = 3; c.collision_settings.distance_min = .005; c.collision_settings.collision_quality = 2; c.point_cache.frame_start = 1; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): s.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; R = np.zeros(len(X) * 3); e.vertices.foreach_get('co', R); R = R.reshape(-1, 3); bpy.data.objects.remove(o); bpy.data.objects.remove(bo); d = np.linalg.norm(R - X, axis=1); print("  cloth moved median %.3f max %.3f" % (np.median(d), d.max())); bad = ~np.isfinite(d) | (d > .25); R[bad] = X[bad]; return R
def snowcap(V, F, seed, cover, cell=.0045, hmax=.024):
    """height field of settled snow on whatever looks up"""
    r = rng(seed + 77); T = np.concatenate([F[:, :3], F[F[:, 3] != F[:, 2]][:, [0, 2, 3]]]); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1) / 2; k = np.minimum(np.ceil(ar / cell ** 2 * 3).astype(int), 400) + 1; i = np.repeat(np.arange(len(T)), k); u, v = r.random(len(i)), r.random(len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]; P = P[P[:, 2] > .55]
    lo = P[:, :2].min(0) - .04; g = np.floor((P[:, :2] - lo) / cell).astype(int); sh = g.max(0) + 10; H = np.full(sh, -1.); np.maximum.at(H, (g[:, 0], g[:, 1]), P[:, 2]); ok = H > 0
    from scipy.ndimage import grey_closing, binary_opening, binary_closing
    H = np.where(ok, H, grey_closing(np.where(ok, H, 0), 3)); Hs = gaussian_filter(H, 1.4); gx, gy = np.gradient(gaussian_filter(H, .8), cell); sl = np.hypot(gx, gy); xy = np.stack(np.meshgrid(np.arange(sh[0]), np.arange(sh[1]), indexing='ij'), -1) * cell + lo; q3 = np.concatenate([xy, Hs[..., None]], -1); n1 = fbm(q3, seed, 7, 3); n2 = fbm(q3, seed + 1, 34, 3); lee = r.random() * 6.28; wd = (xy[..., 0] * math.cos(lee) + xy[..., 1] * math.sin(lee)) * 1.2
    n3 = fbm(q3, seed + 2, 95, 3); n4 = fbm(q3 * [1, 1, .3], seed + 3, 17, 3); keep = (H > .6) & (sl < 1.15 + .5 * n2) & (n1 * .72 + n2 * .46 + n3 * .10 + wd < cover - .38); keep = binary_opening(keep, iterations=1); keep = binary_closing(keep, iterations=1) & (H > .6); ds = gaussian_filter(np.where(keep, distance_transform_edt(keep) - .5, .5 - distance_transform_edt(~keep)).clip(-6, 60), 1.35) * cell; w = np.clip(ds / .020, 0, 1); th = hmax * (.45 + .55 * cover) * np.clip(.80 + .75 * n1 + .45 * n2 + .55 * (1 - 2 * np.abs(n4)) + .30 * n3, .18, 2.2) * np.sqrt(1 - (1 - w) ** 2); th = np.where(ds > 0, np.maximum(th, 0), np.maximum(ds * .9, -.007))
    Hd = H.copy(); dk = maximum_filter(np.where(keep, H, -9.), 5); Hd = np.where(~keep & (dk > 0) & (dk - H > .012 + 3.6 * cell), dk, H); top = np.where(keep, np.maximum(Hs, H) * .5 + H * .5, Hd) + th
    pos = ds > 0; ok_ = (dk > 0) | keep; q = (pos[:-1, :-1] | pos[1:, :-1] | pos[1:, 1:] | pos[:-1, 1:]) & ok_[:-1, :-1] & ok_[1:, :-1] & ok_[1:, 1:] & ok_[:-1, 1:]; hh = np.stack([top[:-1, :-1], top[1:, :-1], top[1:, 1:], top[:-1, 1:]]); q &= (hh.max(0) - hh.min(0)) < .05
    idx = np.arange(sh[0] * sh[1]).reshape(sh); Fq = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[q]; u, inv = np.unique(Fq, return_inverse=True); X = np.concatenate([xy, top[..., None]], -1).reshape(-1, 3)[u]; return X, inv.reshape(-1, 4), np.clip(1 - w.ravel()[u] * 1.6, 0, 1)
def tomesh(name, V, F, mi, mats, at):
    me = bpy.data.meshes.new(name); tri = F[:, 3] == F[:, 2]; cnt = np.where(tri, 3, 4); st = np.r_[0, np.cumsum(cnt)[:-1]]; keep = np.ones(F.shape, bool); keep[tri, 3] = False; li = F[keep]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li.astype('i')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', st.astype('i')); me.update(calc_edges=True); me.polygons.foreach_set('material_index', mi.astype('i')); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for m in mats: me.materials.append(m)
    for k, v in at.items(): ve = v.ndim == 2; a = me.attributes.new(k, 'FLOAT_VECTOR' if ve else 'FLOAT', 'POINT'); a.data.foreach_set('vector' if ve else 'value', v.astype('f').ravel())
    me.validate(); return me
def hwv(X, k, W, n):
    """how much of a turn of the head every vertex follows; held things 0, snow like the nearest cloth"""
    h = W[:, BN.index("head")] + .45 * W[:, BN.index("neck")]; return np.r_[h, np.zeros(n - k), h[cKDTree(X[:k]).query(X[n:])[1]]] if len(X) > n else np.r_[h, np.zeros(n - k)]
def make(i, sim=True, levels=((0, None), (0, 42000), (1, 7000), (1, 1500))):
    t0 = time.time(); o = outfit(i); levels = ((0, None), (0, 60000), (1, 16000), (1, 3600)) if o["pose"][:4] == "RIDE" else levels; m = amats.all_(); D, H, Wp = A.asolve(A.APOSES[o["pose"]]); M = np.array([np.array(D[b]) for b in BN]); body = np.einsum('vb,bij,vj->vi', BW, M[:, :3, :3], BV) + BW @ M[:, :3, 3]; res = {}; raw = {}
    for q in (0, 1):
        mb, info = assemble(o, m, q); R = np.concatenate(mb.v); F = np.concatenate(mb.f); W = np.concatenate(mb.bw); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); X = np.einsum('vb,bij,vj->vi', W, M[:, :3, :3], R) + W @ M[:, :3, 3]; mi = np.concatenate(mb.m)
        if mb.strands: a_, N_, sg_, w_ = mb.strands; B__ = X[a_:a_ + N_ * sg_ * 3].reshape(N_, sg_, 3, 3); d_ = nz(B__[:, :, 2] - B__[:, :, 0]) * w_; mid_ = (B__[:, :, 0] + B__[:, :, 2]) / 2; B__[:, :, 0] = mid_ - d_; B__[:, :, 2] = mid_ + d_
        mats = list(mb.mats); C = np.concatenate(mb.c); wear = np.concatenate(mb.w); rn = np.concatenate(mb.r); uv = np.concatenate(mb.uv); g = np.concatenate(mb.grp)
        if q == 0 and sim:
            k = np.nonzero(g)[0]; mp = -np.ones(len(X), int); mp[k] = np.arange(len(k)); Fk = mp[F[(mp[F] >= 0).all(1)]]; z = R[k]; arm = W[k][:, [BN.index(b + s) for b in ("upperarm.", "forearm.") for s in "LR"]].sum(1); fo = W[k][:, [BN.index("forearm." + s) for s in "LR"]].sum(1); isarm = np.abs(z[:, 0]) > .165; leg = (z[:, 2] < .66) | False
            pin = np.where(isarm, np.maximum(1 - sst(.0, .5, arm), sst(.55, .9, fo)), np.where(z[:, 2] > (1.03 if o['armour'] else 1.40), 1., np.where((np.abs(z[:, 2] - 1.035) < .02) & (z[:, 2] > .9), 1., np.where(z[:, 2] < .40, 1., 0.)))); 
            try: X[k] = simulate(X[k], Fk, pin, (body, BT))
            except Exception as e: print("!! cloth failed", e)
        hv = held(o, H, Wp, m, q); n = len(X); mounted = o["pose"][:4] == "RIDE"
        if mounted: import horse; hv = hv + [(v @ S90, f, m[k_], c) for v, f, k_, c in horse.horse(o["seed"], o["side"], q)]
        for v, f, mt, c in hv:
            if mt not in mats: mats.append(mt)
            X = np.r_[X, v]; R = np.r_[R, v]; F = np.r_[F, f + n]; mi = np.r_[mi, np.full(len(f), mats.index(mt))]; C = np.r_[C, np.broadcast_to(c, (len(v), 3))]; wear = np.r_[wear, np.full(len(v), .3)]; rn = np.r_[rn, np.full(len(v), .5)]; uv = np.r_[uv, v[:, :2]]; n += len(v)
        if mounted: hh_ = np.concatenate([np.zeros(len(g))] + [np.zeros(len(v)) for v, *_ in held(o, H, Wp, m, q)] + [sst(.40, .84, v[:, 0]) * (v[:, 2] > 1.05) for v, *_ in horse.horse(o["seed"], o["side"], q)])
        nz_ = n; sv, sf, sd = snowcap(*((X, F) if mounted else (X[:len(g)], F[(F < len(g)).all(1)])), o["seed"], o["snow"], cell=(.0045 if q == 0 else .014) * (1.7 if mounted else 1)); mats.append(m['snow']); X = np.r_[X, sv]; R = np.r_[R, sv]; F = np.r_[F, sf + n]; mi = np.r_[mi, np.full(len(sf), len(mats) - 1)]; C = np.r_[C, np.full((len(sv), 3), .75)]; wear = np.r_[wear, sd]; rn = np.r_[rn, np.zeros(len(sv))]; uv = np.r_[uv, sv[:, :2]]
        raw[q] = tomesh(f"AS_{i:03d}_q{q}", X @ S90.T, F, mi, mats, dict(rco=R, pc=C, wear=wear, rnd=rn, cuv=np.c_[uv, uv[:, :1] * 0], oz=X[:, 2], **({"hw": hwv(X, len(g), W, nz_)} | ({"hh": np.r_[hh_, hh_[cKDTree(X[:nz_]).query(X[nz_:])[1]]]} if mounted else {}) if q == 0 else {}))); hd = np.array(D["head"]); hc = hd[:3, :3] @ [0, -.022, 1.70] + hd[:3, 3]; print(f"  {i} q{q} {len(F)} faces, snow {len(sf)}, {time.time()-t0:.0f}s", flush=True)
    obs = []
    for l, (q, nf) in enumerate(levels):
        me = raw[q]
        if nf and len(me.polygons) > nf:
            t = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(t); d = t.modifiers.new("d", 'DECIMATE'); me.calc_loop_triangles(); d.ratio = nf / len(me.loop_triangles); d.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
        me.name = f"AS_{i:03d}_{l}"; ob = bpy.data.objects.new(f"AS_{i:03d}_{l}", me); obs.append(ob)
    s = dict(pose=o["pose"], side=o["side"], top=float(hc[2] + .10), hat=(S90 @ hc).tolist(), faces=[len(x.data.polygons) for x in obs], outfit={k: v for k, v in o.items() if k in ("hat", "back", "armour", "flap", "hv")} | {k: [round(float(x), 3) for x in o[k]] for k in ("c1", "c2", "c3")})
    if "spear" in Wp: p, d, w = Wp["spear"]; s["spear"] = dict(grip=(S90 @ np.array(p + d * w["R"])).tolist(), dir=(S90 @ np.array(d)).tolist(), b=float(w["R"] - (w["butt"] or 0)))
    ch = M[BN.index("chest")]; nk_ = ch[:3, :3] @ [0, -.005, 1.50] + ch[:3, 3]; s["neck"] = dict(p=(S90 @ nk_).tolist(), z=(S90 @ ch[:3, 2]).tolist(), y=(S90 @ (-ch[:3, 0])).tolist()); b0 = ch[:3, :3] @ [0, .19, 1.22] + ch[:3, 3]; s["back"] = dict(p=(S90 @ b0).tolist(), d=(S90 @ (ch[:3, :3] @ nz(np.array([0, .10, 1.])))).tolist()); print(i, s["pose"], s["faces"], f"{time.time()-t0:.0f}s", flush=True); return obs, s
# ---- actors: men near the lens who move. One mesh, positions of several key poses as attributes p1..pn (core/army.py blends them), the spear stays a rigid object
def B_(base, **k): d = dict(A.APOSES[base]); d.update(k); return d
def spd(base, **k): return dict(A.APOSES[base]["spear"], **k)
SPW = dict(A.APOSES["COLD"]["spear"], p=(.25, .13, 0), d=(.01, .05, 1), R=1.40, L=1.16)      # held on the left: the face stays free
ACT = {
 # head turns after the arrow: looks over his right shoulder at the lens, follows the point forward
 "TURNER": (dict(side="B", pose="BRACE", seed=124), dict(hv="b", mask=True, hat="cone", flap=False, back="mino", armour=True, bag=False, gourd=False, snow=.55, tilt=(5, -3), gaze=(-16, 2)), [
    B_("BRACE", head=(10, 10, 0)), B_("BRACE", head=(-45, 6, -3), chest=(-6, 5, 1), spine=(-3, 4, 0), pelvis_r=(-14, 5, 0)), B_("BRACE", head=(-104, 2, -6), chest=(-19, 4, 0), spine=(-12, 4, 0), pelvis_r=(-20, 5, 0)), B_("BRACE", head=(-115, 0, -7), chest=(-21, 4, 0), spine=(-13, 4, 0), pelvis_r=(-21, 5, 0)), B_("BRACE", head=(-68, 0, -4), chest=(-13, 4, 0), spine=(-7, 4, 0), pelvis_r=(-17, 5, 0)), B_("BRACE", head=(-20, 2, 0), chest=(-1, 5, 0), spine=(0, 4, 0))]),
 # lowers his spear across the lane; the arrow slips over it
 "LOWER": (dict(side="B", pose="SLANT", seed=127), dict(hv="a", mask=True, hat="bowl", flap=False, back="roll", armour=True, bag=False, gourd=True, snow=.5, tilt=(6, 4), gaze=(10, 0)), [
    B_("SLANT", spear=spd("SLANT", p=(.20, -.20, 1.10), d=(.10, .08, 1), R=.22, L=.60), pelvis=(0, 0, .86), head=(20, -6, 0), chest=(-2, -2, 2)), B_("SLANT", spear=spd("SLANT", p=(.16, -.20, 1.08), d=(.42, .09, .91), R=.25, L=.68), pelvis=(0, 0, .845), head=(22, -3, 0), chest=(-3, 1, 2)), B_("SLANT", spear=spd("SLANT", p=(.12, -.20, 1.06), d=(.66, .10, .75), R=.28, L=.75), pelvis=(0, 0, .825), head=(24, 1, 0), chest=(-4, 4, 2)), B_("SLANT", spear=spd("SLANT", p=(.08, -.20, 1.04), d=(.85, .10, .53), R=.30, L=.82), pelvis=(.01, 0, .81), head=(26, 4, 0), chest=(-5, 6, 2)), B_("SLANT", spear=spd("SLANT", p=(.06, -.20, 1.03), d=(.94, .09, .33), R=.32, L=.86), pelvis=(.02, 0, .80), head=(28, 6, 0), chest=(-6, 7, 2)), B_("SLANT", spear=spd("SLANT", p=(.06, -.19, 1.03), d=(.98, .08, .17), R=.32, L=.86), pelvis=(.03, 0, .79), head=(28, 6, 0), chest=(-6, 8, 2))]),
 # second one, right side, lifts his head and looks round to his left
 # left side: cold, eyes on the ground; lifts his head, finds the arrow, his eyes stay on it until it is past
 "WATCHER": (dict(side="B", pose="COLD", seed=136), dict(hv="a", mask=True, hat="bowl", flap=False, back="none", armour=True, bag=False, gourd=False, snow=.45, tilt=(-7, 2), gaze=(-9, 5)), [
    B_("COLD", spear=SPW, head=(-6, 27, 3)), B_("COLD", spear=SPW, head=(-24, 14, 1), chest=(-6, 11, 1)), B_("COLD", spear=SPW, head=(-52, -3, -2), chest=(-13, 7, 0), spine=(-5, 7, 0)), B_("COLD", spear=SPW, head=(-64, -9, -3), chest=(-16, 5, 0), spine=(-7, 6, 0)), B_("COLD", spear=SPW, head=(-46, -9, -2), chest=(-12, 5, 0), spine=(-5, 6, 0)), B_("COLD", spear=SPW, head=(-6, -4, 0), chest=(-3, 7, 1), spine=(-2, 7, 1))]),
 "LISTEN": (dict(side="B", pose="COLD", seed=133), dict(hv="b", mask=True, hat="straw", flap=False, back="roll", armour=True, bag=True, gourd=False, snow=.6, tilt=(3, 2), gaze=(14, 3)), [
    B_("COLD", head=(6, 24, 4)), B_("COLD", head=(34, 12, 3), chest=(4, 11, 2)), B_("COLD", head=(84, 3, 5), chest=(16, 8, 1), spine=(7, 8, 1), pelvis_r=(9, 6, 1)), B_("COLD", head=(105, -1, 5), chest=(21, 7, 0), spine=(11, 7, 1), pelvis_r=(11, 6, 1)), B_("COLD", head=(70, -3, 3), chest=(14, 7, 0), spine=(7, 7, 1), pelvis_r=(9, 6, 1)), B_("COLD", head=(24, -3, 1), chest=(4, 8, 0), spine=(2, 8, 1))]),
}
def actor(name, sim=True):
    """-> object ACT_<name> with p1..pn, dict"""
    t0 = time.time(); who, wear_, keys = ACT[name]; WHO.append((who["side"], who["pose"], who["seed"])); o = outfit(len(WHO) - 1); o.update(wear_); o.setdefault("lames", 5); m = amats.all_(); mb, info = assemble(o, m, 0)
    R = np.concatenate(mb.v); F = np.concatenate(mb.f); W = np.concatenate(mb.bw); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); mi = np.concatenate(mb.m); C = np.concatenate(mb.c); wear = np.concatenate(mb.w); rn = np.concatenate(mb.r); uv = np.concatenate(mb.uv); g = np.concatenate(mb.grp); mats = list(mb.mats); X0 = None; PK = []; SPK = []; dl = 0.; nb = len(R)
    SOLV = []; prev_ = {}
    for q_, key in enumerate(keys): log = []; D, H, Wp = A.asolve(key, log, prev_); print(name, q_, log, flush=True); SOLV.append(({k_: v_.copy() for k_, v_ in D.items()}, {k_: v_.copy() for k_, v_ in H.items()}, Wp["spear"]))
    def mixm(a_, b_, t_, h_=None):      # rigid blend that keeps the joint h_ on a straight line
        a_, b_ = SM.Matrix(a_), SM.Matrix(b_); h_ = SM.Vector(h_ if h_ is not None else (0, 0, 0)); R_ = a_.to_quaternion().slerp(b_.to_quaternion(), t_).to_matrix(); return SM.Matrix.Translation((a_ @ h_).lerp(b_ @ h_, t_)) @ R_.to_4x4() @ SM.Matrix.Translation(-h_)
    DENSE = []; US = []
    for q_ in range(len(keys) - 1):
        a_, b_ = SOLV[q_], SOLV[q_ + 1]; ang_ = max((lambda g_: min(g_, 360 - g_))(math.degrees(a_[0][k_].to_quaternion().rotation_difference(b_[0][k_].to_quaternion()).angle)) for k_ in ("head", "chest", "upperarm.L", "upperarm.R", "forearm.L", "forearm.R")); n_ = max(1, math.ceil(ang_ / 21))
        for j_ in range(n_): t_ = j_ / n_; sp_ = a_[2]; sq_ = b_[2]; DENSE.append(({k_: mixm(a_[0][k_], b_[0][k_], t_, J[k_][0] if k_ in J else None) for k_ in a_[0]}, {k_: mixm(a_[1][k_], b_[1][k_], t_, HANDS[k_ + 'v'].mean(0)) for k_ in a_[1]}, (sp_[0].lerp(sq_[0], t_), sp_[1].lerp(sq_[1], t_).normalized(), dict(sp_[2], R=sp_[2]["R"] * (1 - t_) + sq_[2]["R"] * t_)))); US.append(q_ + t_)
    DENSE.append(SOLV[-1]); US.append(len(keys) - 1); print(name, "dense keys", len(DENSE), flush=True)
    for q_, (D, H, sp_) in enumerate(DENSE):
        Wp = dict(spear=sp_); M = np.array([np.array(D[b]) for b in BN]); Am = np.einsum('vb,bij->vij', W, M[:, :3, :3]); tr = W @ M[:, :3, 3]; X = np.einsum('vij,vj->vi', Am, R + dl) + tr
        if q_ == 0 and sim:
            body = np.einsum('vb,bij,vj->vi', BW, M[:, :3, :3], BV) + BW @ M[:, :3, 3]; k = np.nonzero(g)[0]; mp = -np.ones(nb, int); mp[k] = np.arange(len(k)); Fk = mp[F[(mp[F] >= 0).all(1)]]; z = R[k]; arm = W[k][:, [BN.index(b + s) for b in ("upperarm.", "forearm.") for s in "LR"]].sum(1); fo = W[k][:, [BN.index("forearm." + s) for s in "LR"]].sum(1); isarm = np.abs(z[:, 0]) > .165
            pin = np.where(isarm, np.maximum(1 - sst(.0, .5, arm), sst(.55, .9, fo)), np.where(z[:, 2] > (1.03 if o['armour'] else 1.40), 1., np.where((np.abs(z[:, 2] - 1.035) < .02) & (z[:, 2] > .9), 1., np.where(z[:, 2] < .40, 1., 0.)))); Xs = X.copy(); Xs[k] = simulate(X[k], Fk, pin, (body, BT)); dl = np.linalg.solve(Am + np.eye(3) * 1e-6, (Xs - X)[..., None])[..., 0]; X = Xs
        if mb.strands: a_, N_, sg_, w_ = mb.strands; Y_ = X[a_:a_ + N_ * sg_ * 3].reshape(N_, sg_, 3, 3); d_ = nz(Y_[:, :, 2] - Y_[:, :, 0]) * w_; mid_ = (Y_[:, :, 0] + Y_[:, :, 2]) / 2; Y_[:, :, 0] = mid_ - d_; Y_[:, :, 2] = mid_ + d_
        hv = held(o, H, Wp, m, 0); XX = np.concatenate([X] + [v for v, f, mt, c in hv])
        if q_ == 0:
            n = nb; RR, FF, MI, CC, WE, RN, UV_ = [R], [F], [mi], [C], [wear], [rn], [uv]
            for v, f, mt, c in hv:
                if mt not in mats: mats.append(mt)
                RR.append(v); FF.append(f + n); MI.append(np.full(len(f), mats.index(mt))); CC.append(np.broadcast_to(c, (len(v), 3))); WE.append(np.full(len(v), .3)); RN.append(np.full(len(v), .5)); UV_.append(v[:, :2]); n += len(v)
            sv, sf, sd = snowcap(X, F, o["seed"], o["snow"], cell=.0040); mats.append(m['snow']); near_ = cKDTree(X).query(sv, 6)[1]; Ws = W[near_].mean(1); As = np.einsum('vb,bij->vij', Ws, M[:, :3, :3]); ts = Ws @ M[:, :3, 3]; Sr = np.linalg.solve(As, (sv - ts)[..., None])[..., 0]
            RR.append(sv); FF.append(sf + n); MI.append(np.full(len(sf), len(mats) - 1)); CC.append(np.full((len(sv), 3), .75)); WE.append(sd); RN.append(np.zeros(len(sv))); UV_.append(sv[:, :2]); hd = np.array(D["head"]); hc = hd[:3, :3] @ [0, -.022, 1.70] + hd[:3, 3]
        As = np.einsum('vb,bij->vij', Ws, M[:, :3, :3]); XX = np.r_[XX, np.einsum('vij,vj->vi', As, Sr) + Ws @ M[:, :3, 3]]; PK.append(XX @ S90.T); hd = np.array(D["head"]); mo = hd[:3, :3] @ [0, -.17, 1.585] + hd[:3, 3]; fw = hd[:3, :3] @ [0, -1, 0]
        p, d, w = Wp["spear"]; SPK.append(dict(grip=(S90 @ np.array(p + d * w["R"])).tolist(), dir=(S90 @ np.array(d)).tolist(), b=float(w["R"] - (w["butt"] or 0)), mouth=(S90 @ mo).tolist(), fwd=(S90 @ fw).tolist(), hat=(S90 @ (hd[:3, :3] @ np.array([0, -.022, 1.70]) + hd[:3, 3])).tolist()))
    fs_ = FF[-1]; el = lambda X_: np.linalg.norm(X_[fs_] - X_[np.roll(fs_, -1, 1)], axis=2).max(1); e0 = el(PK[0]); ks = np.all([el(X_) < 1.6 * e0 + .006 for X_ in PK], 0); FF[-1] = fs_[ks]; MI[-1] = MI[-1][ks]; print(name, "snow faces that would stretch, taken out:", int((~ks).sum()), "of", len(ks))      # snow that bridged two limbs tears when they part
    at = dict(rco=np.concatenate(RR), pc=np.concatenate(CC), wear=np.concatenate(WE), rnd=np.concatenate(RN), cuv=np.c_[np.concatenate(UV_), np.concatenate(UV_)[:, :1] * 0], oz=PK[0][:, 2]); [at.__setitem__(f"p{j}", PK[j]) for j in range(1, len(PK))]
    me = tomesh(f"ACT_{name}", PK[0], np.concatenate(FF), np.concatenate(MI), mats, at); print(name, len(me.polygons), "faces", f"{time.time()-t0:.0f}s", flush=True); return bpy.data.objects.new(f"ACT_{name}", me), dict(keys=SPK, side=o["side"], u=US)
if __name__ == "__main__":
    a = args(); sim = "nosim" not in a; reset()
    if a[0] in ACT:
        ob, s = actor(a[0], sim); f = P(f"work/ARMY/data/act_{a[0]}.blend"); bpy.data.libraries.write(f + ".tmp", {ob}, compress=False); os.replace(f + ".tmp", f); json.dump(s, open(f[:-6] + ".json", "w")); raise SystemExit
    ids = [int(x) for x in a[0].split(",")]
    for i in ids:
        obs, s = make(i, sim); f = P(f"work/ARMY/data/sol_{i:03d}.blend"); bpy.data.libraries.write(f + ".tmp", set(obs), compress=False); os.replace(f + ".tmp", f); json.dump(s, open(f[:-6] + ".json", "w")); [bpy.data.objects.remove(o) for o in obs]; bpy.data.orphans_purge(do_recursive=True)
