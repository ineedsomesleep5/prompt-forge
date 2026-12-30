def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("core/world.py", [
 (".46, .72), n.map(n1, .28, .72, .62, .10)); veil = n.math('MULTIPLY', veil, n.fmix(soil, 1., .38));", ".36, .66), n.map(n.noise(pos, .8, 3), .30, .66, .92, .28)); veil = n.math('MULTIPLY', veil, n.fmix(soil, 1., .55));"),
 ("col = n.mix(veil, col, (.60, .62, .64))", "col = n.mix(veil, col, (.68, .70, .72))"),
 ("n.fmix(comp, .003, .022)); h = n.math('ADD', h, n.math('MULTIPLY', n2, n.fmix(comp, .003, .010)))", "n.fmix(comp, .003, .012)); h = n.math('ADD', h, n.math('MULTIPLY', n2, n.fmix(comp, .003, .007)))"),
 ("wetsnow = n.mix(n.map(n2, .35, .7), (.40, .375, .34), (.26, .235, .205))", "wetsnow = n.mix(n.map(n2, .35, .7), (.47, .45, .42), (.33, .305, .275))")])
ed("work/WORLD/build_fort.py", [("k = n.math(\"MULTIPLY\", n.map(b, .42, .56), n.math(\"SUBTRACT\", 1., c[1]));", "k = n.math(\"MULTIPLY\", n.map(b, .38, .60), n.map(c[1], .05, .42, 1., 0.));")])
ed("work/WORLD/build_ground.py", [("np.clip(h * (.62 + .9 * ground.fbm(XX / 1.7, YY / 1.2, 47, 4)), 0, 1)", "np.clip(h * (.88 + .55 * ground.fbm(XX / 1.3, YY / .9, 47, 5, .62)), 0, 1)"), ("h = 1 - ground.ss(.45, 1.15, d);", "h = 1 - ground.ss(.25, 1.35, d);")])
