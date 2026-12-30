import re
p="work/WORLD/build_trees.py"; s=open(p,encoding="utf-8").read()
s=s.replace("for _ in range(g.integers(1, 3) + (lev > 0)): e = dd + g.normal(0, .62, 3) + (0, 0, .15)","for _ in range(1 if g.random() < (.75 if lev < 3 else .5) else 2 if lev < 2 else 0): e = dd + g.normal(0, .75, 3) + (0, 0, .05)").replace("dd = dd + g.normal(0, .13, 3) + (0, 0, .04)","dd = dd + g.normal(0, .24, 3) + (0, 0, .03)")
open(p,"w",encoding="utf-8").write(s)
p="core/world.py"; s=open(p,encoding="utf-8").read()
s=s.replace("(61., 19.5, .9, 1, 2.2)","(72., 17.5, .9, 1, 2.2)").replace("(47., -24., 1.05, 0, 1.2)","(53., -25., 1.05, 0, 1.2)").replace("(30., 21., .95, 1, 5.2)","(37., 24., .95, 1, 5.2)").replace("(13., -27., 1., 1, 2.8)","(12., -30., 1., 1, 2.8)").replace("(74., 23., 1.1, 2, 4.)","(80., 30., 1.1, 2, 4.)")
s=s.replace("pick(170, lambda x, y: .30 * tread(x, y) ** 2, 9., .8); ok = np.abs(y) > 1.6; x, y = x[ok], y[ok]; m = len(x)","pick(150, lambda x, y: .30 * tread(x, y) ** 2, 9., .8); ok = np.abs(y) > 2.2; x, y = x[ok], y[ok]; m = len(x); ks = np.where(g.random(m) < .12, 0, g.integers(1, 3, m))").replace("np.column_stack([x, y, ground_z(x, y) - .01]), g.uniform(0, 6.28, m), 1., g.integers(0, 3, m))\n    x, y = pick(260","np.column_stack([x, y, ground_z(x, y) - .01]), g.uniform(0, 6.28, m), 1., ks)\n    x, y = pick(260")
open(p,"w",encoding="utf-8").write(s)
p="work/WORLD/ground_sim.py"; s=open(p,encoding="utf-8").read()
if "FIRES" not in s:
    s=s.replace("def lone(","""_t = open("core/fire.py", encoding="utf-8").read(); _t = _t[_t.index("FIRES = {") + 8:]; FIRES = [(v["at"][0], v["at"][1], v["w"]) for v in eval(_t[:_t.index(chr(10) + "}") + 2]).values() if v["kind"] == "wood"]
def lone(""",1)
    s=s.replace("    XX = X[:, None]; dy = Y[None]","""    heat = np.zeros_like(H)            # snow melts round the fires
    for fx, fy, fw in FIRES:
        i0, i1 = np.searchsorted(X, (fx - 3.2 * fw, fx + 3.2 * fw)); j0, j1 = np.searchsorted(Y, (fy - 3.2 * fw, fy + 3.2 * fw))
        if i1 - i0 > 2 and j1 - j0 > 2: gx, gy = np.meshgrid(X[i0:i1], Y[j0:j1], indexing="ij"); d = np.hypot(gx - fx, gy - fy) / fw * (1 + .30 * fbm(gx / .8, gy / .8, 47, 3)); heat[i0:i1, j0:j1] = np.maximum(heat[i0:i1, j0:j1], 1 - ss(.75, 1.9, d))
    H = H * (1 - .97 * heat); XX = X[:, None]; dy = Y[None]""",1)
    s=s.replace("M = np.zeros_like(H); C = np.zeros_like(H);","M = (heat * .95).astype(np.float32); C = np.clip(heat * 1.2, 0, 1).astype(np.float32);",1)
open(p,"w",encoding="utf-8").write(s)
