R="{{FOLDER}}/seats/DECAY/"
s=open(R+"closeup.py",encoding="utf-8").read(); i=s.index("im8 = ("); j=s.index("print(\"CLOSE\""); s=s[:i]+"np.save(R + out[:-4] + \".npy\", im); "+s[j:]; open(R+"closeup.py","w",encoding="utf-8").write(s)
f=open(R+"finds.py",encoding="utf-8").read()
old="pr.sheet(S, int(r.choice([6, 7, 0, 6])), px, py, 4.8, w, w * 1.2, r, 1.0, crumple=r.choice([0, .03, .06]))"
assert old in f
f=f.replace(old,"floor_paper(S, px, py, r)")
f=f.replace("def build(Z):","""def floor_paper(S, x, y, r):
    \"\"\"napkins, tray liners, bags and receipts on the food court floor: mostly flat, half folded or stuck, a few balls\"\"\"
    n0 = len(S.v); q = np.random.default_rng(int(abs(x * 7919 + y * 104729) * 100) % 2 ** 32); k = q.random()
    if k < .16: p3.ball(S, p3.M_dry(), 6, x, y, q.uniform(.024, .040), q)
    elif k < .30: p3.leaf_(S, p3.M_kraft(), 6, x, y, .19, .30, q, [(0, 1, .55, q.uniform(1.8, 2.9), .004)], .001, .5, .010)
    else: p3.one(S, int(q.choice([6, 7, 0, 6, 11])), x, y, q, k > .72, str(q.choice(["flat", "half", "book", "wavy", "half", "flat"])) if k <= .72 else None)
    for i in range(n0, len(S.v)): S.v[i] = S.v[i] + np.array([0, 0, 4.8])
def build(Z):""",1)
open(R+"finds.py","w",encoding="utf-8").write(f)
