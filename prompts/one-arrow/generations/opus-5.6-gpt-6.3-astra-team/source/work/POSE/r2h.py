p = "work/POSE/wear.py"; s = open(p, encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("and 1.0 < (W @ v.co).z < 1.452}", "and 1.14 < (W @ v.co).z < 1.452}")
rep("h = T.ray_cast(p - nn * .085, nn, .165)", "h = T.ray_cast(p - nn * .13, nn, .21)")
rep("off[i] = min(.020, max(-.080, h[3] - .085 - .010))", "off[i] = min(.020, max(-.125, h[3] - .13 - .010)); hit += 1")
rep("off = np.full(n, .010)", "off = np.full(n, .010); hit = 0")
rep("    E = np.empty(len(me.edges) * 2, np.int32)", "    zr = np.array([v.co.z for v in bm.verts]) if len(bm.verts) == n else np.full(n, 1.3); off = np.minimum(off, .02 - .06 * np.clip((1.23 - zr) / .08, 0, 1))\n    E = np.empty(len(me.edges) * 2, np.int32)")
rep('"plates, offset mm",', '"plates", [q.name for q in pl], "hit", hit, "offset mm",')
open(p, "w", encoding="utf8").write(s)
