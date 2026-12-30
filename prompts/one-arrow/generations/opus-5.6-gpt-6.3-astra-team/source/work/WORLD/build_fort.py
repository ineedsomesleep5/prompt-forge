"""WORLD: the castle and the village -> publish/WORLD_FORT.blend (WORLD_FORT).  tools/q.py cpu -- --python work/WORLD/build_fort.py     (view: q.py gpu ... -- view)
Built like the real thing: battered dry stone base (ishigaki), plaster over dark weather boards, lattice windows, curved ribbed tile roofs with rafters, hip ridges, gables, snow that melts where it burns.
Places, sizes and storey heights come from core/fort.py (FIRE's flames are baked on them): do not change them here."""
import sys; sys.path.insert(0, "core"); from common import *
import random, numpy as np, fort, ground; from ground import ground_z, fbm, ss; from world import NT, new_mat
reset(); C = coll("WORLD_FORT"); MATS = {}
def material(name, fn): m, n = new_mat("WORLD_" + name); s = fn(n); n.node("ShaderNodeOutputMaterial", {"Surface": s}); MATS[name] = m
def P_(n, col, r, bump=None, dist=1.): return n.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": r, **({"Normal": n.node("ShaderNodeBump", {"Height": bump, "Strength": 1., "Distance": dist}).outputs[0]} if bump is not None else {})}).outputs[0]
SNOW = (.66, .69, .73)
def geo(n): g = n.node("ShaderNodeNewGeometry"); return g.outputs["Position"], n.node("ShaderNodeSeparateXYZ", {0: g.outputs["Normal"]}).outputs[2], n.sep(n.node("ShaderNodeAttribute", attribute_name="c").outputs["Color"])
def soot(n, p): a = n.noise(n.vmath("MULTIPLY", p, (.17, .17, .06)), 1., 3); b = n.noise(n.vmath("MULTIPLY", p, (1.6, 1.6, .30)), 1., 5, .62); return n.math("ADD", n.math("MULTIPLY", a, 1.5), n.math("MULTIPLY", b, .7))
def f_stone(n):
    p, nz, c = geo(n); a = n.noise(p, 3.2, 5, .6); b = n.noise(p, 17., 4); col = n.mix(c[0], (.085, .080, .074), (.235, .225, .205)); col = n.mix(1., col, n.mix(n.map(a, .3, .7), (.62, .60, .58), (1.2, 1.17, 1.1)), "MULTIPLY"); col = n.mix(c[1], (.018, .016, .014), col); col = n.mix(n.map(soot(n, p), 1.05, 1.4, 0., .8), col, (.022, .020, .018))
    k = n.map(n.math("ADD", nz, n.math("MULTIPLY", n.math("SUBTRACT", b, .5), .35)), .60, .74); return P_(n, n.mix(k, col, SNOW), .85, n.math("ADD", n.math("MULTIPLY", a, .05), n.math("MULTIPLY", b, .018)))
def f_plaster(n):
    p, nz, c = geo(n); k = n.math("ADD", soot(n, p), n.math("MULTIPLY", c[0], .55)); f = n.noise(p, 6., 4); s = n.map(n.math("ADD", k, n.math("MULTIPLY", f, .16)), 1.02, 1.50); drip = n.noise(n.vmath("MULTIPLY", p, (5., 5., .5)), 1., 4); col = n.mix(n.map(drip, .42, .72, 0., .55), (.43, .41, .375), (.25, .225, .195)); return P_(n, n.mix(s, col, (.020, .018, .016)), .9, n.math("MULTIPLY", f, .02))
def f_board(n):
    p, nz, c = geo(n); z = n.node("ShaderNodeSeparateXYZ", {0: p}).outputs[2]; fr = n.math("FRACT", n.math("MULTIPLY", z, 3.7)); gr = n.noise(n.vmath("MULTIPLY", p, (1.2, 1.2, 22.)), 1., 4); col = n.mix(gr, (.020, .017, .015), (.075, .060, .048)); col = n.mix(n.map(fr, .0, .14, 1., 0.), col, (.006, .005, .005)); return P_(n, col, .8, n.math("MULTIPLY", fr, .035))
def f_char(n):
    p, nz, c = geo(n); a = n.noise(p, 2.1, 4); b = n.noise(p, 14., 4, .65); col = n.mix(b, (.010, .009, .008), (.050, .043, .038)); s = n.map(n.math("ADD", nz, n.math("MULTIPLY", n.math("SUBTRACT", a, .5), 1.4)), .85, 1.1); s = n.math("MULTIPLY", s, n.math("SUBTRACT", 1., c[0]))
    glow = n.math("MULTIPLY", n.math("MULTIPLY", n.map(b, .60, .70), n.map(a, .50, .64)), c[0]); return n.node("ShaderNodeAddShader", {0: P_(n, n.mix(s, col, SNOW), .85), 1: n.node("ShaderNodeEmission", {"Color": (1., .27, .05), "Strength": n.math("MULTIPLY", glow, 7.)}).outputs[0]}).outputs[0]
def f_wood(n): p, nz, c = geo(n); a = n.noise(p, 1.4, 5); s = n.map(n.math("ADD", nz, n.math("MULTIPLY", n.math("SUBTRACT", a, .5), 1.)), .75, 1.); return P_(n, n.mix(s, n.mix(a, (.030, .024, .019), (.105, .078, .058)), SNOW), .85)
def f_tile(n):          # c = (snow, soot, -)
    p, nz, c = geo(n); a = n.noise(p, 2.3, 5, .6); b = n.noise(p, 11., 4); col = n.mix(a, (.040, .043, .048), (.105, .110, .120)); col = n.mix(c[1], col, (.014, .012, .011)); k = n.map(n.math("ADD", c[0], n.math("ADD", n.math("MULTIPLY", n.math("SUBTRACT", a, .5), .55), n.math("MULTIPLY", n.math("SUBTRACT", b, .5), .35))), .42, .58); return P_(n, n.mix(k, col, SNOW), n.fmix(k, .42, .75), n.math("MULTIPLY", b, .02))
def f_thatch(n): p, nz, c = geo(n); a = n.noise(n.vmath("MULTIPLY", p, (1., 9., 1.)), 1.3, 5); b = n.noise(p, .9, 4); k = n.math("MULTIPLY", n.map(b, .38, .60), n.map(c[1], .05, .42, 1., 0.)); return P_(n, n.mix(k, n.mix(c[1], n.mix(a, (.055, .043, .031), (.16, .13, .09)), (.014, .012, .010)), SNOW), .9, n.math("MULTIPLY", a, .06))
def f_drift(n): p, nz, c = geo(n); a = n.noise(p, 1.7, 4); b = n.noise(p, 24., 4); return P_(n, n.mix(n.map(a, .3, .7), (.70, .72, .74), (.60, .63, .67)), .7, n.math('ADD', n.math('MULTIPLY', a, .05), n.math('MULTIPLY', b, .008)))
for k, f in dict(drift=f_drift, stone=f_stone, plaster=f_plaster, board=f_board, char=f_char, wood=f_wood, tile=f_tile, thatch=f_thatch).items(): material(k, f)
ML = list(MATS)
class B:
    def __init__(s): s.V, s.F, s.M, s.K, s.n = [], [], [], [], 0
    def add(s, V, F, m, c=(0, 0, 0)):
        V = np.asarray(V, float).reshape(-1, 3); c = np.asarray(c, float); s.V.append(V); s.F.append(np.asarray(F, int).reshape(-1, 4) + s.n); s.M.append(np.full(len(s.F[-1]), ML.index(m))); s.K.append(np.broadcast_to(c, (len(V), 3)) if c.ndim == 1 else c.reshape(-1, 3)); s.n += len(V)
    def grid(s, Q, m, c=(0, 0, 0), keep=None):
        n, k = Q.shape[:2]; i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"); F = np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1], -1)
        F = F[keep] if keep is not None else F.reshape(-1, 4); s.add(Q, F, m, c)
    def quad(s, p, m, c=(0, 0, 0)): s.add([tuple(q) for q in p], [(0, 1, 2, 3)], m, c)
    def beam(s, a, b, t, m, u=None, c=(0, 0, 0)):
        a, b = Vector(a), Vector(b)
        if (b - a).length < 1e-4: return
        d = (b - a).normalized(); x = d.cross(Vector((0, 0, 1)) if abs(d.z) < .95 else Vector((1, 0, 0))).normalized(); y = d.cross(x); u = (u or t) / 2; t /= 2
        s.add([tuple(p + x * i * t + y * j * u) for p in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (0, 3, 2, 1), (4, 5, 6, 7)), m, c)
    def obj(s, name, x, y, rot, sink=.4, z=None):
        V = np.concatenate(s.V); F = np.concatenate(s.F); me = bpy.data.meshes.new("WORLD_" + name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32)); [me.materials.append(MATS[k]) for k in ML]; me.polygons.foreach_set("material_index", np.concatenate(s.M).astype(np.int32)); me.update(calc_edges=True); me.validate()
        K = np.ones((len(V), 4), np.float32); K[:, :3] = np.concatenate(s.K); me.attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", K.ravel()); o = bpy.data.objects.new("WORLD_" + name, me); C.objects.link(o); o.location = (x, y, ground_z(x, y) - sink if z is None else z); o.rotation_euler.z = math.radians(rot); print(name, len(F), flush=True); return o
    # ---- roofs. A slope is a grid: u along the eave, t from the eave (0) to its top (1)
    def slope(s, e0, e1, r0, r1, h, lift, ruin, seed, rib=.30, pitch=.0):
        """e0, e1 = ends of the eave (x,y), r0, r1 = ends of the upper edge, z from e.z to e.z+h; concave, corners swept up, round tile ribs, snow, burnt holes with the rafters left"""
        e0, e1, r0, r1 = (np.array(q, float) for q in (e0, e1, r0, r1)); L = np.linalg.norm(e1 - e0); nu = max(8, int(L / rib * 4)); nt = max(7, int(np.hypot(h, np.linalg.norm((e0 + e1 - r0 - r1)[:2]) / 2) / .28)); u = np.linspace(0, 1, nu + 1)[:, None]; t = np.linspace(0, 1, nt + 1)[None]; E = e0 + (e1 - e0) * u[..., None]; T = r0 + (r1 - r0) * u[..., None]; Q = np.repeat(E, nt + 1, 1) * (1 - t[..., None]) + T * t[..., None]; w = np.abs(2 * u - 1)
        zz = e0[2] + h * (.42 * t + .58 * t ** 1.7) + lift * w ** 5 * (1 - t) ** 1.3; x = u * L; fb = fbm(x / 2.2 + seed * 3.1, t * 2.4 * h / 1.6 + seed, 90 + seed, 4); hot = np.clip(fb * 1.6 + ruin * 1.15 - .52, 0, 1); hole = fb > .62 - .95 * ruin; sn = np.clip(.95 - 1.9 * hot - .55 * t * (1 - ruin) * 0 + .35 * fbm(x / .9, t * 5, 70 + seed, 3), 0, 1); k = np.clip((sn - .42) / .2, 0, 1)
        ribs = .055 * np.abs(np.cos(np.pi * x / rib)) ** .8; sag = .10 * hot * np.sin(x * 1.9 + seed); Q[..., 2] = zz + ribs * (1 - .75 * k) + .085 * k - sag; mid = lambda a: a[:-1, :-1]; keep = ~(mid(np.broadcast_to(hole, Q.shape[:2])) & (np.random.default_rng(seed).random((nu, nt)) < .985)); s.grid(Q, "tile", np.stack(np.broadcast_arrays(sn, hot, 0 * hot), -1), keep)
        ed = Q[:, 0].copy(); lo = ed.copy(); lo[:, 2] = zz[:, 0] - .17; s.grid(np.stack([ed, lo], 1), "char", (min(1, ruin * .6), 0, 0))                # eave board
        R = np.linspace(0, nu, max(3, int(L / .42)) + 1).astype(int)          # rafters: their ends show under the eave, their backs where the tiles are gone
        for i in R:
            a = E[i, 0].copy(); a[2] = zz[i, 0] - .19; b = T[i, 0].copy(); b[2] = zz[i, -1] - .19; m = Q[i, nt // 2].copy(); m[2] = zz[i, nt // 2] - .19; s.beam(a, m, .09, "char", .13, (ruin, 0, 0)); s.beam(m, b, .09, "char", .13, (ruin, 0, 0))
        for j in range(1, nt, 2): a, b = Q[0, j].copy(), Q[-1, j].copy(); a[2], b[2] = zz[0, j] - .10, zz[-1, j] - .10; s.beam(a, b, .06, "char", .05, (ruin, 0, 0))
        return Q, zz
    def ridge(s, a, b, t=.30, orn=False, soot=0.):
        a, b = Vector(a), Vector(b); s.beam(a + Vector((0, 0, .06)), b + Vector((0, 0, .06)), t, "tile", t * 1.25, (.1, soot, 0)); s.beam(a + Vector((0, 0, .06 + t * .68)), b + Vector((0, 0, .06 + t * .68)), t * .66, "tile", t * .34, (.9 - soot, soot, 0))
        if orn:                    # fish tail at the ends
            d = (b - a).normalized()
            for p, e in ((a, -1), (b, 1)):
                q = [p + d * e * o + Vector((0, 0, z)) for o, z in ((-.10, .2), (.10, .50), (.02, .85), (-.22, 1.12))]; [s.beam(q[i], q[i + 1], .24 - .06 * i, "tile", .30 - .07 * i, (0, .3, 0)) for i in range(3)]
    def skirt(s, w, d, w2, d2, z, h, over, ruin, seed, lift=.30, gable=0.):
        """roof round a storey: from the eave down to the foot of the next, smaller storey (w2, d2)"""
        X, Y, x, y = d / 2 + over, w / 2 + over, d2 / 2, w2 / 2; ov = [(-X, -Y), (-X, Y), (X, Y), (X, -Y)]; iv = [(-x, -y), (-x, y), (x, y), (x, -y)]
        for k in range(4): a, b, p, q = ov[k], ov[(k + 1) % 4], iv[k], iv[(k + 1) % 4]; s.slope((*a, z), (*b, z), (*p, z), (*q, z), h, lift, ruin, seed + k)
        for a, p in zip(ov, iv):
            P3 = [Vector((a[0] + (p[0] - a[0]) * t, a[1] + (p[1] - a[1]) * t, z + h * (.42 * t + .58 * t ** 1.7) + lift * (1 - t) ** 1.3 + .05)) for t in np.linspace(0, 1, 5)]; [s.ridge(P3[i], P3[i + 1], .17, soot=ruin * .8) for i in range(4)]
        if gable: s.gable(0, -X + .25, z + .10, gable, h + .95, X - x + .4, ruin, seed)
    def gable(s, yc, x, z, w, h, depth, ruin, seed):
        """chidori-hafu: the triangular gable on the front of a roof"""
        n = 9; t = np.linspace(0, 1, n); cur = lambda q: h * (.42 * q + .58 * q ** 1.7)
        for e in (-1, 1): s.slope((x - .25, yc + e * w / 2, z), (x + depth, yc + e * w / 2, z), (x - .25, yc, z), (x + depth, yc, z), h, .0, ruin * .8, seed + 11 + e)
        Q = np.array([[(x + .12, yc - w / 2 * (1 - q) * .93, z - .05), (x + .12, yc - w / 2 * (1 - q) * .93, z + cur(q) - .12)] for q in t] + [[(x + .12, yc + w / 2 * (1 - q) * .93, z - .05), (x + .12, yc + w / 2 * (1 - q) * .93, z + cur(q) - .12)] for q in t[::-1]]); s.grid(Q, "plaster", (ruin, 0, 0))
        for e in (-1, 1): [s.beam((x - .20, yc + e * w / 2 * (1 - t[i]), z + cur(t[i]) - .10), (x - .20, yc + e * w / 2 * (1 - t[i + 1]), z + cur(t[i + 1]) - .10), .09, "char", .26, (ruin * .7, 0, 0)) for i in range(n - 1)]
        s.beam((x - .24, yc, z + h - .85), (x - .24, yc, z + h - .15), .30, "char", .07); s.ridge((x - .35, yc, z + h + .05), (x + depth, yc, z + h + .05), .24, soot=ruin)
    def top(s, w, d, z, h, over, ruin, seed, lift=.38, orn=True):
        """irimoya: hipped below, gabled above; ridge across our view"""
        X, Y = d / 2 + over, w / 2 + over; f = .42; hh = h * (.42 * f + .58 * f ** 1.7); xm = X * (1 - f); ym = max(Y - X * f * 1.05, Y * .55)
        for e in (-1, 1):
            s.slope((e * X, -Y, z), (e * X, Y, z), (e * xm, -ym, z), (e * xm, ym, z), hh, lift, ruin, seed + e + 2); s.slope((e * xm, -ym, z + hh), (e * xm, ym, z + hh), (0, -ym, z), (0, ym, z), h - hh, .0, min(1, ruin * 1.15), seed + e + 5); s.slope((-X, e * Y, z), (X, e * Y, z), (-xm, e * ym, z), (xm, e * ym, z), hh, lift, ruin, seed + e + 8)
            [s.ridge((a * X, e * Y, z + lift + .02), (a * xm, e * ym, z + hh + .05), .18, soot=ruin * .8) for a in (-1, 1)]
            s.add([(-xm, e * ym * .97, z + hh - .1), (xm, e * ym * .97, z + hh - .1), (0, e * ym * .97, z + h), (0, e * ym * .97, z + h)], [(0, 1, 2, 3)], "plaster", (ruin, 0, 0)); [s.beam((a * xm, e * (ym + .05), z + hh), (0, e * (ym + .05), z + h), .10, "char", .28) for a in (-1, 1)]
        if ruin < .95: s.ridge((0, -ym - .1, z + h + .05), (0, ym + .1, z + h + .05), .36, orn, ruin * .7)
    # ---- walls
    def wall(s, a, b, z0, z1, ruin, seed, board=.42, win=True, cell=.15):
        """plaster over weather boards on a timber frame. Fire has eaten holes: there only the frame and its embers stand"""
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(4, int(round(L / cell))); m = max(4, int(round((z1 - z0) / cell))); U = np.linspace(0, 1, n + 1); W = np.linspace(z0, z1, m + 1); d = (b - a) / L; out = np.array((d[1], -d[0])); g = np.random.default_rng(seed); Q = np.zeros((n + 1, m + 1, 3)); Q[..., :2] = (a + (b - a) * U[:, None])[:, None]; Q[..., 2] = W[None]
        um, wm = (U[:-1] + U[1:])[:, None] * L / 2, (W[:-1] + W[1:])[None] / 2; no = fbm(um / 1.5 + seed * 1.7, wm / 1.9 + seed, 60 + seed % 7, 4); no = no + .22 * fbm(um / .38 + seed, wm / .5, 66, 3); gone = no > .62 - .98 * ruin; zb = z0 + board * (z1 - z0); up = wm > zb; op = np.zeros_like(gone)
        if win:
            nw = max(1, int(L / 2.6)); c0 = (np.arange(nw) + .5) * L / nw; zc = zb + .52 * (z1 - zb); hw, hz = .62, min(.5, .30 * (z1 - zb))
            for c in c0:
                op |= (np.abs(um - c) < hw) & (np.abs(wm - zc) < hz); p = lambda q, z, o=.05: (*(a + d * q + out * o), z)
                for q in np.arange(c - hw, c + hw + .01, hw / 3.5): s.beam(p(q, zc - hz - .15), p(q, zc + hz + .15), .075, "char", None, (ruin * .6, 0, 0))
                for z in (zc - hz - .15, zc + hz + .15): s.beam(p(c - hw - .15, z, .07), p(c + hw + .15, z, .07), .12, "char", .10)
        so = np.clip(ruin + .8 * fbm(U[:, None] * L / 2 + seed, W[None] / 1.3, 64, 3), 0, 1); s.grid(Q, "plaster", np.stack([so, so * 0, so * 0], -1), ~gone & ~op & up); Q2 = Q.copy(); Q2[..., :2] += out * (.06 + .05 * (1 - (W[None] - z0) / (z1 - z0)))[..., None]; s.grid(Q2, "board", (0, 0, 0), ~gone & ~up)
        for q in np.arange(0, L + .01, L / max(2, round(L / 1.55))): s.beam((*(a + d * q - out * .02), z0), (*(a + d * q - out * .02), z1), .17, "char", None, (ruin, 0, 0))
        for z in (z0 + .1, zb, z1 - .12): s.beam((*(a + out * .07), z), (*(b + out * .07), z), .14, "char", .16, (ruin * .7, 0, 0))
        if ruin > .3: [s.beam((*(a + d * (L * i / 4)), z0), (*(a + d * (L * (i + 1) / 4)), z1), .10, "char", None, (ruin, 0, 0)) for i in range(4)]
    def storey(s, w, d, z0, z1, ruin, seed, **k):
        x, y = d / 2, w / 2; v = [(-x, y), (-x, -y), (x, -y), (x, y)]; [s.wall(v[i], v[(i + 1) % 4], z0, z1, ruin, seed + i * 3, **k) for i in range(4)]
    # ---- dry stone
    def stones(s, P2, out, zt, H, bat, seed=0, r=.055, sx=.95, sy=.58):
        """battered stone face under the line P2 (n,2) with outward normals out (n,2), top heights zt (n,), height H (n,), foot stands bat*H out: big fitted stones, open joints"""
        n = len(P2); m = int(H.max() / r) + 1; t = np.linspace(0, 1, m); S_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P2, axis=0), axis=1))]); X = np.repeat(S_[:, None], m, 1); h = H[:, None] * t[None]; g = np.random.default_rng(seed + 5); gx, gy = int(S_[-1] / sx) + 6, int(H.max() / sy) + 6; J = g.uniform(-.36, .36, (gx, gy, 2)); val = g.random((gx, gy)); off = g.uniform(-.055, .055, (gx, gy)); ti = g.uniform(-.13, .13, (gx, gy, 2)); f1 = np.full(X.shape, 9.); f2 = f1.copy(); ID = np.zeros((*X.shape, 2), int); ci = np.floor(X / sx).astype(int); cj = np.floor(h / sy).astype(int); DX = np.zeros_like(X); DY = DX.copy(); wob = .10 * fbm(X / .35, h / .35, 41, 2)
        for di in (-1, 0, 1, 2):
            for dj in (-1, 0, 1):
                i, j = ci + di + 1, cj + dj + 1; ox = (i - 1 + .5 * ((j % 2) == 1) + .25 + J[i, j, 0]) * sx; oy = (j - 1 + .5 + J[i, j, 1] * .7) * sy; dx, dy = X - ox, h - oy; q = np.abs(dx / sx) ** 2.4 + np.abs(dy / sy) ** 2.4; q = q ** (1 / 2.4) + wob; new = q < f1; f2 = np.where(new, f1, np.minimum(f2, q)); f1 = np.where(new, q, f1); ID[new] = np.stack([i, j], -1)[new]; DX = np.where(new, dx, DX); DY = np.where(new, dy, DY)
        e = np.clip((f2 - f1) / .20, 0, 1); I = (ID[..., 0], ID[..., 1]); o = .13 * e ** .55 + (off[I] + ti[I][..., 0] * DX + ti[I][..., 1] * DY) * np.clip(e * 3, 0, 1); ba = bat * H[:, None] * (1 - t[None]) ** 1.45; Q = np.zeros((n, m, 3)); Q[..., :2] = P2[:, None] + out[:, None] * (ba + o)[..., None]; Q[..., 2] = zt[:, None] - H[:, None] + h; s.grid(Q, "stone", np.stack([val[I], np.clip(e * 2.2, 0, 1), 0 * e], -1))
def resample(P, st):
    P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0, L[-1], int(L[-1] / st) + 1); Q = np.stack([np.interp(u, L, P[:, k]) for k in (0, 1)], 1); d = np.gradient(Q, axis=0); k = max(1, int(1.2 / st)); ker = np.ones(2 * k + 1) / (2 * k + 1); d = np.stack([np.convolve(np.pad(d[:, i], k, "edge"), ker, "valid") for i in (0, 1)], 1); d /= np.linalg.norm(d, axis=1)[:, None]; return u, Q, np.stack([-d[:, 1], d[:, 0]], 1)          # normal points to -X for a line that runs to +Y
for i, (nm, kind, x, y, rot, w, d, h, n, ruin) in enumerate(fort.FORT):
    b = B(); z = .4; sd = i * 17
    if kind == "keep":
        q = [(d / 2 + .3, -w / 2 - .3), (-d / 2 - .3, -w / 2 - .3), (-d / 2 - .3, w / 2 + .3), (d / 2 + .3, w / 2 + .3)]
        for a, c in zip(q, q[1:]): u, P2, o = resample((a, c), .07); b.stones(P2, o, np.full(len(u), z + .02), np.full(len(u), 2.6), .30, sd)
        for s in range(n):
            f, f2 = .80 ** s, .80 ** (s + 1); hh = h * .82 ** s; ru = min(1, ruin * (.55 + .5 * s)); b.storey(w * f, d * f, z, z + hh, ru * .8, sd + s * 5, board=.45 if s < n - 1 else .3); z += hh
            if s == n - 1: b.top(w * f, d * f, z - .15, 2.4 * .75 ** (n - 1) + .9, 1.15 * f + .25, ru, sd + s)
            else: b.skirt(w * f, d * f, w * f2, d * f2, z - .35, 1.45, 1.15 * f + .15, ru, sd + s * 3, gable=(w * f * .42 if s == (1 if n > 2 else 0) else 0.))
            z += 1.
    elif kind == "gate":         # gate house: open passage between great posts, long plastered room above
        xf, Y = -d / 2, w / 2
        for yy in (-Y, -Y * .52, Y * .52, Y): [b.beam((e * d / 2, yy, -.5), (e * d / 2, yy, z + h), .46, "char", None, (.35, 0, 0)) for e in (-1, 1)]
        for zz, t in ((z + h - .3, .5), (z + h - 1.0, .26)): b.beam((xf - .05, -Y - .5, zz), (xf - .05, Y + .5, zz), .34, "char", t, (.3, 0, 0))
        for e in (-1, 1): b.wall((xf, e * Y) if e > 0 else (xf, -Y * .52), (xf, e * Y * .52) if e > 0 else (xf, -Y), z - .8, z + h - 1.1, .35, sd + e, board=1., win=False)
        def door(y0, ang, w1, hh, lean):
            ca, sa = math.cos(ang), math.sin(ang); p = lambda q, zz, o=0: (xf + sa * q + ca * o + lean * zz, y0 + ca * q * (1 if y0 < 0 else -1), zz + z - .4)
            for k in range(8): q0, q1 = w1 * k / 8 + .012, w1 * (k + 1) / 8 - .012; ht = hh * (1 - (.28 * abs(math.sin(k * 2.3 + y0)) if k > 3 else 0)); b.quad([p(q0, 0), p(q1, 0), p(q1, ht), p(q0, ht)], "board")
            for zz in (.5, hh * .5, hh - .5): b.beam(p(0, zz, -.07), p(w1 * .97, zz, -.07), .10, "char", .2, (.5, 0, 0))
        door(-Y * .50, .35, Y * .50, h - 1.2, 0.); door(Y * .50, 1.15, Y * .50, h - 1.2, .05)
        z += h; b.skirt(w, d, w * .98, d * .98, z - .45, .55, .75, ruin * .5, sd, .18); b.storey(w * 1.02, d * 1.04, z, z + h - .6, ruin * .8, sd + 3, board=.36); b.top(w * 1.02, d * 1.04, z + h - .75, 2.4 + .4, 1.25, ruin, sd + 9)
    elif kind == "house": b.storey(w, d, z, z + h, ruin * .75, sd, board=.4); b.top(w, d, z + h - .1, d * .42, 1.25, ruin, sd, .28, False)
    elif kind == "thatch":
        b.storey(w, d, z - .5, z + h, ruin * .8, sd, board=1., win=False); hh = d * .62; X, Y = d / 2 + .95, w / 2 + .9; nu, nt = 60, 16; u = np.linspace(-1, 1, nu + 1)[:, None]; t = np.linspace(0, 1, nt + 1)[None]
        for e in (-1, 1):       # thick soft thatch, sagging, burnt open
            ym = Y * (1 - .42 * t); Q = np.zeros((nu + 1, nt + 1, 3)); Q[..., 0] = e * X * (1 - t) ** .92; Q[..., 1] = u * ym; no = fbm(u * Y / 1.6 + sd, t * hh / 1.1 + e * 3, 90 + i, 4); Q[..., 2] = z + h - .5 + (hh + .5) * t ** .86 + .10 * no - .22 * ruin * (1 - u ** 2) * t; hole = no > .66 - 1.0 * ruin; hot = np.clip(no * 1.4 + ruin * 1.2 - .45, 0, 1); b.grid(Q, "thatch", np.stack([0 * hot, hot, 0 * hot], -1), ~hole[:-1, :-1]); lo = Q[:, 0].copy(); lo[:, 2] -= .42; lo[:, 0] -= e * .22; b.grid(np.stack([Q[:, 0], lo], 1), "thatch", (0, .5, 0))
            for q in np.linspace(-.95, .95, 9): b.beam((e * X * .98, q * Y, z + h - .62), (0, q * Y * .58, z + h + hh - .12), .11, "char", None, (ruin, 0, 0))
            for q in (.25, .5, .75): b.beam((e * X * (1 - q), -Y * (1 - .42 * q), z + h - .5 + hh * q ** .86 - .1), (e * X * (1 - q), Y * (1 - .42 * q), z + h - .5 + hh * q ** .86 - .1), .08, "char", None, (ruin, 0, 0))
            Q = np.array([[(-X * (1 - q), e * Y * (1 - .42 * q), z + h - .5 + (hh + .5) * q ** .86), (X * (1 - q), e * Y * (1 - .42 * q), z + h - .5 + (hh + .5) * q ** .86)] for q in np.linspace(0, 1, 9)]); b.grid(Q, "thatch", (0, ruin, 0), np.random.default_rng(sd).random((8, 1)) > ruin * .8)
        b.beam((0, -Y * .6, z + h + hh + .02), (0, Y * .6, z + h + hh + .02), .34, "thatch", .30, (0, ruin, 0))
    else:                # watch tower
        for a in (-1, 1):
            for c in (-1, 1): b.beam((a * d * .62, c * w * .62, -.5), (a * d * .42, c * w * .42, h + 1.6), .24, "wood")
            for k in range(3): z0, z1 = h * k / 3, h * (k + 1) / 3; g0, g1 = .62 - .2 * z0 / (h + 1.6), .62 - .2 * z1 / (h + 1.6); [(b.beam((a * d * g0, -s * w * g0, z0), (a * d * g1, s * w * g1, z1), .11, "wood"), b.beam((-s * d * g0, a * w * g0, z0), (s * d * g1, a * w * g1, z1), .11, "wood")) for s in (-1, 1)]; b.beam((a * d * g1, -w * g1, z1), (a * d * g1, w * g1, z1), .14, "wood")
        for k in range(9): yy = w * .62 * (k / 4 - 1); b.beam((-d * .62, yy, h), (d * .62, yy, h), w * .15, "wood", .06)
        b.storey(w * 1.12, d * 1.12, h, h + .95, ruin * .6, sd, board=1., win=False); b.top(w * .95, d * .95, h + 1.6, 1.25, .75, ruin, sd + 2, .22, False)
    assert (x, y) == tuple(fort.FORT[i][2:4]), nm; b.obj(nm, x, y, rot)
# ---- the great wall: battered stone base that holds the courtyard, plastered parapet with loopholes and its own little roof
def parts(P):
    o = [[]]
    for p in P:
        if p is None: o.append([])
        else: o[-1].append(p)
    return o
b = B(); BASE, PAR = 3.3, 1.95
for k, P in enumerate(parts(fort.WALL)):
    u, Q, o = resample(P, .055); ker = np.ones(91) / 91; zg = np.convolve(np.pad(ground.terrain(Q[:, 0], Q[:, 1]), 45, "edge"), ker, "valid"); zg = zg.max() * .35 + zg * .65; zt = zg + BASE - .9; b.stones(Q, o, zt, np.full(len(u), BASE + .9), .40, 30 + k)
    b.grid(np.stack([np.column_stack([Q + o * .16, zt - .02]), np.column_stack([Q - o * 2.2, zt + .02])], 1), "stone", (.6, 1, 0))
    b.stones(np.array([Q[-1 if k == 0 else 0] - o[0] * q for q in np.linspace(0, 2.2, 30)]) if k == 0 else np.array([Q[0] - o[0] * q for q in np.linspace(2.2, 0, 30)]), np.repeat([[0, 1.]] if k == 0 else [[0, -1.]], 30, 0), np.full(30, zt[-1 if k == 0 else 0]), np.full(30, BASE + .9), .12, 50 + k)          # flank at the gate
    st = 6; uu, q, oo, z = u[::st], Q[::st], o[::st], zt[::st]; br = ss(.16, .40, fbm(uu / 5.5 + 7 * k, uu * 0 + 3, 88, 3)); jag = .5 + .5 * np.abs(fbm(uu / .45, uu * 0, 89, 2) * 2); hh = PAR * (1 - br * np.clip(.35 + .75 * jag, 0, .95)); full = hh > PAR * .97; zz = np.linspace(0, 1, 9); G = np.zeros((len(uu), 9, 3)); G[..., :2] = q[:, None]; G[..., 2] = z[:, None] + hh[:, None] * zz[None]; so = np.repeat(np.clip(br * 1.5, 0, 1)[:, None], 9, 1); b.grid(G, "plaster", np.stack([so, so * 0, so * 0], -1))
    G2 = G.copy(); G2[..., :2] += oo[:, None] * .07; G2[..., 2] = z[:, None] + np.minimum(hh, .72)[:, None] * zz[None]; b.grid(G2, "board")
    for i in range(0, len(uu), 5): p = np.array((*(q[i] - oo[i] * .16), z[i])); b.beam(p, p + (0, 0, max(hh[i], .9)), .15, "char", None, (float(br[i]), 0, 0))
    for i in range(3, len(uu) - 3, 8):       # loopholes, tall and square in turn
        if full[i]: a = q[i] + oo[i] * .012; dd = np.array((-oo[i][1], oo[i][0])); hw, z0, z1 = (.075, 1.0, 1.55) if (i // 8) % 2 else (.14, 1.12, 1.42); b.quad([(*(a - dd * hw), z[i] + z0), (*(a + dd * hw), z[i] + z0), (*(a + dd * hw), z[i] + z1), (*(a - dd * hw), z[i] + z1)], "char")
    run = np.flatnonzero(np.diff(np.concatenate([[0], full.astype(int), [0]]))).reshape(-1, 2)          # its roof, where the wall still stands
    for i0, i1 in run:
        if i1 - i0 < 5: continue
        s_ = slice(i0 * st, min((i1 - 1) * st, len(u) - 1) + 1); n2 = int((u[s_][-1] - u[s_][0]) / .07); v = np.linspace(u[s_][0], u[s_][-1], n2 + 1); X2, Y2, OX, OY, ZT = (np.interp(v, u, a) for a in (Q[:, 0], Q[:, 1], o[:, 0], o[:, 1], zt)); t = np.linspace(-1, 1, 11); prof = .44 * (1 - np.abs(t)) ** 1.25; hot = np.clip(fbm(v / 2.6, v * 0, 86, 3) * 1.5, 0, 1)[:, None] * np.ones(11); sn = np.clip(.95 - 1.7 * hot + .3 * fbm(v[:, None] / .7, t[None] * 2, 87, 3), 0, 1); kk = np.clip((sn - .42) / .2, 0, 1); rib = .05 * np.abs(np.cos(np.pi * v / .28))[:, None] ** .8; G = np.stack([X2[:, None] + OX[:, None] * t * .62, Y2[:, None] + OY[:, None] * t * .62, ZT[:, None] + PAR - .02 + prof[None] + rib * (1 - .75 * kk) * (np.abs(t) > .1) + .075 * kk], -1); b.grid(G, "tile", np.stack([sn, hot, 0 * hot], -1))
        for e in (0, -1): lo = G[:, e].copy(); lo[:, 2] = ZT + PAR - .13; b.grid(np.stack([G[:, e], lo], 1), "char")
b.obj("WALL", 0, 0, 0, z=0.)
bp = B(); R = random.Random(4)
def logs(a, c):          # stakes in families: leaning together, sunk, burnt short, thrown down; rails only where stakes still carry them
    a, c = Vector((*a, 0)), Vector((*c, 0)); n = int((c - a).length / .23); run = []; f1 = lambda i, k, s: float(fbm(np.array([a.y / 3 + i * k]), np.array([.3 + s]), 95 + s, 3)[0])
    def rails():
        if len(run) > 9:
            for zz in (.75, 1.55):
                if R.random() < .75: p, q = run[1], run[-2]; m = run[len(run) // 2]; bp.beam(p + Vector((.14, 0, zz)), m + Vector((.15, 0, zz + R.gauss(0, .06))), .09, "wood"); bp.beam(m + Vector((.15, 0, zz)), q + Vector((.14, 0, zz + R.gauss(0, .08))), .09, "wood")
        run.clear()
    for i in range(n):
        gap = f1(i, .06, 0); p = a.lerp(c, i / n); p.x += .10 * f1(i, .4, 2); z = ground_z(p.x, p.y); p.z = z
        if gap > .22:
            rails()
            if R.random() < .10: an = R.uniform(0, 6.28); L = R.uniform(1.2, 2.3); q = p + Vector((R.uniform(-1.4, .4), 0, .10)); e = q + Vector((math.cos(an) * L, math.sin(an) * L, 0)); e.z = ground_z(e.x, e.y) + R.uniform(.05, .3); bp.beam(q, e, R.uniform(.14, .19), "char")
            continue
        if R.random() < .05: continue
        hh = (R.gauss(2.05, .20)) * (R.uniform(.22, .75) if gap > .08 and R.random() < .6 else 1); le = Vector((.55 * f1(i, .07, 4) + R.gauss(0, .05), .50 * f1(i, .09, 6) + R.gauss(0, .06), 0)); t = R.uniform(.13, .23); m = "char" if gap > .0 or R.random() < .25 else "wood"; k = "char" if m == "char" else "wood"; bp.beam((p.x, p.y, z - .4), (p.x + le.x, p.y + le.y, z + hh), t, k, None, (.25 if m == "char" else 0, 0, 0)); e = Vector((p.x + le.x, p.y + le.y, z + hh)); q = [tuple(e + Vector((x * t / 2, y * t / 2, 0))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; top = tuple(e + Vector((R.gauss(0, .03), R.gauss(0, .03), R.uniform(.12, .38)))); bp.add(q + [top], [(u, (u + 1) % 4, 4, 4) for u in range(4)], k); run.append(p.copy())
    rails()
def drift(P, side, hmax, wid, seed):          # snow blown against it
    u, Q, o = resample(P, .22); v = side + np.linspace(-1.7, 2.9, 31); H = hmax * np.clip(.35 + .9 * fbm(u / 3.2, u * 0 + seed, 97, 3), .05, 1)[:, None]; w = wid * (.8 + .5 * fbm(u / 2.1, u * 0 + seed, 98, 2))[:, None]; off = side + .35 * fbm(u / 2.6, u * 0 + seed, 99, 2)[:, None]; d = (v[None] - off) / w; pr = np.exp(-np.where(d > 0, d, d * 1.9) ** 2); XY = Q[:, None] + o[:, None] * v[None, :, None]; end = np.minimum(1, np.minimum(np.arange(len(u)), np.arange(len(u))[::-1]) / 9.)[:, None]; Z = ground.terrain(XY[..., 0], XY[..., 1]) + H * pr * end * (1 + .18 * fbm(XY[..., 0] / .5, XY[..., 1] / .5, 96, 3)) - .09 * (1 - pr) + .03; bp.grid(np.concatenate([XY, Z[..., None]], -1), "drift")
for k, P in enumerate(parts(fort.PALISADE)): [logs(a, c) for a, c in zip(P, P[1:])]; drift(P, .25, .95, .75, 3 + k)
for k, P in enumerate(parts(fort.WALL)): drift(P, 1.75, .85, .7, 8 + k)
bp.obj("PALISADE", 0, 0, 0, z=0.)
print("fort faces", sum(len(o.data.polygons) for o in C.objects)); publish("WORLD_FORT")
if "view" in args():
    setup_render(w=1920, h=900, spp=24); w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.42, .46, .54, 1); area("K", (60, -60, 60), (145, 5, 12), 20, 160000, (1, .8, .62))
    bpy.ops.mesh.primitive_plane_add(size=1); bpy.data.objects.remove(bpy.context.object); camera((62, 0, 2), (142, 3, 13), 50); render("stills/WORLD/fort.png"); camera((108, 8, 6), (142, 1, 14), 38, name="C2"); render("stills/WORLD/fort2.png")
