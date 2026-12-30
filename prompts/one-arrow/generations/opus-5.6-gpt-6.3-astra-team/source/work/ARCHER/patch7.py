p = 'beats/B1.py'; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
rep("f0=8, f1=78", "f0=-12, f1=78, lead=.12")
rep("T0 = path.tw(f0)", "T0 = path.tw(max(1, f0)) - lead      # the breath is already on its way in frame 1")
rep("f0 - 1, f1 + 2)", "max(0, f0 - 1), f1 + 2)", 2)
open(p, 'w', encoding='utf8').write(s)
