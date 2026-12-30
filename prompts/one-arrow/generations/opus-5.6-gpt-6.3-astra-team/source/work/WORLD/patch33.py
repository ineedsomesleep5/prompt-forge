def ed(p, L):
    s = open(p, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
ed("work/WORLD/ground_sim.py", [
 (".55 * ss(77.5, 81.0, x) * (1 - ss(83, 86, x)) + .75 * ss(82, 88, x)", ".62 * ss(77.5, 81.0, x) * (1 - ss(83, 87, x)) * ss(-.28, .30, fbm(x / 1.9, y / 2.3, 39, 4) + .55 * np.exp(-(r / 1.3) ** 2)) + .75 * ss(82, 90, x)")])
ed("work/WORLD/build_ground.py", [("def sew(x0, x1, y, st, ax=0):", '''def up(a):          # the 4 cm map on the 1 cm grid
    a = a[int(round((-9 + 34) / .04)):, int(round((-9 + 62) / .04)):].astype(np.float32); u = np.arange(zz.shape[0]) / 4; i = u.astype(int); t = (u - i)[:, None].astype(np.float32); b = a[i] * (1 - t) + a[i + 1] * t; u = np.arange(ny) / 4; i = u.astype(int); t = (u - i)[None].astype(np.float32); return b[:, i] * (1 - t) + b[:, i + 1] * t
gx = (-9 + r * np.arange(zz.shape[0], dtype=np.float32))[:, None]; gy = (-9 + r * np.arange(ny, dtype=np.float32))[None]; wb = np.minimum(np.minimum(ground.ss(0, 3.2, 87.9 - gx), ground.ss(0, 1.6, gx + 8.8)), ground.ss(0, 1.9, 8.8 - np.abs(gy))).astype(np.float32)          # near its border the fine ground melts into the coarse one: no line
zz = (wb * zz + (1 - wb) * up(D["wide"]["z"])).astype(np.float32)
for q, nm in enumerate(("mud", "snow", "wat", "comp")): CH[..., q] = wb * CH[..., q] + (1 - wb) * up(D["wide"][nm]) / 255.
def sew(x0, x1, y, st, ax=0):''')])
