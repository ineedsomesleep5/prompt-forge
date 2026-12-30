"""Small things people left on the food court tables, all within about a metre of the lens. Placed at the free edge of each table, facing the camera's path."""
from soup import *
import props as pr, litter as lt, plants as pl, decay as dk, paper3 as p3, json
R = np.random.default_rng(1983); T0 = 5.545
def P_(n, c, rough=.5, metal=0.0, dust=.45, spec=.5): return pr.paint("f_" + n, c, rough, metal, dust, spec)
def lathe_(S, prof, n, mat, at, M=None): pr.lathe(S, prof, n, mat, at, M)
def crayons(S, x, y, z, a, r):
    for k, c in enumerate([(.45, .035, .03), (.04, .12, .40), (.05, .26, .07), (.55, .38, .03), (.30, .05, .30)]):
        b = a + r.normal(0, .8); L = r.uniform(.045, .088); q = np.array([x + r.normal(0, .045), y + r.normal(0, .045), z + .0042]); d = np.array([math.cos(b), math.sin(b), 0]); m = P_(f"wax{k}", c, .45, 0, .3); w = P_(f"wrap{k}", tuple(min(1, v * 1.2 + .12) for v in c), .8, 0, .4)
        v, f = tube([q, q + d * L], .0040, 10); S.add(v, f, m); v, f = tube([q + d * .008, q + d * (L - .010)], .0043, 10, False); S.add(v, f, w); v, f = tube([q + d * L, q + d * (L + .007)], [.0038, .0014], 10); S.add(v, f, m)
def cassette(S, x, y, z, a, r):
    M = rotz(np.array([a]))[0]; w = lambda p: tuple(np.array([x, y, z]) + M @ np.array(p)); pr.box(S, (x, y, z), (.100, .064, .009), P_("cass", (.035, .034, .036), .42, 0, .4), a, .0015); pr.box(S, w((0, -.0165, .0089)), (.066, .013, .0022), P_("cass", (.035, .034, .036), .42, 0, .4), a, .0004)
    pr.box(S, w((0, .008, .0088)), (.088, .036, .0006), P_("label", (.50, .47, .40), .8, 0, .35), a, .0001); pr.box(S, w((0, .003, .0091)), (.052, .015, .0006), P_("casswin", (.02, .02, .022), .2, 0, .2), a, .0001); pr.box(S, w((0, .021, .0091)), (.070, .0035, .0005), P_("inkline", (.05, .09, .25), .8, 0, .2), a, .0001)
    for s in (-1, 1): lathe_(S, [(.0032, 0), (.0062, 0), (.0062, .0012), (.0032, .0012)], 14, P_("hub", (.52, .50, .45), .6, 0, .2), w((s * .021, .003, .0095)))
    L = pr.smooth_path([w((-.030, -.034, .002)), w((-.045, -.055, .001)), w((-.02, -.080, .002)), w((.03, -.070, .001)), w((.05, -.095, .002)), w((.02, -.120, .001)), w((-.03, -.105, .002))], 6); n = len(L); S.add(np.concatenate([L + [0, 0, 0], L + [.0004, .0004, .0036]]), [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], P_("tape", (.055, .028, .018), .25, 0, .15))
def pretzel(S, x, y, z, a, r):
    t = np.linspace(0, 1, 60); M = rotz(np.array([a]))[0]; q = [(-.030, .045), (-.012, .020), (.012, -.010), (.040, -.030), (.062, .000), (.045, .035), (.0, .050), (-.045, .035), (-.062, .0), (-.040, -.030), (-.012, -.010), (.012, .020), (.030, .045)]; L = pr.smooth_path([(p[0], p[1], .010 + .009 * (i in (1, 2, 10, 11)) * (i > 5)) for i, p in enumerate(q)], 6)
    rad = .0095 + .003 * np.sin(np.linspace(0, math.pi, len(L))); v, f = tube(L, rad, 12); v = v * (1 + .03 * np.sin(v[:, :1] * 400)); c = lt.mat("DECAY_pretzel", lambda g: g.mixs(g.fresnel(1.45) * .35, g.diffuse(g.mixc(g.mixc((.16, .058, .018), (.40, .20, .075), g.noise(g.geo("Position"), 60, 4)), dk.DUST, g.sst(.4, .9, g.sep(g.geo("Normal"))[2]) * .35), 1, g.bump(g.noise(g.geo("Position"), 420, 4, .7), .0009, .8)), g.glossy((1, 1, 1), .35))); S.add(v, f, c, M[None], [(x, y, z)])
    iv, if_ = lt.blob(4, .3); k = r.integers(4, len(L) - 4, 46); n = np.c_[r.normal(0, .5, (46, 2)), np.full(46, 1.0)]; n /= np.linalg.norm(n, axis=1)[:, None]; S.add(iv * .0016, if_, P_("salt", (.62, .60, .56), .3, 0, .1), M[None].repeat(46, 0), (L[k] + n * rad[k][:, None]) @ M.T + [x, y, z], smooth=False)
    pr.sheet(S, 6, x + .01, y - .015, z - .0008, .17, .20, r, .25, rot=a + .4)
def ashtray(S, x, y, z, a, r):
    lathe_(S, [(0, .004), (.040, .004), (.046, .020), (.050, .026), (.056, .026), (.058, .020), (.054, .0), (0, 0)], 32, P_("ash_amber", (.22, .10, .022), .12, 0, .35), (x, y, z)); lathe_(S, [(0, .0055), (.039, .0055)], 24, lt.mat("DECAY_ash", lambda g: g.diffuse(g.mixc((.10, .098, .094), (.30, .295, .285), g.noise(g.geo("Position"), 220, 4, .7)), 1, g.bump(g.noise(g.geo("Position"), 260, 3), .002, 1))), (x, y, z))
    for k in range(7):
        b = r.uniform(0, 6.28); p = np.array([x, y, z + .009 + .002 * k * .4]) + np.array([math.cos(b * 3), math.sin(b * 3), 0]) * r.uniform(0, .024); d = np.array([math.cos(b), math.sin(b), r.uniform(-.05, .25)]); L = r.uniform(.022, .034); v, f = tube([p, p + d * L * .55, p + d * L], .0038, 9); S.add(v, f, P_("filter", (.42, .24, .10), .9, 0, .15)); v, f = tube([p + d * L * .97, p + d * (L + .008)], [.0040, .0030], 9); S.add(v, f, P_("butt", (.48, .46, .42), .9, 0, .15))
def crown(S, x, y, z, a, r):
    """a paper birthday crown, one side crushed"""
    n = 60; v = []
    for zz in (0, .5, 1):
        for j in range(n + 1): t = 2 * math.pi * j / n; k = .078 * (1 - .28 * max(0, math.cos(t - 1.0)) * zz); h = .045 + .040 * abs(((j % 10) / 5) - 1); v.append((k * math.cos(t), k * math.sin(t) * .82, h * zz * (1 - .35 * max(0, math.cos(t - 1.0)))))
    f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(2) for j in range(n)]; S.add(v, f, P_("crown", (.50, .33, .06), .45, .25, .4), rotz(np.array([a])), [(x, y, z)], smooth=False)
    for k in range(6): t = 2 * math.pi * (k + .5) / 6; pr.lathe(S, [(0, 0), (.006, 0), (.0045, .002), (0, .003)], 10, P_(f"gem{k%3}", ((.38, .03, .05), (.03, .16, .33), (.03, .24, .10))[k % 3], .15, 0, .2), tuple(np.array([x, y, z + .022]) + rotz(np.array([a]))[0] @ np.array([.0785 * math.cos(t), .0785 * .82 * math.sin(t), 0])), rotz(np.array([a + t]))[0] @ roty(np.array([math.pi / 2]))[0])
def squeeze(S, x, y, z, a, r):
    for k, (c, dx) in enumerate((((.36, .035, .022), 0), ((.52, .34, .03), .062))): px, py = x + dx * math.cos(a), y + dx * math.sin(a); m = P_(f"sauce{k}", c, .38, 0, .4); lathe_(S, [(0, 0), (.024, 0), (.026, .004), (.0255, .05), (.0245, .095), (.0255, .10), (.0255, .112), (.020, .118), (.008, .126), (.0045, .158), (.003, .160), (0, .160)], 24, m, (px, py, z)); lathe_(S, [(.0035, 0), (.006, -.004), (.0055, -.016), (.0048, -.022)], 9, P_(f"crust{k}", tuple(v * .35 for v in c), .7, 0, .1), (px, py, z + .160))
def keys(S, x, y, z, a, r):
    st = P_("key", (.42, .40, .35), .35, .9, .25); br = P_("keyb", (.42, .29, .11), .35, .9, .25); q = np.array([x, y, z + .002]); t = np.linspace(0, 2 * math.pi, 26); v, f = tube(np.c_[q[0] + .012 * np.cos(t), q[1] + .012 * np.sin(t), np.full(26, q[2])], .0010, 6, False); S.add(v, f, st)
    for k, b in enumerate((a, a + .5, a + 1.1)):
        d = np.array([math.cos(b), math.sin(b), 0]); M = rotz(np.array([b]))[0]; c = q + d * .026; lathe_(S, [(.004, 0), (.0115, 0), (.0115, .002), (.004, .002)], 18, (st, br, st)[k], tuple(c + [0, 0, .0006 * k])); pr.box(S, tuple(c + d * .022 + [0, 0, .0006 * k]), (.030, .0065, .0019), (st, br, st)[k], b, .0003); [pr.box(S, tuple(c + d * (.016 + .005 * i) + M @ np.array([0, .0042, 0]) + [0, 0, .0006 * k]), (.0032, .003 + .002 * (i % 2), .0018), (st, br, st)[k], b, .0002) for i in range(4)]
    d = np.array([math.cos(a - .7), math.sin(a - .7), 0]); pr.box(S, tuple(q + d * .040), (.050, .024, .003), P_("fob", (.05, .20, .20), .35, 0, .3), a - .7, .001)
def cards(S, x, y, z, a, r):
    for k in range(9): b = a - .5 + k * .125; c = np.array([x, y, z + .0003 + k * .00045]) + np.array([math.cos(b), math.sin(b), 0]) * .055; pr.box(S, tuple(c), (.088, .063, .0004), P_("card", (.55, .52, .46), .5, 0, .3), b, .0001); pr.box(S, tuple(c + [0, 0, .0004]), (.076, .051, .00012), P_("cardback", (.34, .055, .06), .5, 0, .3), b, .00003)
def dice(S, x, y, z, a, r):
    for k in range(2):
        b = r.uniform(0, 6.28); px, py = x + r.normal(0, .03), y + r.normal(0, .03); pr.box(S, (px, py, z), (.016, .016, .016), P_("die", (.52, .49, .42), .4, 0, .25), b, .0018)
        for i, j in ((-1, -1), (1, 1), (0, 0), (-1, 1), (1, -1))[: 3 + 2 * k]: q = rotz(np.array([b]))[0] @ np.array([i * .0042, j * .0042, 0]); lathe_(S, [(0, .0003), (.0017, .0002), (.0018, 0)], 9, P_("pip", (.02, .02, .02), .5, 0, .1), (px + q[0], py + q[1], z + .016))
def bottle(S, x, y, z, a, r):
    """a child's drinking cup with a lid and a chewed straw"""
    lathe_(S, [(0, 0), (.026, 0), (.028, .004), (.034, .085), (.0355, .086), (.0365, .092), (.034, .096), (.028, .098), (.0, .099)], 28, P_("tumbler", (.10, .27, .26), .35, 0, .45), (x, y, z)); pr.pipe(S, [(x + .006, y, z + .09), (x + .010, y + .004, z + .15), (x + .032, y + .016, z + .172)], .0034, P_("tstraw", (.52, .20, .18), .4, 0, .3), 9)
def pencil(S, x, y, z, a, r):
    d = np.array([math.cos(a), math.sin(a), 0]); q = np.array([x, y, z + .0036]); v, f = tube([q, q + d * .118], .0036, 6); S.add(v, f, P_("pencil", (.55, .33, .03), .4, 0, .3), smooth=False); v, f = tube([q + d * .118, q + d * .134], [.0035, .0008], 8); S.add(v, f, P_("pwood", (.45, .30, .17), .8, 0, .2)); v, f = tube([q - d * .010, q], .0037, 10); S.add(v, f, P_("ferrule", (.5, .45, .3), .3, .9, .2)); v, f = tube([q - d * .018, q - d * .010], .0036, 10); S.add(v, f, P_("eraser", (.42, .16, .15), .9, 0, .3))
SET = [("crayons and a half-coloured drawing", crayons, 10, .30), ("a cassette with its tape pulled out", cassette, None, .13), ("a pretzel turned to stone", pretzel, None, .13), ("an ashtray, still full", ashtray, None, .12), ("a paper birthday crown", crown, None, .17), ("dried ketchup and mustard bottles", squeeze, None, .17), ("car keys nobody came back for", keys, None, .10), ("a hand of cards, face down", cards, None, .15), ("a child's cup with a chewed straw", bottle, None, .17), ("a crossword, half solved, and its pencil", pencil, 2, .30), ("two dice", dice, None, .05), ("cards from the same game", cards, None, .15), ("another full ashtray", ashtray, None, .12)]
def floor_paper(S, x, y, r):
    """napkins, tray liners, bags and receipts on the food court floor: mostly flat, half folded or stuck, a few balls"""
    n0 = len(S.v); q = np.random.default_rng(int(abs(x * 7919 + y * 104729) * 100) % 2 ** 32); k = q.random()
    if k < .16: p3.ball(S, p3.M_dry(), 6, x, y, q.uniform(.024, .040), q)
    elif k < .30: p3.leaf_(S, p3.M_kraft(), 6, x, y, .19, .30, q, [(0, 1, .55, q.uniform(1.8, 2.9), .004)], .001, .5, .010)
    else: p3.one(S, int(q.choice([6, 7, 0, 6, 11])), x, y, q, k > .72, str(q.choice(["flat", "half", "book", "wavy", "half", "flat"])) if k <= .72 else None)
    for i in range(n0, len(S.v)): S.v[i] = S.v[i] + np.array([0, 0, 4.8])
def build(Z):
    L = json.load(open(ct.ROOT + "/seats/DECAY/food_layout.json")); tb = [q for q in L if q[0] == "TABLE_table"]; ob = np.array([[q[1], q[2], max(q[4], q[5]) / 2] for q in L if q[0] != "TABLE_table"]); cam = np.array([f["pos"] for f in ct.load("camera.json")["frames"]])[880:1230]; S = Soup(); r = R
    tb = [q for q in tb if np.hypot(q[1] - 51.5, q[2] + 1.2) > .5]; dist = [np.linalg.norm(cam - np.array([q[1], q[2], T0]), axis=1).min() for q in tb]; order = np.argsort(dist)[:12]; used = np.zeros((0, 2)); k = 0; spots = []
    for rank in range(2):
        for i in order:
            q = tb[i]; hx, hy = q[4] / 2 * .80, q[5] / 2 * .80; best = None
            for _ in range(500):
                x, y = q[1] + r.uniform(-hx, hx), q[2] + r.uniform(-hy, hy)
                if q[4] < .95 and np.hypot(x - q[1], y - q[2]) > q[4] / 2 * .78: continue
                c = (np.hypot(ob[:, 0] - x, ob[:, 1] - y) - ob[:, 2] * .86).min(); u = np.hypot(used[:, 0] - x, used[:, 1] - y).min() if len(used) else 9; d = np.linalg.norm(cam - np.array([x, y, T0]), axis=1).min(); s = min(c, .10) * 6 + min(u, .30) * 2 - abs(d - .75) * .6 - 9 * (d < .42)
                if best is None or s > best[0]: best = (s, x, y, d, c)
            spots.append(best[1:]); used = np.r_[used, [best[1:3]]]
    for (name, fn, cell, size), (x, y, d, c) in zip(SET, sorted(spots, key=lambda s: -(min(s[3], .11) * 8 - abs(s[2] - .75)))[:len(SET)]):
        near = cam[np.linalg.norm(cam - np.array([x, y, T0]), axis=1).argmin()]; a = math.atan2(near[1] - y, near[0] - x) + math.pi / 2 + r.normal(0, .35)
        if cell is not None: pr.sheet(S, cell, x, y, T0 - .0006, .20, .27, r, .25, rot=a)
        fn(S, x + (.03 if cell else 0), y, T0 + (.002 if cell else 0), a, r); pr.reg(name, (x, y, T0 + .02), size, "on a food court table"); print("find", name, round(x, 2), round(y, 2), "camera", round(d, 2), "free", round(c, 2))
    # on the floor beside the path: a mitten, a dropped tray liner, napkins in a drift
    for x, y, n in ((46.6, .2, 6), (49.8, 2.0, 7), (52.6, .9, 6), (54.6, -.7, 7), (50.2, -2.6, 5)):
        for _ in range(n): px, py = x + r.normal(0, .35), y + r.normal(0, .28); w = r.choice([.12, .16, .20]); floor_paper(S, px, py, r)
        pr.reg("napkins and coupons in a drift", (x, y, 4.82), .8, "food court floor")
    o = S.obj("DECAY_finds_FOOD", Z["FOOD"], True); pl.sway(o, Flutter=.004, Bend=0, Z0=0, Height=1, Speed=2.0, Calm=0); print("finds", S.tris(), len(S.mats)); json.dump(pr.REG, open(ct.ROOT + "/seats/DECAY/out/details.json", "w"), indent=0)
