def ed(p, reps):
    s=open(p,encoding='utf8').read()
    for r in reps:
        a,b=r[:2]; n=r[2] if len(r)>2 else 1
        assert s.count(a)==n,(p,s.count(a),a[:100]); s=s.replace(a,b)
    open(p,'w',encoding='utf8').write(s)
ed('work/ARMY/soldier.py',[
 ('("B", "RIDE", 604), ("B", "RIDE2", 605)]','("B", "RIDE", 604), ("B", "RIDE2", 605)] + [("A", "KBOW", 701), ("A", "KBOW", 703), ("A", "DRAW", 704), ("A", "NOCK", 706)]'),
 ('B=[(.125, .034, .024), (.095, .045, .027), (.060, .040, .029), (.085, .078, .070), (.19, .155, .115), (.105, .026, .022), (.050, .034, .027)]','B=[(.072, .036, .027), (.070, .042, .029), (.056, .040, .030), (.066, .062, .058), (.118, .100, .078), (.056, .030, .026), (.040, .034, .031)]'),
 ('if pose in ("DRAW", "NOCK") else ["mino"','if pose in ("DRAW", "NOCK", "KBOW") else ["mino"'),
 ('    if i in HATS: o["hat"] = HATS[i]','    if i < 16 or 41 <= i < 49: o["armour"] = True      # ranks near the lens: lamellar or straw, no bare jackets\n    if i in HV: o["snow"] = float(r.uniform(.28, .62))\n    if i in HATS: o["hat"] = HATS[i]'),
 ('        nz_ = n; sv, sf, sd = snowcap(','        if mounted: hh_ = np.concatenate([np.zeros(len(g))] + [np.zeros(len(v)) for v, *_ in held(o, H, Wp, m, q)] + [sst(.40, .84, v[:, 0]) * (v[:, 2] > 1.05) for v, *_ in horse.horse(o["seed"], o["side"], q)])\n        nz_ = n; sv, sf, sd = snowcap('),
 ('oz=X[:, 2])); hd = np.array(D["head"]); hc = hd[:3, :3] @ [0, -.022, 1.70] + hd[:3, 3]; print(f"  {i} q{q}','oz=X[:, 2], **({"hw": hwv(X, len(g), W, nz_)} | ({"hh": np.r_[hh_, hh_[cKDTree(X[:nz_]).query(X[nz_:])[1]]]} if mounted else {}) if q == 0 else {}))); hd = np.array(D["head"]); hc = hd[:3, :3] @ [0, -.022, 1.70] + hd[:3, 3]; print(f"  {i} q{q}'),
 ('def make(i, sim=True','''def hwv(X, k, W, n):
    """how much of a turn of the head every vertex follows; held things 0, snow like the nearest cloth"""
    h = W[:, BN.index("head")] + .45 * W[:, BN.index("neck")]; return np.r_[h, np.zeros(n - k), h[cKDTree(X[:k]).query(X[n:])[1]]] if len(X) > n else np.r_[h, np.zeros(n - k)]
def make(i, sim=True'''),
 ('for k, v in o.items() if k in ("hat", "back", "armour", "flap")})','for k, v in o.items() if k in ("hat", "back", "armour", "flap", "hv")} | {k: [round(float(x), 3) for x in o[k]] for k in ("c1", "c2", "c3")})'),
 ('    ch = M[BN.index("chest")]; b0 =','    ch = M[BN.index("chest")]; nk_ = ch[:3, :3] @ [0, -.005, 1.50] + ch[:3, 3]; s["neck"] = dict(p=(S90 @ nk_).tolist(), z=(S90 @ ch[:3, 2]).tolist(), y=(S90 @ (-ch[:3, 0])).tolist()); b0 ='),
 (' "TURNER": (dict(side="B", pose="BRACE", seed=124), dict(hat="cone",',' "TURNER": (dict(side="B", pose="BRACE", seed=124), dict(hv="b", mask=True, hat="cone",'),
 (' "LOWER": (dict(side="B", pose="SLANT", seed=127), dict(hat="bowl", flap=True,',' "LOWER": (dict(side="B", pose="SLANT", seed=127), dict(hv="a", mask=False, hat="bowl", flap=False,'),
 (' "LISTEN": (dict(side="B", pose="COLD", seed=133), dict(hat="straw", flap=False, back="roll", armour=False,',''' # left side: cold, eyes on the ground; lifts his head, finds the arrow, his eyes stay on it until it is past
 "WATCHER": (dict(side="B", pose="COLD", seed=136), dict(hv="a", mask=True, hat="bowl", flap=False, back="none", armour=True, bag=False, gourd=False, snow=.45, tilt=(-7, 2), gaze=(-9, 5)), [
    B_("COLD", spear=SPW, head=(-6, 27, 3)), B_("COLD", spear=SPW, head=(-24, 14, 1), chest=(-6, 11, 1)), B_("COLD", spear=SPW, head=(-52, -3, -2), chest=(-13, 7, 0), spine=(-5, 7, 0)), B_("COLD", spear=SPW, head=(-64, -9, -3), chest=(-16, 5, 0), spine=(-7, 6, 0)), B_("COLD", spear=SPW, head=(-46, -9, -2), chest=(-12, 5, 0), spine=(-5, 6, 0)), B_("COLD", spear=SPW, head=(-6, -4, 0), chest=(-3, 7, 1), spine=(-2, 7, 1))]),
 "LISTEN": (dict(side="B", pose="COLD", seed=133), dict(hv="b", mask=True, hat="straw", flap=False, back="roll", armour=True,'''),
 ('ACT = {','SPW = dict(A.APOSES["COLD"]["spear"], p=(.25, .13, 0), d=(.01, .05, 1), R=1.40, L=1.16)      # held on the left: the face stays free\nACT = {'),
])
ed('work/ARMY/apose.py',[(' "NOCK": B(',''' "KBOW": B(pelvis=(-.04, 0, .50), pelvis_r=(-62, 3, 0), spine=(-3, 1, 0), chest=(-5, -3, 0), head=(66, 2, 0), footL=(.36, .06, -24, 0), footR=(-.36, -.14, -78, 60), kneeL=(1, .1, .2), kneeR=(.45, -.9, -.7),
    bow=SP((.54, .10, 1.17), (.18, -.22, 1), L=0), freeR=B(p=(-.17, -.02, 1.21), d=(.1, .1, 1)), elbowR=(-1, -.2, .15), elbowL=(.0, .6, -1)),
 "NOCK": B(''')])
# hats: real spread of sizes, broken and sagging brims
ed('work/ARMY/parts.py',[
 ('Rr *= r.uniform(.95, 1.06); Hh *= r.uniform(.92, 1.08)','Rr *= r.uniform(.80, 1.08) if kind != "helm" else 1.; Hh *= r.uniform(.80, 1.18) if kind != "helm" else 1.; rb = rng(seed + 91)'),
 ("T = np.maximum(T, .004); z = prof(T)","""T = np.maximum(T, .004)
    if kind != 'helm':       # bites out of the rim, frayed or snapped; T = share of the radius
        for _ in range(int(rb.integers(0, 4))):
            a0, w0, dp = rb.uniform(-np.pi, np.pi), rb.uniform(.05, .26), rb.uniform(.05, .24); u_ = np.abs((A - a0 + np.pi) % (2 * np.pi) - np.pi) / w0; jag = fbm(np.stack([A * 9, A * 0, A * 0], -1), seed + 50 + _, 2.2, 3); T = T * (1 - dp * sst(1.15, .75, u_ + .35 * jag) * (1 + .5 * jag) * T ** 5)
    z = prof(T)"""),
 ("    for _ in range(r.integers(1, 5)): p = np.array([*(r.uniform(-.8","""    if kind != 'helm':       # the rim hangs, one side is bent; a snapped panel
        X[..., 2] -= rb.uniform(.0, .022) * np.clip(np.cos(A - rb.random() * 6.28), 0, 1) ** 2 * T ** 4 + (.010 if kind == 'straw' else .003) * np.abs(fbm(np.stack([np.cos(A) * 2.2, np.sin(A) * 2.2, T * .5], -1), seed + 60, 1.4, 2)) * T ** 5
        if rb.random() < .30: a0 = rb.uniform(-2.8, 2.8); u_ = A - a0; k_ = sst(0, .02, u_) * sst(.85, .35, u_) * sst(.45, 1., T); X[..., 2] -= rb.uniform(.015, .035) * k_
    for _ in range(r.integers(1, 5)): p = np.array([*(r.uniform(-.8"""),
])
# settled snow: clods, wind ridges, crumbled edge
ed('work/ARMY/soldier.py',[
 ('keep = (H > .6) & (sl < 1.15 + .5 * n2) & (n1 * .55 + n2 * .33 + wd < cover - .38)','n3 = fbm(q3, seed + 2, 95, 3); n4 = fbm(q3 * [1, 1, .3], seed + 3, 17, 3); keep = (H > .6) & (sl < 1.15 + .5 * n2) & (n1 * .72 + n2 * .46 + n3 * .10 + wd < cover - .38)'),
 ('* (.75 + .6 * n1 + .25 * n2) * np.sqrt','* np.clip(.80 + .75 * n1 + .45 * n2 + .55 * (1 - 2 * np.abs(n4)) + .30 * n3, .18, 2.2) * np.sqrt'),
 ('hmax=.022','hmax=.024')])
# banners
ed('work/ARMY/props.py',[
 ('B=[(.105, .043, .029), (.23, .195, .150), (.085, .050, .036), (.105, .098, .092)], A=[(.055, .078, .150), (.27, .25, .215)','B=[(.066, .036, .029), (.120, .102, .078), (.056, .042, .034), (.070, .066, .063)], A=[(.040, .050, .078), (.150, .140, .122)'),
 ('(2.1, 1.75, 1.35)','(1.30, 1.15, .98)'),
 ('x.inputs[0].default_value = .60;','k.set(x.inputs[0], k.m("MULTIPLY_ADD", k.ss(n1, .38, .70), .30, .12));'),
 ("(2 + i % 3 if small else 1 + i % 3)","(2 + i % 3)"),("r.uniform(1.04, 1.09)) if not furl","r.uniform(1.07, 1.14)) if not furl")])
