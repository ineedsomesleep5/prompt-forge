"""WORLD: height maps -> publish/WORLD_GROUND.blend, collection WORLD_GROUND (meshes only, material by core/world.py).  tools/q.py cpu -- --python work/WORLD/build_ground.py"""
import sys; sys.path.insert(0, "core"); from common import *
import numpy as np, ground, time
t0 = time.time(); reset(); C = coll("WORLD_GROUND"); D = {k: np.load(P("tmp", "WORLD", k + ".npz")) for k in ("near", "wide")}; D = {k: {n: d[n] for n in d.files} for k, d in D.items()}
import firetable; HOUSES = [(v["at"][0], v["at"][1], v["w"]) for v in firetable.FIRES.values() if v["kind"] == "house"]; assert HOUSES
def scorch(X, Y):
    """snow melts and the soil is sooty round a burning house: 1 = bare black mud"""
    h = np.zeros_like(X)
    for fx, fy, w in HOUSES: d = np.hypot(X - fx, Y - fy) / (w * .62) * (1 + .38 * ground.fbm(X / 2.6, Y / 2.6, 48, 4)); h = np.maximum(h, 1 - ground.ss(.95, 2.1, d))
    return h
def mesh(name, X, Y, Z, col, hole=None):
    """grid X (n) x Y (m); hole = (x0,x1,y0,y1) left open"""
    n, m = Z.shape; F = np.ones((n - 1, m - 1), bool)
    for h in hole or []:
        cx = (X[:-1] >= h[0] - 1e-6) & (X[1:] <= h[1] + 1e-6); cy = (Y[:-1] >= h[2] - 1e-6) & (Y[1:] <= h[3] + 1e-6); F &= ~(cx[:, None] & cy[None])
    i, j = np.nonzero(F); a = i * m + j; q = np.stack([a, a + m, a + m + 1, a + 1], 1).astype(np.int32); used = np.zeros(n * m, bool); used[q.ravel()] = True; idx = (np.cumsum(used) - 1).astype(np.int32); q = idx[q]
    V = np.stack([np.repeat(X, m), np.tile(Y, n), Z.ravel()], 1)[used].astype(np.float32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32))
    me.update(calc_edges=True); me.shade_smooth(); at = me.attributes.new("g", 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", col.reshape(-1, 4)[used].astype(np.float32).ravel()); o = bpy.data.objects.new(name, me); C.objects.link(o); print(name, len(q), flush=True); return o
def part(name, k, x0, x1, y0, y1, st, hole=None):
    d = D[k]; r = float(d["r"]); a = int(round((x0 - float(d["x0"])) / r)); b = int(round((x1 - float(d["x0"])) / r)); c = int(round((y0 - float(d["y0"])) / r)); e = int(round((y1 - float(d["y0"])) / r)); s = np.s_[a:b + 1:st, c:e + 1:st]
    Z = d["z"][s]; X = float(d["x0"]) + (a + np.arange(Z.shape[0]) * st) * r; Y = float(d["y0"]) + (c + np.arange(Z.shape[1]) * st) * r; return mesh(name, X, Y, Z, np.stack([d[n][s] / 255. for n in ("mud", "snow", "wat", "comp")], -1), hole)
w_ = D["wide"]; i0 = int((100 + 34) / .04); XX, YY = np.meshgrid(-34 + .04 * np.arange(i0, w_["z"].shape[0]), -62 + .04 * np.arange(w_["z"].shape[1]), indexing="ij"); hh = scorch(XX[::5, ::5], YY[::5, ::5]); hh = np.kron(hh, np.ones((5, 5)))[:XX.shape[0], :XX.shape[1]].astype(np.float32)
w_["mud"][i0:] = np.maximum(w_["mud"][i0:], hh * 250).astype(np.uint8); w_["comp"][i0:] = np.maximum(w_["comp"][i0:], hh * 255).astype(np.uint8); w_["snow"][i0:] = (w_["snow"][i0:] * (1 - hh)).astype(np.uint8)
# NEAR: three grids (1, 2, 4 cm) welded into one skin; odd border points of the finer grid lie on the coarser edge, so nothing gapes
d = D["near"]; r = .01; zz = d["z"]; CH = np.stack([d[n] / np.float32(255) for n in ("mud", "snow", "wat", "comp")], -1); ny = zz.shape[1]; ix = lambda v: int(round((v + 9) / r))
def up(a):          # the 4 cm map on the 1 cm grid
    a = a[int(round((-9 + 34) / .04)):, int(round((-9 + 62) / .04)):].astype(np.float32); u = np.arange(zz.shape[0]) / 4; i = u.astype(int); t = (u - i)[:, None].astype(np.float32); b = a[i] * (1 - t) + a[i + 1] * t; u = np.arange(ny) / 4; i = u.astype(int); t = (u - i)[None].astype(np.float32); return b[:, i] * (1 - t) + b[:, i + 1] * t
gx = (-9 + r * np.arange(zz.shape[0], dtype=np.float32))[:, None]; gy = (-9 + r * np.arange(ny, dtype=np.float32))[None]; wb = np.minimum(np.minimum(ground.ss(0, 3.2, 87.9 - gx), ground.ss(0, 1.6, gx + 8.8)), ground.ss(0, 1.9, 8.8 - np.abs(gy))).astype(np.float32)          # near its border the fine ground melts into the coarse one: no line
zz = (wb * zz + (1 - wb) * up(D["wide"]["z"])).astype(np.float32)
for q, nm in enumerate(("mud", "snow", "wat", "comp")): CH[..., q] = wb * CH[..., q] + (1 - wb) * up(D["wide"][nm]) / 255.
def sew(x0, x1, y, st, ax=0):            # line of the fine grid along a coarse edge
    if ax == 0: i = np.arange(ix(x0), ix(x1) + 1, st); j = np.full(len(i), ix(y))
    else: j = np.arange(ix(x0), ix(x1) + 1, st); i = np.full(len(j), ix(y))
    z = zz[i, j].copy(); z[1:-1:2] = (z[:-2:2] + z[2::2]) / 2; zz[i, j] = z
for y in (-1.52, 1.52): sew(24, 84, y, 1)
for x in (24, 84): sew(-1.52, 1.52, x, 1, 1)
for y in (-4, 4): sew(-9, 87.96, y, 2)
Q = []
for (x0, x1, y0, y1, st, h) in ((24, 84, -1.52, 1.52, 1, None), (-9, 87.96, -4, 4, 2, (24, 84, -1.52, 1.52)), (-9, 87.96, -8.96, 8.96, 4, (-9, 88, -4, 4))):
    I = np.arange(ix(x0), ix(x1), st); J = np.arange(ix(y0), ix(y1), st); II, JJ = np.meshgrid(I, J, indexing="ij")
    if h: k = ~((II >= ix(h[0])) & (II < ix(h[1])) & (JJ >= ix(h[2])) & (JJ < ix(h[3]))); II, JJ = II[k], JJ[k]
    II, JJ = II.ravel(), JJ.ravel(); Q.append(np.stack([II * ny + JJ, (II + st) * ny + JJ, (II + st) * ny + JJ + st, II * ny + JJ + st], 1))
QA = np.concatenate(Q); QI = QA[:, 0] // ny; BX = (-9., 24., 44., 64., 88.)
for t in range(4):          # tiles along the flight, so a section loads only what it can see (core/world.py). Each runs 12 cm under its neighbour, sinking 2 mm per 10 cm: no gap, no line
    k = (QI >= ix(BX[t])) & (QI < ix(BX[t + 1]) + (12 if t < 3 else 0)); u, q = np.unique(QA[k], return_inverse=True); q = q.reshape(-1, 4).astype(np.int32); i, j = np.divmod(u, ny); V = np.stack([-9 + i * r, -9 + j * r, zz[i, j] - (.02 * np.maximum(0, -9 + i * r - BX[t + 1]) if t < 3 else 0)], 1).astype(np.float32)
    me = bpy.data.meshes.new(f"WG_near{t}"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    at = me.attributes.new("g", 'FLOAT_COLOR', 'POINT'); at.data.foreach_set("color", CH[i, j].astype(np.float32).ravel()); o = bpy.data.objects.new(f"WG_near{t}", me); C.objects.link(o); print(o.name, len(q))
def _low(a, s):          # lowest height in the blocks round each coarse point
    n, m = -(-a.shape[0] // s), -(-a.shape[1] // s); b = np.pad(a, ((0, n * s - a.shape[0]), (0, m * s - a.shape[1])), mode="edge").reshape(n, s, m, s).min((1, 3)); c = np.pad(b, 1, mode="edge"); return np.min([c[i:i + n, j:j + m] for i in (0, 1, 2) for j in (0, 1, 2)], axis=0)
st = 32; II, JJ = np.arange(0, zz.shape[0], st), np.arange(0, ny, st); mesh("WG_c", -9 + r * II, -9 + r * JJ, _low(zz, st)[:len(II), :len(JJ)] - .06, CH[::st, ::st])          # a coarse floor under all of it: where a tile is left out no light comes from below
q = w_["z"]; ia, ib, ja, jb = [int(round(v / .04)) for v in (76 + 34, 107.92 + 34, 62 - 17.92, 62 + 17.92)]          # finer skin under the front ranks, so their prints stay prints; its rim is sewn to the 8 cm grid
for l in (q[ia:ib + 1, ja], q[ia:ib + 1, jb], q[ia, ja:jb + 1], q[ib, ja:jb + 1]): l[1:-1:2] = (l[:-2:2] + l[2::2]) / 2
part("WG_f", "wide", 76, 107.92, -17.92, 17.92, 1, [(-8.9, 87.9, -8.8, 8.8)])
part("WG_d", "wide", -34, 116, -26, 26, 2, [(-8.9, 87.9, -8.8, 8.8), (76, 107.92, -17.92, 17.92)])
part("WG_e", "wide", -34, 116, -61.92, 61.92, 6, [(-34, 116, -25.8, 25.8)])
g = lambda a, b, s, k: np.array([a + (b - a) * ((1 + k) ** (u * s) - 1) / ((1 + k) ** s - 1) for u in np.linspace(0, 1, s + 1)])
X = np.concatenate([-34 - g(0, 260, 60, .05)[::-1], np.linspace(-34, 116, 120)[1:-1], 116 + g(0, 900, 130, .035)]); Y = np.concatenate([-61.8 - g(0, 700, 100, .04)[::-1], np.linspace(-61.8, 61.8, 100)[1:-1], 61.8 + g(0, 700, 100, .04)])
XX, YY = np.meshgrid(X, Y, indexing="ij"); Z = ground.terrain(XX, YY) + .035 - .16 * ((XX > -34.5) & (XX < 116.1) & (np.abs(YY) < 61.9)); col = np.zeros((*Z.shape, 4)); col[..., 1] = 1; col[..., 0] = .3 * ground.ss(100, 112, XX) * (np.abs(YY) < 50) * np.clip(.5 + ground.fbm(XX / 9, YY / 9, 3), 0, 1); mesh("WG_f", X, Y, Z, col, [(-31, 113, -59, 59)])
for i, (fx, fy, w) in enumerate(HOUSES):          # beyond the simulated field the big grid is too coarse for the burnt spots: fine skins on top
    R = w * 1.75; X = np.arange(max(116.05, fx - R), fx + R, .16); Y = np.arange(fy - R, fy + R, .16)
    if len(X) < 4: continue
    XX, YY = np.meshgrid(X, Y, indexing="ij"); h = scorch(XX, YY); ed = np.minimum(1, np.minimum(np.minimum(XX - X[0] + (9 if X[0] < 116.1 else 0), X[-1] - XX), np.minimum(YY - Y[0], Y[-1] - YY)) / .8); col = np.zeros((*XX.shape, 4)); col[..., 0] = h; col[..., 3] = h; col[..., 1] = 1 - h; mesh(f"WG_g{i}", X, Y, ground.terrain(XX, YY) + .035 + .035 * ed - .10 * (1 - ed) + .03 * h * ground.fbm(XX / .7, YY / .7, 49, 3), col)
X = np.arange(113.2, 147, .16); Y = np.arange(-7.5, 12.5, .16); XX, YY = np.meshgrid(X, Y, indexing="ij"); yc = 2.5 * ground.ss(114, 132, XX) + .5 * np.sin(XX * .35); hw = 3.4 + .9 * ground.fbm(XX / 4, XX * 0, 45, 2) + 5 * ground.ss(140, 146, XX); d = np.abs(YY - yc) / hw + .55 * ground.fbm(XX / 2.2, YY / 1.6, 46, 4); h = 1 - ground.ss(.25, 1.35, d); ed = np.clip(np.minimum(YY - Y[0], Y[-1] - YY) / 1.5, 0, 1) * np.clip((X[-1] - XX) / 1.5, 0, 1) * ground.ss(0, 2.6, XX - X[0] + .5 * ground.fbm(YY / 1.3, XX / 1.3, 43, 3))          # the way up to the gate, trodden to mud
h = h * ed; col = np.zeros((*XX.shape, 4)); ya = YY - yc + .5 * ground.fbm(XX / 5., YY / 5., 42, 2); lane = np.exp(-((np.abs(ya) - .72) / .30) ** 2) + .8 * np.exp(-((ya + 2.1) / .45) ** 2) + .6 * np.exp(-((ya - 2.0) / .38) ** 2); st = ground.fbm(XX / 6.5, ya / .55, 47, 4); col[..., 0] = np.clip(h * (.30 + .75 * lane + .55 * st + .16 * ground.fbm(XX / .5, YY / .35, 44, 3)), 0, 1); col[..., 3] = h; col[..., 1] = 1 - .7 * h; mesh("WG_h", X, Y, ground.terrain(XX, YY) + .035 + .03 * ed - .13 * (1 - ed) + h * (.050 * ground.fbm(XX / 2.4, ya / .42, 49, 4) - .02 - .055 * np.clip(lane, 0, 1)), col)
publish("WORLD_GROUND"); import shutil
for k in range(20):          # ground and foot heights change in the same moment
    try: shutil.copy(P("tmp", "WORLD", "feet_new.npz"), P("publish", "world", "_feet.npz")); os.replace(P("publish", "world", "_feet.npz"), P("publish", "world", "feet.npz")); print("FEET live"); break
    except PermissionError: time.sleep(.5)
print("total", round(time.time() - t0, 1))
