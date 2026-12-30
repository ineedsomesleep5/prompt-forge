p = "core/snow.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
r("DENS = dict(near=230., mid=150., far=24.)", "DENS = dict(near=215., mid=135., far=21.)"); r("VERSION = 5 ", "VERSION = 6 ")
r("size = np.clip(np.exp(g.normal(np.log(.0060), .45, n)), .0020, .0200)", "size = np.where(g.random(n) < .17, np.clip(np.exp(g.normal(np.log(.0135), .28, n)), .009, .026), np.clip(np.exp(g.normal(np.log(.0046), .42, n)), .0018, .0110))          # many small ones, some big soft clumps\n        fam = fbm(p[:, 0] / 2.6 + p[:, 2] * .55, p[:, 1] / 2.2 - p[:, 2] * .40, 140 + seed, 3); ok &= g.random(n) < np.clip(.62 + 1.25 * fam, .16, 1.)          # it comes in veils and gaps, not as an even rain")
r("from world import NT\n", "from world import NT\nfrom ground import fbm\n")
r("kd = g.integers(2, 6, n); k = vis(\"mid\")", "kd = np.where(D[\"mid_s\"] > .009, g.integers(4, 6, n), g.integers(2, 5, n)); k = vis(\"mid\")")
open(p, "w", encoding="utf-8").write(s)
