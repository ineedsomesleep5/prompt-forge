from props import *
from signs import plastic, halo_mat
def lightbox(coll, name, key, w, h, M, ev, power=.6, fate="ok", rgb=(1, .85, .6), k=1.0):
    """backlit sign box: aluminium can, printed plastic face, tubes behind it glow unevenly"""
    g = SG(); g.box((0, .10, 0), (w + .06, .20, h + .06), mat("alu", (.46, .45, .43), .36, 1, .4, .12), .008); g.put(name + "_can", coll, M); f = SG(); u = uvr("signs", key); m = mat("signface", img="signs", rough=.35, dust=.3, var=.10, emit=.95, lit=True)
    nx = 12; [quad(f, w / nx, h, T((-w / 2 + (i + .5) * w / nx, -.002, 0)) @ UPR, f.k(m), (u[0] + (u[2] - u[0]) * i / nx, u[1], u[0] + (u[2] - u[0]) * (i + 1) / nx, u[3])) for i in range(nx)]
    o = f.put(name, coll, M); ct.tag_lamp(o, ev, "sign", power * k); o["ct_rgb"] = rgb; o["ct_fate"] = fate
    if fate == "dead": o["lit"] = 0.0
    return o
def word3d(coll, name, W, h, M, mf, ms, depth=.05, skip=(), tilt={}, each=None):
    """a word of solid letters from the traced glyphs, centred. each(i, object) may tag them"""
    w = W["width"] * h; out = []
    for i, L in enumerate(W["letters"]):
        if i in skip: continue
        g = SG(); cx = np.mean([p[0] for p in L["edge"][0]]) * h; K = T((-w / 2 + cx, 0, h * .5)) @ R(0, tilt.get(i, 0), 0) @ T((-cx, 0, -h * .5)) @ UPR; letter(g, L, h, depth, K @ T((0, -h * .5, .0)), "solid", g.k(mf), g.k(ms), g.k(ms)); o = g.put(f"{name}_{i}", coll, M); out.append(o)
        if each: each(i, o)
    return out
def font_letters(coll, name, txt, fnt, size, M, mats_, gap=1.05, depth=.05, tilt=lambda i: 0, dy=lambda i: 0, skip=()):
    """separate letters set one by one, so that each has its own colour, tilt and height"""
    x = 0; P = []
    for ch in txt:
        if ch == " ": x += size * .35; P.append(None); continue
        V, F = text_mesh(ch, fnt, size, depth / 2); w = np.ptp(V[:, 0]); P.append((V - (V[:, 0].min(), 0, 0), F, x, w)); x += w * gap + size * .05
    g = SG()
    for i, p in enumerate(P):
        if p is None or i in skip: continue
        V, F, u, w = p; g.add(V - (w / 2, 0, 0), F, g.k(mats_[i % len(mats_)]), M=T((u + w / 2 - x / 2, 0, dy(i))) @ R(0, tilt(i), 0) @ UPR)
    return g.put(name, coll, M), [(None if p is None else p[2] + p[3] / 2 - x / 2) for p in P]
def clock(g, M, r, h, m, rim):
    """a stopped wall clock, viewer side -y"""
    K = M @ UPR; g.lathe([(r * .90, .012), (r * .94, .026), (r, .022), (r * 1.02, .0)], rim, K, 32); g.lathe([(.0001, .010), (r * .92, .010)], mat("clockface", LIN("d9d2be"), .5, 0, .45), K, 32)
    for i in range(12): a = math.radians(i * 30); g.box((r * .78 * math.sin(a), r * .78 * math.cos(a), .0115), (r * (.05 if i % 3 else .08), r * .17, .002), BLK(), .0004, K, None) if i % 6 == 0 else g.box((0, r * .78, .0115), (r * (.035 if i % 3 else .06), r * .15, .002), BLK(), .0004, K @ R(0, 0, -i * 30))
    for a, L_, w in ((-(h + m / 60) * 30, .50, .07), (-m * 6, .74, .045)): g.box((0, r * L_ * .42, .015), (r * w, r * L_, .003), BLK(), .0006, K @ R(0, 0, a))
    g.lathe([(.0001, .020), (r * .05, .019), (r * .05, .012)], rim, K, 10)
GOLD = lambda: mat("gold_leaf", LIN("8f6c2c"), .34, 1, .4, .3)
def ground(top, conc):
    c = ct.coll("SHOPS.CONC.BACK", conc); r = random.Random(77)
    # ---------------------------------------------------------------- jeweller: black stone, gold script, an empty velvet window
    S, W = frame("JEWEL"); room("JEWEL", c, mat("jew_wall", LIN("4a3a3c"), .6, 0, .4), carpet_mat("jew_carpet", LIN("3d2a35"), LIN("2c1d26")), lights=[(17.3, -9.0, "on")], ev="JEWEL", depth=4.0); g = SG(); st = mat("blackstone", LIN("1d1b1f"), .16, 0, .5, .4, 3, rgb2=LIN("2d2a2c")); vel = mat("velvet", LIN("3a1c2e"), .95, 0, .8, .2, 6, rgb2=LIN("4c2940"), spec=.05)
    F = T((16.9, -6.0, 0)) @ R(0, 0, 180); g.box((0, .02, 3.45), (W - .1, .06, .84), st, .004, F); g.box((.38, .16, .42), (1.40, .10, .84), st, .006, F); g.box((.38, .55, .88), (1.36, .80, .06), vel, .02, F)
    for x, y, h in ((-.05, .45, .30), (.35, .55, .22), (.75, .42, .26)):            # necklace busts; one string of pearls stayed
        pr = neon.smooth(np.array([(.062, 0, 0), (.060, .012, 0), (.030, .03, 0), (.024, h * .30, 0), (.050, h * .42, 0), (.092, h * .60, 0), (.098, h * .70, 0), (.070, h * .80, 0), (.034, h * .87, 0), (.029, h, 0), (.0001, h + .008, 0)]), .006); K_ = F @ T((x, y, .91)) @ R(-8, 0, 0); g.lathe([(max(1e-4, p[0]), p[1]) for p in pr], vel, K_ @ Matrix.Diagonal((1, .52, 1, 1)), 26)
        if h == .26:
            for q in range(34): a = math.radians(200 + q * 140 / 33); g.lathe([(.0045 * math.sin(u), -.0045 * math.cos(u)) for u in np.linspace(.05, 3.09, 6)], mat("pearl", LIN("d9cfbd"), .2, 0, .3), K_ @ T((.066 * math.cos(a), -.053 - .004 * math.sin(a), h * .80 + .085 * math.sin(a) + .02)), 7)
    for i, x in enumerate((.12, .19, .26, .50, .57, .98)):                                      # ring cones, two rings nobody came for
        K_ = F @ T((x, .27 + .02 * (i % 2), .91)); g.lathe([(.017, 0), (.016, .004), (.0045, .066), (.0001, .070)], vel, K_, 14); i in (1, 4) and g.tube(neon.to3(neon.circle(0, 0, .0115, None, 0)) + (0, 0, .024), .0014, GOLD(), K_, 6)
    # inside: a wall of stopped clocks, glass counter with empty trays, stool
    WR = [(.30, 2.18, .17, 9, 0), (.72, 2.25, .12, 4, 37), (.62, 1.86, .15, 11, 12), (.24, 1.70, .10, 7, 50), (.90, 1.90, .09, 2, 21), (.45, 1.42, .11, 6, 6), (.84, 1.50, .13, 1, 44)]; cm = [GOLD(), OAK(), BLK(), CHR(), GOLD(), OAK(), RED()]
    for i, (x, z, rr, hh, mm) in enumerate(WR): clock(g, S @ T((x, 3.93, z)) @ R(0, (0, -4, 2, 0, 11, 0, -3)[i], 0), rr, hh, mm, cm[i])
    for i, (y, z, rr, hh, mm) in enumerate(((1.3, 2.0, .15, 8, 25), (2.1, 1.75, .12, 3, 8), (2.8, 2.1, .16, 9, 0))): clock(g, S @ T((W / 2 - .05, y, z)) @ R(0, 0, -90), rr, hh, mm, cm[(i + 2) % 7])
    C_ = S @ T((.30, 2.15, 0)); g.box((0, 0, .33), (1.30, .50, .66), OAK(), .008, C_); [g.box((sx * .64, sy * .24, .82), (.018, .018, .32), GOLD(), .002, C_) for sx in (-1, 1) for sy in (-1, 1)]; g.box((0, 0, .985), (1.32, .52, .012), CLR(), .002, C_); g.quad(1.26, .30, C_ @ T((0, -.245, .82)) @ UPR, glass("glass_case", .3)); [g.box((-.42 + q * .42, .0, .68 + .10 * (q == 1)), (.36, .30, .02), vel, .004, C_, R(0, (0, 14, -3)[q], 0)) for q in range(3)]; desk = C_ @ T((.45, .05, .99)); g.lathe([(.0001, 0), (.07, 0), (.07, .012), (.008, .02), (.008, .24), (.0001, .24)], GOLD(), desk, 16); stool(g, S @ T((-.55, 2.6, 0)), mat("stool_red", LIN("8c2f3f"), .4, 0, .85), .62)
    for i in range(9): g.box((-.15 + i * .125, .30 + .02 * (i % 2), .925), (.07, .06, .03), vel, .006, F, R(0, 0, r.uniform(-12, 12)))
    w = F @ T((.62, .26, .918)) @ R(0, 0, 25); g.lathe([(.0001, .009), (.017, .009), (.019, .006), (.019, 0)], GOLD(), w, 20); g.lathe([(.0001, .0095), (.0155, .0095)], WHT(), w, 20); g.box((0, .045, .004), (.016, .06, .003), mat("strap", LIN("3a2418"), .5, 0, .5), .001, w); g.box((0, -.045, .004), (.016, .06, .003), mat("strap", LIN("3a2418"), .5, 0, .5), .001, w)
    font_letters(c, "SHOPS_JEWEL_word", "JEWELERS", "PERTIBD.TTF", .16, F @ T((.12, -.05, 3.20)), [GOLD()], 1.25, .02); word3d(c, "SHOPS_JEWEL_script", GL["HOLLIS"], .36, F @ T((0, -.014, 3.40)), GOLD(), GOLD(), .03); tag(g, F @ T((-.62, .105, 1.35)) @ UPR, "closing", .34); g.put("SHOPS_JEWEL_front", c)
    shopglass(c, "JEWEL", [(15.86, 17.24, .84, 2.86)], -1, dirt=.18); door_leaf(c, "SHOPS_JEWEL_door", (17.28, -6.14), .66, 0, -1, r)
    # ---------------------------------------------------------------- shoes: striped light box, sloping wall racks with single shoes, open boxes, foot gauge
    S, W = frame("SHOES"); room("SHOES", c, mat("sho_wall", LIN("a88a6c"), .7, 0, .35), carpet_mat("sho_carpet", LIN("6a4a38"), LIN("50382c")), lights=[(26.4, -9.0, "bare"), (28.2, -10.0, "on"), (25.8, -11.2, "dead")], ev="SHOES"); F = T((27.1, -6.0, 0)) @ R(0, 0, 180); lightbox(c, "SHOPS_SHOES_sign", "shoes", 4.2, .525, F @ T((0, -.21, 3.45)), "SHOES", .7, "flutter", (1, .75, .45)); g = SG()
    for (M, w) in ((S @ T((-W / 2 + .05, 3.0, 0)) @ R(0, 0, 90), 5.0), (S @ T((W / 2 - .05, 3.0, 0)) @ R(0, 0, -90), 5.0), (S @ T((0, 6.5, 0)), 3.6)):
        g.box((0, .01, 1.35), (w, .02, 1.9), mat("slat", LIN("8a7a6c"), .5, 0, .6), .003, M)
        for j in range(5):
            g.box((0, -.10, .55 + j * .36), (w, .20, .014), CLR(), .002, M, R(14, 0, 0));
            for i in range(int(w / .24)):
                if r.random() < .30: shoe(g, M @ T((-w / 2 + .15 + i * .24, -.10, .565 + j * .36)) @ R(14, 0, 0) @ R(0, 0, r.uniform(-25, 25)), r)
    for x, y, n in ((-1.2, 1.2, 4), (.9, 2.4, 6), (1.5, 1.0, 3)):
        for i in range(n): carton(g, S @ T((x + r.uniform(-.05, .05), y + r.uniform(-.05, .05), i * .125)) @ R(0, 0, r.uniform(-12, 12)), .32, .19, .12, i == n - 1, r)
    for x in (-.6, .1): g.box((x, 2.2, .40), (.62, .60, .10), mat("vinyl_teal", LIN("33605c"), .35, 0, .8), .03, S); g.box((x, 2.5, .68), (.62, .08, .5), mat("vinyl_teal", LIN("33605c"), .35, 0, .8), .03, S, R(-10, 0, 0)); [g.rod((x + a, 2.2 + b, 0), (x + a, 2.2 + b, .36), .012, CHR(), S) for a in (-.27, .27) for b in (-.25, .25)]
    for _ in range(9): a_ = r.choice((0, 0, 88)); shoe(g, S @ T((r.uniform(-1.8, 1.8), r.uniform(.4, 3), .045 if a_ else 0)) @ R(0, 0, r.uniform(0, 360)) @ R(0, a_, 0), r)
    g.box((-.9, .7, .02), (.13, .34, .02), CHR(), .01, S, R(0, 0, 24)); litter(g, S, 0, 1.6, r, 20, (1.8, 1.3), ("paper", "receipt", "tag")); g.put("SHOPS_SHOES_dressing", c); shopglass(c, "SHOES", [(24.96, 26.0, .30, 2.86), (26.0, 27.04, .30, 2.86), (28.16, 29.24, .30, 2.86), (27.04, 28.16, 2.24, 2.86)], -1); door_leaf(c, "SHOPS_SHOES_door", (27.08, -6.14), 1.04, -48, -1, r, stickers=[("open", .5, 1.4, .34, -4)])
    # ---------------------------------------------------------------- pretzel stand: a big wooden pretzel, counter with warmer
    S, W = frame("PRETZEL"); room("PRETZEL", c, tiles("pre_tile", LIN("c9b48c"), LIN("9a5a3a")), mat("pre_floor", LIN("7a4a34"), .5, 0, .6), lights=[(9.6, 8.6, "on")], ev="PRETZEL", depth=3.6); F = T((10.0, 6.0, 0)); g = SG(); wd = wood("pre_wood", LIN("6e4526"), LIN("4d2f1a")); g.box((0, .02, 3.45), (W - .1, .06, .84), wd, .004, F)
    kn = GL["Knot"]; f1 = plastic("knot_face", LIN("e8b45a"), 1.2)
    def tagit(i, o): ct.tag_lamp(o, "PRETZEL", "sign", .35); o["ct_rgb"] = (1, .62, .2); o["ct_fate"] = "dead" if i == 3 else "ok"
    word3d(c, "SHOPS_PRETZEL_word", kn, .34, F @ T((.36, -.014, 3.32)), f1, mat("knot_side", LIN("4a2a18"), .5, 0, .6), .08, each=tagit, tilt={3: 8}); t = np.linspace(0, 1, 90); a = t * 2 * np.pi; X_ = -1.0 + .27 * np.sin(a) * (1 + .42 * np.cos(a)) * 1.0; a2 = (t - .5) * 2; pz = np.stack([-.98 + .33 * np.sin(2.55 * a2) * (1 - .12 * a2 ** 2), -.085 - .03 * np.cos(5 * a2), 3.45 + .27 * np.cos(2.85 * a2) * (1 if True else 0) - .02], 1); g.tube(pz, .042 * (1 - .35 * np.abs(a2) ** 3), mat("pretzel", LIN("8c5426"), .38, 0, .5, .3, 9, rgb2=LIN("5e3214")), F, 12)
    for _ in range(26): q = pz[r.randint(4, 85)]; g.box((q[0] + r.uniform(-.02, .02), q[1] - .04, q[2] + r.uniform(-.02, .02)), (.012, .008, .012), WHT(), .002, F)
    g.box((0, .35, .52), (W - .1, .6, 1.04), wd, .01, F); g.box((0, .32, 1.06), (W - .06, .72, .04), LAM(), .01, F); g.box((-.7, .4, 1.40), (.62, .42, .06), CHR(), .01, F); [g.rod((-.7 + a, .4 + b, 1.08), (-.7 + a, .4 + b, 1.72), .01, CHR(), F) for a in (-.3, .3) for b in (-.2, .2)]; g.box((-.7, .4, 1.74), (.66, .46, .05), CHR(), .01, F); g.lathe([(.012, 1.08), (.012, 1.7)], CHR(), F @ T((-.7, .4, 0)), 8); register(g, F @ T((.55, .38, 1.08)) @ R(0, 0, 175)); tag(g, F @ T((.05, .045, .74)) @ UPR, "p_2 for $1", .5); tag(g, F @ T((1.0, .045, .72)) @ R(0, 7, 0) @ UPR, "p_LAST ONE", .3)
    for i, L_ in enumerate((("SALTED", ".99"), ("CINNAMON", "1.29"), ("CHEESE DIP", ".49"), ("LEMONADE", ".89"), ("BAG OF SIX", "4.99"))):
        B_ = F @ T((-1.1 + i * .55, 3.3, 2.1)) @ R(0, (0, 0, 0, 5, 0)[i], 0); g.box((0, 0, 0), (.5, .02, .62), WHT(), .004, B_); g.box((0, -.011, .21), (.46, .004, .13), RED(), .001, B_); add_text(g, L_[0], "ERASBD.TTF", .062, B_ @ T((0, -.015, .19)) @ UPR, g.k(WHT()), .001, 1.05); add_text(g, L_[1], "ERASBD.TTF", .17, B_ @ T((0, -.012, -.12)) @ UPR, g.k(wd), .001, 1.05)
    for q in range(9): K_ = F @ T((-.92 + .22 * (q % 3), .28 + .12 * (q // 3), 1.60 - .0 * q)) @ R(0, 0, r.uniform(-25, 25)) @ Matrix.Scale(.24, 4) @ T((.98, .085, -3.45)); r.random() < .7 and g.tube(pz[::3], .042 * (1 - .35 * np.abs(a2[::3]) ** 3), mat("pretzel_old", LIN("5e4128"), .6, 0, .6, .3, 9, rgb2=LIN("3e2a1a")), K_, 7)
    for sx, sy, a_, b_ in ((0, -.215, .62, 0), (-.305, 0, 0, .42), (.305, 0, 0, .42)): g.quad(a_ or b_, .30, F @ T((-.7 + sx, .4 + sy, 1.58)) @ R(0, 0, 0 if a_ else 90) @ UPR, glass("glass_case", .3))
    g.box((.05, .35, 1.13), (.16, .12, .11), CHR(), .006, F); [g.lathe([(.030, 0), (.040, .10), (.038, .10), (.028, .004), (.0001, .004)], WHT(), F @ T((.95 + .0 * i, .30, 1.08 + .016 * i)), 14) for i in range(9)]; litter(g, F, 0, -.05 + .1, r, 8, (1.2, .04), ("receipt",))
    g.put("SHOPS_PRETZEL_front", c)
    # ---------------------------------------------------------------- travel agent: faded beach, globe, desk, a model plane on its stand
    S, W = frame("TRAVEL"); room("TRAVEL", c, mat("tra_wall", LIN("8aa0a4"), .7, 0, .35), carpet_mat("tra_carpet", LIN("41525c"), LIN("303e47")), lights=[(20.3, 8.6, "on")], ev="TRAVEL", depth=4.2); F = T((20.5, 6.0, 0)); lightbox(c, "SHOPS_TRAVEL_sign", "travel", 2.08, .26 * 1.6, F @ T((0, -.21, 3.45)), "TRAVEL", .5, "ok", (.6, .8, 1)); g = SG()
    poster(g, F @ T((-.52, .62, 1.55)), "t_beach", r, .84); poster(g, F @ T((.45, .75, 1.70)), "t_alps", r, .56); poster(g, S @ T((.4, 4.1, 1.6)), "t_isle", r, .8); g.box((-.05, 2.2, .72), (1.3, .65, .04), OAK(), .008, F); [g.box((-.05 + a, 2.2, .36), (.04, .6, .70), OAK(), .004, F) for a in (-.6, .6)]; G_ = F @ T((.32, .35, .45)); g.box((-.05, .42, .22), (1.7, .5, .44), carpet_mat("tra_plinth", LIN("3a5a66"), LIN("2c4650")), .01, F); g.lathe([(.0001, 0), (.09, .0), (.09, .012), (.012, .02), (.012, .06)], GOLD(), G_, 18); g.lathe([(.13 * math.sin(u), .19 - .13 * math.cos(u)) for u in np.linspace(.01, 3.13, 16)], mat("globe", LIN("5f86a0"), .35, 0, .7, .2, 9, rgb2=LIN("9a8a5a")), G_ @ R(0, 22, 0), 24)
    P = F @ T((-.35, .32, .45)); g.lathe([(.0001, 0), (.06, 0), (.06, .01), (.006, .014), (.004, .20)], CHR(), P, 14); A_ = P @ T((0, 0, .22)) @ R(0, 8, 24); wh = WHT(); g.lathe([(.0001, -.19), (.012, -.17), (.024, -.10), (.024, .10), (.012, .17), (.0001, .21)], wh, A_ @ R(0, 90, 0), 14); g.box((.0, 0, 0), (.09, .42, .006), wh, .002, A_); g.box((-.17, 0, .01), (.05, .16, .005), wh, .002, A_); g.box((-.17, 0, .045), (.06, .005, .08), mat("vinyl_teal", LIN("33605c"), .35, 0, .8), .002, A_); litter(g, F, 0, 1.4, r, 12, (.8, .6), ("paper", "paper", "receipt")); g.put("SHOPS_TRAVEL_dressing", c)
    shopglass(c, "TRAVEL", [(19.46, 20.56, .44, 2.86), (20.56, 21.54, 2.24, 2.86)], 1, dirt=.18); door_leaf(c, "SHOPS_TRAVEL_door", (21.52, 6.14), -.94, 0, 1, r, stickers=[("hours", .47, 1.42, .30, 0)])
def tiles(name, a, b):
    m = bpy.data.materials.get("SHOPS_" + name)
    if m: return m
    m = mat(name, a, .3, 0, .3); nt = m.node_tree; p = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; br = N(nt, "TexBrick", Scale=1.0); br.offset = 0; br.inputs["Color1"].default_value = (*a, 1); br.inputs["Color2"].default_value = (*[v * .8 for v in a], 1); br.inputs["Mortar"].default_value = (*[v * .35 for v in a], 1); br.inputs["Brick Width"].default_value = .15; br.inputs["Row Height"].default_value = .15; br.inputs["Mortar Size"].default_value = .004; tc = N(nt, "TexCoord"); nt.links.new(tc.outputs["UV"], br.inputs[0]); nt.links.new(br.outputs[0], p.inputs["Base Color"]); return m
def shoe(g, M, r):
    """a single shoe: sole, upper, opening, sometimes a heel"""
    m = mat(f"shoe{r.randint(0, 5)}", LIN(r.choice(("2a2020", "6b4a30", "8a3a36", "c0b49a", "33465a", "7c6a50"))), .42, 0, .8); L = .25; u = np.linspace(0, 1, 11); hl = r.random() < .45; h0 = .055 if hl else .012; P = []; n = 12
    for v in u:
        w = .040 * (1 - .25 * math.sin(v * 6)) * min(1, (v + .03) * 7) ** .5 * min(1, (1.03 - v) * 5) ** .5; z0 = h0 * max(0, 1 - v * 1.7) ** 1.5 + .004; hh = .062 * (1 - v) ** .6 + .030 * min(1, (1.02 - v) * 6) ** .5
        P.append([(w * math.cos(a), (v - .5) * -L, z0 + hh * max(0, math.sin(a)) ** .8 - .004 * max(0, -math.sin(a))) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)])
    V = np.array(P).reshape(-1, 3); i = np.arange(10)[:, None] * n; j = np.arange(n)[None]; k = (j + 1) % n; g.add(V, np.stack([i + j, i + k, i + n + k, i + n + j], -1).reshape(-1, 4), g.k(m), smooth=True, M=M); g.lathe([(.0001, .0), (.026, 0)], BLK(), M @ T((0, .055, .078 + h0)) @ Matrix.Diagonal((1, 1.9, 1, 1)), 12)
    if hl: g.box((0, .105, .03), (.03, .03, .06), BLK(), .004, M)
def upper(top):
    """gallery stores: a real room 3.2 m deep behind dusty glass, sign above, mostly dark"""
    u = ct.coll("SHOPS.UPPER", top); Z = ct.Z1; cfg = dict(TOYS=("toys", "6f5a86"), OPTIC=("optic", "7f9a92"), BOOKS=("books", "3f5a48"), TAILOR=("tailor", "6a4a40"), DRUG=("drug", "a8a294"), LUGGAGE=("bags", "7a6248"), PHOTO=("foto", "9a7a3a"), KITCHEN=("pans", "8a5a40"))
    for key, (nm, s, x0, x1) in ct.UPPER_STORES.items():
        kind, col = cfg[key]; r = random.Random(key); W = x1 - x0; X = (x0 + x1) / 2; S = T((X, s * 7.2, Z)) @ R(0, 0, 0 if s > 0 else 180); F = T((X, s * 7.0, Z)) @ R(0, 0, 0 if s > 0 else 180); g = SG(); wl = mat("up_" + kind, LIN(col), .7, 0, .4, .2, 1.5); D = 3.4; fl = mat("up_floor", LIN("6a6258"), .7, 0, .9, .2, 1.4, rgb2=LIN("4c463f")); vo = mat("void", (.012, .011, .010), .9, dust=0)
        for P, m in (([(-W/2, 0, 0), (W/2, 0, 0), (W/2, D, 0), (-W/2, D, 0)], fl), ([(-W/2, D, 0), (W/2, D, 0), (W/2, D, 3), (-W/2, D, 3)], wl), ([(-W/2, 0, 0), (-W/2, D, 0), (-W/2, D, 3), (-W/2, 0, 3)], wl), ([(W/2, 0, 0), (W/2, D, 0), (W/2, D, 3), (W/2, 0, 3)], wl), ([(-W/2, 0, 2.86), (W/2, 0, 2.86), (W/2, D, 2.86), (-W/2, D, 2.86)], mat("ceil_tile", LIN("cfc6b2"), .9, dust=0))): g.add(P, [0, 1, 2, 3], g.k(m), M=S)
        # shelving along the back with what nobody bought
        sh = mat("up_shelf", LIN("85796a"), .55, 0, .8); n = max(2, int(W / 1.5))
        # the hero camera only sees the wall at the low-x end, close to the glass: shelves there too
        sd_ = -1 if s > 0 else 1; SIDE = [] if kind == "foto" else [(S @ T((sd_ * (W / 2 - .05), yy, 0)) @ R(0, 0, -sd_ * 90), 1.15) for yy in (1.05, 2.28)]
        for M, w in [(S @ T((-W / 2 + (i + .5) * W / n, D - .05, 0)), W / n - .12) for i in range(n)] + SIDE:
            for j in range(5): g.box((0, -.16, .25 + j * .45), (w, .30, .022), sh, .003, M, R(0, r.uniform(-3, 3) if r.random() < .15 else 0, 0))
            for sx in (-1, 1): g.box((sx * w / 2, -.16, 1.1), (.025, .32, 2.2), sh, .003, M)
            for j in range(5):
                for q in range(int(w / .22)):
                    if r.random() < (.30 if w == 1.15 else .62): continue
                    K = M @ T((-w / 2 + .12 + q * .22 + r.uniform(-.03, .03), -.18, .262 + j * .45)) @ R(0, 0, r.uniform(-20, 20))
                    if kind == "toys": plush_(g, K, r)
                    elif kind == "books": [g.box((k * .034, 0, .11), (.03, .16, .20 + r.uniform(-.03, .03)), mat(f"book{r.randint(0, 5)}", LIN(r.choice(("6b2f2a", "2f4a5a", "7a6a3a", "3a4a34", "8a8070", "4a2f4a"))), .6, 0, .7), .002, K, R(0, r.uniform(-9, 3), 0)) for k in range(r.randint(1, 5))]
                    elif kind == "bags": g.box((0, 0, .15), (.19, .16, .28), mat(f"bag{r.randint(0, 3)}", LIN(r.choice(("5a3a24", "2a2a30", "6a2f2f", "7a6a4a"))), .55, 0, .8), .02, K)
                    elif kind == "pans": g.lathe([(.0001, 0), (.08, 0), (.09, .07), (.087, .07), (.078, .004), (.0001, .004)], mat("copper", LIN("8a4a2a"), .3, 1, .6, .35), K, 14)
                    elif kind == "drug": g.lathe([(.0001, 0), (.03, 0), (.03, .10), (.014, .12), (.014, .14), (.0001, .14)], r.choice([WHT(), RED(), mat("amberglass", LIN("6a3a14"), .2, 0, .5)]), K, 10)
                    else: g.box((0, 0, .05), (.15, .12, .10), r.choice([CARD(), WHT(), BLK()]), .004, K)
        g.box((r.uniform(-1, 1), 1.6, .5), (1.8, .55, 1.0), mat("up_counter", LIN("5c4c40"), .5, 0, .8), .01, S); carton(g, S @ T((r.uniform(-W/3, W/3), .6, 0)) @ R(0, 0, r.uniform(0, 90)), r=r); carton(g, S @ T((r.uniform(-W/3, W/3), .9, 0)) @ R(0, 0, r.uniform(0, 90)), .5, .4, .35, r=r)
        if kind == "toys": horse(g, S @ T((1.6, .8, 0)) @ R(0, 0, 30))
        if kind == "bags": [g.box((-1.4 + q * .12, .7, .24 + q * .5), (.7 - q * .1, .26, .46), mat(f"bag{q}", LIN(("5a3a24", "2a2a30", "6a2f2f")[q]), .55, 0, .8), .04, S, R(0, 0, 9 - q * 11)) for q in range(3)]
        # frontage: panes, a door that stands ajar, papers on the glass, one pane cracked
        nm_ = f"UP_{key}"; dx = x0 + W * r.choice((.25, .5, .72)); door = 1.05; sp = []; a = x0 + .06
        k1 = max(1, round((dx - door / 2 - a) / 1.5)); k2 = max(1, round((x1 - .06 - dx - door / 2) / 1.5)); sp += [(a + i * (dx - door / 2 - a) / k1, a + (i + 1) * (dx - door / 2 - a) / k1, Z + .28, Z + 2.66) for i in range(k1)]; b = dx + door / 2; sp += [(b + i * (x1 - .06 - b) / k2, b + (i + 1) * (x1 - .06 - b) / k2, Z + .28, Z + 2.66) for i in range(k2)]
        r.choice((0, 12, 34))                       # panes, frames and doors up here are SHELL's
        if key == "TAILOR":
            for i in range(26): g.box((0, -.06, .05 + i * .105), (W - .1, .018, .098), mat("shutter", LIN("6d6a62"), .5, .5, .6, .25), .006, F @ T((0, .1, 0)))
        for q in range(2): x = r.choice(sp); g.sheet(.42, .21, plane((r.uniform(x[0] + .25, x[1] - .25), s * 7.105, Z + r.uniform(.9, 1.6)), (s, 0, 0), (0, 0, 1)) @ R(0, 0, r.uniform(-8, 8)), SMALL(), uvr("small", r.choice(("closing", "sale", "p_70% OFF", "open"))), r, curl=.03, nx=5, ny=4)
        # fascia board and sign, z 7.62 .. 8.62
        fb = mat("upf_" + kind, LIN(col), .5, 0, .5, .2, 2.5); g.box((0, -.02, 3.38), (W - .1, .05, .96), fb, .006, F); sg = F @ T((0, -.05, 3.38)); A_ = mat("alu", (.46, .45, .43), .36, 1, .4, .12); [g.box((0, -.03, 3.38 + q * .48), (W - .06, .07, .025), A_, .003, F) for q in (-1, 1)]
        if key == "TOYS":
            cl = [mat(f"block{i}", LIN(h), .45, 0, .6) for i, h in enumerate(("a8443a", "c4963a", "3f7f6c", "4a5f9a", "9a5f86"))]; tl = [r.uniform(-14, 14) for _ in range(20)]; o, xs = font_letters(u, f"SHOPS_{nm_}_word", "TUMBLEWICK TOYS", "COOPBL.TTF", .50, sg, cl, 1.12, .10, lambda i: tl[i], lambda i: .05 * math.sin(i * 1.9), skip=(6,)); nest(g, sg @ T((xs[1], -.06, -.02)), r); L_ = SG(); V, F_ = text_mesh("W", "COOPBL.TTF", .50, .05); L_.add(V, F_, L_.k(cl[1])); L_.put(f"SHOPS_{nm_}_fallen", u, F @ T((xs[6], -.24, .23)) @ R(72, 0, 12))
        elif key == "OPTIC": lightbox(u, f"SHOPS_{nm_}_sign", "optic", 4.3, .54, sg @ T((0, -.20, 0)), "OPTIC", .6, "flutter", (.8, 1, .95))
        elif key == "BOOKS": lightbox(u, f"SHOPS_{nm_}_sign", "books", 4.8, .60, sg @ T((0, -.20, 0)), "BOOKS", .5, "ok", (1, .75, .4)); barebulb(u, "SHOPS_UP_BOOKS_lamp", S @ T((-W / 2 + 1.55, 1.25, 0)), 2.84, 1.95, "BOOKS", 1.9, r)
        elif key == "TAILOR": word3d(u, f"SHOPS_{nm_}_word", GL["Stitch"], .42, sg @ T((0, 0, -.16)), mat("ivory", LIN("c8b994"), .45, 0, .6), mat("ivory_d", LIN("7a6c50"), .5, 0, .6), .05, skip=(9,))
        elif key == "DRUG": lightbox(u, f"SHOPS_{nm_}_sign", "drug", 4.8, .60, sg @ T((0, -.20, 0)), "DRUG", .6, "ok", (1, .92, .8)); troffer("SHOPS_UP_DRUG_lamp", u, X - 2.55, s * 9.95, Z + 2.84, .6, 1.1, "DRUG", "bare", r)["ct_fate"] = "flutter"
        elif key == "LUGGAGE":
            for i, (w_, q) in enumerate((("Bon", 0),)):
                def tg(i, o): ct.tag_lamp(o, "LUGGAGE", "sign", .25); o["ct_rgb"] = (1, .55, .4); o["ct_fate"] = "dead" if i == 4 else "ok"
                word3d(u, f"SHOPS_{nm_}_word", GL["Bon"], .52, sg @ T((0, 0, -.18)), plastic("bon_face", LIN("c85a48"), 1.0), mat("bon_side", LIN("4a2620"), .5, 0, .6), .07, each=tg)
        elif key == "PHOTO": lightbox(u, f"SHOPS_{nm_}_sign", "foto", 4.2, .525, sg @ T((0, -.20, 0)), "PHOTO", .7, "ok", (1, .75, .25)); safelight(u, S @ T((W / 2 - .20, 1.35, 2.30)) @ R(0, 0, -90))
        elif key == "KITCHEN": font_letters(u, f"SHOPS_{nm_}_word", "COPPER WHISK", "GARABD.TTF", .46, sg, [mat("copper", LIN("8a4a2a"), .3, 1, .6, .35)], 1.18, .06, lambda i: 9 if i == 8 else 0)
        g.put(f"SHOPS_{nm_}_store", u)
def barebulb(coll, name, M, z0, z, ev, power, r):
    """a bulb on its cord over a reading chair, still burning"""
    import lampmat; g = SG(); g.tube(sag((0, 0, z0), (.03, 0, z + .10), .0, 6), .004, BLK(), M); g.lathe([(.014, .10), (.022, .09), (.022, .03), (.012, .02)], BLK(), M @ T((.03, 0, z)), 12); v = mat("arm_leather", LIN("5a3326"), .42, 0, .5, .3, 5, rgb2=LIN("3c2018"))
    for c_, q in (((0, 0, .30), (.70, .68, .24)), ((0, .30, .62), (.70, .16, .62)), ((-.33, -.02, .48), (.12, .66, .20)), ((.33, -.02, .48), (.12, .66, .20))): g.box(c_, q, v, .045, M @ T((-.25, .45, 0)) @ R(0, 0, 38))
    for i in range(6): g.box((.55 + r.uniform(-.02, .02), .55 + r.uniform(-.02, .02), .02 + i * .036), (.17, .23, .033), mat(f"book{i % 6}", LIN(("6b2f2a", "2f4a5a", "7a6a3a", "3a4a34", "8a8070", "4a2f4a")[i % 6]), .6, 0, .7), .003, M, R(0, 0, r.uniform(-25, 25)))
    g.put(name + "_set", coll); q = Geo(); lathe(q, [(.032 * math.sin(u), -.034 * math.cos(u)) for u in np.linspace(.02, 2.75, 10)], 0, 16); o = q.obj(name, coll, [lampmat.bulb(9.0)], M @ T((.03, 0, z - .012))); ct.tag_lamp(o, ev, "halogen", power); o["ct_rgb"] = (1, .70, .38); o["ct_fate"] = "ok"
def safelight(coll, M):
    """red darkroom lamp that nobody switched off, over the door at the back"""
    import lampmat; g = SG(); g.box((0, .10, .02), (.10, .16, .10), BLK(), .01, M); g.box((-.55, .19, -1.15), (.95, .04, 2.1), mat("dark_door", LIN("3c3634"), .5, 0, .6), .004, M); g.put("SHOPS_UP_PHOTO_dark", coll); q = Geo(); lathe(q, [(.045 * math.sin(u), -.045 * math.cos(u)) for u in np.linspace(.02, 3.1, 9)], 0, 14)
    o = q.obj("SHOPS_UP_PHOTO_safelight", coll, [lampmat.bulb(5.0)], M @ T((0, 0, -.04))); ct.tag_lamp(o, "PHOTO", "halogen", 1.0); o["ct_rgb"] = (1, .05, .02); o["ct_fate"] = "ok"
def plush_(g, K, r):
    import arcade; arcade.plush(g, K, mat(f"toy{r.randint(0, 5)}", LIN(r.choice(("b8543f", "c99a3a", "4d8a70", "6b7fb0", "b06a8c", "a8a090"))), .7, 0, .7), r, r.uniform(.6, .9), (6, 7))
def nest(g, M, r):
    t = mat("twig", LIN("5a4630"), .9, 0, .4)
    for i in range(90): a = r.uniform(0, 6.28); q = r.uniform(.05, .10); b = a + r.uniform(.5, 1.3); z = r.uniform(-.03, .035); g.tube(np.array([(q * math.cos(a), q * math.sin(a) * .6, z), (q * 1.12 * math.cos((a + b) / 2), q * 1.12 * math.sin((a + b) / 2) * .6, z + .006), (q * math.cos(b), q * math.sin(b) * .6, z + r.uniform(-.02, .02))]), .0016, t, M, 3)
def horse(g, M):
    m = wood("toy_wood", LIN("8a6a44"), LIN("6a4c2c"))
    for s in (-1, 1): g.tube(np.array([(x, s * .13, .03 + .10 * ((x) / .45) ** 2) for x in np.linspace(-.45, .45, 12)]), .018, m, M); g.rod((-.22, s * .13, .06), (-.14, s * .06, .42), .018, m, M); g.rod((.22, s * .13, .06), (.14, s * .06, .42), .018, m, M)
    g.lathe([(.0001, -.27), (.07, -.24), (.09, 0), (.085, .2), (.0001, .26)], m, M @ T((0, 0, .47)) @ R(0, 90, 0), 14); g.box((.27, 0, .64), (.13, .05, .34), m, .03, M, R(0, 24, 0)); g.box((.38, 0, .78), (.22, .05, .11), m, .03, M, R(0, 22, 0))
def anchor(top):
    w = ct.coll("SHOPS.WEST", top); W = GL["Halloran"]; h = .86; M = T((-20.40, 0, 6.42)) @ R(0, 0, 90); f = plastic("hall_face", LIN("d8c9a0"), .55); sd = mat("hall_side", LIN("5a3a34"), .5, 0, .6)
    def tg(i, o): ct.tag_lamp(o, "WEST", "sign", .22); o["ct_rgb"] = (1, .8, .5); o["ct_fate"] = "dead" if i == 8 else "ok"
    word3d(w, "SHOPS_HALLORANS", W, h, M, f, sd, .12, skip=(6,), tilt={8: -7}, each=tg)
    q = SG(); L = W["letters"][6]; cx = np.mean([p[0] for p in L["edge"][0]]) * h; letter(q, L, h, .12, T((-.0, 0, 0)) @ UPR @ T((-cx, 0, 0)), "solid", q.k(sd if False else mat("hall_dead", LIN("a89a78"), .5, 0, .8)), q.k(sd), q.k(sd)); q.put("SHOPS_HALLORANS_fallen", w, T((-20.05, .95, .10)) @ R(0, 0, 84) @ R(-17, 0, 0) @ R(0, 13, 0))
def booth(top):
    """photo booth at ct.PHOTOBOOTH: curtain half open, stool, sample strips, four flash windows, strip slot"""
    c = ct.coll("SHOPS.ESC", top); x, y = ct.PHOTOBOOTH; M = T((x, y, 0)); r = random.Random(12); g = SG(); b = mat("booth_cream", LIN("b7a584"), .42, 0, .7, .2, 3, rgb2=LIN("9a8763")); rd = mat("booth_red", LIN("8a2f30"), .42, 0, .7, .2, 3); W, D, H = 1.62, .78, 1.98; xo = (-.12, .77)
    g.box((-.46, D / 2, H / 2), (.70, D, H), b, .02, M); g.box((.32, D - .015, H / 2), (.96, .03, H), b, .006, M); g.box((.80, D / 2, H / 2), (.03, D, H), b, .008, M); g.box((.33, D / 2, .06), (.96, D, .12), BLK(), .006, M); g.box((.33, D / 2, H - .04), (.96, D, .08), b, .01, M); g.box((0, D / 2, H + .13), (W + .03, D * .9, .26), rd, .02, M)
    for z in (.32, 1.86): g.box((-.46, -.003, z), (.70, .006, .05), rd, .002, M)
    f = SG(); quad(f, 1.44, .20, T((0, -.0, 0)) @ UPR, f.k(plastic("booth_top", LIN("f0dca8"), 1.1))); add_text(f, "PHOTOS", "BRITANIC.TTF", .17, T((0, -.006, 0)) @ UPR, f.k(rd), .003, 1.35); o = f.put("SHOPS_BOOTH_header", c, M @ T((0, D * .05 - .012, H + .13))); ct.tag_lamp(o, "ESC", "sign", .4); o["ct_rgb"] = (1, .82, .5); o["ct_fate"] = "flutter"
    # front panel: price, mirror, framed strips, instructions, coin slot, delivery slot, brown foot, chrome edges
    BP = mat("boothprint", img="booth", rough=.42, dust=.22, var=.08); bu = lambda x, y, w, h: ((x + 1) / 1024, 1 - (y + h - 1) / 1024, (x + w - 1) / 1024, 1 - (y + 1) / 1024); F_ = lambda x, z, off=.006, tilt=0: M @ T((x, -off, z)) @ R(0, tilt, 0) @ UPR; ch = CHR(); br_ = mat("booth_brown", LIN("452a24"), .4, 0, .7, .2, 3); mir = mat("mirror", (.62, .64, .63), .06, 1, .35, .05)
    g.box((-.46, -.004, .155), (.70, .010, .29), br_, .003, M); g.box((-.46, -.012, .055), (.69, .006, .09), ch, .002, M, R(.8, 0, 0))
    for x in (-.808, -.113, .806): g.box((x, -.004, H / 2), (.020, .022, H - .01), ch, .004, M)
    g.box((-.808, D - .02, H / 2), (.014, .03, H - .02), ch, .003, M); g.box((.33, -.004, .122), (.92, .020, .014), ch, .003, M); g.box((.33, -.004, 1.915), (.92, .020, .014), ch, .003, M)
    quad(g, .36, .18, F_(-.46, 1.715), g.k(BP), bu(512, 768, 512, 256)); quad(g, .40, .20, F_(-.46, 1.115), g.k(BP), bu(0, 512, 512, 256)); quad(g, .17, .085, F_(-.285, .955), g.k(BP), bu(512, 512, 512, 256))
    def frame_(x, z, w, h): [g.box((x + s_ * w / 2, -.012, z), (.014, .022, h + .014), ch, .003, M) for s_ in (-1, 1)]; [g.box((x, -.012, z + s_ * h / 2), (w, .022, .014), ch, .003, M) for s_ in (-1, 1)]
    frame_(-.690, 1.42, .17, .33); quad(g, .165, .325, F_(-.690, 1.42, .008), g.k(mir)); frame_(-.355, 1.42, .40, .33); g.box((-.355, -.003, 1.42), (.40, .006, .33), mat("booth_black", LIN("221c1e"), .6, 0, .5), .001, M)
    for i, k in enumerate((0, 2, 3, 4, 5)): quad(g, .068, .272, F_(-.355 + (i - 2) * .076, 1.42 - (.012 if i == 3 else 0), .0085, (0, 1.2, -.8, 5.5, .6)[i]), g.k(BP), bu(k * 128, 0, 128, 512))
    for x, z in ((-.76, 1.80), (-.16, 1.80), (-.76, 1.02), (-.16, 1.02), (-.76, .36), (-.16, .36)): g.lathe([(.0001, .003), (.006, .002), (.008, 0)], ch, F_(x, z, .001), 10)
    g.box((-.66, -.012, .74), (.10, .02, .17), ch, .004, M); g.box((-.66, -.023, .775), (.004, .004, .035), BLK(), .001, M); g.lathe([(.0001, .012), (.012, .012), (.014, 0)], rd, F_(-.66, .70, .022), 14); g.box((-.285, -.014, .76), (.13, .03, .27), ch, .008, M); g.box((-.285, -.024, .77), (.078, .02, .22), BLK(), .004, M)
    g.sheet(.24, .12, M @ T((-.640, -.030, .885)) @ R(0, -5, 0) @ UPR, BP, bu(0, 768, 512, 256), r, curl=.012, nx=6, ny=5, corners=[(0, 0)], follow=True); tp = mat("tape_old", LIN("c2ab73"), .3, 0, .3)
    for x, z, q in ((-.745, .938, 38), (-.532, .920, -32)): g.box((x, -.034, z), (.060, .0012, .020), tp, .0004, M, R(0, q, 0))
    # tonight's strip waits in the slot: the empty stool four times. An older one lies on the floor
    g.sheet(.058, .232, M @ T((-.285, -.046, .785)) @ R(9, 5, 0) @ UPR, BP, bu(128, 0, 128, 512), r, curl=.02, nx=4, ny=12, corners=[(0, 0), (1, 0)], follow=True); g.sheet(.058, .232, M @ T((-.16, -.30, .012)) @ R(0, 0, 63), BP, bu(6 * 128, 0, 128, 512), r, curl=.03, nx=4, ny=12, corners=[(0, 1)], follow=True)
    # roof seen from the escalator: spare paper carton, vent, a cable that goes down the back to the shutter
    carton(g, M @ T((.42, .44, H + .262)) @ R(0, 0, 14), .38, .28, .20, r=r); g.box((-.42, .42, H + .272), (.30, .22, .022), BLK(), .004, M); [g.box((-.42, .34 + q * .032, H + .286), (.26, .012, .010), ch, .001, M, R(24, 0, 0)) for q in range(6)]
    g.tube(neon.smooth(np.array([(-.70, .55, H + .27), (-.80, .66, H + .29), (-.845, .74, H + .16), (-.85, .77, 1.2), (-.845, .80, .30), (-.90, .84, .02), (-1.02, .93, .010), (-1.30, 1.00, .010)]), .02), .0055, BLK(), M, 6)
    for x in np.linspace(-.08, .38, 12): g.tube(neon.to3(neon.circle(0, 0, .0165, None, 0)), .0018, ch, M @ T((x, .03, 1.884)) @ R(0, 90, 0) @ R(r.uniform(-14, 14), 0, 0), 4)
    # inside: stool, back curtain, camera window with four flash panes on the left inner wall
    stool(g, M @ T((.40, .40, .12)), BLK(), .50); g.box((-.105, .40, 1.28), (.02, .60, .62), BLK(), .006, M); g.box((-.093, .40, 1.28), (.008, .20, .24), mat("lens_glass", (.02, .02, .03), .05, 0, .2), .002, M)
    for i, (dy, dz) in enumerate(((-.2, .16), (.2, .16), (-.2, -.16), (.2, -.16))): q = SG(); q.box((0, 0, 0), (.012, .15, .22), plastic("flashpane", (.82, .90, 1.0), 12.0), .003); o = q.put(f"SHOPS_BOOTH_flash_{i+1}", c, M @ T((-.088, .40 + dy, 1.28 + dz))); ct.tag_lamp(o, "BOOTH_FLASH", "flash", 1.0); o["ct_rgb"] = (.75, .87, 1.0)
    cu = fab_("booth_curtain", LIN("4a2f52"), LIN("37223e")); n = 80; u = np.linspace(0, 1, n); z = np.linspace(1.88, .62, 16); hem = np.zeros(n); rh = random.Random(5); [hem.__setitem__(slice(a_, a_ + w_), rh.uniform(.02, .10)) for a_, w_ in ((9, 5), (22, 3), (31, 9), (55, 4), (68, 7))]; dusty_top(cu); fold = lambda k: .030 * np.sin(u * 52) + .012 * np.sin(u * 19 + 1); X_ = -.10 + .50 * u; X2 = np.stack([X_ + .02 * np.sin(k * 3) for k in np.linspace(0, 1, 16)]); V = np.stack([X2, .03 + np.outer(np.linspace(.55, 1.15, 16), fold(0)) + .01 * np.outer(np.linspace(0, 1, 16), np.sin(u * 7)), z[:, None] + np.clip(np.linspace(-2.2, 1, 16), 0, 1)[:, None] ** 1.5 * hem[None]], -1).reshape(-1, 3); i = (np.arange(15)[:, None] * n + np.arange(n - 1)).ravel(); g.add(V, np.stack([i, i + n, i + n + 1, i + 1], 1), g.k(cu), smooth=True, M=M)
    for q in range(16): a_ = rh.choice((12, 23, 33, 36, 39, 57, 70, 73)); p_ = V[15 * n + a_ + rh.randint(-1, 1)]; L_ = rh.uniform(.03, .11); g.tube(np.array([p_, p_ + (rh.uniform(-.006, .006), -.003, -L_ * .5), p_ + (rh.uniform(-.012, .012), -.002, -L_)]), .0007, cu, M, 3)
    g.rod((-.12, .03, 1.89), (.79, .03, 1.89), .010, CHR(), M); [g.tube(neon.to3(neon.circle(0, 0, .017, None, 0)) @ np.array([[0, 0, 0], [0, 1, 0], [0, 0, 0]]) + 0, .002, CHR(), M, 4) if False else None for _ in range(1)]; litter(g, M, .1, -.35, r, 9, (.7, .3), ("receipt", "token", "token", "tag")); litter(g, M, .30, -.42, r, 2, (.5, .15), ("paper",)); g.put("SHOPS_BOOTH_body", c)
def fab_(name, a, b): return mat("fab_" + name, a, .9, 0, .55, .12, 5, rgb2=b, spec=.15)
def dusty_top(m):
    """grey dust that settled where the folds meet the rail"""
    nt = m.node_tree; L = nt.links.new; p = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; src = p.inputs["Base Color"].links[0].from_socket; g = N(nt, "NewGeometry"); sx = N(nt, "SeparateXYZ"); L(g.outputs["Position"], sx.inputs[0]); r = N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); L(sx.outputs[2], r.inputs[0]); r.inputs[1].default_value = 1.42; r.inputs[2].default_value = 1.90
    n = N(nt, "TexNoise", Scale=38.0, Detail=4.0, Roughness=.7); L(g.outputs["Position"], n.inputs["Vector"]); mx = N(nt, "MixRGB"); L(MA(nt, "MULTIPLY", r.outputs[0], MA(nt, "MULTIPLY_ADD", n.outputs[0], 1.1, .1)), mx.inputs[0]); L(src, mx.inputs[1]); mx.inputs[2].default_value = (.30, .285, .26, 1); L(mx.outputs[0], p.inputs["Base Color"])
def traces(top, conc):
    """what the last week left on the glass of the unnamed stores: vinyl letters with gaps, tape corners, a lease board, brown paper"""
    c = ct.coll("SHOPS.CONC.BACK", conc); u = ct.coll("SHOPS.UPPER", top); r = random.Random(91); g = SG(); wh = mat("vinyl_white", LIN("d9d2c2"), .5, 0, .3); rd = mat("vinyl_red", LIN("a2433a"), .5, 0, .3); kr = mat("kraft", LIN("8a6d49"), .85, 0, .5, .25, 3, rgb2=LIN("755a3a"))
    def on_glass(x, y, z, s): return plane((x, s * y, z), (s, 0, 0), (0, 0, 1))
    add_text(g, "WE'RE M VING", "ERASBD.TTF", .13, on_glass(25.62, 6.108, 1.86, -1), g.k(wh), .001, 1.12); add_text(g, "THANK YO", "ERASBD.TTF", .11, on_glass(25.55, 6.108, 1.62, -1), g.k(wh), .001, 1.12)
    add_text(g, "50 YEARS", "GARABD.TTF", .12, on_glass(16.56, 6.108, 2.30, -1), g.k(GOLD()), .001, 1.15); add_text(g, "LOW FAR S", "ERASBD.TTF", .10, on_glass(20.02, 6.108, 2.30, 1), g.k(rd), .001, 1.12)
    for (x, y, z, s, w, h, k) in ((28.70, 6.106, 1.75, -1, .92, 1.9, 3), ):
        for i in range(k): g.sheet(w * .62, h * .55, on_glass(x + (i - 1) * .27, y - .001 * i, z - .25 + r.uniform(-.2, .3), s) @ R(0, 0, r.uniform(-7, 7)), kr, (0, 0, 1, 1), r, curl=.05, nx=8, ny=10, back=kr)
    for x, y, z, s in ((25.2, 6.107, 1.3, -1), (26.7, 6.107, 1.7, -1), (16.2, 6.107, 1.1, -1), (19.8, 6.107, 1.0, 1)):       # tape corners of a poster that has gone
        for a, b in ((-.19, .29), (.19, .29), (-.19, -.29), (.19, -.29)):
            if r.random() < .8: g.quad(.05, .016, on_glass(x + a, y, z + b, s) @ R(0, 0, 45 if a * b < 0 else -45), mat("tape", LIN("b59b62"), .35, 0, .3))
    g.put("SHOPS_BACK_traces", c); g = SG()
    for key, dx, z, txt in (("TOYS", -1.6, 1.55, "GONE FI HING"), ("OPTIC", 1.2, 1.7, "EYES TES ED"), ("BOOKS", -1.1, 1.6, "LAST CHAPT R"), ("KITCHEN", .8, 1.6, "BASEMENT PR CES"), ("PHOTO", -1.0, 1.7, "SMILE!"), ("LUGGAGE", 1.1, 1.5, "SAFE TRAV LS")):
        nm, s, x0, x1 = ct.UPPER_STORES[key]; add_text(g, txt, "ERASBD.TTF", .20, on_glass((x0 + x1) / 2 + dx, 7.105, ct.Z1 + z, s), g.k(wh), .001, 1.12)
    g.put("SHOPS_UP_traces", u)
class Fixed:
    """random numbers for a sheet whose corner size is chosen by hand"""
    def __init__(s, seed, size): s.r, s.size = random.Random(seed), size
    def uniform(s, a, b): return s.size if a == .16 else s.r.uniform(a, b)
    def random(s): return s.r.random()
def cases(top):
    """three poster cases and a lost-property shelf on the blank upper wall x 36.2 .. 40.6, y +7 (f845 .. f878)"""
    u = ct.coll("SHOPS.UPPER", top); g = SG(); r = random.Random(3); Z = ct.Z1; A_ = mat("alu_frame", (.36, .35, .33), .38, 1, .6)
    for i, (x, k) in enumerate(((36.5, "f_heart"), (37.75, "f_ferry"), (34.5, "f_toll"))):
        M = T((x, 6.99, Z + 1.55)); w, h = .92, 1.34; f = SG(); PL = mat("postlit", img="posters", rough=.5, dust=.15, var=.08, emit=.45, lit=True); at = T((0, -.03, 0)) @ R(0, 1.2 if i == 1 else 0, 0) @ UPR
        # a light box: yellowed diffuser behind the paper, so a loose corner shows light and the rolled paper glows through. The two lit ones have one modest loose corner, the titles stay readable
        f.quad(w - .02, h - .02, T((0, -.0115, 0)) @ UPR, mat("postbox", LIN("efe0bd"), .6, 0, .25, var=.12, emit=.30, lit=True)); BK = mat("postback", LIN("dccfb4"), .8, 0, .2, var=.12, emit=.14, lit=True)
        (f if i == 2 else SG()).sheet(.86, 1.28, at, PL, uvr("posters", k), r, curl=.04, nx=8, ny=10, back=BK, follow=True)      # the other two still draw the same random numbers, so nothing behind them in the list moves
        if i < 2: f.sheet(.86, 1.28, at, PL, uvr("posters", k), Fixed(41 + i, (.24, .19)[i]), curl=.034, nx=8, ny=10, corners=[((0, 1), (1, 1))[i]], back=BK, follow=True)
        o = f.put(f"SHOPS_CASE_{i}", u, M); ct.tag_lamp(o, "ESC", "sign", .35); o["ct_rgb"] = (1, .8, .6); o["ct_fate"] = ("ok", "flutter", "dead")[i]
        g.box((0, -.005, 0), (w, .01, h), BLK(), .002, M)
        for a, b, sx, sz in ((0, h / 2, w + .05, .05), (0, -h / 2, w + .05, .05), (-w / 2, 0, .05, h), (w / 2, 0, .05, h)): g.box((a, -.045, b), (sx, .09, sz), A_, .005, M)
        g.quad(w - .05, h - .05, M @ T((0, -.075, 0)) @ UPR, glass("glass_case", .3))
    M = T((40.98, 6.72, Z)); g.box((0, 0, .72), (.95, .5, .03), OAK(), .006, M); [g.box((a, 0, .36), (.03, .46, .72), OAK(), .004, M) for a in (-.44, .44)]; carton(g, M @ T((-.1, 0, .735)) @ R(0, 0, 7), .56, .36, .26, r=r); k = uvr("signs", "lost"); g.box((0, .265, 1.35), (.98, .015, .16), WHT(), .003, M); quad(g, .96, .12, M @ T((0, .256, 1.35)) @ UPR, g.k(SIGNS()), k)
    shoe(g, M @ T((.32, .0, .735)) @ R(0, 0, 40), r); g.tube(np.array([(-.3, .05, .98), (-.28, .02, 1.12), (-.18, -.03, 1.08), (-.12, -.1, .96), (-.1, -.2, .80)]), .022, mat("fab_scarf", LIN("7c4a44"), .9, 0, .6), M); import arcade; arcade.plush(g, M @ T((-.02, .02, .96)) @ R(-12, 14, -20), mat("toy3", LIN("6b7fb0"), .7, 0, .7), r, .9); g.put("SHOPS_CASES", u)
def build(top, conc): ground(top, conc); upper(top); anchor(top); booth(top); cases(top); traces(top, conc)
