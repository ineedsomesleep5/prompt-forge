p = r"{{FOLDER}}/seats/SHOPS/back.py"; t = open(p, encoding="utf8").read()
a = 'f = SG(); f.sheet(.80, 1.20, T((0, -.03, 0)) @ R(0, 2.5 if i == 1 else 0, 0) @ UPR, mat("postlit", img="posters", rough=.5, dust=.15, var=.08, emit=.45, lit=True), uvr("posters", k), r, curl=.04, nx=8, ny=10, follow=True); o = f.put('
assert t.count(a) == 1
b = '''f = SG(); PL = mat("postlit", img="posters", rough=.5, dust=.15, var=.08, emit=.45, lit=True); at = T((0, -.03, 0)) @ R(0, 2.5 if i == 1 else 0, 0) @ UPR
        # a light box: yellowed diffuser behind the paper, so a loose corner shows light and the rolled paper glows through. The two lit ones have one modest loose corner, the titles stay readable
        f.quad(w - .02, h - .02, T((0, -.0115, 0)) @ UPR, mat("postbox", LIN("efe0bd"), .6, 0, .25, var=.12, emit=.30, lit=True)); BK = mat("postback", LIN("dccfb4"), .8, 0, .2, var=.12, emit=.14, lit=True)
        (f if i == 2 else SG()).sheet(.80, 1.20, at, PL, uvr("posters", k), r, curl=.04, nx=8, ny=10, back=BK, follow=True)      # the other two still draw the same random numbers, so nothing behind them in the list moves
        if i < 2: f.sheet(.80, 1.20, at, PL, uvr("posters", k), Fixed(41 + i, (.24, .19)[i]), curl=.034, nx=8, ny=10, corners=[((0, 1), (1, 1))[i]], back=BK, follow=True)
        o = f.put('''
t = t.replace(a, b)
c = "def cases(top):\n"; assert t.count(c) == 1
t = t.replace(c, '''class Fixed:
    """random numbers for a sheet whose corner size is chosen by hand"""
    def __init__(s, seed, size): s.r, s.size = random.Random(seed), size
    def uniform(s, a, b): return s.size if a == .16 else s.r.uniform(a, b)
    def random(s): return s.r.random()
''' + c)
open(p, "w", encoding="utf8").write(t)
