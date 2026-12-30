p = "work/WORLD/build_ground.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
r("def mesh(name, X, Y, Z, col, hole=None):", '''import firetable; HOUSES = [(v["at"][0], v["at"][1], v["w"]) for v in firetable.FIRES.values() if v["kind"] == "house"]; assert HOUSES
def scorch(X, Y):
    """snow melts and the soil is sooty round a burning house: 1 = bare black mud"""
    h = np.zeros_like(X)
    for fx, fy, w in HOUSES: d = np.hypot(X - fx, Y - fy) / (w * .62) * (1 + .38 * ground.fbm(X / 2.6, Y / 2.6, 48, 4)); h = np.maximum(h, 1 - ground.ss(.95, 2.1, d))
    return h
def mesh(name, X, Y, Z, col, hole=None):''')
r('# NEAR: three grids', '''w_ = D["wide"]; i0 = int((100 + 34) / .04); XX, YY = np.meshgrid(-34 + .04 * np.arange(i0, w_["z"].shape[0]), -62 + .04 * np.arange(w_["z"].shape[1]), indexing="ij"); hh = scorch(XX[::5, ::5], YY[::5, ::5]); hh = np.kron(hh, np.ones((5, 5)))[:XX.shape[0], :XX.shape[1]].astype(np.float32)
w_["mud"][i0:] = np.maximum(w_["mud"][i0:], hh * 250).astype(np.uint8); w_["comp"][i0:] = np.maximum(w_["comp"][i0:], hh * 255).astype(np.uint8); w_["snow"][i0:] = (w_["snow"][i0:] * (1 - hh)).astype(np.uint8)
# NEAR: three grids''')
r('publish("WORLD_GROUND")', '''for i, (fx, fy, w) in enumerate(HOUSES):          # beyond the simulated field the big grid is too coarse for the burnt spots: fine skins on top
    R = w * 1.75; X = np.arange(max(116.05, fx - R), fx + R, .16); Y = np.arange(fy - R, fy + R, .16)
    if len(X) < 4: continue
    XX, YY = np.meshgrid(X, Y, indexing="ij"); h = scorch(XX, YY); ed = np.minimum(1, np.minimum(np.minimum(XX - X[0] + (9 if X[0] < 116.1 else 0), X[-1] - XX), np.minimum(YY - Y[0], Y[-1] - YY)) / .8); col = np.zeros((*XX.shape, 4)); col[..., 0] = h; col[..., 3] = h; col[..., 1] = 1 - h; mesh(f"WG_g{i}", X, Y, ground.terrain(XX, YY) + .035 + .035 * ed - .10 * (1 - ed) + .03 * h * ground.fbm(XX / .7, YY / .7, 49, 3), col)
publish("WORLD_GROUND")''')
open(p, "w", encoding="utf-8").write(s)
