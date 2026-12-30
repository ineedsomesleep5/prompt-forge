p='work/ARMY/soldier.py'; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('    if pose[:4] == "RIDE": o.update(','''    if i in HATS: o["hat"] = HATS[i]
    if o["hat"] == "helm": o["flap"] = False
    o["flap"] = o["flap"] and i not in HV and r.random() < .35
    o["hv"] = "c" if o["hat"] == "helm" else HV.get(i, ("d" if r.random() < .6 else "b") if back == "mino" else "ab"[int(r.random() < .45)])
    if pose[:4] == "RIDE": o.update(hv="c" if seed in (601, 603, 605) else "b", ''')
rep("def outfit(i):",'''# the men close to the lens in B3, chosen by hand: what one sees between hat and shoulders (parts.head)
HV = {0: "b", 1: "a", 2: "d", 3: "d", 5: "a", 6: "b", 8: "d", 9: "b", 10: "a", 11: "b", 12: "a", 13: "b", 14: "a", 15: "d", 41: "b", 42: "a", 43: "a", 44: "a", 45: "a", 48: "d"}
HATS = {7: "helm", 46: "helm", 12: "none", 44: "none"}
def outfit(i):''')
rep('gaze=c.get("gaze", (0, 0)), hat_=c["hat"] != "helm")','gaze=c.get("gaze", (0, 0)), hat_=c["hat"] != "helm", hv=c.get("hv", "a"), c2=c["c1"], bare=c["hat"] == "none", mask_=c.get("mask"))')
rep('if c["flap"] and c["hat"] != "helm"','if c["flap"] and c["hat"] not in ("helm", "none")')
open(p,'w',encoding='utf8').write(s)
p='work/ARMY/parts.py'; s=open(p,encoding='utf8').read()
rep('    r = rng(seed); n, mm = (192, 46) if q == 0 else (18, 5); a = np.linspace(-np.pi, np.pi, n + 1)','    if kind == "none": return dict(top=1.76, R=.10)\n    r = rng(seed); n, mm = (192, 46) if q == 0 else (18, 5); a = np.linspace(-np.pi, np.pi, n + 1)')
open(p,'w',encoding='utf8').write(s)
