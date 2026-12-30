p = "work/POSE/wear.py"; s = open(p, encoding="utf8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
rep("and 1.13 < (W @ v.co).z < 1.44}", "and 1.225 < (W @ v.co).z < 1.44}")
rep("np.minimum(rad + .030, wall - .012)", "np.minimum(rad + .065, wall - .012)")
rep("low = [i for i in range(n) if np.isnan(wall[i]) and bm.verts[i].co.z < 1.19]", "low = [i for i in range(n) if rad[i] > wall[i] + .004]")
open(p, "w", encoding="utf8").write(s)
