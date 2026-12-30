from props import *
def build(top, conc):
    c = ct.coll("SHOPS.CONC.TV", conc); S, W = frame("TV"); r = random.Random(33); X = lambda x: x - 15.5
    wall = mat("tv_wall", LIN("4f7480"), .7, 0, .35, .18, 1.6, rgb2=LIN("3f5f6c")); fl = carpet_mat("tv_carpet", LIN("2f4a55"), LIN("24363f"))
    room("TV", c, wall, fl, lights=[(18.3, 7.6, "on"), (13.4, 9.6, "dead"), (15.6, 10.2, "on"), (18.0, 10.4, "bare"), (16.8, 12.0, "hang")], ev="TV", back=mat("tv_back", LIN("6b5f52"), .7, 0, .35, .2, 1.5))
    g = SG(); car = carpet_mat("riser_carpet", LIN("3a4650"), LIN("2a333c")); pl = json.load(open(HERE + "/placement.json"))["placements"]; Z = [.34, .90, 1.46, 2.02]; Y = [7.12, 7.26, 7.40, 7.54]; xa, xb = 12.44, 17.70
    # stepped carpeted risers for the 28 sets, uprights, back board, cables behind
    for i, (z, y) in enumerate(zip(Z, Y)):
        y0 = y - .29 - 6.2; g.box((X((xa + xb) / 2), y0 + .33, z - .015), (xb - xa, .66, .03), car, .008, S); g.box((X((xa + xb) / 2), y0 + .006, z - .035), (xb - xa, .014, .055), mat("alu_edge", (.42, .41, .39), .32, 1, .6), .002, S)
        for q in range(8):
            if i: g.box((X(12.86 - .3675 + .735 * q), y0 + .36, (z + Z[i - 1]) / 2), (.022, .56, z - Z[i - 1] - .03), car, .004, S)
        for q in range(7):
            if r.random() < .8: tag(g, S @ T((X(12.86 + .735 * q + r.uniform(-.2, .2)), y0 - .004, z - .03)) @ R(0, r.uniform(-9, 9), 0) @ UPR, r.choice(["p_$2", "p_AS IS", "p_70% OFF", "p_LAST ONE", "p_50% OFF"]), .13)
    g.box((X((xa + xb) / 2), .60, .15), (xb - xa, .60, .30), car, .01, S); g.box((X((xa + xb) / 2), 1.92, 1.35), (xb - xa, .03, 2.7), BLK(), .004, S)
    for x in (xa, xb): g.box((X(x), 1.25, 1.30), (.05, 1.35, 2.6), mat("tv_side", LIN("2a3a44"), .5, 0, .6), .01, S)
    g.box((X((xa + xb) / 2), 1.62, 2.68), (xb - xa, .55, .03), car, .008, S); g.box((X((xa + xb) / 2), 1.34, 2.80), (xb - xa, .02, .22), mat("tv_side", LIN("2a3a44"), .5, 0, .6), .003, S); add_text(g, "THIS WEEK ONLY", "ERASBD.TTF", .15, S @ T((X(15.0), 1.326, 2.79)) @ UPR, g.k(WHT()), .004, 1.2)
    # window floor between glass and wall: a carton, cassettes, a remote, a camcorder on a tripod
    carton(g, S @ T((X(12.35), .28, .0)) @ R(0, 0, 14), .34, .26, .42, r=r); litter(g, S, X(15.2), .24, r, 14, (2.4, .10), ("vhs", "tag", "receipt", "paper"))
    P = S @ T((X(18.0), 1.55, 0))
    # returns box and the counter with rewinder, bell, name badge, bent lamp
    P = S @ T((X(18.72), 2.7, 0)) @ R(0, 0, -90);
    cb = mat("tv_counter", LIN("3d6470"), .5, 0, .6); P = S @ T((X(18.15), 3.7, 0)); g.box((0, 0, .5), (1.5, .55, 1.0), cb, .01, P); g.box((0, -.02, 1.015), (1.6, .66, .035), LAM(), .008, P); quad(g, .62, .31, P @ T((-.28, -.281, .62)) @ UPR, g.k(SMALL()), uvr("small", "bekind")); register(g, P @ T((.45, .03, 1.03)) @ R(0, 0, -6))
    g.box((-.25, 0, 1.07), (.22, .16, .07), BLK(), .012, P); g.box((-.25, -.01, 1.112), (.19, .105, .012), CLR(), .004, P); cased(g, .105, .19, .027, P @ T((-.55, -.08, 1.047)) @ R(0, 0, 20), g.k(VHS()), g.k(BLK()), uvr("vhs", "vhs5")); cased(g, .105, .19, .027, P @ T((-.56, -.07, 1.075)) @ R(0, 0, 64), g.k(VHS()), g.k(BLK()), uvr("vhs", "vhs9"))
    P = S @ T((X(18.86), 1.45, 0)) @ R(0, 0, -90); g.box((0, 0, .55), (.6, .26, 1.1), cb, .01, P); g.box((0, -.134, .86), (.42, .012, .09), BLK(), .002, P); quad(g, .5, .25, P @ T((0, -.135, 1.0 - .36)) @ UPR, g.k(SMALL()), uvr("small", "returns"))
    # rental shelves on the back and side walls: stepped, a few sun-faded clamshells left, the rest empty with labels
    sh = mat("tv_shelf", LIN("8d867a"), .5, 0, .8)
    for (M, w) in ((S @ T((-1.4, 6.45, 0)), 4.0), (S @ T((W / 2 - .06, 4.9, 0)) @ R(0, 0, -90), 2.2), (S @ T((.7, 4.4, 0)) @ R(0, 0, 4), 2.4)):
        for j in range(5):
            z = .30 + j * .38; g.box((0, -.10 + j * .008, z), (w, .20, .018), sh, .003, M); g.box((0, -.198 + j * .008, z + .012), (w, .008, .04), sh, .002, M); x = -w / 2 + .1
            while x < w / 2 - .1:
                if r.random() < .34:
                    for v in range(r.randint(1, 3)): cased(g, .125, .205, .030, M @ T((x, -.15 + v * .034, z + .115)) @ R(0, r.uniform(-3, 3) if r.random() < .85 else r.uniform(-26, 26), 0) @ R(80, 0, 0), g.k(VHS()), g.k(BLK()), uvr("vhs", f"vhs{r.randint(0, 23)}"))
                x += .145 + r.random() * .03
        for sx in (-1, 1): g.box((sx * w / 2, -.09, 1.05), (.02, .20, 2.1), sh, .003, M)
        g.box((0, .01, 1.05), (w, .012, 2.1), sh, .002, M)
    # film posters in cheap frames
    for i, (M, k) in enumerate([(S @ T((W / 2 - .03, .95, 1.75)) @ R(0, 0, -90), "f_ferry"), (S @ T((W / 2 - .03, 2.5, 1.85)) @ R(0, 0, -90), "f_robot"), (S @ T((-1.9, 6.52, 2.45)), "f_snow"), (S @ T((-.9, 6.52, 2.45)), "f_heart"), (S @ T((.1, 6.52, 2.45)), "f_city"), (S @ T((2.2, 6.52, 1.75)), "f_toll"), (S @ T((-W / 2 + .03, 3.4, 1.8)) @ R(0, 0, 90), "f_road2")]):
        w = .62; T_ = M @ R(0, r.uniform(-2.5, 2.5) if i != 1 else 9, 0); poster(g, T_, k, r, w, curl=.02)
        for a, b, sx, sz in ((0, w * .77, w + .05, .025), (0, -w * .77, w + .05, .025), (-w * .52, 0, .025, w * 1.54), (w * .52, 0, .025, w * 1.54)): g.box((a, -.014, b), (sx, .02, sz), BLK(), .003, T_)
    # cardboard standee that lost its balance, step ladder, floor litter
    P = S @ T((X(17.95), 1.95, .07)) @ R(0, 0, 14) @ R(-8, 0, 0); cased(g, .6, .9, .006, P @ T((0, 0, .62)) @ UPR, g.k(POSTERS()), g.k(CARD()), uvr("posters", "f_robot")); g.box((0, .004, .1), (.5, .006, .3), CARD(), .001, P); g.box((0, .16, .3), (.2, .006, .7), CARD(), .001, P, R(22, 0, 0))
    litter(g, S, X(18.3), .9, r, 14, (.45, .7), ("vhs", "receipt", "paper", "tag")); litter(g, S, X(16.8), 3.2, r, 22, (1.6, 1.2), ("vhs", "receipt", "paper"))
    t = np.linspace(0, 1, 200); ribbon(g, np.stack([X(18.0) + .8 * t + .10 * np.sin(t * 37), .35 + .22 * np.sin(t * 8) + .07 * np.cos(t * 51), .006 + .010 * np.abs(np.sin(t * 47))], 1), .0127, S, mat("magtape", LIN("33211a"), .22, 0, .3))
    # cables from the sets to a power strip
    for q in range(9): x = X(12.9 + q * .55); g.tube(sag((x, .52, .34), (x + r.uniform(-.3, .3), .22, .02), .0, 10) + np.array([0, 0, 0]), .004, BLK(), S)
    g.box((X(15.6), .2, .02), (.62, .06, .04), WHT(), .006, S, R(0, 0, 4)); g.put("SHOPS_TV_dressing", c)
    wallneon(c, "SHOPS_TV_wall", "REPAIRS", .22, S, 2.35, 6.50, 2.45, "orange", "TV", dead=(2,)); desklamp(c, "SHOPS_TV_lamp", S @ T((X(17.62), 3.75, 1.03)) @ R(0, 0, -20), "TV", shade=RED())
    shopglass(c, "TV", [(12.08, 13.56, .10, 2.86), (13.56, 15.04, .10, 2.86), (15.04, 16.52, .10, 2.86), (16.52, 17.84, .10, 2.86), (17.84, 18.94, 2.24, 2.86)], 1, dirt=.05, ior=1.38)
    door_leaf(c, "SHOPS_TV_door", (18.90, 6.14), -1.0, -64, 1, r, stickers=[("hours", .5, 1.42, .32, 2)])
    n = SG()
    for k, x, z, w, a in (("closing", 17.2, 1.25, .34, 4), ("p_70% OFF", 12.75, .42, .42, -5), ("sale", 14.3, .36, .46, 3)): n.sheet(w, w / 2, plane((x, 6.112, z), (1, 0, 0), (0, 0, 1)) @ R(0, 0, a), SMALL(), uvr("small", k), r, curl=.03, nx=6, ny=4)
    n.put("SHOPS_TV_notes", c); track(c, "TV", 8.6, [17.9, 18.5], 1, ev="TV", power=.8); track(c, "TVb", 11.6, [13.6, 15.6, 17.4], 1, ev="TV", dead=(1,))
