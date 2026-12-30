p='work/ARMY/soldier.py'; s=open(p,encoding='utf8').read()
# head gets the gaze
s=s.replace("""head(mb, m, c["c3"] if s % 2 else c["c2"], s, q); h = hat(""","""head(mb, m, c["c3"] if s % 2 else c["c2"], s, q, gaze=c.get("gaze", (0, 0))); h = hat(""")
i=s.index('if __name__ == "__main__":')
s=s[:i]+'''# ---- actors: men near the lens who move. One mesh, positions of several key poses as attributes p1..pn (core/army.py blends them), the spear stays a rigid object
def B_(base, **k): d = dict(A.APOSES[base]); d.update(k); return d
def spd(base, **k): return dict(A.APOSES[base]["spear"], **k)
ACT = {
 # head turns after the arrow: looks over his right shoulder at the lens, follows the point forward
 "TURNER": (dict(side="B", pose="BRACE", seed=121), dict(hat="cone", flap=False, back="mino", armour=True, bag=False, gourd=False, snow=.55, tilt=(5, -3), gaze=(-16, 2)), [
    B_("BRACE", head=(10, 10, 0)), B_("BRACE", head=(-24, 6, -2), chest=(-2, 5, 1), spine=(0, 4, 0)), B_("BRACE", head=(-60, 1, -5), chest=(-13, 4, 0), spine=(-7, 4, 0), pelvis_r=(-15, 5, 0)), B_("BRACE", head=(-66, 0, -5), chest=(-16, 4, 0), spine=(-9, 4, 0), pelvis_r=(-16, 5, 0)), B_("BRACE", head=(-36, 1, -3), chest=(-9, 4, 0), spine=(-4, 4, 0), pelvis_r=(-14, 5, 0)), B_("BRACE", head=(-8, 2, 0), chest=(1, 5, 0), spine=(1, 4, 0))]),
 # lowers his spear across the lane; the arrow slips over it
 "LOWER": (dict(side="B", pose="SLANT", seed=127), dict(hat="bowl", flap=True, back="roll", armour=True, bag=False, gourd=True, snow=.5, tilt=(6, 4), gaze=(10, 0)), [
    B_("SLANT", spear=spd("SLANT", p=(.20, -.20, 1.10), d=(.10, .08, 1), R=-.20, L=.26), pelvis=(0, 0, .86), head=(20, -6, 0), chest=(-2, -2, 2)), B_("SLANT", spear=spd("SLANT", p=(.16, -.20, 1.08), d=(.42, .09, .91), R=-.18, L=.32), pelvis=(0, 0, .845), head=(22, -3, 0), chest=(-3, 1, 2)), B_("SLANT", spear=spd("SLANT", p=(.12, -.20, 1.06), d=(.66, .10, .75), R=-.16, L=.37), pelvis=(0, 0, .825), head=(24, 1, 0), chest=(-4, 4, 2)), B_("SLANT", spear=spd("SLANT", p=(.08, -.20, 1.04), d=(.85, .10, .53), R=-.14, L=.42), pelvis=(.01, 0, .81), head=(26, 4, 0), chest=(-5, 6, 2)), B_("SLANT", spear=spd("SLANT", p=(.06, -.20, 1.03), d=(.94, .09, .33), R=-.12, L=.44), pelvis=(.02, 0, .80), head=(28, 6, 0), chest=(-6, 7, 2)), B_("SLANT", spear=spd("SLANT", p=(.06, -.19, 1.03), d=(.98, .08, .17), R=-.12, L=.44), pelvis=(.03, 0, .79), head=(28, 6, 0), chest=(-6, 8, 2))]),
 # second one, right side, lifts his head and looks round to his left
 "LISTEN": (dict(side="B", pose="COLD", seed=133), dict(hat="straw", flap=False, back="roll", armour=False, bag=True, gourd=False, snow=.6, tilt=(3, 2), gaze=(14, 3)), [
    B_("COLD", head=(6, 24, 4)), B_("COLD", head=(18, 14, 3), chest=(0, 11, 2)), B_("COLD", head=(44, 4, 4), chest=(6, 8, 1), spine=(2, 8, 1)), B_("COLD", head=(58, -1, 4), chest=(10, 7, 0), spine=(4, 7, 1)), B_("COLD", head=(40, -3, 3), chest=(6, 7, 0), spine=(3, 7, 1)), B_("COLD", head=(16, -3, 1), chest=(2, 8, 0), spine=(1, 8, 1))]),
}
def actor(name, sim=True):
    """-> object ACT_<name> with p1..pn, dict"""
    t0 = time.time(); who, wear_, keys = ACT[name]; WHO.append((who["side"], who["pose"], who["seed"])); o = outfit(len(WHO) - 1); o.update(wear_); o.setdefault("lames", 5); m = amats.all_(); mb, info = assemble(o, m, 0)
    R = np.concatenate(mb.v); F = np.concatenate(mb.f); W = np.concatenate(mb.bw); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); mi = np.concatenate(mb.m); C = np.concatenate(mb.c); wear = np.concatenate(mb.w); rn = np.concatenate(mb.r); uv = np.concatenate(mb.uv); g = np.concatenate(mb.grp); mats = list(mb.mats); X0 = None; PK = []; SPK = []; dl = 0.; nb = len(R)
    for q_, key in enumerate(keys):
        log = []; D, H, Wp = A.asolve(key, log); print(name, q_, log, flush=True); M = np.array([np.array(D[b]) for b in BN]); Am = np.einsum('vb,bij->vij', W, M[:, :3, :3]); tr = W @ M[:, :3, 3]; X = np.einsum('vij,vj->vi', Am, R + dl) + tr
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
            RR.append(sv); FF.append(sf + n); MI.append(np.full(len(sf), len(mats) - 1)); CC.append(np.full((len(sv), 3), .75)); WE.append(sd); RN.append(np.zeros(len(sv))); UV_.append(sv[:, :2]); hd = np.array(D["head"]); hc = hd[:3, :3] @ [0, -.022, 1.76] + hd[:3, 3]
        As = np.einsum('vb,bij->vij', Ws, M[:, :3, :3]); XX = np.r_[XX, np.einsum('vij,vj->vi', As, Sr) + Ws @ M[:, :3, 3]]; PK.append(XX @ S90.T); hd = np.array(D["head"]); mo = hd[:3, :3] @ [0, -.17, 1.585] + hd[:3, 3]; fw = hd[:3, :3] @ [0, -1, 0]
        p, d, w = Wp["spear"]; SPK.append(dict(grip=(S90 @ np.array(p + d * w["R"])).tolist(), dir=(S90 @ np.array(d)).tolist(), b=float(w["R"] - (w["butt"] or 0)), mouth=(S90 @ mo).tolist(), fwd=(S90 @ fw).tolist(), hat=(S90 @ (hd[:3, :3] @ np.array([0, -.022, 1.76]) + hd[:3, 3])).tolist()))
    at = dict(rco=np.concatenate(RR), pc=np.concatenate(CC), wear=np.concatenate(WE), rnd=np.concatenate(RN), cuv=np.c_[np.concatenate(UV_), np.concatenate(UV_)[:, :1] * 0], oz=PK[0][:, 2]); [at.__setitem__(f"p{j}", PK[j]) for j in range(1, len(PK))]
    me = tomesh(f"ACT_{name}", PK[0], np.concatenate(FF), np.concatenate(MI), mats, at); print(name, len(me.polygons), "faces", f"{time.time()-t0:.0f}s", flush=True); return bpy.data.objects.new(f"ACT_{name}", me), dict(keys=SPK, side=o["side"])
'''+'''if __name__ == "__main__":
    a = args(); sim = "nosim" not in a; reset()
    if a[0] in ACT:
        ob, s = actor(a[0], sim); f = P(f"work/ARMY/data/act_{a[0]}.blend"); bpy.data.libraries.write(f + ".tmp", {ob}, compress=False); os.replace(f + ".tmp", f); json.dump(s, open(f[:-6] + ".json", "w")); raise SystemExit
    ids = [int(x) for x in a[0].split(",")]
'''+s[s.index("    for i in ids:\n        obs, s = make"):]
open(p,'w',encoding='utf8').write(s)
