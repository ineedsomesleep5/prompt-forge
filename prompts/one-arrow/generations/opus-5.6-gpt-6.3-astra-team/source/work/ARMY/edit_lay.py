exec(open('work/ARMY/edit_r2.py',encoding='utf8').read().split("ed('work/ARMY/soldier.py'")[0])
ed('work/ARMY/layout.py',[
 ("men, spears, flags = [], [], []      # rows",'''men, spears, flags = [], [], []      # rows
# who is seen in f60-160 (behind B, beside the string, first ranks): only dark dull men stand there
_W = [e for e in d_film["f"] if 60 <= e["n"] <= 160 and e["n"] % 6 == 0]; _WR = []
for e in _W: w, x, y, z = e["quat"]; _WR.append((np.array(e["loc"]), np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]), e["lens"]))
def early(p):
    if p[0] > 24: return False
    for c, M_, ln in _WR:
        q = (np.array([p[0], p[1], 1.4]) - c) @ M_
        if q[2] < -.3 and abs(q[0] / q[2]) * ln / 18 < 1.15 and -q[2] < 45: return True
    return False
DARK = [max(s["outfit"].get("c1", [0])) < .068 or (s["outfit"].get("back") == "mino" and max(s["outfit"].get("c1", [0])) < .08) for s in SOL]; _E = {}; HT = {}      # HT: hats already hung, 1 m cells'''),
 ("    s = SOL[v]; h = h or r.normal(1.0, .045); h = float(np.clip(h, .90, 1.10))","    s = SOL[v]; A_ = s['side'] == 'A'; h = h or r.normal(1.0, .045 if not A_ else .062); h = float(np.clip(h, .90 if not A_ else .86, 1.10 if not A_ else 1.13))"),
 ("    near = abs(p[1]) < 5;" if False else "M = rot(yaw); near = abs(p[1]) < 5;","M = rot(yaw); near = abs(p[1]) < 5; ek = (round(p[0] * 2), round(p[1] * 2)); _E.setdefault(ek, early(p) if s['side'] == 'B' else False);"),
 ("    if near:\n        hd = M @","    if _E[ek] and not DARK[v] and any(DARK[i] for i in by_pose([s['pose']], 'B')): return False\n    hp = M @ (np.array(s.get(\"hat\", (0, 0, 1.76))) * h) + g0; ck = (int(np.floor(hp[0])), int(np.floor(hp[1])))\n    if any(abs(q[2] - hp[2]) < .16 and (q[0] - hp[0]) ** 2 + (q[1] - hp[1]) ** 2 < (.47 if near else .40) ** 2 for a_ in (-1, 0, 1) for b__ in (-1, 0, 1) for q in HT.get((ck[0] + a_, ck[1] + b__), ())): return False      # no hat inside another hat\n    if near:\n        hd = M @"),
 ("    m = len(men); men.append(","    HT.setdefault(ck, []).append(hp); m = len(men); men.append("),
 ("d = d + r.normal(0, .03, 3) * [1, 1, 0] * (b_ is None)","d = d + r.normal(0, .03 if not A_ else (.05 if r.random() < .7 else .16), 3) * [1, 1, 0] * (b_ is None)"),
 ('dict(name="LISTEN", at=(12.95, -.80), yaw=.12, f=(182, 195, 206, 216, 227, 240), spear=4)]','dict(name="LISTEN", at=(12.95, -.80), yaw=.12, f=(182, 195, 206, 216, 227, 240), spear=4), dict(name="WATCHER", at=(17.35, .80), yaw=-1.75, f=(218, 229, 238, 247, 256, 265), spear=2)]'),
 (', (16.75, 1, .84, -.25, "BRACE", "mino"))',')'),
])
s=open('work/ARMY/layout.py',encoding='utf8').read()
# actors' hats are hung too
a='for k_, f_ in zip(J["keys"], a["f"]): hd = M @ np.array(k_["hat"]) + g0;'; assert s.count(a)==1
s=s.replace(a,'for k_, f_ in zip(J["keys"], a["f"]): hd = M @ np.array(k_["hat"]) + g0; HT.setdefault((int(np.floor(hd[0])), int(np.floor(hd[1]))), []).append(hd);')
# A: more unequal first ranks, kneeling archers
a='    crowd(P, u["yaw"], MIX[u["kind"]], "A", u["sd"] + 2)'; assert s.count(a)==1
s=s.replace(a,'    crowd(P, u["yaw"], MIX[u["kind"]], "A", u["sd"] + 2, amp=1.4, spread=.17 + .16 * (abs(yc) < 26))')
a='# single men between and before the units'; assert s.count(a)==1
s=s.replace(a,'''# archers of A: loose groups before the line, most on one knee, a few standing between them
ra = R(263)
for yc, n_, x_, wd in ((6.6, 7, 82.6, 3.6), (-6.2, 6, 82.9, 3.2), (13.5, 6, 78.0, 4.4), (-15.0, 7, 78.8, 5.0), (26., 7, 79.5, 6.), (-29., 6, 78.5, 6.)):
    for k in range(n_):
        for _ in range(8):
            p = np.array([x_ + ra.normal(0, .55) + .10 * abs(k - n_ / 2), yc + (k - n_ / 2 + .5) * wd * 2 / n_ + ra.normal(0, .22)]); pose = ("KBOW", "KBOW", "KBOW", "NOCK", "DRAW", "KNEE")[ra.integers(6)]; vs = by_pose([pose], "A"); HV_ = np.array([m[:2] for m in men[nM:]] + [[0, 0]])
            if vs and np.hypot(*(HV_ - p).T).min() > .85 and abs(p[1]) > 2.6 and put(p, math.pi + ra.normal(0, .14) + np.clip(p[1] / 60, -.4, .4), int(vs[ra.integers(len(vs))]), ra): break
# single men between and before the units''')
open('work/ARMY/layout.py','w',encoding='utf8').write(s)
