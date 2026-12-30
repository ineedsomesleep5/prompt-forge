"""Fascia signs (z 3.0..3.9 at |y| 6) and blade signs (|y| 5) of the hero stores."""
from lib import *
A = neon.arc
def face(s, x, z, off=.0):
    """sign plane on the storefront: s = side, x = centre, off = distance in front of the wall"""
    return plane((x, s * (6.0 - off), z), (s, 0, 0), (0, 0, 1))
def panel(coll, name, s, x0, x1, z0, z1, m, trim, depth=.05, seams=3):
    """fascia board in separate panels with gaps, aluminium channel round it, screws"""
    g = Geo(); r = random.Random(name); w = (x1 - x0) / seams
    for i in range(seams): add_box(g, (x0 + (i + .5) * w, s * (6 - depth / 2 - .002 + r.uniform(-.002, .002)), (z0 + z1) / 2), (w - .005, depth, z1 - z0 - .01), 0, .003, rot=R(0, r.uniform(-.12, .12), 0))
    for z in (z0, z1): add_box(g, ((x0 + x1) / 2, s * (6 - depth / 2 - .006), z), (x1 - x0 + .03, depth + .02, .022), 1, .003)
    for x in (x0, x1): add_box(g, (x, s * (6 - depth / 2 - .006), (z0 + z1) / 2), (.022, depth + .02, z1 - z0), 1, .003)
    for i in range(seams):
        for u in (.04, .96):
            for v in (.08, .92): lathe(g, [(.007, 0), (.006, .002), (.0001, .003)], 1, 6, face(s, x0 + (i + u) * w, z0 + v * (z1 - z0), depth + .003))
    return g.obj(name, coll, [m, trim])
def stroke_word(coll, s, x, z, word, h, colour, ev, off, base, pan=None, dead=(), r=.0075, fate=None, gap=.26, flutter=(), skip=(), depth=.085):
    """single-stroke neon word, each letter one glass unit; pan = (return material, inner material) puts it into open cans"""
    L = neon.text(word, h, y=-h / 2, center=True, gap=gap); W = GL[word]["width"] if word in GL else None; g = Geo(); k = 0
    x0 = min(p[:, 0].min() for _, st in L for p in st)
    for i, (ch, st) in enumerate(L):
        if pan and i not in skip: letter(g, GL[word]["letters"][i], h, depth, face(s, x, z, off) @ T((-W * h / 2, -h / 2, .004)), "pan", 0, 0, 1, trim=2)
        if i in skip: continue
        o = neon.sign(f"SHOPS_{base}_{i}{ch}", [st], colour, ev, coll, face(s, x, z, off), r=r, lift=.05 if pan else .045, dead=(i in dead), power=.5, seed=i, posts=not pan)
        if i in flutter: o["ct_fate"] = "flutter"
    if pan: g.obj(f"SHOPS_{base}_cans", coll, [pan[0], pan[1], pan[2]])
ALU = lambda: mat("alu", (.46, .45, .43), .36, 1, .4, .12)
def blade(coll, key, s, x, z, runs, w, h, shape="round", bg=None, tilt=0):
    """a small double-faced sign on two arms sticking out of the storefront. runs = [(colour, [runs], event)]"""
    y = s * 5.0; m = bg or mat("blade_black", LIN("191a1f"), .35, 0, .7); g = Geo(); d = .07; B = T((x, y, z)) @ R(0, tilt, 0)
    if shape == "round":
        P = np.array([(math.cos(t) * w / 2, math.sin(t) * h / 2) for t in np.linspace(0, 2 * np.pi, 48, endpoint=False)])
    else:
        q = .07; P = np.vstack([neon.arc(sx * (w / 2 - q), sy * (h / 2 - q), q, None, a, a + 90, 5) for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))])
    n = len(P); i = np.arange(n); j = (i + 1) % n; X = lambda o: np.c_[np.full(n, o), P[:, 0], P[:, 1]]
    g.add(np.vstack([X(-d / 2), X(d / 2)]), np.stack([i, j, j + n, i + n], 1), 1, smooth=True, M=B); g.add(X(d / 2), i[None], 0, M=B); g.add(X(-d / 2), i[None, ::-1], 0, M=B)
    for o in (-d / 2, d / 2): sweep(g, np.vstack([X(o), X(o)[:2]]), .008, 1, 6, False, M=B)
    top = h / 2 + .10
    for yy in (-w * .28, w * .28): rod(g, (0, yy, h * .36), (0, yy, top), .009, 1, 8) if False else sweep(g, np.array([(0, yy, h * .3), (0, yy, top)]), .009, 1, 8, M=B)
    sweep(g, np.array([(x, s * 4.62, z + top), (x, s * 5.97, z + top)]), .016, 1, 10); lathe(g, [(.05, 0), (.05, .01), (.02, .014), (.02, .03)], 1, 12, plane((x, s * 5.995, z + top), (s, 0, 0), (0, 0, 1)))
    g.obj(f"SHOPS_{key}_blade_body", coll, [m, ALU()])
    neon.cable(f"SHOPS_{key}_blade_cable", sag((x, s * 5.97, z + top + .06), (x, s * (5.0 + w * .28), z + h * .36), .07), coll, .005)
    for k, (dirn, nm) in enumerate(((1, "E"), (-1, "W"))):
        M = B @ T((dirn * d / 2, 0, 0)) @ plane((0, 0, 0), (0, dirn, 0), (0, 0, 1))
        for q, (col, rs, ev, *dd) in enumerate(runs):
            o = neon.sign(f"SHOPS_{key}_blade_{nm}{q}", rs, col, ev, coll, M, r=.0095, lift=.035, dead=bool(dd and dd[0] == nm), power=.9, black=.018);
            if nm == "W" or q: o["ct_lamp"] = 0 if (nm == "W" and q) else 1

# hand-bent script "Lagoon" in one sweep per word half, x-height .48 of the cap height
def lagoon(h):
    Q = {"L": [(.34, .74), (.36, .92), (.50, 1.0), (.58, .86), (.48, .56), (.36, .24), (.20, .04), (.05, .02), (.02, .12), (.14, .17), (.34, .08), (.54, .0), (.70, .05), (.78, .16)],
         "a": [(.40, .40), (.26, .49), (.09, .38), (.05, .15), (.17, .0), (.32, .12), (.41, .42), (.39, .13), (.47, .0), (.60, .10)],
         "g": [(.40, .40), (.26, .49), (.09, .38), (.05, .17), (.17, .03), (.32, .15), (.41, .43), (.37, .0), (.29, -.34), (.14, -.42), (.07, -.28), (.24, -.10), (.48, .06), (.60, .14)],
         "o": [(.28, .49), (.10, .40), (.04, .18), (.16, .0), (.33, .06), (.40, .28), (.30, .48), (.34, .38), (.48, .35), (.60, .40)],
         "n": [(.03, .42), (.12, .47), (.13, .28), (.10, .0), (.14, .27), (.28, .47), (.39, .40), (.38, .14), (.46, .0), (.62, .12)]}
    out, x = [], 0; ad = dict(L=.72, a=.56, g=.56, o=.56, n=.6); units = [[]]
    for i, ch in enumerate("Lagoon"):
        if i in (1, 4): units.append([])
        units[-1] += [(x + a, b) for a, b in Q[ch]]; x += ad[ch]
    for u in units: P = np.array(u); P = np.c_[(P[:, 0] + P[:, 1] * .30) * h, P[:, 1] * h]; out.append(neon.smooth(P, .01))
    return out, x * h
def planet(R0, tilt=22):
    t = math.radians(tilt); E = lambda a0, a1, k: (lambda q: np.c_[q[:, 0] * math.cos(t) - q[:, 1] * math.sin(t), q[:, 0] * math.sin(t) + q[:, 1] * math.cos(t)])(A(0, 0, R0 * 1.75 * k, R0 * .46 * k, a0, a1, 44))
    return [neon.circle(0, 0, R0)], [E(152, 388, 1.0)], [E(150, 390, .86)]
def note(k):
    """an eighth note, k = height"""
    return [np.vstack([neon.fillet([(.20 * k, -.36 * k), (.20 * k, .5 * k), (.34 * k, .30 * k), (.50 * k, .16 * k), (.46 * k, -.04 * k)], .05 * k)]), A(.04 * k, -.38 * k, .16 * k, .115 * k, 8, 345)]

def record(coll):
    n, s, x0, x1 = store("RECORD"); bg = mat("fascia_navy", LIN("20233a"), .42, 0, .5, .3, 3); panel(coll, "SHOPS_RECORD_fascia", s, x0 + .1, x1 - .1, 3.03, 3.87, bg, ALU())
    pan = (mat("can_black", LIN("17171b"), .4, 0, .8), mat("can_white", LIN("d9d2c0"), .55, 0, .5), mat("trim_steel", (.42, .41, .39), .3, 1, .5))
    zc, X = 3.45, 12.1
    disc = X + 2.42; M = face(s, disc, zc, .056)            # big record with an orbit round it (viewer's left)
    neon.sign("SHOPS_RECORD_disc_a", [neon.circle(0, 0, .335), neon.circle(0, 0, .275)], "magenta", "RECORD_SIGN_01", coll, M, lift=.045)
    neon.sign("SHOPS_RECORD_disc_b", [neon.circle(0, 0, .215), neon.circle(0, 0, .075)], "magenta", "RECORD_SIGN_01", coll, M, lift=.045)["ct_lamp"] = 0
    t = np.radians(18); q = A(0, 0, .56, .125, -205, 28, 40); q = np.c_[q[:, 0] * np.cos(t) - q[:, 1] * np.sin(t), q[:, 0] * np.sin(t) + q[:, 1] * np.cos(t)]; neon.sign("SHOPS_RECORD_orbit", [q], "cyan", "RECORD_SIGN_03", coll, M, lift=.075)
    stroke_word(coll, s, X + .55, zc, "GROOVE", .42, "magenta", "RECORD_SIGN_02", .056, "RECORD_groove", pan, dead=(4,))
    stroke_word(coll, s, X - 1.98, zc, "ORBIT", .42, "cyan", "RECORD_SIGN_03", .056, "RECORD_orbitw", pan, flutter=(2,))
    neon.transformer("SHOPS_RECORD_transf", coll, T((X + .4, s * 5.93, 3.895)), leads=[(X + 1.2, s * 5.95, 3.62), (X - 1.0, s * 5.95, 3.62)])
    blade(coll, "RECORD", s, 14.95, 2.72, [("magenta", [neon.circle(0, 0, .335)], "RECORD_BLADE"), ("magenta", [neon.circle(0, 0, .24)], "RECORD_BLADE"), ("cyan", [note(.30)], "RECORD_BLADE")], .82, .82, tilt=1.2)
def tv(coll):
    n, s, x0, x1 = store("TV"); X = 15.5; zc = 3.45; bg = mat("fascia_teal", LIN("1d4a52"), .4, 0, .5, .3, 3, rgb2=LIN("2b5f63")); panel(coll, "SHOPS_TV_fascia", s, x0 + .1, x1 - .1, 3.03, 3.87, bg, ALU(), .075, seams=4)
    fc = plastic("acry_blue", LIN("2f76b8"), 1.5); sd = mat("can_white2", LIN("cfc9b8"), .5, 0, .7); g = Geo(); h = .46; W = GL["VIDEO"]["width"]; M = face(s, X - 1.45, zc, .081) @ T((-W * h / 2, -h / 2, 0)); inn = mat("can_white", LIN("d9d2c0"), .55, 0, .5); st = mat("trim_steel", (.42, .41, .39), .3, 1, .5)
    for i, L in enumerate(GL["VIDEO"]["letters"]):
        if i == 3: continue
        q = Geo(); letter(q, L, h, .10, M, "face", 0, 1, 2, trim=3); o = q.obj(f"SHOPS_TV_video_{i}", coll, [fc, sd, inn, st]); ct.tag_lamp(o, "TV_SIGN_01" if i < 2 else "TV_SIGN_02", "sign", .8); o["ct_rgb"] = LIN("2f76b8")
    # the E fell: bare tubes still burn on the wall in the clean shape of the letter, the letter leans below
    E = GL["VIDEO"]["letters"][3]; gh = Geo(); cs = [np.array(c) * h for c in E["edge"]]; V, F = tess(cs); gh.add(V + (0, 0, .001), F, 0, M=M); gh.obj("SHOPS_TV_ghost_E", coll, [mat("ghost", LIN("3f7f80"), .35, 0, .05, .1)])
    ex0 = min(p[0] for c in E["edge"] for p in c) * h; o = neon.sign("SHOPS_TV_E_tubes", [[np.array([(ex0 + .10, .03), (ex0 + .17, .43)]), np.array([(ex0 + .24, .42), (ex0 + .36, .42)]), np.array([(ex0 + .32, .235), (ex0 + .20, .235)]), np.array([(ex0 + .17, .05), (ex0 + .30, .05)])]], "white", "TV_SIGN_02", coll, M, r=.007, lift=.04, power=.4); o["ct_fate"] = "flutter"
    q = Geo(); cx = np.mean([p[0] for p in E["edge"][0]]) * h; letter(q, E, h, .10, T((12.28, 5.70, .262)) @ R(0, 0, 9) @ R(104, 0, 0) @ R(0, 0, -7) @ T((-cx, -h / 2, 0)), "face", 0, 1, 2, trim=3); o = q.obj("SHOPS_TV_fallen_E", coll, [fc, sd, inn, st]); o["lit"] = 0.0
    rs, w = lagoon(.52); M2 = face(s, X + 1.42, zc - .06, .081) @ T((-w / 2 - .06, -.15, 0))
    for i, u in enumerate(rs): neon.sign(f"SHOPS_TV_lagoon_{i}", [[u]], "turquoise", "TV_SIGN_03" if i else "TV_SIGN_02", coll, M2, r=.0085, lift=.045, seed=i)
    for i in range(3): neon.sign(f"SHOPS_TV_wave_{i}", [[neon.wave(-2.9 + i * .1, 2.95 - i * .16, -.335 - i * .032, .013, .34, i * 1.9)]], ["blue", "cyan", "blue"][i], f"TV_SIGN_0{i+1}", coll, face(s, X, zc, .081), r=.006, lift=.03)["ct_lamp"] = 0 if i == 1 else 1
    neon.transformer("SHOPS_TV_transf", coll, T((X + 2.2, s * 5.93, 3.895)), leads=[(X + 1.6, s * 5.95, 3.66)])
    wv = lambda y, ph: neon.wave(-.31, .31, y, .055, .30, ph); blade(coll, "TV", s, 18.62, 2.72, [("turquoise", [[wv(.13, 0)]], "TV_BLADE"), ("blue", [[wv(0, .0)]], "TV_BLADE"), ("turquoise", [[wv(-.13, 0)]], "TV_BLADE")], .84, .62, "box", mat("blade_navy", LIN("142433"), .35, 0, .7), tilt=-.8)
def plastic(name, rgb, k=1.2, img=None):
    m = mat(name, rgb, .32, 0, .35, .10, 2.2, emit=k, lit=True, img=img, spec=.5); return m
def fashion(coll):
    n, s, x0, x1 = store("FASHION"); X = 21.4; zc = 3.45; bg = mat("fascia_cream", LIN("cbbba2"), .55, 0, .4, .16, 2.5, rgb2=LIN("bfa98e")); panel(coll, "SHOPS_FASHION_fascia", s, x0 + .1, x1 - .1, 3.03, 3.87, bg, mat("brass", LIN("8a6a34"), .34, 1, .5, .25), seams=5)
    br = mat("brass_dark", LIN("6f5228"), .36, 1, .5, .35); sd = mat("brass_side", LIN("4a3718"), .45, 1, .5); h = .33; words = [("MARLOWE", 0), ("amp", 1), ("VINE", 2)]; gap = .24; ws = [GL[w]["width"] * h for w, _ in words]; tot = sum(ws) + gap * 2; x = -tot / 2; M = face(s, X, zc + .04, .056)
    halo = halo_mat()
    for (w, k) in words:
        for i, L in enumerate(GL[w]["letters"]):
            hang = (w == "VINE" and i == 2); q = Geo(); cx = np.mean([p[0] for p in L["edge"][0]]) * h; K = M @ T((x, -h / 2, .035))
            if hang: K = K @ T((cx, h, 0)) @ R(0, 0, -11) @ T((-cx, -h, 0)) @ T((0, -.03, 0))
            letter(q, L, h, .03, K, "solid", 0, 1, 1); q.obj(f"SHOPS_FASHION_{w}{i}", coll, [br, sd])
            b = Geo()
            for cs in groups(L["edge"]): V, F = tess([np.array(c) * h for c in cs]); b.add((V - (cx, h / 2, 0)) * (.97, .97, 1) + (cx, h / 2, -.004), F[:, ::-1], 0, M=K)
            o = b.obj(f"SHOPS_FASHION_halo_{w}{i}", coll, [halo]); ct.tag_lamp(o, f"FASHION_SIGN_0{k+1}", "sign", .5); o["ct_rgb"] = (1, .62, .32)
            if hang: o["ct_fate"] = "dead"
        x += ws[k] + gap
    vine = lambda a, b, ph: neon.smooth(np.c_[np.linspace(a, b, 34), -.275 + .035 * np.sin(np.linspace(a, b, 34) * 4.2 + ph) + .008 * np.sin(np.linspace(a, b, 34) * 13)], .012); r = random.Random(3)
    for i, (a, b) in enumerate(((-2.75, -.95), (-.85, .9), (1.0, 2.75))):
        neon.sign(f"SHOPS_FASHION_vine_{i}", [[vine(a, b, .4)]], "pink", f"FASHION_SIGN_0{i+1}", coll, M, r=.0065, lift=.03)
        lv = []
        for u in np.linspace(a + .22, b - .2, 5):
            y = -.275 + .035 * math.sin(u * 4.2 + .4); sg = r.choice((-1, 1)); q = [(u, y), (u + .035, y + sg * .045), (u + .095, y + sg * .055), (u + .07, y + sg * .015), (u + .01, y + sg * .004)]; lv.append([neon.smooth(np.array(q), .008)])
        neon.sign(f"SHOPS_FASHION_leaf_{i}", lv, "green" if i != 1 else "warmwhite", f"FASHION_SIGN_0{i+1}", coll, M, r=.005, lift=.026, posts=False)["ct_lamp"] = 0
    V_ = [neon.fillet([(-.21, .24), (0, -.27), (.21, .24)], .03)]; blade(coll, "FASHION", s, 24.02, 2.72, [("warmwhite", [V_], "FASHION_BLADE"), ("pink", [[neon.smooth(np.array([(-.30, -.10), (-.14, -.02), (.02, -.08), (.16, .0), (.31, -.06)]), .012)]], "FASHION_BLADE")], .74, .84, "round", mat("blade_cream", LIN("9c8a78"), .5, 0, .6), tilt=.5)
def halo_mat():
    return plastic("halo", (1.0, .74, .45), 3.0)
def arcade(coll):
    n, s, x0, x1 = store("ARCADE"); X = 25.5; zc = 3.45; bg = mat("fascia_space", LIN("141026"), .42, 0, .5, .4, 2.0, rgb2=LIN("1f1540")); panel(coll, "SHOPS_ARCADE_fascia", s, x0 + .1, x1 - .1, 3.03, 3.87, bg, ALU(), .075, seams=4)
    st = Geo(); r = random.Random(8)                      # painted stars, half of them flaked off
    for _ in range(90):
        u, v, q = r.uniform(-3.2, 3.2), r.uniform(-.36, .36), r.choice((.006, .008, .014)); a = r.random() * 3; P = [((q if j % 2 == 0 else q * .4) * math.cos(a + j * math.pi / 4), (q if j % 2 == 0 else q * .4) * math.sin(a + j * math.pi / 4)) for j in range(8)]; st.add([(p[0], p[1], 0) for p in P], [list(range(8))], 0, M=face(s, X + u, zc + v, .0795))
    st.obj("SHOPS_ARCADE_stars", coll, [mat("starpaint", LIN("d8d0a8"), .7, 0, .3)])
    a, b, c = planet(.235); M = face(s, X - 2.55, zc, .081); neon.sign("SHOPS_ARCADE_planet", [a], "green", "ARCADE_SIGN_01", coll, M); neon.sign("SHOPS_ARCADE_ring", [b], "orange", "ARCADE_SIGN_01", coll, M, lift=.07); neon.sign("SHOPS_ARCADE_ring2", [c], "violet", "ARCADE_SIGN_01", coll, M, lift=.07)["ct_lamp"] = 0
    h = .40; W = GL["COSMIC"]["width"] * h; M = face(s, X - .82, zc, .081) @ T((-W / 2, -h / 2, 0))
    for i, L in enumerate(GL["COSMIC"]["letters"]):
        k = [np.array(c + c[:1]) * h for c in L["inset"]]; runs = [[neon.resample(q, .01)[1:-2, :2]] for q in k]; o = neon.sign(f"SHOPS_ARCADE_cosmic_{i}{L['ch']}", runs, "violet", "ARCADE_SIGN_02", coll, M, r=.0065, lift=.04, seed=i, power=.5)
        if i == 3: o["ct_fate"] = "flutter"
        if i != 2: neon.sign(f"SHOPS_ARCADE_core_{i}{L['ch']}", [[np.array(q) * h] for q in L["tubes"][:3] if len(q) > 4], "green", "ARCADE_SIGN_02", coll, M, r=.005, lift=.03, seed=i, power=.3, posts=False)["ct_lamp"] = 0
    pan = (mat("can_black", LIN("17171b"), .4, 0, .8), mat("can_orange", LIN("c98a52"), .55, 0, .5), mat("trim_steel", (.42, .41, .39), .3, 1, .5)); stroke_word(coll, s, X + 1.72, zc, "QUARTER", .34, "orange", "ARCADE_SIGN_03", .081, "ARCADE_quarter", pan, dead=(4,), r=.007)
    neon.transformer("SHOPS_ARCADE_transf", coll, T((X - 1.2, s * 5.93, 3.895)), leads=[(X - 2.2, s * 5.95, 3.6), (X - .4, s * 5.95, 3.62)])
    a, b, c = planet(.20); blade(coll, "ARCADE", s, 28.62, 2.72, [("green", [a], "ARCADE_BLADE"), ("orange", [b], "ARCADE_BLADE")], .84, .84, "round", mat("blade_space", LIN("191230"), .4, 0, .7), tilt=-1)
