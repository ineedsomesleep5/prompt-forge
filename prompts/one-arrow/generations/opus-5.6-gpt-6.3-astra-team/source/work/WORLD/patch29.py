def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/build_fort.py", [("v = np.linspace(-2.6, 2.2, 25);", "v = side + np.linspace(-1.7, 2.9, 31);"), ("- .05 * (1 - pr) + .02;", "- .09 * (1 - pr) + .03;")])
ed("work/WORLD/build_ground.py", [("X = np.arange(116.05, 147, .16); Y = np.arange(-7.5, 12.5, .16);", "X = np.arange(113.2, 147, .16); Y = np.arange(-7.5, 12.5, .16);"),
 ("* np.clip((X[-1] - XX) / 1.5, 0, 1)          # the way up", "* np.clip((X[-1] - XX) / 1.5, 0, 1) * ground.ss(0, 2.6, XX - X[0] + .5 * ground.fbm(YY / 1.3, XX / 1.3, 43, 3))          # the way up"),
 (".035 + .03 * ed - .10 * (1 - ed) + h * (", ".035 + .03 * ed - .13 * (1 - ed) + h * (")])
ed("core/snow.py", [('if nm == "far": size = size * 1.25', 'if nm == "far": size = np.minimum(size * 1.25, .0045 * best)'), ("VERSION = 6 ", "VERSION = 7 ")])
