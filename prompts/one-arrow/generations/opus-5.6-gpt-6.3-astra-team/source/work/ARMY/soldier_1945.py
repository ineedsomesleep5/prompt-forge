"""Build dressed soldiers. tools/q.py cpu -- --python work/ARMY/soldier.py -- i0,i1,..  [nosim]   -> work/ARMY/data/sol_<iii>.blend (4 levels) + .json"""
import sys, time, json; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np, parts as Q, apose as A, armour_kit as K, amats
from parts import *
S90 = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.]])
# ---- who exists: (side, pose, seed)
RUN_ = ["RUN", "DASH", "KNEE", "DOWN", "CRAWL"]; RANK = ["BRACE", "LEAN", "TURN", "SHOUT", "STEP", "COLD", "SLANT", "PORT"]; MEL = ["THRUST", "BEAT", "CHARGE", "FALL", "CUT", "BLOCK", "GUARD"]
WHO = [("B", p, 100 + i + 40 * j) for j in range(2) for i, p in enumerate(RANK)] + [("B", p, 200 + i) for i, p in enumerate(["DRAW", "NOCK", "DRAW"])] + [("A", p, 300 + i) for i, p in enumerate(RANK)] + [("B", p, 400 + i) for i, p in enumerate(MEL)] + [("A", p, 500 + i) for i, p in enumerate(MEL)] + [("B", p, 181 + i) for i, p in enumerate(RANK)] + [("B", p, 411 + i) for i, p in enumerate(RUN_)] + [("A", p, 511 + i) for i, p in enumerate(RUN_)] + [("A", "RIDE", 601), ("A", "RIDE2", 602), ("A", "RIDE", 603), ("B", "RIDE", 604), ("B", "RIDE2", 605)]
CLO = dict(B=[(.125, .034, .024), (.095, .045, .027), (.060, .040, .029), (.085, .078, .070), (.19, .155, .115), (.105, .026, .022), (.050, .034, .027)], A=[(.026, .038, .080), (.050, .066, .098), (.030, .033, .040), (.17, .145, .115), (.022, .030, .058), (.066, .064, .064), (.040, .050, .074)])
ARM = dict(B=[(.020, .017, .017), (.060, .015, .011), (.040, .025, .017), (.024, .021, .021), (.052, .030, .018)], A=[(.020, .020, .023), (.021, .024, .034), (.032, .024, .019), (.024, .023, .024), (.040, .030, .024)])
def outfit(i):
    side, pose, seed = WHO[i]; r = rng(seed); pick = lambda L: L[r.integers(len(L))]; u = r.random
    hk = ["cone", "bowl", "straw", "cone", "fuji", "straw", "wide", "cone", "helm", "bowl", "straw", "cone"][(i * 5 + (seed > 150)) % 12]; ar = u() < .82; o = dict(side=side, pose=pose, seed=seed, hat=hk, armour=ar, c1=pick(CLO[side]), c2=pick(CLO[side]), c3=pick(CLO[side]), a1=pick(ARM[side]), a2=pick(ARM[side]))
    o["tilt"] = (float(r.normal(4, 5)), float(r.normal(0, 5))); o["flap"] = u() < .72; back = "quiver" if pose in ("DRAW", "NOCK") else ["mino", "roll", "none", "mino", "roll", "bag", "none"][(i * 3 + seed) % 7]; o["back"] = back; o["bag"] = back in ("bag",) or (back in ("none", "roll") and u() < .45); o["sword"] = u() < .75; o["gourd"] = u() < .35; o["fat"] = float(r.uniform(.95, 1.15)); o["snow"] = float(r.uniform(.35, .95)); o["lames"] = int(r.integers(4, 8)); o["ribs"] = u() < .25
    if pose[:4] == "RIDE": o.update(hat=("helm", "bowl", "helm", "fuji", "helm")[seed - 601], armour=True, flap=True, back="none", bag=False, gourd=False, fat=1.1, snow=.6)
    return o
def assemble(o, m, q):
    mb = PB(); s = o["seed"]; r = rng(s + 7); c = o; info = {}
    jacket(mb, m, c["c1"], s, q, lo=.66 if not c["armour"] else .70, loose=not c["armour"]); sleeves(mb, m, c["c1"], s, c["fat"], q); legs(mb, m, c["c2"], s, q, c2=np.array(c["c3"]) * .7)
    if c["armour"]: do(mb, m, c["a1"], s, c["lames"], c["ribs"], q); kusazuri(mb, m, c["a1"], s, q=q, lace=tuple(np.array(c["c3"]) * .8)); splints(mb, m, c["a2"], s, q, lace=tuple(np.array(c["c3"]) * .7))
    if s % 3: splints(mb, m, c["a2"], s + 1, q, leg=True, lace=tuple(np.array(c["c3"]) * .7))
    sash(mb, m, c["c3"], s, q); head(mb, m, c["c3"] if s % 2 else c["c2"], s, q); h = hat(mb, m, c["hat"], (.185, .155, .112) if c["hat"] == "straw" else c["a2"], s, c["tilt"], q); info.update(h)
    if c["flap"] and c["hat"] != "helm": flap(mb, m, c["c2"], s, q, h["R"], c["tilt"], L=r.uniform(.15, .22))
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
def snowcap(V, F, seed, cover, cell=.0045, hmax=.022):
    """height field of settled snow on whatever looks up"""
    r = rng(seed + 77); T = np.concatenate([F[:, :3], F[F[:, 3] != F[:, 2]][:, [0, 2, 3]]]); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1) / 2; k = np.minimum(np.ceil(ar / cell ** 2 * 3).astype(int), 400) + 1; i = np.repeat(np.arange(len(T)), k); u, v = r.random(len(i)), r.random(len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]; P = P[P[:, 2] > .55]
    lo = P[:, :2].min(0) - .04; g = np.floor((P[:, :2] - lo) / cell).astype(int); sh = g.max(0) + 10; H = np.full(sh, -1.); np.maximum.at(H, (g[:, 0], g[:, 1]), P[:, 2]); ok = H > 0
    from scipy.ndimage import grey_closing, binary_opening, binary_closing
    H = np.where(ok, H, grey_closing(np.where(ok, H, 0), 3)); Hs = gaussian_filter(H, 1.4); gx, gy = np.gradient(gaussian_filter(H, .8), cell); sl = np.hypot(gx, gy); xy = np.stack(np.meshgrid(np.arange(sh[0]), np.arange(sh[1]), indexing='ij'), -1) * cell + lo; q3 = np.concatenate([xy, Hs[..., None]], -1); n1 = fbm(q3, seed, 7, 3); n2 = fbm(q3, seed + 1, 34, 3); lee = r.random() * 6.28; wd = (xy[..., 0] * math.cos(lee) + xy[..., 1] * math.sin(lee)) * 1.2
    keep = (H > .6) & (sl < 1.15 + .5 * n2) & (n1 * .55 + n2 * .33 + wd < cover - .38); keep = binary_opening(keep, iterations=1); keep = binary_closing(keep, iterations=1) & (H > .6); ds = gaussian_filter(np.where(keep, distance_transform_edt(keep) - .5, .5 - distance_transform_edt(~keep)).clip(-6, 60), 1.35) * cell; w = np.clip(ds / .020, 0, 1); th = hmax * (.45 + .55 * cover) * (.75 + .6 * n1 + .25 * n2) * np.sqrt(1 - (1 - w) ** 2); th = np.where(ds > 0, np.maximum(th, 0), np.maximum(ds * .9, -.007))
    Hd = H.copy(); dk = maximum_filter(np.where(keep, H, -9.), 5); Hd = np.where(~keep & (dk > 0) & (dk - H > .012), dk, H); top = np.where(keep, np.maximum(Hs, H) * .5 + H * .5, Hd) + th
    pos = ds > 0; ok_ = (dk > 0) | keep; q = (pos[:-1, :-1] | pos[1:, :-1] | pos[1:, 1:] | pos[:-1, 1:]) & ok_[:-1, :-1] & ok_[1:, :-1] & ok_[1:, 1:] & ok_[:-1, 1:]; hh = np.stack([top[:-1, :-1], top[1:, :-1], top[1:, 1:], top[:-1, 1:]]); q &= (hh.max(0) - hh.min(0)) < .05
    idx = np.arange(sh[0] * sh[1]).reshape(sh); Fq = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[q]; u, inv = np.unique(Fq, return_inverse=True); X = np.concatenate([xy, top[..., None]], -1).reshape(-1, 3)[u]; return X, inv.reshape(-1, 4), np.clip(1 - w.ravel()[u] * 1.6, 0, 1)
def tomesh(name, V, F, mi, mats, at):
    me = bpy.data.meshes.new(name); tri = F[:, 3] == F[:, 2]; cnt = np.where(tri, 3, 4); st = np.r_[0, np.cumsum(cnt)[:-1]]; keep = np.ones(F.shape, bool); keep[tri, 3] = False; li = F[keep]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li.astype('i')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', st.astype('i')); me.update(calc_edges=True); me.polygons.foreach_set('material_index', mi.astype('i')); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for m in mats: me.materials.append(m)
    for k, v in at.items(): ve = v.ndim == 2; a = me.attributes.new(k, 'FLOAT_VECTOR' if ve else 'FLOAT', 'POINT'); a.data.foreach_set('vector' if ve else 'value', v.astype('f').ravel())
    me.validate(); return me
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
        nz_ = n; sv, sf, sd = snowcap(*((X, F) if mounted else (X[:len(g)], F[(F < len(g)).all(1)])), o["seed"], o["snow"], cell=(.0045 if q == 0 else .014) * (1.7 if mounted else 1)); mats.append(m['snow']); X = np.r_[X, sv]; R = np.r_[R, sv]; F = np.r_[F, sf + n]; mi = np.r_[mi, np.full(len(sf), len(mats) - 1)]; C = np.r_[C, np.full((len(sv), 3), .75)]; wear = np.r_[wear, sd]; rn = np.r_[rn, np.zeros(len(sv))]; uv = np.r_[uv, sv[:, :2]]
        raw[q] = tomesh(f"AS_{i:03d}_q{q}", X @ S90.T, F, mi, mats, dict(rco=R, pc=C, wear=wear, rnd=rn, cuv=np.c_[uv, uv[:, :1] * 0], oz=X[:, 2])); hd = np.array(D["head"]); hc = hd[:3, :3] @ [0, -.022, 1.76] + hd[:3, 3]; print(f"  {i} q{q} {len(F)} faces, snow {len(sf)}, {time.time()-t0:.0f}s", flush=True)
    obs = []
    for l, (q, nf) in enumerate(levels):
        me = raw[q]
        if nf and len(me.polygons) > nf:
            t = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(t); d = t.modifiers.new("d", 'DECIMATE'); me.calc_loop_triangles(); d.ratio = nf / len(me.loop_triangles); d.use_collapse_triangulate = True; me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
        me.name = f"AS_{i:03d}_{l}"; ob = bpy.data.objects.new(f"AS_{i:03d}_{l}", me); obs.append(ob)
    s = dict(pose=o["pose"], side=o["side"], top=float(hc[2] + .10), hat=(S90 @ hc).tolist(), faces=[len(x.data.polygons) for x in obs], outfit={k: v for k, v in o.items() if k in ("hat", "back", "armour", "flap")})
    if "spear" in Wp: p, d, w = Wp["spear"]; s["spear"] = dict(grip=(S90 @ np.array(p + d * w["R"])).tolist(), dir=(S90 @ np.array(d)).tolist(), b=float(w["R"] - (w["butt"] or 0)))
    ch = M[BN.index("chest")]; b0 = ch[:3, :3] @ [0, .19, 1.22] + ch[:3, 3]; s["back"] = dict(p=(S90 @ b0).tolist(), d=(S90 @ (ch[:3, :3] @ nz(np.array([0, .10, 1.])))).tolist()); print(i, s["pose"], s["faces"], f"{time.time()-t0:.0f}s", flush=True); return obs, s
if __name__ == "__main__":
    a = args(); sim = "nosim" not in a; ids = [int(x) for x in a[0].split(",")]; reset()
    for i in ids:
        obs, s = make(i, sim); f = P(f"work/ARMY/data/sol_{i:03d}.blend"); bpy.data.libraries.write(f + ".tmp", set(obs), compress=False); os.replace(f + ".tmp", f); json.dump(s, open(f[:-6] + ".json", "w")); [bpy.data.objects.remove(o) for o in obs]; bpy.data.orphans_purge(do_recursive=True)
