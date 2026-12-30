p = "core/world.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
r("soil = n.map(k, .36, .82); slush = n.map(k, .06, .44)", "soil = n.map(k, .50, .98); slush = n.map(k, .14, .66)")
r("dirty = n.mix(n.map(n3, .3, .7), (.47, .45, .42), (.31, .285, .255))", "dirty = n.mix(n.map(n3, .3, .7), (.62, .61, .595), (.45, .43, .40))")
r("wetsnow = n.mix(n.map(n2, .35, .7), (.30, .27, .235), (.19, .165, .14))", "wetsnow = n.mix(n.map(n2, .35, .7), (.40, .375, .34), (.26, .235, .205))")
r("s = np.clip(np.exp(g.normal(np.log(.026), .55, m)), .008, .11)", "s = np.clip(np.exp(g.normal(np.log(.020), .55, m)), .006, .075)")
r("g.uniform(0, 6.28, m), s, g.integers(0, 12, m), g.uniform(0, 6.28, (m, 2)))", "g.uniform(0, 6.28, m), s, np.where(s > .03, g.integers(0, 8, m), g.integers(0, 12, m)), g.uniform(0, 6.28, (m, 2)))")
open(p, "w", encoding="utf-8").write(s)
p = "work/WORLD/build_clods.py"; s = open(p, encoding="utf-8").read()
r("q = bv * (1 + .6 * (R.random((len(bv), 1)) - .5)) * R.uniform(.55, 1., 3);", "q = bv * (1 + .9 * (R.random((len(bv), 1)) - .5)) * R.uniform(.40, 1., 3); cut = R.normal(size=(3, 3)); cut /= np.linalg.norm(cut, axis=1)[:, None]; q = q - sum(np.outer(np.maximum(q @ c - R.uniform(.14, .24), 0), c) for c in cut);")
open(p, "w", encoding="utf-8").write(s)
