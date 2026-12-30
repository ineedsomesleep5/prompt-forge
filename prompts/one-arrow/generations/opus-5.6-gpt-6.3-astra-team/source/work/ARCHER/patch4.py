p = 'beats/B1.py'; s = open(p, encoding='utf8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("11. / n, clamp=True)", "34. / n, clamp=True)")
rep("k.m('POWER', k.ss(n1, .34, .72), 1.5)", "k.m('POWER', k.ss(n1, .30, .70), 1.3)")
rep("k.m('ADD', .06, xp)), .75)", "k.m('ADD', .06, xp)), .8)")
rep("k.m('ADD', .010, k.m('MULTIPLY', xp, .36))", "k.m('ADD', .015, k.m('MULTIPLY', xp, .36))")
open(p, 'w', encoding='utf8').write(s)
