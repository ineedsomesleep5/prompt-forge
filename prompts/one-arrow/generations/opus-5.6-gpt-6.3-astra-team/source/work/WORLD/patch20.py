p = "work/WORLD/flakes.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
r("def fern(seed, rich=1., k3=True):", "def fern(seed, rich=1., k3=True, light=False):")
r("        s = np.array((-d[1], d[0])); m = 4;", "        s = np.array((-d[1], d[0]))\n        if light: k = n[0]; w0 *= 1.7; w1 *= 1.7; e = p + d * L; V.extend([(*(p - s * w0), z), (*(p + s * w0), z), (*(e + s * w1), z + L * .06), (*(e - s * w1), z - L * .03)]); F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)]); n[0] += 4; return\n        m = 4;")
r("LO = [fern(300 + i, .55, False) for i in range(8)]", "LO = [fern(300 + i, .45, False, True) for i in range(8)]")
r("enumerate((3, 5, 8, 12, 16, 20))", "enumerate((2, 3, 4, 5, 7, 9))")
open(p, "w", encoding="utf-8").write(s)
