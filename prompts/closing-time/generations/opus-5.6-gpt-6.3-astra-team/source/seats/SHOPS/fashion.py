import sys
from props import *
FACE = [("skin", None), ("face_white", (.74, .72, .66)), ("face_lid", None), ("face_lip", (.42, .12, .13)), ("face_iris", (.16, .22, .28)), ("face_black", (.02, .015, .015)), ("face_brow", (.17, .11, .08)), ("face_cheek", None)]
def fab(name, img=None, rgb=(.5, .5, .5), rough=.85, dust=.55, rep=(1, 1), rgb2=None, spec=.2):
    m = bpy.data.materials.get("SHOPS_fab_" + name)
    if m: return m
    m = mat("fab_" + name, rgb, rough, 0, dust, .12, 5, img=img, uv=True, extension="REPEAT", rgb2=rgb2, spec=spec); p = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]; p.inputs["Sheen Weight"].default_value = .25 if rough > .6 else 0; return m
def skin():
    m = bpy.data.materials.get("SHOPS_skin")
    if m: return m
    m = mat("skin", (.50, .335, .25), .34, 0, .5, .10, 4); nt = m.node_tree; L = nt.links.new; p = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]; src = p.inputs["Base Color"].links[0].from_socket; g = N(nt, "TexCoord"); a = N(nt, "TexNoise", Scale=26.0, Detail=5.0, Roughness=.7); L(g.outputs["Object"], a.inputs["Vector"]); b = N(nt, "TexNoise", Scale=4.0, Detail=1.0); L(g.outputs["Object"], b.inputs["Vector"])
    s = N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); L(MA(nt, "MULTIPLY_ADD", b.outputs[0], .35, a.outputs[0]), s.inputs[0]);
    k = MA(nt, "ADD", a.outputs[0], MA(nt, "MULTIPLY", b.outputs[0], .35)); L(k, s.inputs[0]); s.inputs[1].default_value = .845; s.inputs[2].default_value = .86; mx = N(nt, "MixRGB"); L(s.outputs[0], mx.inputs[0]); L(src, mx.inputs[1]); mx.inputs[2].default_value = (.66, .62, .55, 1)
    # crazed paint: fine dark net in patches, the net opens into bare plaster where it is worst
    vo = N(nt, "TexVoronoi", feature="DISTANCE_TO_EDGE", Scale=118.0); ds = N(nt, "TexNoise", Scale=30.0, Detail=2.0); L(g.outputs["Object"], ds.inputs["Vector"]); ad = N(nt, "VectorMath", operation="MULTIPLY_ADD"); L(ds.outputs[1], ad.inputs[0]); ad.inputs[1].default_value = (.03, .03, .03); L(g.outputs["Object"], ad.inputs[2]); L(ad.outputs[0], vo.inputs["Vector"])
    ln = N(nt, "MapRange"); L(vo.outputs[0], ln.inputs[0]); ln.inputs[1].default_value = .012; ln.inputs[2].default_value = .055; ln.inputs[3].default_value = 1; ln.inputs[4].default_value = 0; pt = N(nt, "MapRange", interpolation_type="SMOOTHSTEP"); L(b.outputs[0], pt.inputs[0]); pt.inputs[1].default_value = .50; pt.inputs[2].default_value = .66
    cr = N(nt, "MixRGB"); L(MA(nt, "MULTIPLY", MA(nt, "MULTIPLY", ln.outputs[0], pt.outputs[0]), .42), cr.inputs[0]); L(mx.outputs[0], cr.inputs[1]); cr.inputs[2].default_value = (.10, .062, .045, 1); L(cr.outputs[0], p.inputs["Base Color"]); return m
def dec(V, Q, ratio):
    """collapse decimation of a bare mesh, remembered on disk"""
    import hashlib, os
    V, Q = np.asarray(V, float), np.asarray(Q, int); h = hashlib.md5(V.tobytes() + Q.tobytes() + str(ratio).encode()).hexdigest()[:14]; fn = f"{TEX}/dec_{h}.npz"
    if os.path.exists(fn): d = np.load(fn); return d["V"], d["F"]
    u, inv = np.unique(Q, return_inverse=True); me = bpy.data.meshes.new("dec"); me.from_pydata(V[u].tolist(), [], inv.reshape(Q.shape).tolist()); o = bpy.data.objects.new("dec", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = ratio; m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); W = np.array([v.co[:] for v in e.vertices]); F = np.array([p.vertices[:] for p in e.polygons]); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); np.savez(fn, V=W, F=F); return W, F
def gridpiece(g, V, Q, m, M, w=1.0, thick=True):
    """garment with UVs: u round the body in metres / w, v = arclength"""
    nt = int(Q[0][1] - Q[0][0]); nz = len(V) // nt; P = V.reshape(nz, nt, 3); rows = np.unique(np.r_[np.arange(0, nz, 2), nz - 1]); P = P[rows]; nz = len(rows); V = P.reshape(-1, 3); a_ = np.arange(nz - 1)[:, None] * nt; b_ = np.arange(nt)[None]; c_ = (b_ + 1) % nt; Q = np.stack([a_ + b_, a_ + nt + b_, a_ + nt + c_, a_ + c_], -1).reshape(-1, 4); L = np.linalg.norm(np.roll(P, -1, 1) - P, axis=2).sum(1).mean(); vv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))] / w; k = max(1, round(L / w)) / nt; i = np.repeat(np.arange(nz - 1), nt); j = np.tile(np.arange(nt), nz - 1)
    uv = np.stack([np.c_[j * k, -vv[i]], np.c_[j * k, -vv[i + 1]], np.c_[(j + 1) * k, -vv[i + 1]], np.c_[(j + 1) * k, -vv[i]]], 1).reshape(-1, 2); g.add(V, Q, g.k(m), uv=uv, smooth=True, M=M)
    if thick:
        for row in (0, nz - 1): sweep(g, np.vstack([P[row], P[row][:2]]), .0022, g.k(m), 5, False, M=M)
def wig(g, M, m, style, r, n=720, veil=0, floor=False):
    """synthetic hair as flat clumps that lost their shape: parted, sagged, dusty"""
    c = np.array([0, .012, .030]); rad = np.array([.080, .099, .093]); Ln = dict(long=.34, bob=.13, short=.03, curls=.20)[style]
    for i in range(n + (190 if veil else 0)):
        a = r.uniform(0, 2 * math.pi) if i < n else -math.pi / 2 + veil * r.uniform(-.15, .9); lay = r.uniform(.0, .016); t = np.linspace(.05, 1.0, 6) * r.uniform(1.45, 1.75); fr = -math.sin(a); az = np.full(6, a);
        if fr > .25: side = 1 if math.cos(a) + r.uniform(-.2, .2) > 0 else -1; side = side if i < n else veil; tgt = -math.pi / 2 + side * math.pi * (r.uniform(.33, .5) if i < n else r.uniform(.10, .36)); d = (tgt - a + math.pi) % (2 * math.pi) - math.pi; az = a + d * np.linspace(0, 1, 6) ** .6
        S = c + (rad + lay) * np.stack([np.sin(t) * np.cos(az), np.sin(t) * np.sin(az), np.cos(t)], 1); e = S[-1]; o = np.array([math.cos(az[-1]), math.sin(az[-1]), 0]); k = np.linspace(.15, 1, 8 if style == "curls" else 5)[:, None]; L = Ln * r.uniform(.75, 1.08); wv = (.012 if style == "curls" else .004); H = e + np.array([0, 0, -1.0]) * k * L + o * (.006 * np.sin(k * 3 + r.random()) - (.012 * k if style != "curls" else -.012 * k)) + wv * np.stack([np.sin(k[:, 0] * (16 if style == "curls" else 5) + i), np.cos(k[:, 0] * (16 if style == "curls" else 5) + i), 0 * k[:, 0]], 1)
        if style == "short": H = H[:3]
        P = np.vstack([S, H])
        if floor: Mn = np.array(M); W_ = P @ Mn[:3, :3].T + Mn[:3, 3]; over = np.minimum(W_[:, 2] - .004, 0); W_[:, 2] = np.maximum(W_[:, 2], .004 + r.random() * .008); W_[:, :2] += (W_[-1, :2] - W_[0, :2]) * np.abs(over)[:, None] * 1.5; ribbon(g, W_, r.uniform(.0035, .0085), None, m, up=(0, .2, 1)); continue
        ribbon(g, P, r.uniform(.0035, .0085), M, m, up=(o[0], o[1], .35))
def decal(V, pts, off, side=1):
    """polygon in (x, z) laid on the front of a garment"""
    from mathutils.kdtree import KDTree
    fr = V[V[:, 1] < np.median(V[:, 1])]; C = [np.array([(side * x, z) for x, z in pts])]; T_, F = tess(C); out = []
    for x, z, _ in T_: d = (fr[:, 0] - x) ** 2 + (fr[:, 2] - z) ** 2; w = np.exp(-d / (2 * .022 ** 2)); out.append((x, (w * fr[:, 1]).sum() / w.sum() - off, z))
    return np.array(out), F
def mannequin(name, mats_, hair=None, shoe=None, yaw=0, lid=(.25, .33, .42), stand=True, seed=1, turn=(8, -4), headless=False, chip=None):
    """returns an SG in its own space: feet at the origin, facing -y"""
    if "headless=1" in sys.argv: headless, hair = True, None      # director 00:35: every standing mannequin like the plaid one
    d = np.load(f"{TEX}/mann_{name}.npz"); g = SG(); r = random.Random(seed); sk = skin(); V, Q = d["body_V"], d["body_Q"]; cz = V[Q].mean(1)[:, 2]
    pl = mat("plaster", LIN("cfc6b4"), .9, 0, .2)
    if chip:                                                    # fingertips broken off: plaster shows at the break
        for k, cut in chip.items():
            w = d["J_wri" + k]; cn = V[Q].mean(1); hand = (np.linalg.norm(cn - w, axis=1) < .24) & (cn[:, 2] < w[2] - .06) & (np.abs(cn[:, 0]) > .15); lo = cn[hand, 2].min(); side = cn[:, 0] > np.median(cn[hand, 0]) if cut > .03 else np.ones(len(cn), bool); gone = hand & side & (cn[:, 2] < lo + cut); edge = hand & side & ~gone & (cn[:, 2] < lo + cut + .011); g.add(V, Q[edge], g.k(pl), smooth=True); c_ = cn[edge].mean(0); g.lathe([(.0001, .004), (.006, .003), (.008, -.004)], pl, T(c_) @ R(180, 0, 0), 8); Q = Q[~gone & ~edge]
        cz = V[Q].mean(1)[:, 2]
    if name in "EF":                                            # the two halves of the body meet here, a little out of line
        q = V[(np.abs(V[:, 2] - 1.085) < .008) & (np.abs(V[:, 0]) < .155)]; an = np.arctan2(q[:, 1], q[:, 0]); rd = np.hypot(q[:, 0], q[:, 1]); bn = np.linspace(-np.pi, np.pi, 49)[:-1]; rr = np.array([rd[np.abs((an - b + np.pi) % (2 * np.pi) - np.pi) < .12].max() if (np.abs((an - b + np.pi) % (2 * np.pi) - np.pi) < .12).any() else np.nan for b in bn]); rr = np.where(np.isnan(rr), np.nanmean(rr), rr); P_ = np.stack([rr * np.cos(bn), rr * np.sin(bn), np.full(48, 1.085)], 1); sweep(g, np.vstack([P_, P_[:2]]), .0022, g.k(BLK()), 5, False)
    if shoe: g.add(*dec(V, Q[cz >= .088], .18), g.k(sk), smooth=True); g.add(V, Q[cz < .088], g.k(shoe), smooth=True)
    else: g.add(*dec(V, Q, .18), g.k(sk), smooth=True)
    for k in "LR":                                              # joint seams
        for a, b, t, rr in ((d["J_elb" + k], d["J_wri" + k], .93, .0212), (d["J_sho" + k], d["J_elb" + k], .22, .0378)):
            if name == "E" and k == "R": continue
            c = a + (b - a) * t; u = (b - a) / np.linalg.norm(b - a); q = Vector(u).to_track_quat("Z", "Y").to_matrix().to_4x4(); g.tube(neon.to3(neon.circle(0, 0, rr * (1.18 if name == "D" else 1), None, 0)), .0016, BLK(), T(c) @ q, 4)
    if name == "E": c = d["J_shoR"]; q = R(0, 90, 0); g.lathe([(.0001, .012), (.012, .012), (.013, .0), (.046, 0), (.050, -.02)], CHR(), T(c + np.array([.032, 0, .0])) @ q, 16)
    H = T(d["neck"]) @ R(0, 0, turn[0]) @ R(turn[1], 0, r.uniform(-3, 3)); HV, HQ, HC = d["head_V"], d["head_Q"], d["head_C"]; fc = HC[HQ[:, 0]]; pal = [np.array([.56, .38, .29])] + [np.array(c) if c else None for _, c in FACE[1:]]; g.k(sk); lab = np.zeros(len(HQ), int)
    x, y, z = np.abs(HV[HQ].mean(1)).T[0], HV[HQ].mean(1)[:, 1], HV[HQ].mean(1)[:, 2]
    for i, p in enumerate(pal):
        if i and p is not None: lab[np.abs(fc - p).sum(1) < .10] = i
    lab[(lab == 0) & (y < -.045) & (z > .012) & (z < .032) & (np.abs(fc - pal[0]).sum(1) > .12)] = 2; lab[(lab == 0) & (y < -.045) & (z < 0) & (np.abs(fc - pal[0]).sum(1) > .05)] = 7; n0 = g.n; first = True
    if not headless:                                            # lighter head, every new face keeps the paint of the nearest old one
        from mathutils.kdtree import KDTree
        c0 = HV[HQ].mean(1); kd = KDTree(len(c0)); [kd.insert(p, i) for i, p in enumerate(c0)]; kd.balance(); HV, HQ = dec(HV, HQ, .42 if name in "AD" else .26); lab = np.array([lab[kd.find(p)[1]] for p in HV[HQ].mean(1)])
    if headless:                                                # turned steel cap a little proud of the neck, threaded pin, dust on top
        nk = d["neck"]; q_ = 1.17 if name == "D" else 1.0; cp_ = T((0, nk[1], nk[2] - .085)); g.lathe([(.0001, .013), (.034 * q_, .012), (.046 * q_, .007), (.0495 * q_, 0), (.0495 * q_, -.006), (.047 * q_, -.012)], CHR(), cp_, 28); g.lathe([(.0001, .050), (.0065, .049), (.0075, .046), (.0075, .012)], CHR(), cp_, 12)
        for z_ in np.arange(.018, .046, .0035): g.tube(neon.to3(neon.circle(0, 0, .0079, None, 0)), .0007, CHR(), cp_ @ T((0, 0, z_)), 3)
    for i in range(8):
        m = sk if i == 0 else mat(FACE[i][0], lid if i == 2 else (.54, .30, .235) if i == 7 else FACE[i][1], .4, 0, .3, .08)
        if (lab == i).any() and not headless:
            if first: g.add(HV, HQ[lab == i], g.k(m), smooth=True, M=H); n0 = g.n - len(HV); first = False
            else: g.F.append((HQ[lab == i] + n0, g.k(m), None, True))
    if hair: wig(g, H, mat("hair_" + hair[0], hair[1], .38, 0, .45, .3, 30), hair[2], r, veil=hair[3] if len(hair) > 3 else 0)
    for nme in d["names"]:
        nme = str(nme); m, w = mats_[nme.split("_")[0]]; gridpiece(g, d[nme + "_V"], d[nme + "_Q"], m, None, w)
    g.D = d; g.H = H
    if stand: g.lathe([(.0001, .012), (.19, .010), (.20, .004), (.20, 0)], mat("standglass", (.30, .32, .32), .12, .4, .8), T((0, .02, 0)), 28); g.rod((.12, .10, .01), (.092, .045, .40), .006, CHR())
    return g
def lapel(g, V, Q, m, prof, uvs):
    """collar and lapels turned over: the first centimetres below the neckline, lifted off the cloth. prof = [(degrees from the front, width)]"""
    nt = int(Q[0][1] - Q[0][0]); nz = len(V) // nt; P = V.reshape(nz, nt, 3)[:16]; th = np.linspace(0, 360, nt, endpoint=False); ph = np.abs((th - 270 + 180) % 360 - 180); wd = np.interp(ph, *zip(*prof)); k = 7; out = np.zeros((k, nt, 3)); s = np.r_[np.zeros((1, nt)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]
    for j in range(nt):
        for c in range(3): out[:, j, c] = np.interp(np.linspace(0, 1, k) * wd[j], s[:, j], P[:, j, c])
    ctr = out.mean((0, 1)); rad = out - np.array([ctr[0], ctr[1] + .02, 0]); rad[..., 2] = 0; rad /= np.linalg.norm(rad, axis=2, keepdims=True); rad[..., 2] = .45; t = np.linspace(0, 1, k)[:, None, None]; out = out + rad * (.003 + .010 * np.sin(np.minimum(t * 2.2, 1.57)) + .003 * t)
    i = np.arange(k - 1)[:, None] * nt; j = np.arange(nt)[None]; q = (j + 1) % nt; F = np.stack([i + j, i + nt + j, i + nt + q, i + q], -1).reshape(-1, 4); f0 = (np.arange(nt)[None] != np.argmin(ph)).repeat(k - 1, 0).ravel(); W_ = out.reshape(-1, 3); uv = np.stack([np.tile(np.arange(nt) * .012 / uvs, k), np.repeat(np.linspace(0, .09, k) / uvs, nt)], 1); F = F[f0]; g.add(W_, F, g.k(m), uv=uv[F].reshape(-1, 2), smooth=True); sweep(g, out[-1], .0016, g.k(m), 4, False)
def loose_head(g, M, name):
    """the head that belongs to the headless one, upright on the floor behind the glass"""
    d = np.load(f"{TEX}/mann_{name}.npz"); V, Q, C = d["head_V"], d["head_Q"], d["head_C"]; fc = C[Q[:, 0]]; c = V[Q].mean(1); keep = c[:, 2] > -.10; pal = [np.array([.56, .38, .29])] + [np.array(k) if k else None for _, k in FACE[1:]]; lab = np.zeros(len(Q), int)
    for i, p in enumerate(pal):
        if i and p is not None: lab[np.abs(fc - p).sum(1) < .10] = i
    first = True
    for i in range(8):
        k = (lab == i) & keep
        if not k.any(): continue
        m = skin() if i == 0 else mat(FACE[i][0], FACE[i][1] or (.54, .30, .235), .4, 0, .3, .08)
        if first: g.add(V, Q[k], g.k(m), smooth=True, M=M); n0 = g.n - len(V); first = False
        else: g.F.append((Q[k] + n0, g.k(m), None, True))
def build(top, conc):
    c = ct.coll("SHOPS.CONC.FASHION", conc); S, W = frame("FASHION"); r = random.Random(55); lx = lambda x: 21.4 - x
    wall = mat("fas_wall", LIN("8c8a99"), .7, 0, .25, .14, 1.4, rgb2=LIN("736f80")); fl = carpet_mat("fas_carpet", LIN("4f2b37"), LIN("371d27"), .03)
    room("FASHION", c, wall, fl, lights=[(19.6, -9.0, "bare"), (23.0, -9.2, "on"), (21.2, -11.4, "on"), (23.4, -11.6, "dead")], ev="FASHION", back=mat("fas_back", LIN("5f4353"), .7, 0, .25, .16, 1.5)); track(c, "FASHION", 6.62, [19.4, 20.4, 22.55, 24.05], -1, dead=(0, 1), power=1.1); track(c, "FASHIONb", 9.6, [20.4, 22.4], -1, ev="FASHION")
    g = SG(); w_ = mat("fas_white", LIN("cfc8ba"), .38, 0, .35)
    # platforms
    for x, y, a, b, h in ((23.35, .85, 1.5, 1.1, .16), (19.5, 1.15, 1.7, 1.2, .16), (22.5, 2.3, 1.2, .9, .30)): g.box((lx(x), y, h / 2), (a, b, h), mat("fas_plinthside", LIN("56666f"), .5, 0, .3, .12, 3), .008, S); g.box((lx(x), y, h + .004), (a - .04, b - .04, .008), carpet_mat("fas_plinth", LIN("36525d"), LIN("253b45"), .06), .002, S)
    satin = fab("satin", None, LIN("5a2436"), .30, .45, rgb2=LIN("44182a"), spec=.6); H_, PL, FL = fab("hounds", "fab_hounds"), fab("plaid", "fab_plaid"), fab("floral", "fab_floral"); tr = fab("trouser", None, LIN("4a4038"), rgb2=LIN("3c342e")); tee = fab("tee", None, LIN("c9c0ac"), rgb2=LIN("b5a88e")); jean = fab("denim", None, LIN("4a6076"), rgb2=LIN("3a4e64")); skirt = fab("skirt", None, LIN("7a7f58"), rgb2=LIN("666b48")); knit = fab("knit", None, LIN("a8562f"), rgb2=LIN("8f4526")); mini = fab("mini", "fab_plaid"); bk = mat("shoe_black", LIN("1b1718"), .35, 0, .7); br = mat("shoe_brown", LIN("4b2f20"), .45, 0, .7)
    def stand(name, x, y, z, yaw, mt, lean=0, **k):
        q = mannequin(name, mt, **k); M = S @ T((lx(x), y, z)) @ R(0, lean, 0) @ R(0, 0, yaw); extras(q, name); return q, q.put(f"SHOPS_FASHION_mann_{name}", c, M)
    def extras(q, n):
        d = q.D
        if n == "A":                                            # straps, choker
            for s in (-1, 1): P = np.array([(s * .075, -.118, 1.335), (s * .092, -.085, 1.42), (s * .098, -.03, 1.470), (s * .092, .035, 1.455), (s * .075, .085, 1.36), (s * .07, .092, 1.33)]); q.tube(neon.smooth(P, .01), .0035, satin, None, 5)
            q.tube(neon.to3(neon.circle(0, 0, .049, .052, 0)) + (0, .008, 1.545), .005, bk, None, 6)
        if n == "B":                                            # lapels, buttons, pocket flaps, sunglasses pushed up
            V = d["blazer_V"]
            lapel(q, V, d["blazer_Q"], H_, [(0, .012), (12, .045), (30, .088), (44, .098), (47, .055), (52, .050), (62, .062), (110, .060), (180, .052)], .22)
            for z in (1.06, .97): lathe_(q, V, .016, z, bk)
        if n == "C":                                            # pinafore straps
            for s in (-1, 1): ribbon(q, neon.smooth(np.array([(s * .070, -.128, 1.285), (s * .080, -.112, 1.38), (s * .084, -.050, 1.488), (s * .084, .040, 1.492), (s * .078, .100, 1.40), (s * .072, .112, 1.29)]), .015), .030, None, FL, up=(0, -.3, 1))
        if n == "D":
            V = d["flannel_V"];
            for z in np.arange(.92, 1.42, .085): lathe_(q, V, .0, z, mat("button", LIN("c8b890"), .3, 0, .3), .006)
            t = np.linspace(-1.36, 4.50, 40); e = np.abs(t - 1.57) / 2.93; rows_ = []            # stand, roll line, fall with two points
            for rr, dz, pt in ((.064, .0, 0), (.066, .036, 0), (.071, .040, 0), (.080, .012, .35), (.090, -.012, 1)): rows_.append(np.stack([rr * 1.10 * np.cos(t), .012 + rr * 1.06 * np.sin(t) - pt * .022 * np.clip((e - .75) / .25, 0, 1), 1.520 + dz * (1 - .35 * e) + .010 * np.sin(t) - pt * .034 * np.clip((e - .72) / .28, 0, 1) ** 1.5], 1))
            V_ = np.vstack(rows_); n_ = len(t); i = (np.arange(4)[:, None] * n_ + np.arange(n_ - 1)).ravel(); F_ = np.stack([i, i + 1, i + n_ + 1, i + n_], 1); u_ = np.stack([np.tile(t * .075, 5), np.repeat(np.arange(5) * .018, n_)], 1) / .20; q.add(V_, F_, q.k(PL), uv=u_[F_].reshape(-1, 2), smooth=True)
        if n in "BCG": q.sheet(.05, .085, T(d["J_wriL"] + np.array([-.03, -.035, -.06])) @ R(0, 8, 20) @ UPR, SMALL(), uvr("small", "p_50% OFF"), r, curl=.01, nx=3, ny=3)
    def lathe_(q, V, x, z, m, rr=.011): fr = V[V[:, 1] < 0]; i = np.argmin((fr[:, 0] - x) ** 2 + (fr[:, 2] - z) ** 2); q.lathe([(.0001, .004), (rr * .8, .004), (rr, .002), (rr, 0)], m, T((x, fr[i, 1] - .003, z)) @ UPR, 12)
    # she who turns
    pv = bpy.data.objects.new("SHOPS_pivot_TURNTABLE", None); c.objects.link(pv); pv.location = (21.55, -7.05, 0); q = mannequin("A", {"dress": (satin, 1)}, hair=("brown", (.055, .032, .020), "long", 1), shoe=bk, turn=(-10, 3), seed=4); extras(q, "A"); a = q.put("SHOPS_FASHION_mann_A", c, T((0, 0, .135)) @ R(0, 0, 180)); a.parent = pv
    b = SG(); b.lathe([(.0001, .13), (.50, .13), (.52, .122), (.52, .085), (.0001, .085)], mat("turn_top", LIN("b7a894"), .45, 0, .85), None, 48); b.lathe([(.522, .118), (.526, .105), (.522, .09)], mat("brass", LIN("8a6a34"), .34, 1, .5, .25), None, 48); o = b.put("SHOPS_FASHION_turntable", c); o.parent = pv; b = SG(); b.lathe([(.0001, .075), (.46, .075), (.48, .06), (.48, 0)], BLK(), None, 48); b.box((.30, .42, .03), (.12, .16, .05), BLK()); b.put("SHOPS_FASHION_turn_base", c).location = pv.location
    stand("B", 23.35, .80, .168, 30, {"blazer": (H_, .22), "cami": (satin, 1), "trousers": (tr, 1)}, hair=("red", (.13, .045, .018), "bob", -1), shoe=bk, turn=(12, -2), seed=5); stand("C", 22.55, 2.25, .308, 10, {"tee": (tee, 1), "pinafore": (FL, .34)}, hair=("blonde", (.33, .24, .12), "curls"), shoe=br, turn=(-16, 5), seed=6)
    stand("D", 19.35, 1.22, .168, 27, {"flannel": (PL, .20), "jeans": (jean, 1)}, shoe=br, turn=(4, 2), seed=7, chip={"L": .032}, headless=True); stand("G", 20.15, 2.05, 0, 34, {"knit": (knit, 1), "mini": (mini, .30)}, hair=("black", (.018, .014, .014), "bob", 1), shoe=bk, turn=(-6, 4), seed=8)
    stand("E", 19.12, 2.6, .004, 6, {}, turn=(20, -6), seed=9, lean=10, stand=False, chip={"L": .024}); stand("F", 23.85, 3.4, 0, 34, {"skirt": (skirt, 1)}, hair=("dark", (.03, .02, .015), "bob", 1), turn=(-46, 9), seed=10, chip={"R": .034, "L": .016}); loose_head(g, S @ T((lx(22.22), .34, .105)) @ R(0, 0, 40) @ R(-6, 14, 0), "F")
    # the arm on the floor, fingers up
    import body; f, J, _ = body.body(False, {"R": {"elb": (.03, .02, -.27), "wri": (.0, -.05, -.24)}}, ("R",)); Vb, Qb = np.load(f"{TEX}/mann_F.npz")["body_V"], np.load(f"{TEX}/mann_F.npz")["body_Q"]
    lo, hi = J["wriR"] - np.array([.09, .13, .16]), J["shoR"] + np.array([.10, .09, -.035]); arm = lambda p: np.maximum(f(p), -(p[..., 0] - .172)); AV, AQ = body.nets(arm, lo, hi, .0055); AV = AV - AV.mean(0); ax = np.linalg.svd(AV[::7], full_matrices=False)[2]; ax[2] = np.cross(ax[0], ax[1]); AV = AV @ ax.T; AV[:, 2] -= np.percentile(AV[:, 2], .3); g.add(AV, AQ, g.k(skin()), smooth=True, M=S @ T((lx(20.78), .34, .012)) @ R(0, 0, 24))       # lies flat on its broad side
    # round rails, a few hangers, one dress slipping off, three-way mirror, cash wrap, curtain
    for x, y, n in ((22.35, 3.9, 13), (20.4, 4.1, 9)): rail(g, S @ T((lx(x), y, 0)), r, n)
    for x, y, a in ((22.05, 3.25, 20), (20.95, 2.75, 75), (20.75, 4.55, 130)): heap(g, S @ T((lx(x), y, .004)) @ R(0, 0, a), r)
    for sx in (-1, 1):
        M = S @ T((sx * (W / 2 - .10), 3.6, 0)) @ R(0, 0, -sx * 90)
        for z in (1.05, 1.95): g.rod((-2.3, -.25, z), (2.3, -.25, z), .012, CHR(), M); [g.rod((u, 0, z + .03), (u, -.25, z), .008, CHR(), M) for u in (-2.2, -.7, .8, 2.2)]
        for i in range(26):
            if r.random() < .45: continue
            u = -2.2 + i * .17 + r.uniform(-.04, .04); z = r.choice((1.05, 1.95)); hanger(g, M @ T((u, -.25, z)) @ R(0, 0, 90 + r.uniform(-14, 14)), r, r.random() < .55)
        for i, k in enumerate(("fa0", "fa1") if sx < 0 else ("fa2", "fa3")): poster(g, M @ T((-1.2 + i * 2.3, -.012, 2.48)), k, r, .52, curl=.03)
    P = S @ T((.2, 5.0, 0)); g.box((0, 0, .5), (2.0, .6, 1.0), w_, .012, P); g.box((0, 0, 1.02), (2.1, .7, .04), mat("fas_marble", LIN("8d7f78"), .25, 0, .7, .3, 5, rgb2=LIN("6b5c58")), .008, P); register(g, P @ T((.55, .02, 1.04)) @ R(0, 0, -8)); tag(g, P @ T((-.3, -.31, .7)) @ R(0, 4, 0) @ UPR, "p_70% OFF", .4); g.box((-.35, .05, 1.05), (.28, .2, .02), WHT(), .002, P)
    t = np.linspace(0, 1, 90); q_ = np.where(t < .42, t / .42, 1.0); dn = np.clip((t - .42) / .40, 0, 1); fl_ = np.clip((t - .82) / .18, 0, 1)       # the last receipt ran on: over the counter, down its front, across the floor
    ribbon(g, np.stack([.42 - .50 * q_ - .10 * dn + .05 * np.sin(t * 19) - .30 * fl_, -.02 - .335 * q_ - .012 * np.sin(np.pi * dn) - .42 * fl_, 1.052 + .035 * np.abs(np.sin(t * 24)) * (dn <= 0) - 1.04 * dn + .012 * np.abs(np.sin(t * 40)) * (fl_ > 0)], 1), .062, P, mat("receipt", LIN("d6cfbd"), .7, 0, .25), up=(0, -.6, 1))
    mir = mat("mirror", (.62, .64, .63), .06, 1, .35, .05)
    for a, x in ((-28, -1.95), (0, -2.45), (28, -1.45)): pass
    for a, x, y in ((24, -2.38, 6.22), (0, -1.75, 6.38), (-24, -1.12, 6.22)): M = S @ T((x, y, 1.05)) @ R(0, 0, a); g.box((0, .02, 0), (.66, .03, 2.0), OAK(), .008, M); g.quad(.58, 1.9, M @ T((0, .003, 0)) @ UPR, mir)
    cur = fab("curtain", None, LIN("7a4a54"), rgb2=LIN("5f3842"));
    for x0, x1 in ((1.35, 1.95), (2.1, 2.75)): n = 60; u = np.linspace(0, 1, n); z = np.linspace(2.15, .12, 14); X_ = x0 + (x1 - x0) * u; V = np.stack([np.broadcast_to(X_, (14, n)), 6.2 + .045 * np.sin(u * 44)[None] * np.linspace(.6, 1.1, 14)[:, None] + .02 * np.sin(u * 13), np.broadcast_to(z[:, None], (14, n))], -1).reshape(-1, 3); i = (np.arange(13)[:, None] * n + np.arange(n - 1)).ravel(); g.add(V, np.stack([i, i + n, i + n + 1, i + 1], 1), g.k(cur), smooth=True, M=S)
    g.rod((1.25, 6.2, 2.18), (2.85, 6.2, 2.18), .012, CHR(), S)
    # floor: tags, hangers, a fallen wig, a ceiling tile that came down in pieces
    litter(g, S, lx(21.3), 2.6, r, 34, (2.6, 2.2), ("tag", "receipt", "paper", "tag")); wig(g, S @ T((lx(22.75), .32, .02)) @ R(-70, 0, 40), mat("hair_blonde", (.33, .24, .12), .38, 0, .75, .3, 30), "bob", r, 340, floor=True)
    for _ in range(7): hanger(g, S @ T((lx(r.uniform(19, 24)), r.uniform(.3, 4), .012)) @ R(0, 0, r.uniform(0, 360)) @ R(88, 0, 0) @ T((0, 0, .1)), r, False)
    tl = mat("ceil_tile", LIN("cfc6b2"), .9, dust=0)
    for _ in range(16): a = r.uniform(.05, .22); g.box((lx(20.9) + r.uniform(-.5, .5), 1.5 + r.uniform(-.4, .4), .012 + r.random() * .02), (a, a * r.uniform(.5, 1.2), .014), tl, .003, S, R(r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 360)))
    g.put("SHOPS_FASHION_dressing", c)
    # bulbs round the fitting-room mirror, a third of them gone, and a small sign over the curtains
    import lampmat; b = SG(); b.box((-1.75, 6.34, 2.16), (1.9, .07, .10), WHT(), .008, S); b.put("SHOPS_FASHION_mirrorbar", c)
    for i in range(9):
        q = Geo(); lathe(q, [(.030 * math.sin(u), -.030 * math.cos(u)) for u in np.linspace(.02, 3.1, 9)], 0, 14); o = q.obj(f"SHOPS_FASHION_mbulb_{i}", c, [lampmat.bulb(7.0)], S @ T((-2.6 + i * .2125, 6.28, 2.16))); ct.tag_lamp(o, "FASHION", "bulb", 1.0); o["ct_rgb"] = (1, .74, .44); o["ct_fate"] = "dead" if i in (2, 5, 8) else "ok"
    wallneon(c, "SHOPS_FASHION_wall", "FITTING", .16, S, 2.05, 6.45, 2.42, "pink", "FASHION", r=.006); desklamp(c, "SHOPS_FASHION_lamp", S @ T((-.55, 5.0, 1.04)), "FASHION", shade=mat("lamp_cream", LIN("c8b48c"), .5, 0, .7))
    grille(c, r); b = SG(); n = 60; u = np.linspace(0, 1, n); v = np.linspace(0, 1, 8); U, VV = np.meshgrid(u, v); w, h = 4.7, .5875; X_ = 21.35 + w / 2 - U * w; sag_ = -.075 * 4 * U * (1 - U) - .10 * np.clip((U - .82) / .18, 0, 1) ** 2; Z_ = 2.33 + VV * h + sag_ + .02 * VV * np.sin(U * 21); Y_ = -5.90 + .018 * np.sin(U * 31 + VV * 2) + .025 * np.sin(U * 9) * (1 - VV); P = np.stack([X_, Y_, Z_], -1).reshape(-1, 3); i = (np.arange(7)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([i, i + 1, i + 1 + n, i + n], 1); k = uvr("signs", "emg"); tu = np.stack([k[0] + (k[2] - k[0]) * U, k[1] + (k[3] - k[1]) * VV], -1).reshape(-1, 2); b.add(P, F, b.k(SIGNS()), uv=tu[F].reshape(-1, 2), smooth=True)
    for i, x in ((n * 7, 23.72), (n * 7 + n - 1, 18.95), (n * 7 + n // 2, 21.3)): b.tube(sag(P[i], (x, -5.95, 3.02), .0, 4), .0025, WHT(), None, 4); b.lathe([(.006, .001), (.012, .001), (.012, -.001), (.006, -.001)], mat("brass", LIN("8a6a34"), .34, 1, .5, .25), T(P[i] + np.array([0, .003, -.012])) @ UPR, 10)
    b.put("SHOPS_FASHION_banner", c)
    for i, (x, z, L_, w_) in enumerate(((18.98, 2.24, .92, .030), (19.02, 2.23, .55, .022), (23.70, 2.31, .70, .028))): flutter(c, f"SHOPS_FASHION_ribbon_{i}", (x, -5.885, z), L_, w_, mat("ribbon", LIN("b8616a"), .35, 0, .3, .1, 5, spec=.6), "FASHION", 2.3 + .4 * i, .06, i + 1, 180)
def grille(c, r):
    """rolling grille jammed half way: rods, links, crooked bottom bar, tracks, hood"""
    g = SG(); a = mat("grille_alu", (.40, .39, .36), .36, 1, .55, .2); x0, x1 = 18.52, 24.28; y = -6.10; zb = lambda x: 2.04 + (x - x0) / (x1 - x0) * -.25; n = 19
    for x in (x0 - .05, x1 + .05): g.box((x, y, 1.45), (.07, .08, 2.9), a, .004); g.box((x, y + .02, 1.45), (.02, .06, 2.9), BLK(), .002)
    g.box(((x0 + x1) / 2, y - .10, 2.82), (x1 - x0 + .2, .26, .16), a, .01)
    for i in range(n):
        t = i / (n - 1); z0, z1 = [2.78 + (zb(x) + .05 - 2.78) * t for x in (x0, x1)]; g.rod((x0, y, z0), (x1, y, z1), .0030, a, None, 6)
        if i < n - 1:
            for k in range(30): x = x0 + .06 + k * .194; u = (x - x0) / (x1 - x0); za = z0 + (z1 - z0) * u; dz = ((zb(x) + .05 - 2.78) / (n - 1)); x < x1 and g.box((x, y, za + dz / 2), (.0065, .004, abs(dz) + .006), a, .001)
    ang = math.degrees(math.atan2(zb(x1) - zb(x0), x1 - x0)); g.box(((x0 + x1) / 2, y, (zb(x0) + zb(x1)) / 2), (x1 - x0, .035, .075), a, .006, None, R(0, -ang, 0)); g.box((21.4, y + .03, zb(21.4)), (.14, .03, .05), BLK(), .006); g.put("SHOPS_FASHION_grille", c)
CLOTH = [("tee", None, "c9c0ac"), ("knit", None, "a8562f"), ("denim", None, "4a6076"), ("moss", None, "565b3f"), ("floral", "fab_floral", None), ("plaid", "fab_plaid", None), ("satin", None, "5a2436"), ("hounds", "fab_hounds", None), ("navy", None, "2b3350"), ("rust", None, "7d3f2c"), ("dove", None, "86808a"), ("mustard", None, "9a7430")]
def cloth(r):
    n, im, c = r.choice(CLOTH); return fab(n, im) if im else fab(n, None, LIN(c), rgb2=tuple(v * .72 for v in LIN(c)))
def tubegrid(g, C, A, B, m, M, ph, folds=.0, nf=7, n=30):
    """cloth tube round a centre line: C centres (k,3), A half widths in x, B in y"""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); k = len(C); v = np.linspace(0, 1, k)[:, None]
    fo = 1 + folds * v ** .7 * (np.sin(nf * t + ph)[None] * .6 + np.sin((nf * 2 - 3) * t + ph * 1.7 + v * 1.3) * .4); X = C[:, :1] + A[:, None] * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .75 * (1 + (fo - 1) * .25); Y = C[:, 1:2] + B[:, None] * np.sin(t) * fo; Z = np.broadcast_to(C[:, 2:3], X.shape).copy(); V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(k - 1)[:, None] * n; j = np.arange(n)[None]; q = (j + 1) % n; return V, np.stack([i + j, i + n + j, i + n + q, i + q], -1).reshape(-1, 4), n, k, t
def hanger(g, M, r, garment):
    """wire, white or wooden hanger. With garment: a top with sleeves, a dress, or a skirt, hanging from sloped shoulders in deep folds"""
    k = r.choice((CHR(), WHT(), OAK())); g.tube(neon.smooth(np.array([(0, 0, .012), (.018, 0, .03), (.004, 0, .05), (-.016, 0, .03), (0, 0, -.01), (0, 0, -.05)]), .006), .0018, CHR(), M, 4); g.tube(np.array([(-.20, 0, -.115), (0, 0, -.05), (.20, 0, -.115), (-.20, 0, -.115)]), .004, k, M, 5)
    if not garment: return
    m = cloth(r); room_ = max(.35, M.translation.z - .24); kind = r.choice(("top", "top", "short", "dress", "dress", "skirt")); ph = r.random() * 6; v = np.linspace(0, 1, 25); sway = r.uniform(-.025, .025)
    L = min(room_, {"top": r.uniform(.56, .68), "short": r.uniform(.50, .62), "dress": r.uniform(.85, 1.05), "skirt": r.uniform(.42, .62)}[kind]); z0 = -.062 if kind != "skirt" else -.125
    prof = {"top": ([0, .06, .3, .7, 1], [.198, .205, .185, .182, .190]), "short": ([0, .06, .3, .7, 1], [.198, .205, .180, .178, .186]), "dress": ([0, .05, .20, .40, 1], [.170, .176, .155, .135, .215]), "skirt": ([0, .1, 1], [.135, .145, .215])}[kind]
    A = np.interp(v, *prof); B = .016 + .030 * np.minimum(1, v * 2.4) + (.022 * v if kind in ("dress", "skirt") else 0); C = np.stack([sway * v ** 2, .012 * np.sin(v * 2 + ph), z0 - L * v], 1); V, Q, n, kk, t = tubegrid(g, C, A, B, m, M, ph, .55 if kind in ("dress", "skirt") else .38, 9 if kind in ("dress", "skirt") else 6)
    P = V.reshape(kk, n, 3)
    if kind != "skirt":                                         # shoulders fall away from the neck, the neckline dips in front
        fall = np.exp(-(v / .10) ** 2)[:, None]; ax = np.abs(P[..., 0]); P[..., 2] -= fall * np.clip(ax - .055, 0, 1) * .42; P[..., 2] -= fall * np.clip(1 - ax / .075, 0, 1) * (.075 * (np.sin(t) < 0) + .015)[None]
    P[..., 2] -= .016 * v[:, None] ** 3 * (1 + np.sin(3 * t + ph))[None]; gridpiece(g, P.reshape(-1, 3), Q, m, M, .3, False)
    if kind in ("top", "short"):
        ls = min(room_ - .1, r.uniform(.50, .58)) if kind == "top" else r.uniform(.16, .22)
        for s in (-1, 1):
            u = np.linspace(0, 1, 17); c = np.stack([s * (.178 + .040 * np.minimum(1, u * 5) - .018 * u + .010 * np.sin(u * 5 + ph)), .010 * np.sin(u * 4 + ph + s) - .02 * u * r.uniform(-1, 1), -.108 - ls * u], 1); V, Q, *_ = tubegrid(g, c, np.interp(u, (0, .2, 1), (.022, .034, .026)), np.interp(u, (0, .15, 1), (.030, .050, .034)), m, M, ph + s, .22, 3, 12); gridpiece(g, V, Q, m, M, .3, False)
def heap(g, M, r, a=.30, b=.22, h=.085):
    """a garment that slid off its hanger and was left lying"""
    n = 44; u = np.linspace(-1, 1, n); U, W = np.meshgrid(u, u); p = [r.uniform(0, 6.28) for _ in range(8)]; rho = np.sqrt(U ** 2 * .9 + W ** 2 * .9); e = np.clip(1 - rho ** 2.4, 0, 1)
    X = a * U * (1 + .16 * np.sin(3 * W + p[0])) + .035 * np.sin(6 * W + p[1]) + .018 * np.sin(13 * U + p[2]); Y = b * W * (1 + .22 * np.sin(2.4 * U + p[3])) + .030 * np.sin(7 * U + p[4]) + .014 * np.sin(12 * W + p[5]); rd = np.abs(np.sin(3.3 * U + 2.1 * np.sin(1.7 * W + p[6]))) ** 1.6 * .55 + np.abs(np.sin(4.6 * W + 1.6 * np.sin(2.2 * U + p[7]))) ** 1.8 * .45
    Z = .006 + h * e ** .6 * (.30 + .85 * rd) + .006 * np.abs(np.sin(9 * U + 8 * W)); V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); F = np.stack([i, i + 1, i + 1 + n, i + n], 1); uv = np.stack([U, W], -1).reshape(-1, 2) * 1.1; g.add(V, F, g.k(cloth(r)), uv=uv[F].reshape(-1, 2), smooth=True, M=M)
def rail(g, M, r, n):
    g.tube(neon.to3(neon.circle(0, 0, .46, None, 0)) + (0, 0, 1.28), .013, CHR(), M, 8); g.rod((0, 0, .02), (0, 0, 1.28), .016, CHR(), M); [g.rod((0, 0, 1.28), (.46 * math.cos(a), .46 * math.sin(a), 1.28), .008, CHR(), M) for a in (0, 2.09, 4.19)]; [g.rod((0, 0, .06), (.40 * math.cos(a), .40 * math.sin(a), .02), .012, CHR(), M) for a in (.5, 2.07, 3.64, 5.21)]
    for _ in range(n): a = r.uniform(0, 6.28); hanger(g, M @ T((.46 * math.cos(a), .46 * math.sin(a), 1.28)) @ R(0, 0, math.degrees(a)), r, r.random() < .8)
    tag(g, M @ T((0, -.02, 1.45)) @ UPR, "p_50% OFF", .26); g.rod((0, 0, 1.28), (0, 0, 1.40), .004, CHR(), M)
