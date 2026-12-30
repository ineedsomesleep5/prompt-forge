"""The corner at the photo booth, seen from the escalator (f640 to f745). Hidden until dk.SWAP like the rest of the F set: the corner is out of sight from f620 to f636."""
from soup import *
import litter as lt, paper3 as p3, props as pr, decay as dk
from mathutils import noise as mn, Vector
def chain_(S, r):
    """paper chain from the last party: one end still up, the other on the floor"""
    P = pr.smooth_path([(30.42, 5.93, 2.62), (30.62, 5.90, 2.05), (30.95, 5.90, 1.35), (31.22, 5.88, .66), (31.42, 5.80, .12), (31.62, 5.62, .035), (31.92, 5.50, .035), (32.12, 5.30, .035), (32.02, 5.08, .035)], 14); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; st = .064; n = int(L / st); R0 = .041; W = .034; k = 18; a = np.arange(k + 1) / k * 2 * np.pi
    cols = [pr.paint(f"chain{i}", c, .9, 0, .22, .2) for i, c in enumerate(((.52, .15, .27), (.09, .36, .33), (.62, .53, .36), (.58, .22, .06), (.52, .42, .08)))]
    for i in range(n):
        q = np.array([np.interp(i * st, d, P[:, j]) for j in range(3)]); t = np.array([np.interp(i * st + .02, d, P[:, j]) for j in range(3)]) - q; t /= np.linalg.norm(t) + 1e-9; u = np.cross(t, [0, 0, 1.0] if abs(t[2]) < .9 else [1.0, 0, 0]); u /= np.linalg.norm(u); w = np.cross(t, u); f = i % 2 * np.pi / 2 + r.normal(0, .25); u, w = u * math.cos(f) + w * math.sin(f), w * math.cos(f) - u * math.sin(f); sq = r.uniform(.72, 1.0)
        v = np.concatenate([q + R0 * (np.cos(a)[:, None] * t + sq * np.sin(a)[:, None] * u) + s * W / 2 * w for s in (-1, 1)]); v[:, 2] = np.maximum(v[:, 2], .0015); v[:, 1] = np.minimum(v[:, 1], 5.965); S.add(v, [(j, j + 1, k + 2 + j, k + 1 + j) for j in range(k)], cols[i % 5], rnd=[r.random()], sway=np.full(len(v), .3 if q[2] > .2 else 0))
    pr.reg("paper chain from the last party, one end came down", (31.0, 5.9, 1.3), 2.4, "from f630")
def taped(S, cell, x, z, w, rot, r, y=6.045):
    """a sheet taped to the shutter: vertical, lower corner lifted"""
    h = w * 1.33; nu, nv = 8, 10; U, V = np.meshgrid(np.linspace(-.5, .5, nu + 1), np.linspace(-.5, .5, nv + 1), indexing="ij"); lift = np.clip(-V - .05 + U * .5, 0, 1) ** 1.6 * .16; X, Zz = U * w, V * h; c, s = math.cos(rot), math.sin(rot); P = np.stack([x + X * c - Zz * s, y - .004 - lift - .003 * np.sin(U * 9 + V * 5), z + X * s + Zz * c], -1).reshape(-1, 3); x0, y0 = cell % 4 / 4, 1 - (cell // 4 + 1) / 3
    uv = np.stack([x0 + (U + .5) * .2495 + .0002, y0 + (V + .5) * .3328 + .0003], -1).reshape(-1, 2); S.add(P, grid_faces(nu, nv), p3.M_dry(), rnd=[.10], sway=(lift * 6).reshape(-1), uv=uv); tp = pr.paint("tape", (.42, .33, .16), .45, 0, .3)
    for sx in (-1, 1):
        if rot and sx > 0: continue
        q = np.array([x + sx * w * .40 * c - h * .5 * s * -1 * 0 - (h * .49) * s, y - .0065, z + sx * w * .40 * s + h * .49 * c]); S.add(q + np.array([(-.03, 0, -.010), (.03, 0, -.012), (.03, 0, .011), (-.03, 0, .010)]), [(0, 1, 2, 3)], tp, smooth=False)
def balloon(S, x, y, r):
    """foil heart balloon, months old: flat welded rim, wrinkles running in from the rim, sunken belly, curled ribbon"""
    nr, na = 22, 132; tt = np.arange(na) / na * 2 * np.pi; H = np.c_[16 * np.sin(tt) ** 3, 13 * np.cos(tt) - 5 * np.cos(2 * tt) - 2 * np.cos(3 * tt) - np.cos(4 * tt)] / 16 * .215; H[:, 1] += .03; ph = r.uniform(0, 6, 5); v = []
    wr = sum(A * np.sin(k * tt + p) for A, k, p in ((1.0, 31, ph[0]), (.8, 47, ph[1]), (.6, 19, ph[2]), (.4, 66, ph[3])))
    for s in (1, -1):
        for i in range(nr + 1):
            t = i / nr; t2 = min(1.0, t * 1.07)                              # the last ring is the flat weld
            for j in range(na):
                p = H[j] * t; z = .068 * max(0, 1 - t2 ** 2.1) ** .62 + .0052 * wr[j] * t2 ** 3 * (1 - t2) ** .45 * 1.9; sink = .040 * math.exp(-((p[0] + .05) / .075) ** 2 - ((p[1] + .02) / .10) ** 2) if s > 0 else 0; fold = .006 * mn.noise(Vector((p[0] * 14, p[1] * 14, s * 3)))
                v.append((p[0], p[1], s * z - sink + fold * (1 - t2) + .006 * math.sin(p[0] * 16 + 1) * t))
    n = (nr + 1) * na; f = []
    for b in (0, n):
        for i in range(nr):
            for j in range(na): q = (b + i * na + j, b + (i + 1) * na + j, b + (i + 1) * na + (j + 1) % na, b + i * na + (j + 1) % na); f.append(q if b else q[::-1])
    v = np.array(v); M = rotz(np.array([-2.35])) @ rotx(np.array([.30])); low = (M[0] @ v.T).T[:, 2].min(); foil = pr.paint("foilheart", (.72, .055, .13), .13, 1.0, .10); S.add(v, f, foil, M, [(x, y, -low + .001)]); rb = pr.paint("ribbon", (.45, .42, .36), .4, 0, .3); tip = M[0] @ np.array([0, H[:, 1].min(), 0]); p = [(x + tip[0], y + tip[1], max(.004, tip[2] - low))]; a = 3.6
    for k in range(26): a += r.normal(.45, .35); p.append((p[-1][0] + .045 * math.cos(a * .7), p[-1][1] + .045 * math.sin(a * .7) - .006, .004 + .014 * abs(math.sin(k * 1.3))))
    v, f = tube(pr.smooth_path(p, 4), .0026, 4); S.add(v, f, rb); pr.reg("a foil heart balloon, months after the party", (x, y, .06), .42, "from f630")
def strips(S, r):
    """the booth's strips: four small dark pictures of an empty seat, narrow border"""
    pic = lt.mat("DECAY_strip_pic2", lambda g: (lambda u: g.mixs(g.fresnel(1.45), g.diffuse(g.mixc(g.mixc((.10, .035, .030), (.040, .018, .018), g.sst(-.6, .7, g.m("SINE", g.sep(u)[0] * 34.0))), (.020, .018, .020), g.sst(.40, .30, g.sep(u)[1]) * g.sst(.36, .27, g.abs(g.sep(u)[0] - .5)))), g.glossy((1, 1, 1), .16)))(V_uv(g))); rim = lt.mat("DECAY_strip_rim", lambda g: g.mixs(g.fresnel(1.45), g.diffuse((.30, .275, .23)), g.glossy((1, 1, 1), .18)))
    for x, y in ((32.55, 4.35), (32.9, 4.12), (33.35, 4.28), (33.1, 3.75), (32.2, 3.95)):
        a = r.uniform(0, 6.28); cu = r.uniform(.5, 1.6); us = [-.0205, -.0186, .0186, .0205]; vs = [-.1]
        for k in range(4): vs += [-.0982 + k * .0493, -.0982 + k * .0493 + .0474]
        vs.append(.1); z = lambda v: .0014 + cu * 1.1 * max(0, v) ** 2 + cu * .5 * max(0, -v - .03) ** 2; nv = len(vs) - 1
        for i in range(3):
            for j in range(nv):
                q = [(us[i], vs[j], z(vs[j])), (us[i + 1], vs[j], z(vs[j])), (us[i + 1], vs[j + 1], z(vs[j + 1])), (us[i], vs[j + 1], z(vs[j + 1]))]; S.add(np.array(q), [(0, 1, 2, 3)], pic if i == 1 and j % 2 == 1 else rim, rotz(np.array([a])), [(x, y, 0)], smooth=False, uv=np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float))
def V_uv(g): return dk.V(g, g.node("ShaderNodeUVMap").outputs[0])
def car(S, x, y, rot):
    M = rotz(np.array([rot]))[0]; w = lambda a, b, z: tuple(np.array([x, y, 0]) + M @ np.array([a, b, z])); red, gl, bk = pr.paint("toycar", (.36, .30, .05), .35, .2, .5), pr.paint("toyglass", (.03, .04, .05), .15, 0, .4), pr.paint("toywheel", (.025, .025, .025), .6, 0, .3); pr.box(S, w(0, 0, .010), (.100, .044, .018), red, rot, .004); pr.box(S, w(-.006, 0, .027), (.052, .038, .016), gl, rot, .005, .80); pr.box(S, w(-.006, 0, .0425), (.036, .030, .003), red, rot, .001)
    for a in (-.031, .031):
        for b in (-.022, .022): pr.lathe(S, [(0, -.004), (.0105, -.004), (.0115, 0), (.0105, .004), (0, .004)], 14, bk, w(a, b, .0115), M @ rotx(np.array([math.pi / 2]))[0])
    pr.reg("a toy car, parked", (x, y, .02), .10, "from f630")
def mitten(S, x, y, rot, r):
    v0, f = pr.ball(3); v = v0 * np.array([.048, .082, .013]); v[:, 0] *= 1 - .22 * np.clip(-v0[:, 1], 0, 1); v[:, 2] += .004 * np.array([mn.noise(Vector(p) * 60) for p in v]); wool = lt.mat("DECAY_wool", lambda g: g.diffuse(g.mixc((.34, .20, .035), (.15, .085, .02), g.noise(g.geo("Position"), 240, 3, .7)), 1.0, g.bump(g.noise(g.geo("Position"), 420, 2), .0016, 1.0))); M = rotz(np.array([rot])); S.add(v, f, wool, M, [(x, y, .0135)])
    t = v0 * np.array([.017, .036, .011]); S.add(t, f, wool, M @ rotz(np.array([-.8])), [tuple(np.array([x, y, .012]) + M[0] @ np.array([.050, .006, 0]))]); pr.box(S, tuple(np.array([x, y, .001]) + M[0] @ np.array([0, -.083, 0])), (.078, .034, .020), wool, rot, .006); pr.reg("one mitten", (x, y, .02), .19, "from f630")
def crate(S, x, y, rot, r):
    """plastic milk crate with record sleeves"""
    M = rotz(np.array([rot]))[0]; w = lambda a, b, z: tuple(np.array([x, y, 0]) + M @ np.array([a, b, z])); bl = pr.paint("crate", (.06, .11, .17), .55, 0, .55); W, H = .34, .28; h = W / 2
    for s in (-1, 1):
        for k in range(7):
            q = -h + W * k / 6; pr.box(S, w(q, s * h, .0), (.012, .010, H), bl, rot, .002); pr.box(S, w(s * h, q, .0), (.010, .012, H), bl, rot, .002)
        for zz in (0, .055, .11, .165, H - .028): b = .028 if zz in (0, H - .028) else .010; pr.box(S, w(0, s * h, zz), (W + .01, .013, b), bl, rot, .002); pr.box(S, w(s * h, 0, zz), (.013, W + .01, b), bl, rot, .002)
    for k in range(5): pr.box(S, w(0, -h + W * (k + .5) / 5, .004), (W, .018, .008), bl, rot, .002)
    cs = [(.33, .12, .06), (.10, .17, .19), (.36, .31, .22), (.20, .08, .16), (.05, .05, .055), (.30, .24, .10), (.12, .20, .12)]
    for k, c in enumerate(cs):
        T = -.22 - .03 * k + r.normal(0, .02); m2 = M @ rotx(np.array([T]))[0]; pr.box(S, w(r.normal(0, .004), -.115 + k * .021, .014), (.312, .0035, .312), pr.paint(f"sleeve{k}", c, .75, 0, .5), 0, .0004, 1.0, m2)
    pr.box(S, tuple(np.array([x, y, .001]) + M @ np.array([.36, -.10, 0])), (.312, .312, .0035), pr.paint("sleeve2", cs[2], .75, 0, .5), rot + .5, .0004); pr.reg("a milk crate with record sleeves nobody bought", (x, y, .2), .36, "from f630")
def build_into(S):
    r = np.random.default_rng(640); chain_(S, r); taped(S, 0, 31.72, 1.42, .23, 0, r); taped(S, 11, 32.05, 1.16, .20, -.62, r); pr.reg("sale notice taped to the shutter", (31.72, 6.04, 1.42), .30, "from f630"); pr.reg("a second notice, hanging by one corner", (32.05, 6.03, 1.16), .26, "from f630")
    balloon(S, 34.75, 4.10, r); strips(S, r); car(S, 32.35, 4.55, .5); mitten(S, 33.95, 4.45, 2.2, r); crate(S, 32.05, 5.74, .10, r)
    n = 900; x = r.uniform(30.2, 36.4, n); o = r.exponential(.10, n); q = (r.random(n) < np.clip(lt.nz(x, x * 0, .7, 31) * 5 + .35, 0, 1) * .55) & ((x < 32.3) | (x > 34.1)); lt.leaves(S, x[q], 5.96 - o[q] + (x[q] > 31) * .08, r.random(q.sum()) * .03 * np.exp(-o[q] / .1)); pr.reg("leaves blown against the shutter", (34.6, 5.95, .02), .8, "from f630")
    pr.reg("the booth's lit sign standing in a puddle", (33.4, 3.2, 0), 1.2, "ground_b.exr, from f630"); pr.reg("broken ceiling tile, still where it fell", (31.5, 4.4, .02), .8, "")
