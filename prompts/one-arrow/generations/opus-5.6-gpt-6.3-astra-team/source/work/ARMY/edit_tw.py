p='work/ARMY/layout.py'; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep("def by_pose(names, side):","""def near_twin(p, v, d=4.2): return any(m[4] == v and (m[0] - p[0]) ** 2 + (m[1] - p[1]) ** 2 < d * d for m in men[-900:] if m[0] < 27)
def by_pose(names, side):""")
rep("v = [i for i in by_pose([pose], side)]; v = int(v[r.integers(len(v))])","v = [i for i in by_pose([pose], side)]; v = [i for i in v if not near_twin(target, i)] or v; v = int(v[r.integers(len(v))])")
rep("for dd in (0, .05, .10, .16, .24):\n        for v in vs:","for dd in (0, .05, .10, .16, .24):\n        for v in [i for i in vs if not near_twin((X, 0), i)] or vs:")
rep("            of = SOL[v][\"outfit\"]; nb =","            if _ < 9 and abs(p[1]) < 4 and 3 < p[0] < 26 and near_twin(p, v, 3.4): continue\n            of = SOL[v][\"outfit\"]; nb =")
rep("vs = [i for i in vs if bk is None or SOL[i][\"outfit\"][\"back\"] == bk] or vs; r.shuffle(vs)","r.shuffle(vs); vs.sort(key=lambda i: bk is not None and SOL[i][\"outfit\"][\"back\"] != bk)")
open(p,'w',encoding='utf8').write(s)
