p = "seats/DECAY/litter.py"; s = open(p, encoding="utf8").read()
def r(a, b):
    global s
    assert a in s, a[:60]; s = s.replace(a, b, 1)
r("shore = np.exp(-(((d + .1) / 1.1) ** 2))", "shore = np.exp(-(((d + 1.0) / 1.7) ** 2))")
r(".40 * shore * np.clip(nz(x, y, .7, 4) * 6 - .8, 0, 1)", ".62 * shore * np.clip(nz(x, y, .7, 4) * 6 - .5, 0, 1)")
open(p, "w", encoding="utf8").write(s); print("litter ok")
