"""Leaves, glass, ceiling tile rubble, grit, twigs, coins. Everything lies where water, wind or gravity took it."""
from soup import *
import decay as dk
from mathutils import noise as mn, Vector
import os, json
RNG = np.random.default_rng(1996); FREEZE = os.environ.get("DK_FREEZE") == "1"
MAP = {k: (np.load(f"{ct.COMMON}/decay_maps/{k}.npy").astype(np.float32), ct.load(f"decay_maps/{k}.json")) for k in ("ground", "food")}
if FREEZE: MAP["food"] = (np.load(ct.ROOT + "/seats/DECAY/frozen/maps0001/food.npy").astype(np.float32), MAP["food"][1])
def fmap(x, y, k="ground"):
    a, e = MAP[k]; i = np.clip(((x - e["x0"]) / (e["x1"] - e["x0"]) * e["w"]).astype(int), 0, e["w"] - 1); j = np.clip(((y - e["y0"]) / (e["y1"] - e["y0"]) * e["h"]).astype(int), 0, e["h"] - 1); return a[j, i]
CIRC = [(*ct.FOUNTAIN, ct.FOUNTAIN_R), (*ct.TREE, ct.TREE_PLANTER_R)] + [(*p, .7) for p in ct.PALMS] + [(0, 0, .28), (*ct.DIRECTORY, .55)]
def wall_dist(x, y):
    """distance to the nearest ground wall, positive inside the mall"""
    ax, ay = np.abs(x - ct.COURT_C[0]), np.abs(y); o = ct.COURT_AP - np.maximum(np.maximum(ax, ay), (ax + ay) / math.sqrt(2)); c = np.where((x > 7) & (x < 41), 6 - ay, -9); w = np.where((x > -20.4) & (x < -10), np.minimum(3.73 - ay, x + 20.5), -9); return np.maximum(np.maximum(o, c), w)
def obst_dist(x, y):
    d = np.full(x.shape, 99.0)
    for cx, cy, r in CIRC: d = np.minimum(d, np.hypot(x - cx, y - cy) - r)
    for bx, by, yaw in ct.BENCHES:
        a = math.radians(yaw); u = np.abs((x - bx) * math.cos(a) + (y - by) * math.sin(a)) - .8; v = np.abs(-(x - bx) * math.sin(a) + (y - by) * math.cos(a)) - .25; d = np.minimum(d, np.maximum(u, v) + .1)
    d = np.minimum(d, np.maximum(np.maximum(29.45 - x, np.abs(y) - 1.75), x - 40)); return d
CAMP = np.array([f["pos"] for f in ct.load("camera.json")["frames"]][100:])[::4]
def cam_dist(x, y, z=0.0):
    """closest the film camera ever comes to each point"""
    q = np.stack([np.asarray(x, float), np.asarray(y, float), np.broadcast_to(np.asarray(z, float), np.shape(x))], -1); return np.concatenate([np.sqrt(((q[i:i + 2000, None] - CAMP[None]) ** 2).sum(-1)).min(1) for i in range(0, len(q), 2000)]) if len(q) else np.zeros(0)
def nz(x, y, s, seed=0): return np.array([mn.noise(Vector((a * s + seed * 7.1, b * s, seed * 3.3))) for a, b in zip(x, y)])
def scatter(n, x0, x1, y0, y1, prob, batch=6):
    """n points by rejection with prob(x, y) in 0..1"""
    X, Y = [], []; got = 0
    for _ in range(60):
        x = RNG.uniform(x0, x1, n * batch); y = RNG.uniform(y0, y1, n * batch); ok = (wall_dist(x, y) > .03) & (obst_dist(x, y) > .01); x, y = x[ok], y[ok]; k = RNG.random(len(x)) < prob(x, y); X.append(x[k]); Y.append(y[k]); got += k.sum()
        if got >= n: break
    return np.concatenate(X)[:n], np.concatenate(Y)[:n]
def zone_of(x): return np.where(x < -10.5, "WEST", np.where(x < 7.5, "COURT", np.where(x < 29.3, "CONC", "ESC")))

# ---------- materials
def mat(name, build):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); t = dk._nodes(m); t.nodes.clear(); g = dk.G(t); g.put(g.node("ShaderNodeOutputMaterial").inputs[0], build(g)); return m
def ramp(g, x, cols):
    n = g.node("ShaderNodeValToRGB"); e = n.color_ramp.elements
    while len(e) < len(cols): e.new(.5)
    for i, (p, c) in enumerate(cols): e[i].position = p; e[i].color = (*c, 1)
    g.put(n.inputs[0], x); return dk.V(g, n.outputs[0])
def uvn(g): return g.sep(dk.V(g, g.node("ShaderNodeUVMap").outputs[0]))
def leaf_mat(name, cols, trans=.18, dusty=.35, rough=.5, spec=.25, pale=.45):
    def b(g):
        r = g.attr("rnd"); u, v, _ = uvn(g); P = g.geo("Position"); n = g.noise(P, 60, 3, .6); au = g.abs(u)
        vein = g.sst(.10, .02, g.abs(g.m("FRACT", v * 7 - au * 1.6) - .5) * .5) * .35 + g.sst(.07, .0, au)
        c = ramp(g, r, cols); c = g.mixc(c, g.mixc(c, (.25, .17, .10), .8, "MULTIPLY"), g.sst(.45, .7, n)); c = g.mixc(c, g.mixc(c, (1.6, 1.4, 1.1), 1, "MULTIPLY"), vein * .5)
        c = g.mixc(c, g.mixc(c, (.42, .37, .30), pale), g.geo("Backfacing")); up = g.sst(.2, .9, g.abs(g.sep(g.geo("Normal"))[2])); c = g.mixc(c, dk.DUST, up * dusty * g.sst(.3, .7, n + r * .3))
        nn = g.bump(vein, .0008, .6); s = g.diffuse(c, 1.0, nn); tr = g.node("ShaderNodeBsdfTranslucent"); g.put(tr.inputs[0], g.mixc(c, (1.3, 1.0, .5), 1, "MULTIPLY")); s = g.mixs(trans, s, dk.V(g, tr.outputs[0]))
        return g.mixs(g.fresnel(1.4, nn) * spec, s, g.glossy((1, 1, 1), rough, nn))
    return mat(name, b)
DRY = [(0, (.045, .026, .014)), (.3, (.095, .050, .022)), (.6, (.19, .105, .042)), (.85, (.30, .19, .085)), (.97, (.22, .19, .055))]
def M_leaf(): return leaf_mat("DECAY_leaf_dry", DRY)
def M_leafwet(): return leaf_mat("DECAY_leaf_wet", [(p, tuple(c * .45 for c in q)) for p, q in DRY], .05, .0, .16, 1.0)
def M_tile_face():
    def b(g):
        P = g.geo("Position"); r = g.attr("rnd"); u, v, _ = uvn(g); q = g.com(u, v, r * 9.0); pin = g.sst(.24, .12, g.voro(q, 95)[0]); fis = g.sst(.035, .0, g.abs(g.noise(q, 22, 3, .6, .8) - .5)) * g.sst(.5, .6, g.noise(q, 9, 1)); st = g.noise(q, 2.2, 4, .6); ringd = g.sst(.04, .0, g.abs(st - .52)); stain = g.sst(.44, .58, st + r * .15 - .05)
        c = g.mixc((.56, .53, .46), (.31, .215, .12), stain * .75); c = g.mixc(c, (.13, .075, .035), ringd * .75); c = g.mixc(c, (.10, .085, .07), g.mx(pin, fis) * .85); c = g.mixc(c, dk.FLOOR_DUST, .55 * g.noise(P, 14, 3)); c = g.vm("MULTIPLY", c, g.mixc((.36, .35, .34), (.86, .85, .83), g.sst(.15, .95, r)))
        return g.diffuse(c, 1.0, g.bump(g.mx(pin, fis) * -1.0, .0015, .8))
    return mat("DECAY_tile_face", b)
def M_tile_core():
    def b(g):
        P = g.geo("Position"); n = g.noise(P, 120, 4, .7); f = g.noise(g.vm("MULTIPLY", P, (1, 1, 5)), 260, 2, .7); r = g.attr("rnd"); w = g.sst(-3.0, .2, r * 0 - 1); c = g.mixc((.23, .195, .15), (.40, .36, .29), n); c = g.mixc(c, (.12, .085, .05), g.sst(.55, .8, r) * .6)
        return g.diffuse(c, 1.0, g.bump(n + f * .7, .003, .9))
    return mat("DECAY_tile_core", b)
def M_glass():
    def b(g):
        r = g.attr("rnd"); tr = g.node("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.80, .90, .86, 1); s = g.mixs(.10 + r * .12, dk.V(g, tr.outputs[0]), g.diffuse((.33, .32, .28))); nz_ = g.sep(g.geo("True Normal"))[2]
        edge = g.sst(.75, .55, g.abs(nz_)); s = g.mixs(edge * .7, s, g.diffuse((.10, .24, .20))); return g.mixs(g.fresnel(1.5), s, g.glossy((1, 1, 1), .02 + r * .05))
    return mat("DECAY_glass_shard", b)
def M_grit():
    def b(g):
        r = g.attr("rnd"); c = ramp(g, r, [(0, (.05, .045, .04)), (.25, (.17, .15, .125)), (.5, (.36, .33, .28)), (.72, (.50, .47, .41)), (.88, (.22, .10, .06)), (.97, (.06, .16, .15))]); return g.diffuse(c)
    return mat("DECAY_grit", b)
def M_twig(): return mat("DECAY_twig", lambda g: g.diffuse(g.mixc((.055, .038, .026), (.16, .125, .09), g.noise(g.geo("Position"), 40, 3)), 1.0, g.bump(g.noise(g.geo("Position"), 160, 3, .7), .001, .8)))

# ---------- shapes
def leaf_shape(L, W, curl, cup, twist, seed, nu=2, nv=6, stem=.28, lod=False):
    """dry leaf lying around the origin, long axis y. u across -1..1"""
    r = np.random.default_rng(seed); v, uv = [], []; ph = r.uniform(0, 6)
    for i in range(2 * nu + 1):
        for j in range(nv + 1):
            u = i / nu - 1; t = j / nv; w = W * .5 * (np.sin(np.pi * min(1, t ** .78 * .98 + .02)) ** .85) * (1 - .25 * t) * (1 + .10 * math.sin(t * 19 + ph + (u > 0) * 2)); a = curl * (t - .45); x = u * w; y = L * (t - .5) if abs(curl) < .05 else L / curl * math.sin(a); z = 0 if abs(curl) < .05 else L / curl * (1 - math.cos(a))
            z += cup * abs(u) ** 1.6 * w + .07 * L * math.sin(5 * t + ph) * abs(u) * .5; b = twist * (t - .5); x, z = x * math.cos(b) - z * math.sin(b), x * math.sin(b) + z * math.cos(b); v.append((x, y, z)); uv.append((u, t))
    f = grid_faces(2 * nu, nv); n = len(v)
    if lod: v = np.array(v); v[:, 2] -= v[:, 2].min(); return v, f, uv
    s = [(0, -L * (.5 + stem * k / 3), .1 * L * r.uniform(-.2, .6) * (k / 3) ** 2) for k in range(4)]; s = [np.array(p) + np.array([0, v[nu * (nv + 1)][1] + L * .5, v[nu * (nv + 1)][2]]) for p in s]; sv, sf = tube(s, L * .008, 3); v = np.concatenate([v, sv]); uv += [(0, 0)] * len(sv); f += [tuple(i + n for i in q) for q in sf]
    v[:, 2] -= v[:, 2].min(); return v, f, uv
SHAPES = [(.050, .034, 1.2, .5, .5), (.062, .040, 2.4, .9, .9), (.045, .030, .4, .3, .2), (.070, .045, 1.7, -.6, 1.2), (.055, .030, 3.4, 1.2, .6), (.080, .050, .9, .5, -.8), (.040, .028, 2.0, .7, 1.6), (.065, .042, -1.4, .6, .4), (.058, .044, .2, .15, .1), (.074, .040, 2.9, .9, -1.4)]
def leaves(S, x, y, z, flat=None, scale=1.0, wet=None):
    """lay leaves at points; flat: bool array (floating or soaked)"""
    n = len(x); flat = np.zeros(n, bool) if flat is None else flat; wet = flat if wet is None else wet; T = {}; far = cam_dist(x, y, z) > 2.7
    for i, p in enumerate(SHAPES):
        for l in (False, True): k = dict(nu=1, nv=4, lod=True) if l else dict(nu=2, nv=5); T[i, False, l] = leaf_shape(*p, seed=i, **k); T[i, True, l] = leaf_shape(p[0], p[1], p[2] * .12, p[3] * .1, p[4] * .06, seed=i + 50, **k)
    kind = RNG.integers(0, len(SHAPES), n); sz = np.where(RNG.random(n) < .28, RNG.uniform(.25, .6, n), (RNG.lognormal(.08, .30, n) * scale).clip(.5, 2.0))
    for k in range(len(SHAPES)):
        for fl in (False, True):
            for we in (False, True):
                for lo in (False, True):
                    i = np.nonzero((kind == k) & (flat == fl) & (wet == we) & (far == lo))[0]
                    if not len(i): continue
                    v, f, uv = T[k, fl, lo]; m = len(i); s = sz[i]; tilt = 0.03 if fl else .38
                    M = rotz(RNG.uniform(0, 6.283, m)) @ rotx(RNG.normal(0, tilt, m)) @ roty(RNG.normal(0, tilt, m) + (0 if fl else (RNG.random(m) < .3) * np.pi)) * s[:, None, None]; low = np.einsum("kij,nj->kni", M, v)[..., 2].min(1)
                    S.add(v, f, M_leafwet() if we else M_leaf(), M, np.stack([x[i], y[i], np.broadcast_to(z, (n,))[i] - low + .0006], -1), uv=uv)

def fracture(n, seed, size=.6, th=.016):
    """a ceiling tile broken into convex pieces: list of polygons (k,2)"""
    r = np.random.default_rng(seed); p = r.random((n, 2)) * size - size / 2; hit = r.uniform(-.2, .2, 2) * size; p[: n // 2] = hit + r.normal(0, size * .16, (n // 2, 2)); p = np.clip(p, -size * .49, size * .49); out = []
    for i in range(n):
        poly = [(-size / 2, -size / 2), (size / 2, -size / 2), (size / 2, size / 2), (-size / 2, size / 2)]
        for j in range(n):
            if i == j: continue
            m = (p[i] + p[j]) / 2; d = p[j] - p[i]; q = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a[0] - m[0]) * d[0] + (a[1] - m[1]) * d[1], (b[0] - m[0]) * d[0] + (b[1] - m[1]) * d[1]
                if da <= 0: q.append(a)
                if da * db < 0: t = da / (da - db); q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            poly = q
            if len(poly) < 3: break
        if len(poly) >= 3: out.append(np.array(poly))
    return out
def piece(poly, th, r):
    """prism with ragged edge: (verts, faces, mats, uv), centred"""
    c = poly.mean(0); pts = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        L = np.hypot(*(b - a)); k = max(1, int(L / .022)); nrm = np.array([b[1] - a[1], a[0] - b[0]]) / (L + 1e-9)
        for i in range(k): pts.append(a + (b - a) * i / k + (nrm * r.normal(0, .0028) if i else 0))
    P = np.array(pts); n = len(P); q = P - c; top = np.c_[q, np.full(n, th)]; mid = np.c_[q * (1 + r.normal(0, .03, (n, 1))), np.full(n, th * .45)]; bot = np.c_[q * .97 + r.normal(0, .001, (n, 2)), np.zeros(n)]
    v = np.concatenate([top, mid, bot, [[0, 0, th]], [[0, 0, 0]]]); f, m = [], []
    for i in range(n):
        j = (i + 1) % n; f += [(i, j, 3 * n)]; m.append(0); f += [(2 * n + j, 2 * n + i, 3 * n + 1)]; m.append(1); f += [(i, n + i, n + j, j), (n + i, 2 * n + i, 2 * n + j, n + j)]; m += [1, 1]
    uv = np.concatenate([P, P, P, [c], [c]]); return v, f, m, uv
def tile_fall(S, x, y, z, seed, tiles=2, spread=.55, crumbs=260, drop=1.0):
    """what lies under a hole in the ceiling: big pieces near the middle, crumbs further out, a soaked heap"""
    r = np.random.default_rng(seed); FM = [M_tile_face(), M_tile_core()]
    for t in range(tiles):
        rot = r.uniform(0, 6.28); cx, cy = r.normal(0, spread * .35, 2)
        for pl in fracture(r.integers(9, 20), seed * 31 + t):
            a = np.ptp(pl, 0).max(); v, f, m, uv = piece(pl, .016, r); c = pl.mean(0); d = c * r.uniform(1.0, 2.3) + r.normal(0, spread * .28, 2); flip = r.random() < .45; near = np.hypot(*d) < spread * .45; tilt = r.normal(0, .13 if near else .012, 2) if a > .08 else r.normal(0, .35, 2)
            M = rotz(np.array([rot + r.normal(0, .5)])) @ rotx(np.array([tilt[0] + np.pi * flip])) @ roty(np.array([tilt[1]])); low = (M[0] @ v.T).T[:, 2].min(); dd = np.array([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]]) @ d
            S.add(v, f, [FM[i] for i in m], M, [[x + cx + dd[0], y + cy + dd[1], z - low - .001 + max(0, r.normal(0, .010)) * (np.hypot(*dd) < spread * .6)]], rnd=[r.random()], uv=uv, smooth=False)
    n = crumbs; rr = np.abs(r.normal(0, spread * .85, n)); a = r.uniform(0, 6.28, n); s = np.minimum(r.lognormal(-5.0, .55, n), .03); v, f = blob(3, .5) if cam_dist(np.array([x]), np.array([y]), z)[0] < 4 else octa(3); M = rotz(r.uniform(0, 6, n)) @ rotx(r.uniform(0, 6, n)) * s[:, None, None] * np.array([1, 1, .6])[None, None]; S.add(v, f, M_tile_core(), M, np.stack([x + rr * np.cos(a), y + rr * np.sin(a), np.full(n, z) + s * .25], -1), rnd=r.random(n), smooth=False)
_ico = None
def blob(seed, amt=.35):
    """20-face stone"""
    p = (1 + 5 ** .5) / 2; v = np.array([(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]) / 1.902; r = np.random.default_rng(seed); v = v * (1 + r.uniform(-amt, amt, (12, 1)))
    return v, [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def octa(seed): r = np.random.default_rng(seed + 9); return np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1.0)]) * r.uniform(.6, 1.15, (6, 1)), [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
FALLS = [(11.7, -4.6, 3, 0), (15.6, 4.6, 1, 0), (18.9, -5.0, 2, 0), (22.5, -5.0, 2, 0), (24.0, 4.6, 2, 0), (28.2, -4.6, 1, 0), (31.5, 4.4, 1, 0), (3.4, -6.1, 2, 0), (4.5, -5.7, 1, 0), (-5.7, 6.0, 2, 0), (-8.9, -2.0, 3, 0), (-13.4, -1.4, 2, 0),
         (16.3, 1.0, 1, 0), (-7.9, 3.1, 2, 0), (6.4, 2.6, 1, 0),                                                                                                 # from the high ceiling through the well
         (13.4, 5.0, 1, 4.8), (19.5, 5.3, 2, 4.8), (24.7, 5.4, 1, 4.8), (32.0, 4.6, 2, 4.8), (34.4, 6.0, 1, 4.8), (10.2, -4.6, 1, 4.8), (20.6, -5.4, 2, 4.8), (22.8, -5.6, 2, 4.8), (27.7, -5.3, 1, 4.8), (30.2, -5.3, 2, 4.8), (33.2, -4.9, 2, 4.8)]     # x, y, tiles, floor: under SHELL's holes.json

def build(zones):
    S = {k: Soup() for k in zones}; put = lambda x: [(z, np.nonzero(zone_of(x) == z)[0]) for z in ("WEST", "COURT", "CONC", "ESC")]; GF = [f for f in FALLS if f[3] == 0]
    # ---- leaves: blown in through the skylight hole, carried by water, stopped by things
    hole = (1.6, -2.6)
    def pl(x, y):
        d, du, da, si = fmap(x, y).T; o = np.minimum(obst_dist(x, y), wall_dist(x, y) + .05); far = np.exp(-np.maximum(np.hypot(x - hole[0], y - hole[1]) - 3, 0) / 7.0); shore = np.exp(-(((d + 1.0) / 1.7) ** 2)); clump = np.clip(nz(x, y, .9, 1) * 1.8 + .35, 0, 1)
        lee = np.clip(nz(x, y, .55, 2) * 3.2 + .45, 0, 1); spot = np.clip(nz(x, y, .8, 9) * 5 - 1.1, 0, 1); return np.clip((.25 + .75 * far) * (1.0 * np.exp(-o / .12) * np.clip(nz(x, y, .55, 2) * 4.5 + .15, 0, 1) + .62 * shore * np.clip(nz(x, y, .7, 4) * 6 - .5, 0, 1) + .30 * spot ** 2 + .0010), 0, 1)
    x, y = scatter(4600, -20, 29.4, -8.9, 8.9, pl, 14); d = fmap(x, y)[:, 0]; w = d > -.2
    for z, i in put(x): leaves(S[z], x[i], y[i], np.where(w[i], .0004, 0.0) + (~w[i]) * RNG.random(len(i)) * .05 * np.exp(-np.minimum(obst_dist(x[i], y[i]), wall_dist(x[i], y[i])) / .10), flat=w[i], wet=w[i] | (fmap(x[i], y[i])[:, 2] > .55))
    # packed against the escalator's comb plate and the base of the balustrades
    n = 420; y = np.clip(RNG.normal(-.85, .62, n), -2.0, 1.9); x = 29.45 - np.abs(RNG.exponential(.13, n)); leaves(S["ESC"], x, y, RNG.random(n) ** 1.5 * .045 * np.exp(-(29.45 - x) / .15), flat=RNG.random(n) < .3, wet=np.zeros(n, bool))
    # ---- broken skylight glass under the holes
    def pg(x, y): r = np.hypot(x - hole[0], y - hole[1]); return np.clip(np.exp(-(r / 1.9) ** 2) + .10 * np.exp(-(r / 4.2) ** 2), 0, 1)
    x, y = scatter(620, -6, 8, -8, 6, pg); r = RNG
    for k in range(6):
        i = np.arange(k, len(x), 6); m = len(i); q = np.sort(r.uniform(0, 6.283, 3 + k % 3)); p = np.c_[np.cos(q), np.sin(q)] * r.uniform(.5, 1, (len(q), 1)); n = len(q); th = .10; v = np.concatenate([np.c_[p, np.full(n, th)], np.c_[p, np.zeros(n)]]); f = [tuple([0, j, j + 1]) for j in range(1, n - 1)] + [tuple([n, n + j + 1, n + j]) for j in range(1, n - 1)] + [(j, n + j, n + (j + 1) % n, (j + 1) % n) for j in range(n)]
        s = np.clip(r.lognormal(-3.7, .75, m), .005, .16); M = rotz(r.uniform(0, 6.283, m)) @ rotx(r.normal(0, .06, m)) @ roty(r.normal(0, .06, m)) * s[:, None, None]; M[:, :, 2] *= np.clip(.05 / s, .25, 4)[:, None]; S["COURT"].add(v, f, M_glass(), M, np.stack([x[i], y[i], np.full(m, .0005)], -1), smooth=False)
    # ---- grit: thousands of crumbs, thickest near walls, falls and shores
    path = lambda x, y: np.exp(-np.maximum(np.abs(y) - 1.5, 0) / 1.4)
    fx = np.array([f[:2] for f in GF])
    def pgr(x, y): d, du, da, si = fmap(x, y).T; near = np.exp(-np.min(np.hypot(x[:, None] - fx[None, :, 0], y[:, None] - fx[None, :, 1]), 1) / .7); return np.clip((.14 + .5 * np.exp(-((d + 1.2) / 1.6) ** 2) + .4 * si + .7 * near + .5 * np.exp(-wall_dist(x, y) / .2)) * np.clip(nz(x, y, 1.7, 5) * 1.6 + .55, .08, 1) * (.35 + .65 * path(x, y)), 0, 1) * (d < .4)
    x, y = scatter(15000, -10, 29.4, -8.9, 8.9, pgr, 4); s = np.clip(RNG.lognormal(-6.35, .55, len(x)), .0006, .009); far = cam_dist(x, y); keep = s / far > .00028; x, y, s, far = x[keep], y[keep], s[keep], far[keep]; lo = s / far < .0011
    for k in range(5):
        for l in (False, True):
            v, f = octa(k) if l else blob(k, .4)
            for z, i in put(x):
                i = i[(i % 5 == k) & (lo[i] == l)]; m = len(i)
                if m: S[z].add(v, f, M_grit(), (rotz(RNG.uniform(0, 6, m)) @ rotx(RNG.uniform(0, 6, m))) * s[i][:, None, None], np.stack([x[i], y[i], s[i] * .55], -1), smooth=False)
    # ---- ceiling tile falls
    for k, (fx_, fy, t, fz) in enumerate(FALLS): z = str(zone_of(np.array([fx_]))[0]) if fz == 0 else "UPPER"; tile_fall(S[z], fx_, fy, fz, 100 + k, t, .45 + .12 * t, (90 if fz else 130) + 60 * t)
    # ---- twigs and small branches near the tree and along the water
    def pt(x, y): return np.clip(np.exp(-np.hypot(x - ct.TREE[0], y - ct.TREE[1] - .6) / 2.2) + .05 * np.exp(-np.abs(fmap(x, y)[:, 0] + .5)), 0, 1)
    x, y = scatter(190, -9, 29, -8.8, 8.8, pt)
    for i in range(len(x)):
        L = RNG.lognormal(-2.2, .5); a = RNG.uniform(0, 6.28); n = 6; t = np.linspace(0, 1, n); bend = RNG.normal(0, .25) * L; P = np.c_[t * L, bend * np.sin(t * 3) + RNG.normal(0, .012 * L, n), .003 + np.abs(RNG.normal(0, .02 * L, n))]; v, f = tube(P @ rotz(np.array([a]))[0].T + [x[i], y[i], 0], np.linspace(.0022, .0008, n) * (1 + L * 2), 4); S[str(zone_of(x[i:i + 1])[0])].add(v, f, M_twig())
    # ---- food court: under the three roof holes, and what the draught pushed against the walls and counters
    F = S["FOOD"]; H = [(47, 4), (55, -5), (60, 6)]; r = np.random.default_rng(77); X, Y = [], []
    for hx, hy in H: n = 260; q = np.abs(r.normal(0, 1.5, n)); a = r.uniform(0, 6.283, n); X.append(hx + q * np.cos(a)); Y.append(hy + q * np.sin(a))
    n = 420; X.append(r.uniform(42.2, 65, n)); Y.append(r.uniform(-11.6, 11.6, n)); X, Y = np.concatenate(X), np.concatenate(Y); k = (X > 41.9) & (X < 65.2) & (np.abs(Y) < 11.8) & (r.random(len(X)) < np.clip(nz(X, Y, .8, 5) * 5 + .55, 0, 1)); X, Y = X[k], Y[k]; d = fmap(X, Y, "food")[:, 0] > -.2; leaves(F, X, Y, np.full(len(X), 4.8) + (~d) * r.random(len(X)) * .012, flat=d, wet=d)
    for j, (hx, hy) in enumerate(H):
        tile_fall(F, hx + .3, hy - .2, 4.8, 300 + j, 2, .8, 240)
        n = 130; q = np.abs(r.normal(0, 1.2, n)); a = r.uniform(0, 6.283, n); s = np.clip(r.lognormal(-3.7, .7, n), .005, .13)
        for b_ in range(4):
            i = np.arange(b_, n, 4); m = len(i); w = np.sort(r.uniform(0, 6.283, 3 + b_ % 3)); p = np.c_[np.cos(w), np.sin(w)] * r.uniform(.5, 1, (len(w), 1)); g_ = len(w); v = np.concatenate([np.c_[p, np.full(g_, .1)], np.c_[p, np.zeros(g_)]]); f = [(0, j_, j_ + 1) for j_ in range(1, g_ - 1)] + [(g_, g_ + j_ + 1, g_ + j_) for j_ in range(1, g_ - 1)] + [(j_, g_ + j_, g_ + (j_ + 1) % g_, (j_ + 1) % g_) for j_ in range(g_)]
            M = rotz(r.uniform(0, 6.283, m)) @ rotx(r.normal(0, .06, m)) * s[i][:, None, None]; M[:, :, 2] *= np.clip(.05 / s[i], .25, 4)[:, None]; F.add(v, f, M_glass(), M, np.stack([hx + q[i] * np.cos(a[i]), hy + q[i] * np.sin(a[i]), np.full(m, 4.8005)], -1), smooth=False)
    n = 5200; X, Y = r.uniform(42, 65, n), r.uniform(-11.7, 11.7, n); hd = np.min([np.hypot(X - a, Y - b) for a, b in H], 0); s = np.clip(r.lognormal(-6.0, .55, n), .0008, .010); k = (r.random(n) < .22 + .8 * np.exp(-hd / 1.3)) & (s / cam_dist(X, Y, 4.8) > .00035); X, Y, s = X[k], Y[k], s[k]; m = len(X); v, f = octa(2); F.add(v, f, M_grit(), (rotz(r.uniform(0, 6, m)) @ rotx(r.uniform(0, 6, m))) * s[:, None, None], np.stack([X, Y, 4.8 + s * .5], -1), smooth=False)
    fz_ = ct.ROOT + "/seats/DECAY/frozen/rng_after_food.json"          # C and D were locked with this random state: whatever the food court does, everything after it stays where it was
    if FREEZE: json.dump(RNG.bit_generator.state, open(fz_, "w")); print("RNG state written")
    elif os.path.exists(fz_): RNG.bit_generator.state = json.load(open(fz_))
    # ---- upper galleries: leaves along the shop fronts and the kerb of the railing
    U = S["UPPER"]; n = 900; X = r.uniform(8, 39.5, n); sd = r.choice([-1, 1], n); o = np.where(r.random(n) < .6, 6.85 - r.exponential(.12, n), 3.85 + r.exponential(.10, n)); k = (r.random(n) < np.clip(nz(X, sd * 5.0, .6, 8) * 5 + .3, 0, 1)) & (o > 3.8) & (o < 6.9); leaves(U, X[k], (sd * o)[k], np.full(k.sum(), 4.8) + r.random(k.sum()) * .012)
    n = 1500; X = r.uniform(8, 40, n); Y = r.choice([-1, 1], n) * r.uniform(3.85, 6.9, n); s = np.clip(r.lognormal(-5.6, .5, n), .0015, .012); k = s / cam_dist(X, Y, 4.8) > .0004; X, Y, s = X[k], Y[k], s[k]; m = len(X); v, f = octa(4); U.add(v, f, M_grit(), rotz(r.uniform(0, 6, m)) * s[:, None, None], np.stack([X, Y, 4.8 + s * .5], -1), smooth=False)
    out = []
    for k, s in S.items():
        o = s.obj(f"DECAY_litter_{k}", zones[k]); print("litter", k, s.tris()); out.append(o)
    return out
