def ed(p, reps):
    s=open(p,encoding='utf8').read()
    for a,b,n in reps:
        assert s.count(a)==n,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w',encoding='utf8').write(s)
ed('work/ARMY/parts.py',[
 ("dict(helm=1.700, straw=1.755, cone=1.752, bowl=1.750, fuji=1.742, wide=1.760)[kind]","dict(helm=1.700, straw=1.694, cone=1.694, bowl=1.690, fuji=1.688, wide=1.698)[kind]",1),
 ("[0, 0, 1.775]]","[0, 0, 1.728]]",1),
 ("zc = 1.768 - S;","zc = 1.722 - S;",1),("1.768 - S + sag","1.722 - S + sag",1),("L = L + .10; a0","L = L + .062; a0",1),
 ("R = np.interp(S, [0, .035, .10, .17, .24, .34]","R = np.interp(S, [0, .02, .06, .125, .195, .295]",1)])
ed('work/ARMY/apose.py',[("    D = SM.solve(q); g = SM.grip()","    D = lean(SM.solve(q)); g = SM.grip()",1),("def asolve(pose, log=None, prev=None):",'''def lean(D, dn=.028, fw=.024):
    """cold men: short neck, head sunk between the shoulders and a little forward"""
    R = np.array(D["chest"])[:3, :3]; o = R @ [0, -fw, -dn]
    for b, k in (("head", 1.), ("neck", .5)):
        for j in range(3): D[b][j][3] += float(o[j] * k)
    return D
def asolve(pose, log=None, prev=None):''',1)])
s=open('work/ARMY/soldier.py',encoding='utf8').read(); assert s.count('-.022, 1.76]')==2; s=s.replace('-.022, 1.76]','-.022, 1.70]')
a="A=[(.026, .038, .080), (.050, .066, .098), (.030, .033, .040), (.17, .145, .115), (.022, .030, .058)"; assert a in s; s=s.replace(a,"A=[(.030, .036, .050), (.054, .062, .076), (.030, .033, .040), (.17, .145, .115), (.026, .030, .041)"); open('work/ARMY/soldier.py','w',encoding='utf8').write(s)
ed('work/ARMY/props.py',[("B=[(.170, .052, .030), (.30, .25, .185), (.115, .060, .040)","B=[(.105, .043, .029), (.23, .195, .150), (.085, .050, .036)",1),
 ('if small: st["H"] = r.uniform(.62, 1.05); st["W"] = r.uniform(.24, .34)','if small: st["H"] = r.uniform(.55, 1.05); st["W"] = r.uniform(.22, .32); st["strips"] = 2 + i % 4; st["side"] = r.uniform(.9, 1.9); st["wind"] = r.uniform(180, 520)',1),
 ("tear=1 + i % 3 if not furl else 0, slack=r.uniform(1.04, 1.09) if not furl else 1.0, ties=(.22 if small else .5)","tear=(2 + i % 3 if small else 1 + i % 3) if not furl else 0, slack=(r.uniform(1.12, 1.22) if small else r.uniform(1.04, 1.09)) if not furl else 1.0, ties=(.34 if small else .5)",1)])
