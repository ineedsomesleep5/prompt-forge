def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/build_props.py", [('"WP_hat": (.8, .5, .7)', '"WP_hat": (.30, .55, .9)'), ('"WP_shield": (.75, .5, .8)', '"WP_shield": (.46, .5, .9)')])
ed("core/world.py", [("ground_z(x, y) - .005]), g.uniform(0, 6.28, m), g.uniform(.94, 1.06, m), g.integers(0, 3, m), g.normal(0, .08, (m, 2)))", "ground_z(x, y) - .005 - .035 * g.random(m)]), g.uniform(0, 6.28, m), g.uniform(.94, 1.06, m), g.integers(0, 3, m), g.normal(0, .20, (m, 2)))")])
