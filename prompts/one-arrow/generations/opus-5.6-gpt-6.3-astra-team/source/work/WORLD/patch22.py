p = "core/snow.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
r("def _scatter(name, coll, clocks=None):", "def _scatter(name, coll, clocks=None, real=False):")
r("n.set(go.inputs[0], ip.outputs[0]); return g", "n.set(go.inputs[0], n.node(\"GeometryNodeRealizeInstances\", {0: ip.outputs[0]}).outputs[0] if real else ip.outputs[0]); return g")
r('_scatter("WORLD_snow_mid", lib["mid"]), False: _scatter("WORLD_snow_low", lib["low"])', '_scatter("WORLD_snow_mid", lib["mid"], real=True), False: _scatter("WORLD_snow_low", lib["low"], real=True)')
r('tr[c], C); S.bake(o,', 'tr[c], C); o["nolod"] = True; S.bake(o,')
open(p, "w", encoding="utf-8").write(s)
