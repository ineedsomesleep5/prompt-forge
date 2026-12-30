"""Paper on the floor, no two alike: flat, soaked and stuck, folded, rolled, balled, torn; newspaper, brown bags, cardboard. Few whites.
Everything is one developable sheet bent by fold(): sharp radius = a crease, big radius = a curl."""
from soup import *
import litter as lt, decay as dk
from mathutils import noise as mn, Vector
TINT = [(0, (.60, .55, .45)), (.20, (.50, .45, .36)), (.38, (.40, .33, .24)), (.52, (.30, .235, .165)), (.64, (.36, .355, .34)), (.80, (.245, .24, .225)), (.92, (.17, .155, .135)), (.95, (.70, .665, .59)), (1, (.76, .73, .66))]


def _img(g):
    im = g.node("ShaderNodeTexImage"); im.image = bpy.data.images.load(ct.ROOT + "/seats/DECAY/tex/paper.jpg", check_existing=True); im.extension = "EXTEND"
    if not im.image.packed_file: im.image.pack()
    g.put(im.inputs[0], dk.V(g, g.node("ShaderNodeUVMap").outputs[0])); return dk.V(g, im.outputs[0])


def _tint(g, c, plain):
    """print times the paper's own dirt colour; the back shows only paper"""
    t = lt.ramp(g, g.attr("rnd"), TINT); c = g.vm("MULTIPLY", c, (1.18, 1.18, 1.18)); return g.vm("MULTIPLY", g.mixc(c, (.80, .78, .74), g.geo("Backfacing") if plain is None else plain), g.vm("MULTIPLY", t, (1.15, 1.15, 1.15)))


def M_dry():
    def b(g):
        P = g.geo("Position"); c = _tint(g, _img(g), None); n = g.noise(P, 9, 5, .62); c = g.mixc(c, g.vm("MULTIPLY", c, (.52, .42, .30)), g.sst(.50, .66, n) * .85)
        up = g.sst(.3, .95, g.abs(g.sep(g.geo("Normal"))[2])); c = g.mixc(c, dk.FLOOR_DUST, up * g.sst(.38, .66, g.noise(P, 26, 4, .65)) * .75); tr = g.node("ShaderNodeBsdfTranslucent"); g.put(tr.inputs[0], c)
        return g.mixs(.16, g.diffuse(c, 1.0, g.bump(g.noise(P, 90, 3, .6), .0014, .6)), dk.V(g, tr.outputs[0]))
    return lt.mat("DECAY_paper_dry", b)


def M_wet():
    def b(g):
        P = g.geo("Position"); c = _tint(g, _img(g), 0.0); n = g.noise(P, 14, 5, .65); c = g.vm("MULTIPLY", c, (.40, .37, .32)); c = g.mixc(c, (.055, .050, .043), g.sst(.44, .70, n) * .75); bp = g.bump(g.noise(P, 42, 4, .6), .0022, .8)
        return g.mixs(g.fresnel(1.36) * g.sst(.72, .40, n), g.diffuse(c, 1.0, bp), g.glossy((1, 1, 1), .16))
    return lt.mat("DECAY_paper_wet", b)


def M_kraft():
    def b(g):
        P = g.geo("Position"); r = g.attr("rnd"); c = g.mixc((.235, .155, .085), (.155, .100, .056), r); n = g.noise(P, 8, 5, .62); c = g.mixc(c, g.vm("MULTIPLY", c, (.45, .40, .34)), g.sst(.50, .62, n) * .9); up = g.sst(.3, .95, g.abs(g.sep(g.geo("Normal"))[2])); c = g.mixc(c, dk.FLOOR_DUST, up * g.sst(.36, .66, g.noise(P, 24, 4, .65)) * .7)
        return g.diffuse(c, 1.0, g.bump(g.noise(P, 60, 4, .65), .0020, .8))
    return lt.mat("DECAY_kraft", b)


def M_flute():
    """torn edge of corrugated board: light and dark stripes"""
    def b(g): x, y, z = g.sep(g.geo("Position")); w = g.noise(g.vm("MULTIPLY", g.geo("Position"), (1, 1, 3)), 190, 2, .6); return g.diffuse(g.mixc((.07, .045, .026), (.25, .175, .105), g.sst(.40, .60, w)))
    return lt.mat("DECAY_flute", b)


def fold(P, n, d, th, rad):
    """bend the part of the sheet beyond the line n.p = d by th (radians) around a radius"""
    n = np.asarray(n, float) / np.hypot(*n); s = P[:, 0] * n[0] + P[:, 1] * n[1] - d; q = s > 0; sg = np.sign(th) or 1; a = np.minimum(s[q] / rad, abs(th)); rest = np.maximum(0, s[q] - rad * abs(th)); z = P[q, 2]
    along = rad * np.sin(a) + rest * np.cos(a) - sg * z * np.sin(a); up = sg * (rad * (1 - np.cos(a)) + rest * np.sin(a)) + z * np.cos(a); P[q, 0] += (along - s[q]) * n[0]; P[q, 1] += (along - s[q]) * n[1]; P[q, 2] = up; return P


def leaf_(S, mat, cell, x, y, w, h, r, folds=(), wave=0.0, torn=0.0, crumple=0.0, rot=None, tint=None, z=0.0, nu=None, tent=None, half=None, tilt=0.0):
    """one sheet. folds: list of (nx, ny, d in half widths, angle, radius). tent = angle: crease up, both edges on the floor"""
    nu = nu or max(6, int(w / .020)); nv = max(6, int(h / .022)); us = np.unique(np.r_[np.linspace(-.5, .5, nu + 1), 0]); vs = np.unique(np.r_[np.linspace(-.5, .5, nv + 1), 0]); U, V = np.meshgrid(us, vs, indexing="ij"); a, b, c, d = r.uniform(0, 6.28, 4); X, Y = U * w, V * h
    if torn:                                                               # ragged edge, one corner gone
        e = np.maximum(np.abs(U), np.abs(V)) > .499; j = np.array([[abs(mn.noise(Vector((p * 9 + a, q * 9 + b, c)))) + .4 * r.random() for q in vs] for p in us]) * torn * .030; X = X - np.sign(U) * e * j * (np.abs(U) > .499); Y = Y - np.sign(V) * e * j * (np.abs(V) > .499)
        su, sv = r.choice([-1, 1], 2); k = r.uniform(.55, .95); ov = np.clip(U * su + V * sv - k + (r.random(U.shape) - .5) * .03, 0, 1); X = X - su * ov * w * .5; Y = Y - sv * ov * h * .5
    Z = wave * (np.sin(U * 5 + a) * np.sin(V * 6 + b) + .45 * np.sin(U * 11 + V * 7 + c))
    if crumple: Z = Z + crumple * np.array([[abs(mn.noise(Vector((p * w * 13 + a, q * h * 13 + b, c)))) + .5 * abs(mn.noise(Vector((p * w * 31 + a, q * h * 31 + b, d)))) for q in vs] for p in us])
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); uvx, uvy = (X / w + .5).ravel(), (Y / h + .5).ravel()
    for nx, ny, dd, th, rad in folds: P = fold(P, (nx, ny), dd * (abs(nx) * w + abs(ny) * h) / 2 / np.hypot(nx, ny), th, rad)
    if tent: P[:, 2] += -np.abs(P[:, 0]) * math.sin(tent); P[:, 0] *= math.cos(tent)
    if tilt: P[:, 2] += P[:, 1] * tilt
    P[:, 2] += .0011 + z - P[:, 2].min(); x0, y0 = cell % 4 / 4, 1 - (cell // 4 + 1) / 3; uv = np.stack([x0 + uvx * .2495 + .0002, y0 + uvy * .3328 + .0003], -1); S.add(P, grid_faces(len(us) - 1, len(vs) - 1), mat, rotz(np.array([r.uniform(0, 6.28) if rot is None else rot])), [(x, y, 0)], rnd=[r.random() if tint is None else tint], sway=np.clip((P[:, 2] - z - .006) / .06, 0, 1.2) if mat.name != "DECAY_paper_wet" else None, uv=uv)


def ball(S, mat, cell, x, y, R0, r, tint=None):
    """crumpled paper: facets and pockets"""
    nu, nv = 11, 15; s0 = r.uniform(0, 50); v = [(0, 0, 1.0)] + [(math.sin(math.pi * i / nu) * math.cos(2 * math.pi * (j + .5 * (i % 2)) / nv), math.sin(math.pi * i / nu) * math.sin(2 * math.pi * (j + .5 * (i % 2)) / nv), math.cos(math.pi * i / nu)) for i in range(1, nu) for j in range(nv)] + [(0, 0, -1.0)]; v = np.array(v)
    k = np.array([1 - .55 * abs(mn.noise(Vector(p) * 2.1 + Vector((s0, 0, 0)))) - .30 * abs(mn.noise(Vector(p) * 5 + Vector((0, s0, 0)))) + .10 * r.normal() for p in v]); P = v * k[:, None] * R0 * np.array([1, r.uniform(.75, 1), r.uniform(.62, .85)]); I = lambda i, j: 1 + (i - 1) * nv + j % nv; f = [(0, I(1, j), I(1, j + 1)) for j in range(nv)] + [(len(v) - 1, I(nu - 1, j + 1), I(nu - 1, j)) for j in range(nv)]
    for i in range(1, nu - 1):
        for j in range(nv): f += [(I(i, j), I(i + 1, j), I(i + 1, j + 1)), (I(i, j), I(i + 1, j + 1), I(i, j + 1))]
    P[:, 2] = np.maximum(P[:, 2], np.quantile(P[:, 2], .06)); P[:, 2] -= P[:, 2].min() - .0008; x0, y0 = cell % 4 / 4, 1 - (cell // 4 + 1) / 3; uv = np.stack([x0 + (v[:, 0] * .4 + .5) * .249, y0 + (v[:, 1] * .4 + .5) * .332], -1); S.add(P, f, mat, rotz(np.array([r.uniform(0, 6.28)])), [(x, y, 0)], rnd=[r.random() if tint is None else tint], uv=uv, smooth=False)


def news(S, x, y, r, rot=None, wet=False):
    """a grey newspaper spread lying open, one side lifted"""
    rot = r.uniform(0, 6.28) if rot is None else rot; m = M_wet() if wet else M_dry(); t = r.uniform(.66, .78); w, h = .29, .385; u = np.array([math.cos(rot), math.sin(rot)])
    leaf_(S, m, 2, x - u[0] * w / 2, y - u[1] * w / 2, w, h, r, [] if wet else [(-1, .15, .55, r.uniform(.2, .5), .12)], .0006 if wet else .0022, .5, rot=rot, tint=t)
    leaf_(S, m, 11, x + u[0] * w / 2, y + u[1] * w / 2, w, h, r, [] if wet else [(1, -.3, .2, r.uniform(.4, 1.1), .09)], .0006 if wet else .0025, .8, rot=rot, tint=t + .03)
    if not wet: leaf_(S, m, 11, x + u[0] * .05 + .03, y + u[1] * .05 - .04, w, h, r, [(0, 1, .3, .3, .2)], .002, .6, rot=rot + r.normal(0, .25), tint=t - .02, z=.0035)


def scraps(S, x, y, n, sp, r, wet=False):
    """torn bits, two to seven centimetres"""
    for k in range(n):
        poly = lt.fracture(5, int(r.integers(1 << 30)), .10)[0]; c = poly.mean(0); m = len(poly); q = []
        for a, b in zip(poly - c, np.roll(poly - c, -1, 0)): q += [a + (b - a) * t + r.normal(0, .0016, 2) for t in (0, .33, .66)]
        q = np.array(q); m = len(q); z = np.full(m, .0010) + (0 if wet else 1) * np.abs(r.normal(0, .004)) * np.clip((q @ r.normal(0, 1, 2)) / .04, 0, 1.5); cell = int(r.choice([0, 6, 7, 8, 11, 2])); x0, y0 = cell % 4 / 4, 1 - (cell // 4 + 1) / 3; uv = np.r_[np.stack([x0 + .125 + q[:, 0] * .9, y0 + .166 + q[:, 1] * .9], -1), [(x0 + .125, y0 + .166)]]
        S.add(np.r_[np.c_[q, z], [(0, 0, .0012)]], [(i, (i + 1) % m, m) for i in range(m)], M_wet() if wet else M_dry(), rotz(np.array([r.uniform(0, 6.28)])), [(x + r.normal(0, sp), y + r.normal(0, sp * .8), 0)], rnd=[r.random() * .97], uv=uv)


def board(S, x, y, r, size=.42, rot=None, wet=False, pieces=1):
    """torn corrugated cardboard with a visible fluted edge"""
    for k in range(pieces):
        P = max(lt.fracture(4, int(r.integers(1 << 30)), size), key=lambda q: np.ptp(q, 0).min()); v, f, m, uv = lt.piece(P, .0042, r); a = r.uniform(0, 6.28); d = np.array([math.cos(a), math.sin(a)]); s = np.clip(v[:, 0] * d[0] + v[:, 1] * d[1] - .02, 0, 1); v[:, 2] += s ** 1.5 * (0 if wet else r.uniform(.1, .7)); S.add(v, f, [(M_kraft(), M_flute())[q] for q in m], rotz(np.array([r.uniform(0, 6.28) if rot is None else rot])), [(x + (r.normal(0, size * .5) if k else 0), y + (r.normal(0, size * .5) if k else 0), .0012 + .0044 * k)], rnd=[r.random()], smooth=False)


def flatbox(S, x, y, r, rot, w=1.05, h=.46):
    """a box somebody flattened: four panels, creases that spring back, a torn flap"""
    leaf_(S, M_kraft(), 6, x, y, w, h, r, [(1, 0, .52, r.uniform(.10, .30), .02), (-1, 0, .50, r.uniform(.15, .45), .02), (0, 1, .62, r.uniform(.2, .8), .02), (0, -1, .66, -.04, .03)], .0030, .8, .004, rot=rot, tint=.35, z=.003); leaf_(S, M_kraft(), 6, x, y, w * .985, h * .97, r, [], .0014, .7, 0, rot=rot + .02, tint=.7)


SIZE = {0: .20, 1: .16, 2: .29, 6: .22, 7: .11, 8: .11, 11: .29}


def one(S, c, x, y, r, wet, kind=None, tint=None):
    """one piece of paper of a random kind; in or beside water it lies flat and soaked"""
    w = SIZE.get(c, .2) * r.uniform(.94, 1.05); h = w * 1.33; kind = kind or (r.choice(["stuck", "stuck2", "corner"], p=[.6, .2, .2]) if wet else r.choice(["flat", "stuck", "half", "book", "tent", "tri", "roll", "wavy", "ball", "crump"], p=[.17, .19, .14, .10, .07, .08, .07, .07, .06, .05])); D, W_ = M_dry(), M_wet(); a = r.uniform(0, 6.28); n = (math.cos(a), math.sin(a)); kw = dict(tint=tint)
    if kind == "flat": leaf_(S, D, c, x, y, w, h, r, [(*n, r.uniform(.6, .9), r.uniform(.15, .5), .10)], .0010, r.choice([0, .4, 1]), **kw)
    elif kind == "stuck": leaf_(S, W_, c, x, y, w, h, r, [], .0004, r.uniform(.4, 1.6), **kw)
    elif kind == "stuck2": leaf_(S, W_, c, x, y, w, h, r, [(*n, r.uniform(-.1, .5), 3.10, .0011)], .0003, .8, **kw)
    elif kind == "corner": leaf_(S, W_, c, x, y, w, h, r, [(*n, .55, 3.10, .0012)], .0004, 1.0, **kw)
    elif kind == "half": leaf_(S, D, c, x, y, w, h, r, [((0, 1), (0, -1))[r.integers(2)] + (r.uniform(-.03, .03), r.uniform(2.5, 3.02), .0022)], .0012, r.choice([0, .5]), **kw)
    elif kind == "book": leaf_(S, D, c, x, y, w, h, r, [(1, 0, 0, r.uniform(.35, 1.3), .003), (1, 0, .5, r.uniform(-.5, -.1), .08)], .0012, 0, **kw)
    elif kind == "tent": leaf_(S, D, c, x, y, w, h, r, [], .0008, 0, tent=r.uniform(.35, .85), tilt=r.uniform(-.05, .05), **kw)
    elif kind == "tri": leaf_(S, D, c, x, y, w * .95, h, r, [(0, 1, .33, r.uniform(2.2, 2.95), .003), (0, -1, .33, r.uniform(.3, 1.3), .003)], .0008, 0, **kw)
    elif kind == "roll": leaf_(S, D, c, x, y, w, h, r, [(1, r.normal(0, .15), r.uniform(-.75, -.2), r.uniform(2.5, 6.0), r.uniform(.018, .045))], .0006, 0, **kw)
    elif kind == "wavy": leaf_(S, D, c, x, y, w, h, r, [(*n, .35, r.uniform(.3, .8), .09)], .0042, r.choice([0, .8]), **kw)
    elif kind == "ball": ball(S, D, c, x, y, r.uniform(.026, .045), r, **kw)
    elif kind == "crump": leaf_(S, D, c, x, y, w * .9, h * .9, r, [(*n, .2, r.uniform(.4, 1.2), .05)], .002, .5, .030, **kw)


OLD = Soup()
def extra(by, r, reg):
    """cardboard, kraft bags, newspaper, balls and scraps where wind, feet and water leave them: along walls, at pots, at the foot of things"""
    wet = lambda x, y: float(lt.fmap(np.array([x]), np.array([y]))[0][0]) > -.4
    for x, y, rot, note in ((17.3, 5.25, .12, "a flattened box by the video store"), (23.4, -5.15, -.2, "a box somebody flattened and left"), (31.0, 5.35, .06, "flattened box beside the photo booth")): flatbox(by(x), x, y, r, rot); reg(note, (x, y, .02), 1.0, "corrugated board, soft from damp")
    for x, y, s, n in ((10.9, -4.7, .42, 2), (15.4, 3.9, .34, 1), (18.9, -3.4, .30, 1), (22.9, 4.3, .36, 2), (26.0, -4.6, .44, 2), (28.6, 3.1, .30, 1), (34.4, 4.5, .34, 2), (4.9, -5.6, .4, 1)): board(by(x), x, y, r, s, wet=wet(x, y), pieces=n)
    reg("torn cardboard with its fluted edge", (22.9, 4.3, .01), .4, ""); reg("torn cardboard with its fluted edge", (10.9, -4.7, .01), .42, "")
    for x, y in ((12.0, -3.9), (14.4, 4.3), (24.1, 3.4), (19.8, -4.4), (32.3, 3.6), (8.7, 4.4)):                                    # brown bags and napkins
        S = by(x); q = wet(x, y); leaf_(S, M_kraft(), 6, x, y, .19, .33, r, [(0, 1, .55, r.uniform(1.8, 2.9), .004)] if not q else [(0, 1, .5, 3.08, .0014)], .001, .5, 0 if q else .012)
        for k in range(3): leaf_(S, M_kraft(), 6, x + r.normal(0, .35), y + r.normal(0, .25), .12, .12, r, [(r.normal(), r.normal(), .2, r.uniform(.5, 3), .008)], .002, 1.2, .006)
    for x, y in ((14.9, -4.55), (26.9, 3.9), (30.4, 4.6), (19.0, 4.1)): news(by(x), x, y, r, wet=wet(x, y))
    reg("newspaper, open on the floor", (26.9, 3.9, .02), .58, "The Eastlight Shopper, June 27, 1996"); reg("newspaper, open on the floor", (30.4, 4.6, .02), .58, "seen from the escalator")
    for x, y in ((11.6, 3.7), (16.6, -4.1), (21.0, 3.5), (25.2, -3.7), (29.2, 5.2), (8.9, -4.0)): ball(by(x), r.choice([M_dry(), M_kraft()]), int(r.choice([0, 2, 11, 7])), x, y, r.uniform(.028, .05), r)
    for x, y, n, sp in ((9.8, -4.4, 16, .7), (13.6, 4.2, 14, .7), (18.2, -4.6, 14, .8), (20.9, 4.6, 14, .8), (24.6, 4.2, 18, .9), (22.0, -4.4, 14, .8), (28.0, -3.4, 12, .8), (32.6, 4.4, 18, .7), (6.2, -3.4, 12, .7)): scraps(by(x), x, y, n, sp, r, wet(x, y))
    # the booth's own litter: strips of four pictures nobody came back for (cell 10 cropped is a child's drawing, so plain grey strips with four frames)
    S = OLD                                                                 # hidden from dk.SWAP, booth.strips takes their place
    for x, y in ((32.55, 4.35), (32.9, 4.12), (33.35, 4.28), (33.1, 3.75), (32.2, 3.95)):
        a = r.uniform(0, 6.28); us = [-.020, -.0165, .0165, .020]; vs = [-.1]
        for k in range(4): vs += [-.096 + k * .049, -.096 + k * .049 + .044]
        vs.append(.1); P = np.array([(u, v, .0012 + .05 * max(0, v) ** 1.6) for u in us for v in vs]); F = grid_faces(3, len(vs) - 1); dark = lt.mat("DECAY_strip_pic", lambda g: g.mixs(g.fresnel(1.45), g.diffuse(g.mixc((.045, .04, .04), (.34, .31, .28), g.sst(.4, .62, g.noise(g.geo("Position"), 55, 3)))), g.glossy((1, 1, 1), .12))); white = lt.mat("DECAY_strip_white", lambda g: g.mixs(g.fresnel(1.45), g.diffuse((.50, .48, .43)), g.glossy((1, 1, 1), .14)))
        S.add(P, F, [dark if i // (len(vs) - 1) == 1 and (i % (len(vs) - 1)) % 2 == 1 else white for i in range(len(F))], rotz(np.array([a])), [(x, y, 0)], smooth=False)
    by(33).k += 5                                                           # the strips used to be counted here: keeps every later tint as it is in locked D
    reg("photo strips nobody waited for", (32.9, 4.12, .01), .2, "in front of the booth"); reg("torn scraps, napkins and a paper bag", (32.4, 4.0, .01), .9, "")
