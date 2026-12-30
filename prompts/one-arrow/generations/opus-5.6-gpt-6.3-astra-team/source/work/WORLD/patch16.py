import re
p = "work/WORLD/ground_sim.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
i = s.index("import re; FIRES ="); j = s.index("\n", i)
s = s[:i] + 'import firetable; FIRES = [(v["at"][0], v["at"][1], v["w"]) for v in firetable.FIRES.values() if v["kind"] == "wood"]; assert len(FIRES) > 5; print(len(FIRES), "fires")' + s[j:]
r("NF = int(len(ST) * .90)", "NF = int(len(ST) * .95)")
r("d = np.sqrt((u / a) ** 2 + (v / w) ** 2)", "d = (abs(u / a) ** 2.7 + abs(v / w) ** 2.7) ** (1 / 2.7) if kind < .5 else np.sqrt((u / a) ** 2 + (v / w) ** 2)")
r("w = b * (1 + .16 * u / a - .10 * (1 - (u / a) ** 2)) if kind < .5 else b", "w = b * (1 + .15 * u / a - .20 * max(0., 1 - ((u / a + .15) / .6) ** 2) * (.5 + .5 * RN[k, 1])) if kind < .5 else b")
open(p, "w", encoding="utf-8").write(s)
p = "core/world.py"; s = open(p, encoding="utf-8").read()
# fresh veil: soft and mostly on snow, never pepper on mud
r("veil = n.math('MULTIPLY', n.map(n.math('ADD', n.math('MULTIPLY', n3, .6), n.math('MULTIPLY', n.noise(pos, 170., 2), .5)), .50, .66), n.map(n1, .28, .72, .75, .12));",
  "veil = n.math('MULTIPLY', n.map(n.math('ADD', n.math('MULTIPLY', n.noise(pos, 26., 4), .75), n.math('MULTIPLY', n3, .35)), .46, .72), n.map(n1, .28, .72, .62, .10)); veil = n.math('MULTIPLY', veil, n.fmix(soil, 1., .38));")
open(p, "w", encoding="utf-8").write(s)
