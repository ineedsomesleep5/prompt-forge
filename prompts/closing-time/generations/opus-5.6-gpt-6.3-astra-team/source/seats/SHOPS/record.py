from props import *
def player(c, M):
    """portable record player with the lid up: a warped record goes round, the arm sits in the last groove. pivot SHOPS_pivot_VINYL"""
    g = SG(); red = mat("case_red", LIN("8c3a34"), .55, 0, .45, .2, 9, rgb2=LIN("6e2a28")); cr = mat("case_cream", LIN("cdbf9f"), .5, 0, .4); w, d, h = .40, .32, .11
    g.box((0, 0, h / 2), (w, d, h), red, .008, M); g.box((0, 0, h + .002), (w - .02, d - .02, .006), cr, .002, M); L_ = M @ T((0, d / 2, h)) @ R(-14, 0, 0); g.box((0, .025, d / 2), (w, .05, d), red, .008, L_); g.box((0, -.002, d / 2), (w - .03, .006, d - .03), cr, .002, L_)
    for x in (-.13, .13): g.box((x, -d / 2 - .003, h * .72), (.03, .006, .04), CHR(), .002, M)
    g.box((0, -d / 2 - .004, h * .40), (.20, .004, .05), BLK(), .001, M); [g.lathe([(.0001, .014), (.011, .014), (.012, 0)], WHT(), M @ T((.148 + .0, -.115 + q * .036, h + .004)), 14) for q in range(2)]
    a = np.array([(.150, .105, h + .035), (.148, .06, h + .036), (.128, -.02, h + .030), (.068, -.068, h + .021)]); g.tube(neon.smooth(a, .01), .0036, CHR(), M, 8); g.lathe([(.0001, .040), (.016, .040), (.018, 0)], CHR(), M @ T((.150, .105, h + .004)), 14); g.box(tuple(a[-1] + (-.006, -.006, -.002)), (.016, .026, .010), BLK(), .002, M, R(0, 0, -45)); g.put("SHOPS_RECORD_player", c)
    pv = bpy.data.objects.new("SHOPS_pivot_VINYL", None); c.objects.link(pv); P = M @ T((-.035, 0, h + .008)); pv.location = P.translation
    q = SG(); q.lathe([(.0001, .006), (.105, .006), (.108, 0)], BLK(), None, 36); vn = mat("vinyl", (.012, .012, .013), .22, 0, .12, .1, 30, spec=.7); K = T((0, 0, .011)) @ R(1.6, 0, 0); q.lathe([(.050, .0008), (.146, .0010), (.150, .0), (.146, -.0010)], vn, K, 48); q.lathe([(.0001, .0011), (.050, .0011)], mat("label_a", LIN("d8743c"), .6, 0, .15), K, 32)
    for t0, t1, m in ((0, 150, mat("label_b", LIN("e6d6b0"), .6, 0, .15)), (200, 235, mat("label_c", LIN("2c4a5c"), .6, 0, .15))): t = np.radians(np.linspace(t0, t1, 16)); V = np.vstack([[(0, 0, .0016)], np.stack([.046 * np.cos(t), .046 * np.sin(t), np.full(16, .0016)], 1)]); q.add(V, np.array([(0, k + 1, k + 2) for k in range(15)]), q.k(m), M=K)
    q.lathe([(.0001, .018), (.003, .016), (.003, .006)], CHR(), None, 10); o = q.put("SHOPS_RECORD_vinyl", c); o.parent = pv
    e = ct.events(id="RECORD")[0]; f0 = e["frame"] + 12; f1 = e.get("end") or ct.F_END; w_ = math.radians(200) / ct.FPS; a_ = 0.0
    for f in range(f0, f0 + 25): a_ -= w_ * ((f - f0) / 24); pv.rotation_euler.z = a_; pv.keyframe_insert("rotation_euler", index=2, frame=f)
    a_ -= w_ * (f1 - f0 - 24); pv.rotation_euler.z = a_; pv.keyframe_insert("rotation_euler", index=2, frame=f1)
    for k in range(1, 13): a_ -= 3 * w_ * (1 - k / 12); pv.rotation_euler.z = a_; pv.keyframe_insert("rotation_euler", index=2, frame=f1 + 3 * k)
    linear(pv.animation_data)
def build(top, conc):
    c = ct.coll("SHOPS.CONC.RECORD", conc); S, W = frame("RECORD"); r = random.Random(21); X0, X1 = 8.9, 15.3
    wall = mat("rec_wall", LIN("6d4a63"), .75, 0, .35, .18, 1.6, rgb2=LIN("5a4057")); fl = carpet_mat("rec_carpet", LIN("4a4350"), LIN("38323e")); back = mat("rec_back", LIN("3a3346"), .7, 0, .35, .2, 1.5)
    room("RECORD", c, wall, fl, lights=[(10.0, -7.8, "dead"), (12.0, -8.4, "on"), (14.2, -8.4, "bare"), (10.6, -10.6, "on"), (13.4, -10.8, "hang"), (12.1, -12.0, "on")], ev="RECORD", back=back)
    # local coordinates from here on: lx = 12.1 - x, ly = depth behind the wall
    g = SG(); lx = lambda x: 12.1 - x; car = carpet_mat("rec_plinth", LIN("6a3550"), LIN("4c2a40"))
    # window platform x 9.05..13.05
    g.box((lx(11.05), .50, .19), (3.96, .98, .38), car, .01, S); g.box((lx(11.05), .005, .19), (4.0, .02, .38), STL(), .003, S)
    # hanging posters behind the glass, on fishing line, sun side bleached
    for x, z, k, w in ((9.55, 1.72, "comet", .60), (11.35, 1.55, "static", .62), (12.35, 1.86, "clerks", .56), (12.60, 1.02, "orchard", .42)):
        P = S @ T((lx(x), .86 if z > 1.2 else .55, z)) @ R(0, 0, r.uniform(-7, 7)); poster(g, P, k, r, w, curl=.06)
        for q in (-.45, .45): g.rod((lx(x) + q * w, .86 if z > 1.2 else .55, z + w * .74), (lx(x) + q * w * .9, .86, 2.98), .0007, WHT(), S, 3)
    # LPs and longboxes on little easels, some fallen
    for x, y, k in ((9.35, .35, 3), (9.85, .55, 11), (10.95, .32, 7), (11.75, .40, 19), (12.15, .62, 28), (12.8, .3, 33)):
        fall = r.random() < .3; P = S @ T((lx(x), y, .385)) @ R(0, 0, r.uniform(-22, 22));
        if fall: cased(g, .31, .31, .004, P @ T((0, 0, .004)), g.k(COVERS()), g.k(PAPERBACK()), uvr("covers", f"cd{k}"))
        else: cased(g, .31, .31, .004, P @ T((0, .05, .155)) @ R(90 - 13, 0, 0), g.k(COVERS()), g.k(PAPERBACK()), uvr("covers", f"cd{k}")); g.rod((0, .20, 0), (0, .085, .2), .003, BLK(), P); g.box((0, .02, .008), (.12, .04, .012), BLK(), .002, P)
    cards(g, lx(10.75), lx(10.15), .30, .382, S, r, 5, m=COVERS()); divider(g, lx(10.45), .28, .39, S, "p_2 for $1", r, .2, .16); tag(g, S @ T((lx(11.2), .08, .47)) @ R(-14, 0, 6) @ UPR, "p_70% OFF", .30)
    # a dead spider plant in its pot
    P = S @ T((lx(9.2), .72, .38)); g.lathe([(.0001, .0), (.07, 0), (.095, .16), (.10, .16), (.085, .15), (.0001, .14)], mat("terracotta", LIN("8a4a34"), .8, 0, .6), P, 18)
    for q in range(38): a = r.uniform(0, 6.28); L = r.uniform(.14, .34); t = np.linspace(0, 1, 9); ribbon(g, np.stack([np.cos(a) * L * t, np.sin(a) * L * t, .15 + L * .7 * t - L * 1.25 * t * t], 1), .009, P, mat("deadleaf", LIN("7a6238"), .8, 0, .4))
    player(c, S @ T((lx(12.35), .40, .382)) @ R(0, 0, 32))
    # record neon hanging in the window
    M = face_(lx(10.35), .16, 2.02, S)
    neon.sign("SHOPS_RECORD_disc", [neon.circle(0, 0, .36), neon.circle(0, 0, .30)], "magenta", "RECORD_DISC", c, M, r=.009, lift=.05); neon.sign("SHOPS_RECORD_disc2", [neon.circle(0, 0, .23), neon.circle(0, 0, .085)], "magenta", "RECORD_DISC", c, M, r=.008, lift=.05)["ct_lamp"] = 0
    neon.sign("SHOPS_RECORD_note", [[p * 1.0 for p in _note(.34)]], "cyan", "RECORD_NOTE", c, M, r=.009, lift=.085)
    bb = SG(); bb.box((0, 0, -.004), (.86, .86, .008), CLR(), .002, M) if False else None
    for a in range(3): t = math.radians(90 + a * 120); g.rod((lx(10.35) + .40 * math.cos(t), .165, 2.02 + .40 * math.sin(t)), (lx(10.35), .165, 2.02), .005, BLK(), S)
    g.tube(neon.to3(neon.circle(0, 0, .40, None, 0)), .006, BLK(), M)
    for q in (-.25, .25): g.rod((lx(10.35) + q, .165, 2.33), (lx(10.35) + q, .165, 2.98), .0025, CHR(), S)
    neon.transformer("SHOPS_RECORD_wtr", c, S @ T((lx(10.95), .30, .385)) @ R(0, 0, 12))
    for q, (a, b) in enumerate(((10.55, 10.89), (10.15, 11.03))):          # high-voltage leads hang straight down from the sign and lie in a loop on the window floor
        P = [(lx(a), .175, 1.70), (lx(a) - .01, .185, 1.30), (lx(a + .02), .20, .80), (lx(a + .05), .215, .46), (lx(a + .13), .20, .394), (lx(a + .27), .17, .392), (lx((a + b) / 2 + .2), .20 + .03 * q, .392), (lx(b - .02), .33, .42), (lx(b), .31, .50)]
        neon.cable(f"SHOPS_RECORD_wtr_gto{q}", neon.smooth(np.array([S @ Vector(p) for p in P]), .02), c, .0042)
    # browsers in rows across the shop, seen over each other
    G = ["g_ROCK A-F", "g_ROCK G-M", "g_ROCK N-Z", "g_JAZZ", "g_SOUL", "g_COUNTRY", "g_IMPORTS", "g_USED $3", "p_$5", "p_$2"]
    for x, y, w, rz in ((10.45, 1.75, 2.2, 2), (14.35, 2.15, 1.5, -4), (12.45, 3.0, 2.4, -1), (9.85, 3.5, 1.5, 3), (14.2, 3.9, 1.7, 1)): gondola(g, S @ T((lx(x), y, 0)) @ R(0, 0, rz), w, r, G, 5 if y < 3 else 3)
    # listening post
    P = S @ T((lx(12.55), 1.62, 0)) @ R(0, 0, -12); bd = mat("post_black", LIN("222026"), .4, 0, .8); g.box((0, .10, .52), (.34, .20, 1.04), bd, .01, P); g.box((0, .02, 1.16), (.44, .06, .34), bd, .01, P, R(-28, 0, 0)); F = P @ T((0, .02, 1.16)) @ R(-28, 0, 0); g.quad(.40, .20, F @ T((0, -.0315, .05)) @ UPR, SMALL(), uvr("small", "listen"))
    for q in range(3):
        for b in range(4): g.box((-.13 + q * .13 + (b - 1.5) * .022, -.034, -.10), (.016, .01, .012), WHT(), .002, F)
        l = Geo(); lathe(l, [(.0001, .006), (.004, .005), (.005, 0)], 0, 8); import lampmat; o = l.obj(f"SHOPS_RECORD_led_{q}", c, [lampmat.led((1, .05, .01) if q != 1 else (.05, 1, .1), 6.0)], F @ T((-.13 + q * .13, -.032, -.065)) @ UPR); ct.tag_lamp(o, "LISTEN", "led", .05); o["ct_lamp"] = 0
    for q, dz in ((-1, 0), (1, -.04)): H = P @ T((q * .235, .03, 1.02 + dz)) @ R(0, q * 8, 90); g.rod((q * .17, .03, 1.12 + dz), (q * .26, .03, 1.14 + dz), .006, CHR(), P); headphones(g, H); coil(g, (q * .235, .01, .98 + dz), (q * .12, -.01, .86), P, BLK())
    # cash desk at the back with the spilled receipt roll
    P = S @ T((lx(11.5), 4.7, 0)); g.box((0, 0, .5), (2.1, .6, 1.0), mat("desk", LIN("5b3f58"), .5, 0, .6), .01, P); g.box((0, 0, 1.015), (2.2, .70, .035), LAM(), .008, P); register(g, P @ T((.45, .02, 1.03)) @ R(0, 0, 8)); t = np.linspace(0, 1, 60)
    ribbon(g, np.stack([.30 - 1.05 * t + .05 * np.sin(t * 11), -.05 - .29 * np.minimum(1, t * 1.6) + .04 * np.sin(t * 7), 1.05 + .28 * np.exp(-t * 14) + .012 * np.abs(np.sin(t * 24))], 1), .058, P, SMALL(), uvr("small", "receipt")); ribbon(g, np.stack([-.75 - .02 * np.sin(t * 9), -.345 - .03 * t, 1.04 - .86 * t], 1), .058, P, SMALL(), uvr("small", "receipt"), up=(0, 1, 0)); quad(g, .5, .25, P @ T((-.35, -.306, .62)) @ UPR, g.k(SMALL()), uvr("small", "closing")); tag(g, P @ T((.95, -.306, .8)) @ UPR, "p_AS IS", .2)
    carton(g, P @ T((-.75, .05, 1.035)) @ R(0, 0, 14), .34, .26, .2, r=r); g.box((-.2, .1, 1.05), (.09, .03, .008), WHT(), .002, P)
    # walls: slatwall with hooks, face-out sleeves, posters above. Local left wall = high x
    for sx, mm in ((-1, S @ T((-W / 2 + .03, 3.2, 0)) @ R(0, 0, 90)), (1, S @ T((W / 2 - .03, 3.2, 0)) @ R(0, 0, -90))):
        slatwall(g, 5.6, 1.5, mm, mat("slat", LIN("8a7a6c"), .5, 0, .6), .55); ks = ["dialtone", "gravity", "parade", "comet2", "orchard", "shapes3", "clerks"]; r.shuffle(ks)
        for i in range(5): poster(g, mm @ T((-2.2 + i * 1.12 + r.uniform(-.1, .1), -.012, 2.48 - r.uniform(0, .06))), ks[i], r, r.choice((.52, .58)))
        for i in range(17):
            for j in range(4):
                if r.random() < .52: continue
                q = mm @ T((-2.65 + i * .325 + r.uniform(-.03, .03), -.03, .72 + j * .36)); g.rod((0, 0, .1), (0, -.13, .11), .003, CHR(), q)
                for v in range(r.randint(1, 4)): cased(g, .142, .125, .0104, q @ T((0, -.02 - v * .013, .03)) @ R(0, r.uniform(-7, 7), 0) @ UPR, g.k(COVERS()), g.k(CLR()), uvr("covers", f"cd{r.randint(0, 47)}"))
    mm = S @ T((0, 6.55, 0)); slatwall(g, 3.6, 1.7, mm @ T((1.2, 0, 0)), mat("slat", LIN("8a7a6c"), .5, 0, .6), .6)
    for i in range(6): poster(g, mm @ T((-2.9 + i * .72, -.03, 2.35 + r.uniform(-.1, .1))), ["static", "f_city", "gravity", "clerks", "dialtone", "comet"][i], r, .56)
    # genre signs on chains, one hanging by one end
    for i, (x, y, k) in enumerate(((10.3, 2.2, "g_ROCK A-F"), (12.6, 3.3, "g_SOUL"), (14.4, 2.6, "g_IMPORTS"), (11.4, 4.2, "g_JAZZ"))):
        P = S @ T((lx(x), y, 2.42)) @ R(0, 0 if i != 2 else 24, r.uniform(-14, 14)); g.box((0, 0, 0), (.62, .008, .31), WHT(), .002, P)
        for sy in (-1, 1): quad(g, .60, .30, P @ R(0, 0, 0 if sy < 0 else 180) @ T((0, -.0046, 0)) @ UPR, g.k(SMALL()), uvr("small", k))
        for q in ((-.28, .28) if i != 2 else (-.28,)): g.rod((q, 0, .155), (q, 0, .58), .0016, CHR(), P, 4)
    # floor: cases, paper, a loop of cassette tape pulled out across the entrance
    litter(g, S, lx(13.9), 1.0, r, 16, (1.0, .8), ("receipt", "cd", "tag", "paper")); litter(g, S, lx(12), 3.6, r, 30, (2.6, 1.9), ("receipt", "cd", "tag", "paper", "cd")); t = np.linspace(0, 1, 260); ribbon(g, np.stack([lx(14.3) + 1.5 * t + .16 * np.sin(t * 41) * (1 - t) + .05 * np.sin(t * 90), .55 + .32 * np.sin(t * 9) + .10 * np.cos(t * 57), .006 + .012 * np.abs(np.sin(t * 61)) + .02 * np.exp(-((t - .5) / .05) ** 2)], 1), .0045, S, mat("magtape", LIN("33211a"), .22, 0, .3))
    for k in range(3): carton(g, S @ T((lx(9.35 + k * .1), 5.3 + k * .1, k * .30)) @ R(0, 0, 8 - k * 9), .46, .36, .29, k == 2, r)
    g.put("SHOPS_RECORD_dressing", c)
    wallneon(c, "SHOPS_RECORD_wall", "SOUND", .30, S, lx(13.0), 6.50, 2.38, "cyan", "RECORD", dead=(3,)); desklamp(c, "SHOPS_RECORD_lamp", S @ T((lx(10.75), 4.7, 1.03)) @ R(0, 0, 20), "RECORD")
    # frontage: three panes, a door pair with one leaf open and the keys in its lock
    shopglass(c, "RECORD", [(9.0, 10.36, .42, 2.86), (10.36, 11.72, .42, 2.86), (11.72, 13.06, .42, 2.86), (13.06, 15.24, 2.24, 2.86)], -1)
    door_leaf(c, "SHOPS_RECORD_door_open", (15.2, -6.14), -1.04, 78, -1, r, keys=True, stickers=[("hours", .52, 1.42, .34, 0)]); door_leaf(c, "SHOPS_RECORD_door_shut", (13.10, -6.14), 1.04, -6, -1, r)
    n = SG();
    for k, x, z, w, a, y in (("closing", 12.35, 1.30, .36, -5, 6.112), ("sale", 9.75, .80, .50, 3, 6.112), ("p_50% OFF", 10.9, .72, .34, -8, 6.112), ("hours", 13.62, 1.42, .30, 1, 6.10)): n.sheet(w, w / 2, plane((x, -y, z), (-1, 0, 0), (0, 0, 1)) @ R(0, 0, a), SMALL(), uvr("small", k), r, curl=.03, nx=6, ny=4)
    n.put("SHOPS_RECORD_notes", c); spinner(c, r); track(c, "RECORD", 6.55, [9.7, 11.2, 12.6, 14.2], -1, dead=(2,)); track(c, "RECORDb", 10.2, [10.6, 12.6], -1, ev="RECORD", power=1.2)
def face_(x, y, z, S): return S @ plane((x, y, z), (1, 0, 0), (0, 0, 1))
def _note(k): return [np.vstack([neon.fillet([(.20 * k, -.36 * k), (.20 * k, .5 * k), (.34 * k, .30 * k), (.50 * k, .16 * k), (.46 * k, -.04 * k)], .05 * k)]), neon.arc(.04 * k, -.38 * k, .16 * k, .115 * k, 8, 345)]
def spinner(c, r):
    """four-sided cassette tower on a turning base, half empty"""
    e = bpy.data.objects.new("SHOPS_pivot_SPINNER", None); c.objects.link(e); e.location = (13.70, -7.15, 0); g = SG(); b = SG(); b.lathe([(.0001, .05), (.24, .045), (.27, .02), (.27, 0)], BLK(), None, 24); b.lathe([(.03, .05), (.03, .12)], CHR(), None, 12); o = b.put("SHOPS_RECORD_spinner_foot", c); o.location = e.location
    g.lathe([(.0001, .12), (.2, .12), (.2, .135), (.0001, .135)], BLK(), None, 24); wb = mat("wire_white", LIN("b9b3a2"), .45, 0, .7); ks = [f"cd{i}" for i in range(48)]
    for q in range(4):
        F = R(0, 0, q * 90); g.box((0, -.135, .92), (.27, .008, 1.56), wb, .002, F)
        for j in range(13):
            z = .19 + j * .118; g.box((0, -.155, z), (.27, .036, .004), wb, .001, F, R(8, 0, 0)); g.rod((-.135, -.175, z + .018), (.135, -.175, z + .018), .0018, wb, F, 5)
            for i in range(2):
                if r.random() < .55: cased(g, .109, .069, .016, F @ T((-.062 + i * .124 + r.uniform(-.004, .004), -.158, z + .037)) @ R(0, r.uniform(-3, 3) if r.random() < .8 else 14, 0) @ R(82, 0, 0), g.k(COVERS()), g.k(CLR()), uvr("covers", r.choice(ks)))
    g.box((0, 0, 1.80), (.30, .30, .20), mat("spinner_top", LIN("7c2f52"), .5, 0, .8), .006)
    for q in range(4): quad(g, .28, .14, R(0, 0, q * 90) @ T((0, -.1515, 1.80)) @ UPR, g.k(SMALL()), uvr("small", "p_2 for $1"))
    o = g.put("SHOPS_RECORD_spinner", c); o.parent = e
