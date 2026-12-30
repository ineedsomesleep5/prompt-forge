"""Things that stand in shops. Local frame of a store: x right, y into the store, z up, as seen from the mall."""
from lib import *
class SG(Geo):
    def __init__(s): super().__init__(); s.mats = []
    def k(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def box(s, c, sz, m, b=.003, M=None, rot=None): add_box(s, c, sz, s.k(m), b, M, rot)
    def rod(s, a, b, r, m, M=None, sides=8): sweep(s, [a, b], r, s.k(m), sides, True, M=M)
    def tube(s, P, r, m, M=None, sides=6): sweep(s, P, r, s.k(m), sides, True, M=M)
    def lathe(s, prof, m, M=None, sides=14): lathe(s, prof, s.k(m), sides, M)
    def quad(s, w, h, M, m, uv=None): quad(s, w, h, M, s.k(m), uv)
    def sheet(s, w, h, M, m, uv, rnd, back=None, **k): sheet(s, w, h, M, s.k(m), uv, rnd, back=s.k(back or PAPERBACK()), **k)
    def put(s, name, coll, M=None): return s.obj(name, coll, s.mats, M)
def frame(key):
    n, s, x0, x1 = store(key); return T(((x0 + x1) / 2, s * 6.2, 0)) @ R(0, 0, 0 if s > 0 else 180), x1 - x0
UPR = R(90, 0, 0)                         # turns a sheet (facing +z) upright, facing -y (the viewer)
# materials
PAPERBACK = lambda: mat("paperback", LIN("c9bfa4"), .8, dust=.3)
POSTERS = lambda: mat("posters", img="posters", rough=.55, dust=.25, var=.08); COVERS = lambda: mat("covers", img="covers", rough=.28, dust=.55, var=.12); VHS = lambda: mat("vhs", img="vhs", rough=.3, dust=.5, var=.12); SMALL = lambda: mat("small", img="small", rough=.7, dust=.25, var=.10); SIGNS = lambda: mat("signs", img="signs", rough=.5, dust=.35, var=.12)
BLK = lambda: mat("blackplastic", LIN("1c1c1e"), .42, 0, .8); CLR = lambda: mat("jewel", LIN("4a4d50"), .15, 0, .6); LAM = lambda: mat("laminate_grey", LIN("8c8880"), .45, 0, .8); OAK = lambda: wood("oak", LIN("7d5833"), LIN("5d3e22")); CHR = lambda: mat("chrome", (.5, .49, .47), .3, 1, .5); WHT = lambda: mat("whitepaint", LIN("cfc8b6"), .5, 0, .7); CARD = lambda: mat("cardboard", LIN("8f6d48"), .85, 0, .6); STL = lambda: mat("steel_dark", (.18, .18, .18), .45, .8, .7); TAPE = lambda: mat("oldtape", LIN("a8864a"), .35, 0, .2); RED = lambda: mat("redplastic", LIN("8e2a28"), .4, 0, .6)
def wood(name, a, b):
    m = mat(name, a, .42, 0, .7, .15, 3.0, rgb2=b); nt = m.node_tree
    for n in nt.nodes:
        if n.type == "TEX_NOISE" and not m.get("grain"):
            mp = nt.nodes.new("ShaderNodeMapping"); src = n.inputs["Vector"].links[0].from_socket; nt.links.new(src, mp.inputs[0]); mp.inputs["Scale"].default_value = (.7, 9, 9); nt.links.new(mp.outputs[0], n.inputs["Vector"]); m["grain"] = 1; break
    return m
def carpet_mat(name, a, b, dust=.75): return mat(name, a, .95, 0, dust, .2, 1.3, rgb2=b, bump=.5, spec=.1)
def slatwall(g, w, h, M, m, z0=0.0, pitch=.1):
    """strips with dark grooves, viewer side -y"""
    g.box((0, .025, z0 + h / 2), (w, .01, h), BLK(), .001, M)
    for i in range(int(h / pitch)): g.box((0, .008, z0 + (i + .5) * pitch), (w, .022, pitch - .012), m, .004, M)
def cards(g, x0, x1, y, z, M, r, n, size=(.142, .125, .0104), atlas="covers", m=None, keys=None, lean=(14, 30), body=None):
    """a bin row of cases leaning back, in clumps with gaps; some fallen flat"""
    ks = keys or list(UV[atlas]); x = x0 + size[0] / 2
    while x < x1 - size[0] / 2:
        cnt = max(0, int(r.gauss(n, n * .7))); yy = y; a = r.uniform(*lean)
        for i in range(cnt):
            cased(g, *size, M @ T((x + r.uniform(-.004, .004), yy, z + size[1] / 2 * math.cos(math.radians(a)))) @ R(0, 0, r.uniform(-2, 2)) @ R(90 - a, 0, 0), g.k(m), g.k(body or CLR()), uvr(atlas, r.choice(ks))); yy += size[2] / math.cos(math.radians(a)) + r.choice((0, .0005, .002, .012)); a += r.uniform(-.6, .8)
        x += size[0] + .012
def divider(g, x, y, z, M, key, r, w=.15, h=.20):
    P = M @ T((x, y, z + h / 2)) @ R(0, 0, r.uniform(-4, 4)) @ R(90 - r.uniform(4, 22), 0, 0); g.box((0, 0, 0), (w, h, .002), WHT(), .0005, P); quad(g, w * .96, w * .48, P @ T((0, h / 2 - w * .25, .0014)), g.k(SMALL()), uvr("small", key))
def gondola(g, M, w, r, genres, fill=5, tiers=2, body=None, top=.95):
    """record-shop browser: plinth, sloped body, two or three rows of bins with dividers and too few discs"""
    b = body or mat("gondola", LIN("3a3640"), .5, 0, .8, rgb2=LIN("4a4048")); e = STL(); d = .34 * tiers; g.box((0, d / 2, .05), (w - .08, d - .08, .1), BLK(), .003, M); g.box((0, d / 2, .36), (w, d, .5), b, .006, M)
    for sx in (-1, 1): g.box((sx * (w / 2 - .012), d / 2 + .02, .72), (.024, d + .04, .44), b, .005, M)
    for t in range(tiers):
        y0, z = .02 + t * .34, .62 + t * .10; g.box((0, y0 + .15, z), (w - .05, .31, .014), e, .002, M); g.box((0, y0, z + .05), (w - .05, .012, .11), b, .003, M); g.box((0, y0 + .315, z + .09), (w - .05, .012, .20), e, .003, M)
        n = int((w - .06) / .155)
        for i in range(n + 1): g.box((-w / 2 + .03 + i * (w - .06) / n, y0 + .16, z + .04), (.004, .30, .075), CLR(), .001, M)
        cards(g, -w / 2 + .035, w / 2 - .03, y0 + .03, z + .012, M, r, fill, m=COVERS())
        for i in range(n):
            if r.random() < .45: divider(g, -w / 2 + .03 + (i + .5) * (w - .06) / n, y0 + r.uniform(.12, .27), z + .01, M, r.choice(genres), r)
def poster(g, M, key, r, w=.58, curl=.05, **k):
    """poster on a wall plane: M at its centre, facing local -y. Tape in the corners that still hold"""
    P = M @ R(0, r.uniform(-1.5, 1.5), 0) @ UPR; cs = [c for c in ((0, 0), (1, 0), (0, 1), (1, 1)) if r.random() < (.6 if c[1] == 0 else .3)]; g.sheet(w, w * 1.5, P, POSTERS(), uvr("posters", key), r, curl=curl, corners=cs, nx=9, ny=13, **k)
    for c in ((0, 0), (1, 0), (0, 1), (1, 1)):
        if c not in cs: quad(g, .07, .022, P @ T(((c[0] - .5) * w * .96, (c[1] - .5) * w * 1.47, .012)) @ R(0, 0, r.uniform(30, 60) * (1 if c[0] == c[1] else -1)), g.k(TAPE()))
def tag(g, M, key, w=.11): quad(g, w, w / 2, M, g.k(SMALL()), uvr("small", key))
def register(g, M):
    """1980s electronic cash register, front to the clerk (+y)"""
    b = mat("abs_beige", LIN("a89a7c"), .45, 0, .85); g.box((0, 0, .06), (.42, .44, .12), BLK(), .006, M); g.box((0, .225, .06), (.40, .012, .09), STL(), .003, M); g.box((0, 0, .17), (.40, .42, .10), b, .012, M); g.box((0, .06, .25), (.38, .26, .02), b, .006, M, R(14, 0, 0)); g.box((0, -.13, .30), (.38, .12, .17), b, .012, M); g.box((-.05, -.195, .32), (.20, .012, .06), BLK(), .003, M)
    for i in range(9):
        for j in range(5): g.box((-.15 + i * .037, -.01 + j * .037, .268 + j * -.009), (.028, .028, .016), [WHT(), RED(), LAM()][0 if i < 5 else (i + j) % 3], .004, M)
    g.lathe([(.0001, 0), (.028, 0), (.028, .057), (.0001, .057)], WHT(), M @ T((.12, -.13, .40)) @ R(0, 90, 0) @ T((0, 0, -.03)))
def ribbon(g, P, w, M, m, uvk=None, up=(0, 0, 1)):
    """paper or tape strip along P (n,3), width across"""
    P = np.asarray(P, float); Tn = np.gradient(P, axis=0); S = np.cross(Tn, np.array(up)); S /= np.linalg.norm(S, axis=1)[:, None] + 1e-9; V = np.vstack([P - S * w / 2, P + S * w / 2]); n = len(P); i = np.arange(n - 1); F = np.stack([i, i + 1, i + 1 + n, i + n], 1); uv = None
    if uvk: u = uvk; t = np.linspace(0, 6, n) % 1; tu = np.vstack([np.c_[np.full(n, u[0]), u[1] + (u[3] - u[1]) * t], np.c_[np.full(n, u[2]), u[1] + (u[3] - u[1]) * t]]); uv = tu[F].reshape(-1, 2)
    g.add(V, F, g.k(m), uv=uv, smooth=True, M=M)
def headphones(g, M):
    t = np.linspace(0, np.pi, 14); g.tube(np.stack([.085 * np.cos(t), 0 * t, .11 * np.sin(t)], 1), .007, BLK(), M)
    for sx in (-1, 1): g.lathe([(.0001, -.02), (.034, -.02), (.038, -.008), (.038, .008), (.03, .02), (.0001, .022)], mat("foam", LIN("2b2622"), .95, 0, .6), M @ T((sx * .078, 0, -.015)) @ R(0, sx * 82, 0))
def coil(g, a, b, M, m, turns=26, R0=.007, drop=.12):
    n = turns * 7; u = np.linspace(0, 1, n); a, b = np.array(a, float), np.array(b, float); P = a + (b - a) * u[:, None]; P[:, 2] -= 4 * drop * u * (1 - u); P = P + np.stack([R0 * np.cos(u * turns * 6.283), R0 * np.sin(u * turns * 6.283), 0 * u], 1); g.tube(P, .0018, m, M, 4)
def carton(g, M, w=.4, d=.3, h=.28, open_=True, r=random):
    c = CARD();
    for x, y, sx, sy in ((0, -d/2, w, .005), (0, d/2, w, .005), (-w/2, 0, .005, d), (w/2, 0, .005, d)): g.box((x, y, h / 2), (sx, sy, h), c, .001, M)
    g.box((0, 0, .004), (w, d, .005), c, .001, M)
    if open_:
        for a, x, y, sx, sy in ((r.uniform(20, 120), 0, -d/2, w, d/2), (r.uniform(20, 120), 0, d/2, w, d/2)): s = -1 if y < 0 else 1; g.box((0, s * sy / 2, 0), (sx * .98, sy, .004), c, .001, M @ T((x, y, h)) @ R(s * (90 - a), 0, 0))
    else: g.box((0, 0, h), (w, d, .005), c, .001, M); g.box((0, 0, h + .003), (.05, d, .001), TAPE(), .0003, M)
def stool(g, M, seat, h=.72):
    g.lathe([(.0001, h), (.15, h), (.17, h - .015), (.175, h - .04), (.165, h - .06), (.0001, h - .06)], seat, M, 20); g.lathe([(.176, h - .055), (.18, h - .06), (.176, h - .07)], CHR(), M, 20); g.lathe([(.025, h - .06), (.025, .04)], CHR(), M, 10); g.lathe([(.0001, .05), (.06, .045), (.19, .012), (.2, 0)], CHR(), M, 20); g.tube(neon.to3(neon.circle(0, 0, .15, None, 0)) + (0, 0, .28), .009, CHR(), M)
def litter(g, M, x, y, r, n=30, spread=(1.5, 1.0), kinds=("paper", "receipt", "cd", "tag")):
    for _ in range(n):
        K = M @ T((x + r.uniform(-1, 1) * spread[0], y + r.uniform(-1, 1) * spread[1], .004 + r.random() * .004)) @ R(0, 0, r.uniform(0, 360)); q = r.choice(kinds)
        if q == "paper": g.sheet(.21, .28, K, PAPERBACK(), (0, 0, 1, 1), r, curl=.03, wave=.004, nx=5, ny=6)
        elif q == "receipt": P = np.stack([np.linspace(0, r.uniform(.1, .35), 14), .01 * np.sin(np.linspace(0, 5, 14)), .004 + .012 * np.abs(np.sin(np.linspace(0, r.uniform(3, 9), 14)))], 1); ribbon(g, P, .057, K, SMALL(), uvr("small", "receipt"))
        elif q == "cd": cased(g, .142, .125, .0104, K @ R(r.uniform(0, 5), 0, 0) @ T((0, 0, .006)), g.k(COVERS()), g.k(CLR()), uvr("covers", r.choice(list(UV["covers"]))))
        elif q == "vhs": cased(g, .105, .19, .027, K @ T((0, 0, .014)), g.k(VHS()), g.k(BLK()), uvr("vhs", r.choice(list(UV["vhs"]))))
        elif q == "tag": tag(g, K @ R(r.uniform(-8, 8), 0, 0) @ T((0, 0, .003)), r.choice([k for k in UV["small"] if k.startswith("p_")]), .10)
        elif q == "token": g.lathe([(.0001, 0), (.0125, 0), (.0125, .0018), (.0001, .0018)], mat("token", LIN("8a6a34"), .35, 1, .35), K, 10)
def shopglass(coll, key, spans, s, z0=.42, z1=2.88, y=6.12, dirt=.22, mull=None, ior=1.62):
    """window panes with thin aluminium mullions, a sill and gasket lines. spans = [(x0, x1, z0, z1)]"""
    g = SG(); a = mull or mat("alu_frame", (.36, .35, .33), .38, 1, .6); m = glass("glass", dirt, ior=ior)
    for x0, x1, a0, a1 in spans:
        g.quad(x1 - x0, a1 - a0, plane(((x0 + x1) / 2, s * y, (a0 + a1) / 2), (s, 0, 0), (0, 0, 1)), m)
        for x in (x0, x1): g.box((x, s * y, (a0 + a1) / 2), (.045, .07, a1 - a0), a, .004)
        for z in (a0, a1): g.box(((x0 + x1) / 2, s * y, z), (x1 - x0, .07, .05), a, .004)
    return g.put(f"SHOPS_{key}_glass", coll)
def door_leaf(coll, name, hinge, width, ang, s, r, keys=False, dirt=.2, stickers=()):
    """aluminium shop door with glass, push bar, lock. hinge = (x, y); ang 0 = closed, leaf runs along +x (width < 0: -x)"""
    g = SG(); a = mat("alu_frame", (.36, .35, .33), .38, 1, .6); w = abs(width); M = T((hinge[0], hinge[1], 0)) @ R(0, 0, ang) @ R(0, 0, 0 if width > 0 else 180); h = 2.16
    for x, zz, sx, sz in ((.05, h / 2, .10, h), (w - .05, h / 2, .10, h), (w / 2, .13, w, .24), (w / 2, h - .06, w, .12)): g.box((x, 0, zz), (sx, .045, sz), a, .004, M)
    g.quad(w - .2, h - .36, M @ T((w / 2, 0, .25 + (h - .36) / 2)) @ UPR, glass("glass_door", dirt))
    for sy in (-1, 1):
        g.rod((.12, sy * .06, 1.02), (w - .06, sy * .06, 1.02), .013, a, M)
        for x in (.12, w - .06): g.rod((x, 0, 1.02), (x, sy * .06, 1.02), .009, a, M)
        g.lathe([(.0001, .012), (.016, .012), (.019, .004), (.019, 0)], mat("brass", LIN("8a6a34"), .34, 1, .5, .25), M @ T((w - .05, sy * .022, .92)) @ R(-sy * 90 if sy > 0 else 90, 0, 0))
        if keys:                                # a bunch of keys still in the lock
            K = M @ T((w - .05, sy * .036, .92)); st = CHR(); g.box((0, sy * .012, 0), (.003, .03, .022), st, .001, K); g.tube(neon.to3(neon.circle(0, 0, .016, None, 0, 90)) @ np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]) + (0, sy * .03, -.022), .0012, st, K, 4)
            for q in range(5): K2 = K @ T((0, sy * (.03 + .002 * q), -.038)) @ R(0, (q - 2) * 14, 0); g.lathe([(.0001, 0), (.011, 0), (.011, .002), (.0001, .002)], st if q % 2 else mat("brass", LIN("8a6a34"), .34, 1, .5, .25), K2 @ T((0, 0, -.004)) @ R(90, 0, 0), 10); g.box((0, 0, -.032), (.006, .002, .04), st, .0006, K2)
            break
    for key, x, z, sw, tilt in stickers: tag(g, M @ T((x, -.006, z)) @ R(0, tilt, 0) @ UPR, key, sw)
    return g.put(name, coll)
def track(coll, key, y, xs, s, z=2.86, power=1.0, aim=12, ev=None, dead=()):
    """ceiling track with can heads; each lamp disc is tagged as a halogen"""
    import lampmat; g = SG(); g.box(((min(xs) + max(xs)) / 2, s * y, z + .02), (max(xs) - min(xs) + .8, .035, .03), WHT(), .003); r = random.Random(key)
    for i, x in enumerate(xs):
        M = T((x, s * y, z - .05)) @ R(0, 0, r.uniform(-40, 40)) @ R(-s * r.uniform(aim, aim + 16), 0, 0); g.lathe([(.0001, .06), (.03, .055), (.045, .03), (.05, -.07), (.046, -.07), (.04, .02), (.0001, .03)], BLK(), M, 16); g.rod((x, s * y, z - .02), (x, s * y, z + .02), .008, BLK())
        q = Geo(); lathe(q, [(.0001, -.004), (.02, -.002), (.038, .006)], 0, 14); o = q.obj(f"SHOPS_{key}_track_{i}", coll, [lampmat.bulb(5.0)], M @ T((0, 0, -.03))); ct.tag_lamp(o, ev or key, "halogen", power); o["ct_rgb"] = (1, .80, .56)
        if i in dead: o["ct_fate"] = "dead"
    g.put(f"SHOPS_{key}_track_body", coll)
def wallneon(coll, name, txt, h, S, x, y, z, colour, ev, dead=(), r=.007, power=.8, gap=.26):
    """neon word on an inner wall, seen from the mall: one unit per letter on a dark board"""
    M = S @ plane((x, y, z), (1, 0, 0), (0, 0, 1)); L = neon.text(txt, h, y=-h / 2, center=True, gap=gap); W = max(p[:, 0].max() for _, st in L for p in st) * 2; g = SG(); g.box((0, 0, -.012), (W + .16, h + .16, .02), CLR(), .004, M); g.put(name + "_board", coll)
    for i, (ch, st) in enumerate(L):
        o = neon.sign(f"{name}_{i}{ch}", [st], colour, ev, coll, M, r=r, lift=.035, dead=i in dead, power=power, seed=i, step=.02)
        if i not in dead: o["ct_fate"] = "ok"
def desklamp(coll, name, M, ev, power=.7, shade=None):
    """gooseneck counter lamp left on"""
    import lampmat; g = SG(); s = shade or mat("lamp_green", LIN("2f5a44"), .35, 0, .7); g.lathe([(.0001, .02), (.07, .018), (.08, .006), (.08, 0)], BLK(), M, 20); P = neon.smooth(np.array([(0, 0, .02), (0, .01, .18), (0, .0, .32), (0, -.06, .40), (0, -.13, .39)]), .02); g.tube(P, .006, CHR(), M, 8); K = M @ T((0, -.15, .38)) @ R(18, 0, 0)
    g.lathe([(.018, .05), (.022, .03), (.075, -.05), (.077, -.05), (.026, .036), (.018, .056)], s, K, 20); g.put(name, coll); q = Geo(); lathe(q, [(.028 * math.sin(u), -.028 - .028 * math.cos(u)) for u in np.linspace(.02, 3.0, 9)], 0, 12); o = q.obj(name + "_bulb", coll, [lampmat.bulb(9.0)], K); ct.tag_lamp(o, ev, "bulb", power); o["ct_rgb"] = (1, .70, .38)
def linear(ad):
    """straight lines between all keys, so nothing overshoots"""
    for la in ad.action.layers:
        for st in la.strips:
            b = st.channelbag(ad.action_slot)
            for fc in (b.fcurves if b else ()):
                for k in fc.keyframe_points: k.interpolation = "LINEAR"
def flutter(coll, name, top, length, width, m, ev, hz=2.3, amp=.055, seed=1, yaw=0):
    """a loose ribbon hanging from 'top': travelling wave from two shape keys, stronger toward the free end, breathing with the ventilation"""
    n = 34; v = np.linspace(0, 1, n); r = random.Random(seed); M = T(top) @ R(0, 0, yaw); X = np.array([-.5, 0, .5]) * width; tw = .9 * np.sin(v * 3.1 + seed)
    def shape(ph, k): y = .05 * v ** 1.6 + k * amp * v ** 1.2 * np.sin(v * 9.5 - ph); x = .03 * np.sin(v * 4 + seed) + k * .35 * amp * v * np.sin(v * 7 - ph + 1); return np.stack([np.stack([x + u * np.cos(tw), y + u * np.sin(tw), -v * length * (1 - .05 * v)], 1) for u in X], 1).reshape(-1, 3)
    i = (np.arange(n - 1)[:, None] * 3 + np.arange(2)).ravel(); g = SG(); g.add(shape(0, 0), np.stack([i, i + 3, i + 4, i + 1], 1), g.k(m), smooth=True); o = g.put(name, coll, M); B = shape(0, 0); o.shape_key_add(name="Basis")
    for q, ph in (("s", 0), ("c", -math.pi / 2)): k = o.shape_key_add(name=q); k.slider_min = -2; k.slider_max = 2; k.data.foreach_set("co", shape(ph, 1).ravel())
    e = ct.events(id=ev)[0]; f0, f1 = e["frame"] + 20, e.get("end") or ct.F_END; K = o.data.shape_keys.key_blocks
    for f in [ct.F_START] + list(range(f0, min(f1 + 60, ct.F_END), 2)) + [ct.F_END]:
        t = (f - f0) / ct.FPS; en = 0 if f < f0 else min(1, t / 1.4) * (.62 + .38 * math.sin(t * 1.7 + seed) * math.sin(t * .63)) * (1 if f < f1 else max(0, 1 - (f - f1) / 60)); a = 2 * math.pi * hz * t + .5 * math.sin(t * 1.1)
        K["s"].value = en * math.cos(a); K["c"].value = en * math.sin(a); [K[q].keyframe_insert("value", frame=f) for q in "sc"]
    linear(o.data.shape_keys.animation_data); return o
