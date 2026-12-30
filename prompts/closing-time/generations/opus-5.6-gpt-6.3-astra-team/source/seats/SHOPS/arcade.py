from props import *
def uvcarpet():
    """ultraviolet carpet: the pattern glows only where the black light reaches and no dust lies"""
    m = bpy.data.materials.get("SHOPS_uvcarpet")
    if m: return m
    m = mat("uvcarpet", img="carpet", rough=.95, dust=0, var=.2, extension="REPEAT", spec=.1); nt = m.node_tree; L = nt.links.new; p = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; t = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    uv = N(nt, "TexCoord"); mp = N(nt, "Mapping"); L(uv.outputs["UV"], mp.inputs[0]); mp.inputs["Scale"].default_value = (1 / 2.4, 1 / 2.4, 1); L(mp.outputs[0], t.inputs["Vector"])
    g = N(nt, "NewGeometry"); n = N(nt, "TexNoise", Scale=1.7, Detail=5.0, Roughness=.62); L(g.outputs["Position"], n.inputs["Vector"]); r = N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); L(n.outputs[0], r.inputs[0]); r.inputs[1].default_value = .40; r.inputs[2].default_value = .60
    L(t.outputs[0], p.inputs["Emission Color"])
    # thirty years of feet: a dark path from the entrance through the tunnel, a branch to the machines and one to the change machine
    sx = N(nt, "SeparateXYZ"); L(g.outputs["Position"], sx.inputs[0]); wb = N(nt, "TexNoise", Scale=.9, Detail=2.0); L(g.outputs["Position"], wb.inputs["Vector"]); off = MA(nt, "MULTIPLY_ADD", wb.outputs[0], 1.3, -.65)
    def band(v, c0, w): a = MA(nt, "ABSOLUTE", MA(nt, "ADD", MA(nt, "SUBTRACT", v, c0), off)); q = N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); L(a, q.inputs[0]); q.inputs[1].default_value = w * .45; q.inputs[2].default_value = w; q.inputs[3].default_value = 0; q.inputs[4].default_value = 1; return q.outputs[0]
    path = MA(nt, "MULTIPLY", MA(nt, "MULTIPLY", band(sx.outputs[0], 25.2, .62), band(sx.outputs[1], 9.35, .50)), band(sx.outputs[1], 6.75, .42))       # 0 on the worn track
    keep = MA(nt, "MULTIPLY_ADD", path, .80, .20); cl = r.outputs[0]                                                      # cl = 1 where no dust lies
    st = N(nt, "TexNoise", Scale=26.0, Detail=3.0, Roughness=.7); L(g.outputs["Position"], st.inputs["Vector"]); gr = N(nt, "MapRange"); L(st.outputs[0], gr.inputs[0]); gr.inputs[1].default_value = .36; gr.inputs[2].default_value = .62; gr.inputs[3].default_value = .25; gr.inputs[4].default_value = 1
    base = p.inputs["Base Color"].links[0].from_socket; w1 = N(nt, "MixRGB"); L(MA(nt, "SUBTRACT", 1.0, keep), w1.inputs[0]); L(base, w1.inputs[1]); w1.inputs[2].default_value = (.030, .026, .030, 1)
    d1 = N(nt, "MixRGB"); L(MA(nt, "MULTIPLY", MA(nt, "SUBTRACT", 1.0, cl), .62), d1.inputs[0]); L(w1.outputs[0], d1.inputs[1]); d1.inputs[2].default_value = (.17, .16, .15, 1); L(d1.outputs[0], p.inputs["Base Color"])
    s = MA(nt, "MULTIPLY", MA(nt, "MULTIPLY", MA(nt, "MULTIPLY", MA(nt, "MULTIPLY_ADD", cl, .19, .012), keep), gr.outputs[0]), ct.lit_node(nt).outputs["Fac"]); L(s, p.inputs["Emission Strength"]); return m
def build(top, conc):
    c = ct.coll("SHOPS.CONC.ARCADE", conc); S, W = frame("ARCADE"); r = random.Random(44); X = lambda x: x - 25.5
    wall = mat("arc_wall", LIN("241b46"), .7, 0, .3, .2, 1.4, rgb2=LIN("19122f")); mural = wall
    ob, _ = room("ARCADE", c, wall, BLK(), lights=[(23.0, 9.0, "dead"), (26.4, 8.4, "dead"), (24.6, 11.4, "dead")], ev="ARCADE", missing=.2, back=mat("arc_back", LIN("2a1b52"), .7, 0, .3, .2, 1.5))
    f = Geo(); x0, x1 = 22.0, 29.0; nx, ny = 28, 26; xs, ys = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(6.2, 12.8, ny + 1)); rr = np.random.default_rng(3); Zc = .005 + .003 * np.sin(xs * 3.1) * np.sin(ys * 2.3); k = (np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)).ravel(); F = np.stack([k, k + 1, k + 2 + nx, k + 1 + nx], 1); P = np.stack([xs, ys, Zc], -1).reshape(-1, 3); f.add(P, F, 0, uv=P[F].reshape(-1, 3)[:, :2], smooth=True); o = f.obj("SHOPS_ARCADE_carpet", c, [uvcarpet()]); ct.tag_lamp(o, "ARCADE", "sign", .15); o["ct_lamp"] = 0; o["ct_rgb"] = (.3, .1, 1)
    g = SG(); dk = mat("arc_black", LIN("14121c"), .38, 0, .7)
    # black-light tubes along the ceiling
    import lampmat
    for i, (x, y) in enumerate(((23.6, 8.3), (26.6, 9.0), (25.2, 11.2), (28.2, 11.0))):
        g.box((X(x), y - 6.2, 2.93), (1.26, .09, .06), WHT(), .006, S); q = Geo(); sweep(q, [(-.58, 0, 0), (.58, 0, 0)], .013, 0, 10); o = q.obj(f"SHOPS_ARCADE_uv_{i}", c, [neon.mat_tube("violet")], T((x, y, 2.875))); ct.tag_lamp(o, "ARCADE", "neon", .9); o["ct_rgb"] = (.22, .05, 1.0)
    # tunnel: four free-standing hoops in black channels, one colour each
    for i, (col, y) in enumerate((("violet", 6.42), ("green", 6.95), ("orange", 7.48), ("cyan", 8.01))):
        w, h = 2.24 - i * .10, 2.62 - i * .07; cx = 25.18; out = np.vstack([[(-w / 2, 0)], neon.arc(0, h - w / 2, w / 2, None, 180, 0, 26), [(w / 2, 0)]]); M = plane((cx, y, 0), (1, 0, 0), (0, 0, 1))
        for o_, z0 in ((.0, .0),):
            inn = out * np.array([(w - .22) / w, (h - .11) / h]); n = len(out); q = Geo(); i0 = np.arange(n - 1)
            for zf in (.05, -.05): q.add(np.vstack([np.c_[out, np.full(n, zf)], np.c_[inn, np.full(n, zf)]]), np.stack([i0, i0 + 1, i0 + 1 + n, i0 + n], 1)[:, :: (1 if zf < 0 else -1)], 0)
            for C_ in (out, inn): q.add(np.vstack([np.c_[C_, np.full(n, .05)], np.c_[C_, np.full(n, -.05)]]), np.stack([i0, i0 + 1, i0 + 1 + n, i0 + n], 1), 0, smooth=True)
            q.obj(f"SHOPS_ARCADE_hoop_{i}", c, [dk], M)
        mid = out * np.array([(w - .11) / w, (h - .055) / h]); mid[0, 1] = mid[-1, 1] = .16; m1 = mid * np.array([(w - .19) / (w - .11), 1]) + (0, -.03)
        neon.sign(f"SHOPS_ARCADE_tunnel_{i}", [[neon.resample(mid, .03)[:, :2]]], col, f"ARCADE_TUNNEL_0{i+1}", c, M, r=.0095, lift=.078, back=.05, boots=False, power=1.0, seed=i, posts=False, step=.03)
    # change machine, token sign, wall phone height things right of the claw
    P = S @ T((X(28.35), .62, 0)) @ R(0, 0, 4); g.box((0, 0, .85), (.62, .5, 1.7), mat("chg_blue", LIN("2c3f7a"), .45, .2, .6), .015, P); g.box((0, -.255, 1.25), (.50, .012, .56), STL(), .004, P); g.box((-.08, -.264, 1.18), (.16, .012, .05), BLK(), .003, P); g.box((0, -.262, .62), (.30, .02, .14), BLK(), .006, P); g.box((0, -.264, .92), (.09, .02, .16), CHR(), .004, P); quad(g, .5, .25, P @ T((0, -.263, 1.41)) @ UPR, g.k(SMALL()), uvr("small", "tokens")); tag(g, P @ T((.12, -.266, 1.04)) @ R(0, 7, 0) @ UPR, "p_AS IS", .16)
    q = SG(); q.box((0, 0, 0), (.56, .10, .26), plastic_("arc_change", LIN("e8c050"), 1.3), .01); add_text(q, "CHANGE", "BAUHS93.TTF", .15, T((0, -.052, 0)) @ UPR, q.k(BLK()), .002); o = q.put("SHOPS_ARCADE_change_top", c, P @ T((0, -.12, 1.86))); ct.tag_lamp(o, "ARCADE", "sign", .4); o["ct_rgb"] = (1, .6, .15)
    # prize counter at the back: glass case with a few faded prizes, shelf wall with plush lumps, sign
    P = S @ T((X(23.6), 4.3, 0)); wd = mat("arc_counter", LIN("402a72"), .45, 0, .6); g.box((0, .1, .25), (2.6, .55, .5), wd, .01, P); g.box((0, .1, .98), (2.64, .60, .03), LAM(), .006, P)
    for x in (-1.3, 0, 1.3): g.box((x, -.17, .74), (.03, .03, .48), CHR(), .003, P)
    g.quad(2.6, .46, P @ T((0, -.18, .74)) @ UPR, glass("glass_case", .3)); g.box((0, .1, .74), (2.5, .42, .012), CLR(), .001, P)
    cols = [mat(f"toy{i}", LIN(h), .7, 0, .7) for i, h in enumerate(("b8543f", "c99a3a", "4d8a70", "6b7fb0", "b06a8c", "a8a090"))]
    for q_ in range(46): x, z = r.uniform(-1.2, 1.2), r.choice((.505, .75)); y = r.uniform(-.08, .24); k = r.randint(0, 3); M = P @ T((x, y, z)) @ R(0, 0, r.uniform(0, 360)); m = r.choice(cols); a = r.uniform(.02, .045)
    # (small prizes: balls, rings, boxes, dinosaurs made of blobs)
    for q_ in range(60):
        x, z, y = r.uniform(-1.2, 1.2), r.choice((.505, .75)), r.uniform(-.08, .26); M = P @ T((x, y, z)) @ R(0, 0, r.uniform(0, 360)); m = r.choice(cols); a = r.uniform(.02, .042); k = r.randint(0, 3)
        if k == 0: g.lathe([(a * math.sin(u), a - a * math.cos(u)) for u in np.linspace(.01, 3.13, 8)], m, M, 10)
        elif k == 1: g.box((0, 0, a), (a * 2, a * 1.4, a * 2), m, .004, M)
        elif k == 2: g.lathe([(a * .3, 0), (a, a * .4), (a * .8, a * 1.6), (a * .3, a * 2)], m, M, 10)
        else: g.tube(neon.to3(neon.circle(0, 0, a, None, 0)) + (0, 0, .006), .005, m, M)
    for j in range(3):
        g.box((0, 1.9, 1.15 + j * .48), (3.0, .32, .025), wd, .004, P)
        for q_ in range(9):
            if r.random() < .4: continue
            plush(g, P @ T((-1.35 + q_ * .33 + r.uniform(-.05, .05), 1.86, 1.165 + j * .48)) @ R(0, 0, r.uniform(-30, 30)) @ R(r.uniform(-14, 4), r.uniform(-12, 12), 0), r.choice(cols), r, r.uniform(.8, 1.25))
    q = SG(); q.box((0, 0, 0), (1.5, .09, .42), BLK(), .01); quad(q, 1.44, .40, T((0, -.0465, 0)) @ UPR, q.k(mat("prize_face", img="small", rough=.35, dust=.3, emit=.9, lit=True)), (uvr("small", "prizes")[0], uvr("small", "prizes")[1] + .06, uvr("small", "prizes")[2], uvr("small", "prizes")[3] - .06)); o = q.put("SHOPS_ARCADE_prizes", c, P @ T((0, .1, 2.35)) @ R(0, 2.5, 0)); ct.tag_lamp(o, "ARCADE", "sign", .5); o["ct_rgb"] = (.35, .8, .35)
    # stools, one down; token scatter; tickets
    st = mat("stool_red", LIN("8c2f3f"), .4, 0, .85)
    for x, y in ((22.75, 6.38 + .02), (25.3, 9.5), (26.2, 9.42), (27.1, 9.55)): stool(g, S @ T((X(x), y - 6.2 + (.0 if y > 7 else .0), 0)), st, .62) if y > 7 else None
    stool(g, S @ T((X(24.1), 2.3, .17)) @ R(0, 0, 40) @ R(90, 0, 0) @ T((0, 0, -.3)), st, .62); litter(g, S, X(25.2), 1.4, r, 90, (1.9, 1.5), ("token", "token", "token", "tag", "receipt", "token")); litter(g, S, X(25.4), .15, r, 26, (1.0, .25), ("token", "token", "receipt"))
    t = np.linspace(0, 1, 120); tk = mat("tickets", LIN("b98a3a"), .8, 0, .4); ribbon(g, np.stack([X(26.05) + .9 * t + .07 * np.sin(t * 23), .75 - .5 * t + .06 * np.sin(t * 17), .008 + .025 * np.abs(np.sin(t * 29))], 1), .03, S, tk)
    # painted planets on the walls and a height chart; posters
    wl = SG()
    mu = mat("mural", img="mural", rough=.7, dust=.25, var=.12, emit=.16, lit=True); q = SG()
    q.quad(6.40, 2.74, S @ T((W / 2 - .012, 3.32, 1.50)) @ R(0, 0, -90) @ UPR, mu); q.quad(6.40, 2.74, S @ T((-W / 2 + .012, 3.32, 1.50)) @ R(0, 0, 90) @ UPR, mu); q.put("SHOPS_ARCADE_mural", c)
    for (M, k, w) in ((S @ T((-W / 2 + .03, 1.8, 1.7)) @ R(0, 0, 90), "shapes3", .62), (S @ T((W / 2 - .03, 2.4, 1.7)) @ R(0, 0, -90), "gravity", .62), (S @ T((W / 2 - .03, 4.3, 1.7)) @ R(0, 0, -90), "parade", .62)): poster(g, M, k, r, w)
    g.box((X(23.12), .26, .06), (1.7, .14, .12), dk, .01, S); g.put("SHOPS_ARCADE_dressing", c)
    # frontage: open, a neon-lit header, rolled-up gate box, two columns with star mirrors
    n = SG();
    for x in (22.10, 23.95, 26.42, 28.90): n.box((x, 6.16, 1.45), (.14, .16, 2.9), dk, .012); n.box((x, 6.076, 1.45), (.05, .006, 2.9), CHR(), .002)
    n.box((25.5, 6.18, 2.80), (6.9, .22, .18), dk, .01); n.sheet(.44, .22, plane((28.35, 6.06, 1.50), (1, 0, 0), (0, 0, 1)) @ R(0, 0, -4), SMALL(), uvr("small", "closing"), r, curl=.03, nx=6, ny=4); n.put("SHOPS_ARCADE_front", c)
def plastic_(name, rgb, k): return mat(name, rgb, .32, 0, .35, .10, 2.2, emit=k, lit=True)
def plush(g, M, m, r, k=1.0, n=(9, 12)):
    """a stuffed animal that slumped: body, head, ears, limbs"""
    B = lambda x, y, z, a, b=None, c=None: g.lathe([((a) * math.sin(u), -(c or a) * math.cos(u)) for u in np.linspace(.02, 3.12, n[0])], m, M @ T((x * k, y * k, z * k)) @ Matrix.Diagonal((k, k, k, 1)), n[1])
    B(0, 0, .085, .078, c=.088); B(0, -.012, .205, .062); e = r.random()
    for s in (-1, 1): B(s * .045, 0, .262 if e < .5 else .285, .022, c=.024 if e < .5 else .055); B(s * .085, -.03, .11, .026, c=.045); B(s * .05, -.085, .035, .033, c=.035)
    for s in (-1, 1): g.lathe([(.0001, .008), (.006, .006), (.007, 0)], BLK(), M @ T((s * .022 * k, -.068 * k, .218 * k)) @ UPR, 6)
