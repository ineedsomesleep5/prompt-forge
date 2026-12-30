p = "seats/DECAY/wetmap.py"; s = open(p, encoding="utf8").read()
def r(a, b):
    global s
    assert a in s, a[:60]; s = s.replace(a, b, 1)
r('    if guide is not None: g = cv2.resize(guide', '''    if name == "ground":                                                            # every 1.2 m panel settled a little differently: water stops at brass strips and joints
        cx, cy = np.floor((X - .5) / 1.2).astype(int), np.floor((Y - .6) / 1.2).astype(int); J = np.random.default_rng(seed + 5).normal(0, .34, (80, 80)).clip(-.6, .6); F = F + J[cx + 30, cy + 30] + BIAS * ((np.abs(Y) < 3.5) & (X > 7.5) & (X < 29.5))
    if guide is not None: g = cv2.resize(guide''')
a = s.index("    damp = sst(3.2 + .8 * n1"); b = s.index('    if name == "ground":\n        ax, ay = np.abs(X - C0[0])')
s = s[:a] + '''    wetm = ((F > -.46 + .22 * n1 + .10 * n3) | (m > 0)).astype(np.uint8); k, lab, st, _ = cv2.connectedComponentsWithStats(wetm, connectivity=4); wetm[(st[:, 4] * px * px < .12)[lab]] = 0
    damp = cv2.GaussianBlur((wetm * (1 - m)).astype(np.float32), (0, 0), 1.3) * (.86 + .14 * np.clip(n2, -1, 1)); lines = np.zeros(sh)
    def border(M_): return np.where(M_ > 0, cv2.distanceTransform(M_, cv2.DIST_L2, 5), cv2.distanceTransform(1 - M_, cv2.DIST_L2, 5)) * px
    for lv, wd, st_, sd in ((None, .012, .95, 0), (-1.05, .014, .70, 1), (-1.75, .018, .5, 2)):     # rim of the damp, and the outlines of older, larger puddles
        M_ = wetm if lv is None else (F > lv + .25 * n0 + .10 * n3).astype(np.uint8); br = sst(-.5, .5, field(sh, px, .8, seed + 60 + sd) + .25 * n4 + (.45 if lv is None else -.1)); lines = np.maximum(lines, st_ * br * np.exp(-((border(M_) / (wd * (1 + .4 * n2.clip(-1, 1)))) ** 2)))
''' + s[b:]
r("silt = np.clip((.12 + .10 * n2) * sst(6, 1, dout * 10) * (1 - m), 0, .4)", "silt = np.clip(lines * (1 - m), 0, 1)")
r("- .42 * near * (1 - wall), .06, 1.1)", "- .30 * near * (1 - wall), .06, 1.1)")
r('"pieces", int(cv2.connectedComponents(m)[0]) - 1)', '"pieces", int(cv2.connectedComponents(m)[0]) - 1)\n    if name == "ground": q = (np.abs(Y) < 3.6) & (X > 8) & (X < 29.5); print("in the hero view: water", round(float(m[q].mean()), 2), "damp", round(float((wetm - m)[q].mean()), 2))')
r("if __name__ ==", "BIAS = float(os.environ.get('BIAS', .25))\nif __name__ ==")
import re
s = re.sub(r"G, \[\(4\.0, -1\.0.*?\]\)", "G)", s); s = re.sub(r", None, \[\(47\.0, -1\.2, 3\.0.*?\]\)", ", None)", s)
r("c = np.repeat((dust * .8)[..., None], 3, -1) * (1 - .55 * damp)[..., None]", "c = np.repeat((dust * .8)[..., None], 3, -1) * (1 - .55 * damp)[..., None] * (1 - .8 * lines)[..., None]")
open(p, "w", encoding="utf8").write(s); print("map code ok")
