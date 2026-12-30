def ed(p, reps):
    s=open(p,encoding='utf8').read()
    for a,b,n in reps:
        assert s.count(a)==n,(p,s.count(a),a[:90]); s=s.replace(a,b)
    open(p,'w',encoding='utf8').write(s)
s=open('work/ARMY/soldier.py',encoding='utf8').read(); print(s.count('-.022, 1.76]')); s=s.replace('-.022, 1.76]','-.022, 1.70]')
a="A=[(.026, .038, .080), (.050, .066, .098), (.030, .033, .040), (.17, .145, .115), (.022, .030, .058)"; assert a in s; s=s.replace(a,"A=[(.030, .036, .050), (.054, .062, .076), (.030, .033, .040), (.17, .145, .115), (.026, .030, .041)"); open('work/ARMY/soldier.py','w',encoding='utf8').write(s)
ed('work/ARMY/props.py',[("B=[(.170, .052, .030), (.30, .25, .185), (.115, .060, .040)","B=[(.105, .043, .029), (.23, .195, .150), (.085, .050, .036)",1),
 ('if small: st["H"] = r.uniform(.62, 1.05); st["W"] = r.uniform(.24, .34)','if small: st["H"] = r.uniform(.55, 1.05); st["W"] = r.uniform(.22, .32); st["strips"] = 2 + i % 4; st["side"] = r.uniform(.9, 1.9); st["wind"] = r.uniform(180, 520)',1),
 ("tear=1 + i % 3 if not furl else 0, slack=r.uniform(1.04, 1.09) if not furl else 1.0, ties=(.22 if small else .5)","tear=(2 + i % 3 if small else 1 + i % 3) if not furl else 0, slack=(r.uniform(1.12, 1.22) if small else r.uniform(1.04, 1.09)) if not furl else 1.0, ties=(.34 if small else .5)",1)])

ed('work/ARMY/parts.py',[('C[0] * [1.12, 1, 0] + [0, 0, 1.728]','C[0] * [.98, 1, 0] + [0, 0, 1.712]',1)])
