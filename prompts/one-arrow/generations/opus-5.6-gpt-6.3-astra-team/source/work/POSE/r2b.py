f='core/battle.py'; s=open(f,encoding='utf8').read()
a='''        else: q[f] = tuple(a + b * k for a, b in zip(q[f], d))
    return q
def fit_grip(p):'''
assert a in s
s=s.replace(a,'''        else: q[f] = tuple(a + b * k for a, b in zip(q[f], d))
    return reach(q)
def reach(q):
    """no hand ever leaves its grip: what the arms cannot reach comes closer"""
    g = S.grip()
    for _ in range(5):
        D = S.solve(q); mv = Vector(); far = 0.
        for h in "RL":
            m = D["hold." + h]; d = D["hand." + h] @ S.J["hand." + h][0] - m @ Vector(g[h]["p"])
            if d.length < .002: continue
            far = max(far, d.length); d *= 1.08; d = Vector((-d.y, d.x, d.z))
            if q.get("hold" + h) is not None: q["hold" + h]["p"] = tuple(a + b for a, b in zip(q["hold" + h]["p"], d))
            elif d.length > mv.length: mv = d
        if mv.length and q.get("sword"): q["sword"]["p"] = tuple(a + b for a, b in zip(q["sword"]["p"], mv))
        if far < .002: break
    return q
def fit_grip(p):''')
open(f,'w',encoding='utf8',newline='\n').write(s)
