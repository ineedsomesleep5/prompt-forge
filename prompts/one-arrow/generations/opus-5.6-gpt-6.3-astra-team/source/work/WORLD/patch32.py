def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/build_ground.py", [
 ("col[..., 0] = np.clip(h * (.88 + .55 * ground.fbm(XX / 1.3, YY / .9, 47, 5, .62)), 0, 1)", "ya = YY - yc + .5 * ground.fbm(XX / 5., YY / 5., 42, 2); lane = np.exp(-((np.abs(ya) - .72) / .30) ** 2) + .8 * np.exp(-((ya + 2.1) / .45) ** 2) + .6 * np.exp(-((ya - 2.0) / .38) ** 2); st = ground.fbm(XX / 6.5, ya / .55, 47, 4); col[..., 0] = np.clip(h * (.30 + .75 * lane + .55 * st + .16 * ground.fbm(XX / .5, YY / .35, 44, 3)), 0, 1)"),
 ("h * (.055 * ground.fbm(XX / .55, YY / .4, 49, 4) - .02)", "h * (.050 * ground.fbm(XX / 2.4, ya / .42, 49, 4) - .02 - .055 * np.clip(lane, 0, 1))")])
