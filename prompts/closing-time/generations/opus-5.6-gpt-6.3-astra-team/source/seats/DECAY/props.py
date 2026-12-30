"""Small lost things. Every deliberate detail is registered in REG -> seats/DECAY/out/details.json -> board/DETAILS.md"""
from soup import *
import litter as lt, plants as pl, decay as dk, json, os
from mathutils import Matrix, Vector, Euler
R = np.random.default_rng(629); REG = []; AS = ct.ROOT + "/assets/decay_models/"
def reg(name, pos, size, note): REG.append(dict(name=name, pos=[round(float(v), 2) for v in pos], size=size, seat="DECAY", note=note))
def paint(name, col, rough=.5, metal=0.0, dust=.5, spec=.5):
    m = bpy.data.materials.get("DECAY_p_" + name)
    if m: return m
    m = dk.new_mat("DECAY_p_" + name, col, rough, metal, spec)
    if dust: dk.dust(m, dust, side=.16)
    return m
def lathe(S, prof, n, mat, at=(0, 0, 0), M=None, smooth=True, uv=None):
    v = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for r, z in prof for j in range(n)]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(prof) - 1) for j in range(n)]; S.add(v, f, mat, None if M is None else M[None], [at], smooth=smooth)
def box(S, c, s, mat, rot=0.0, b=.004, taper=1.0, M=None):
    """chamfered box, c = centre of the bottom"""
    x, y, z = s[0] / 2, s[1] / 2, s[2]; v, f = [], []
    for zz, k in ((0, b), (b, 0), (z - b, 0), (z, b)): q = 1 + (taper - 1) * zz / z; v += [(sx * (x * q - k) - (0 if t else 0), sy * (y * q - k), zz) for sx, sy, t in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0))]
    f = [(3, 2, 1, 0), (12, 13, 14, 15)] + [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(3) for j in range(4)]; S.add(v, f, mat, (rotz(np.array([rot]))[0] if M is None else M)[None], [c], smooth=False)
def pipe(S, pts, r, mat, sides=8, closed=False): v, f = tube(pts, r, sides); S.add(v, f, mat)
def smooth_path(P, n=6):
    P = np.array(P, float); Q = np.r_[P[:1] * 2 - P[1:2], P, P[-1:] * 2 - P[-2:-1]]; out = []
    for i in range(1, len(Q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])
def M_paper():
    def b(g):
        im = g.node("ShaderNodeTexImage"); im.image = bpy.data.images.load(ct.ROOT + "/seats/DECAY/tex/paper.jpg", check_existing=True); im.extension = "EXTEND"
        if not im.image.packed_file: im.image.pack()
        g.put(im.inputs[0], dk.V(g, g.node("ShaderNodeUVMap").outputs[0])); c = dk.V(g, im.outputs[0]); P = g.geo("Position"); c = g.mixc(c, g.mixc(c, (.52, .48, .40), .82), g.geo("Backfacing")); up = g.sst(.3, .95, g.abs(g.sep(g.geo("Normal"))[2])); c = g.mixc(c, dk.DUST, up * g.sst(.40, .70, g.noise(P, 24, 4, .65)) * .7)
        tr = g.node("ShaderNodeBsdfTranslucent"); g.put(tr.inputs[0], c); return g.mixs(.22, g.diffuse(c, 1.0, g.bump(g.noise(P, 90, 2), .0012, .5)), dk.V(g, tr.outputs[0]))
    return lt.mat("DECAY_paper", b)
def sheet(S, cell, x, y, z, w, h, r, curl=.6, rot=None, crop=(0, 0, 1, 1), wet=False, M=None, crumple=.0):
    """a sheet that has been damp and dried: waves, one lifted corner or edge, a fold"""
    nu, nv = 8, 10; u = np.linspace(-1, 1, nu + 1); v = np.linspace(-1, 1, nv + 1); U, V = np.meshgrid(u, v, indexing="ij"); a, b, c, d = r.uniform(0, 6.28, 4); Z = (np.sin(U * 2.2 + a) * np.sin(V * 2.7 + b) * .010 + np.sin(U * 5 + V * 3 + c) * .004) * (0 if wet else 1); su, sv = r.choice([-1, 1], 2); lift = np.clip((U * su + V * sv) - r.uniform(.1, .9), 0, 2) ** 2 * .05 * curl + np.clip(-U * su * .9 - V * .2 - .55, 0, 2) ** 2 * .06 * curl; Z = Z + (0 if wet else 1) * lift
    if crumple:
        from mathutils import noise as mn
        Z = Z + crumple * np.array([[abs(mn.noise(Vector((p * 2.6 + a, q * 3.2 + b, c)))) + .5 * abs(mn.noise(Vector((p * 6 + a, q * 7 + b, d)))) for q in v] for p in u])
    k = 1 - np.clip(Z, 0, .05) * 2; X = U * w / 2 * k; Y = V * h / 2 * k; P = np.stack([X, Y, Z - Z.min() + .0012], -1).reshape(-1, 3); x0, y0 = cell % 4 / 4, 1 - (cell // 4 + 1) / 3; uv = np.stack([x0 + (crop[0] + (U + 1) / 2 * (crop[2] - crop[0])) * .2495 + .0002, y0 + (crop[1] + (V + 1) / 2 * (crop[3] - crop[1])) * .3328 + .0003], -1).reshape(-1, 2)
    M = rotz(np.array([r.uniform(0, 6.28) if rot is None else rot]))[0] if M is None else M; S.add(P, grid_faces(nu, nv), M_paper(), M[None], [(x, y, z)], sway=np.clip(lift / .05, 0, 1.6).reshape(-1), uv=uv)
def receipt(S, cell, x, y, z, r, L=.34, w=.075, coil=5.0):
    n = 26; t = np.linspace(0, 1, n); a = np.cumsum(np.r_[0, np.full(n - 1, 1 / (n - 1))] * coil * (t ** 2.0) * 3 * np.linspace(0, 1, n)); P = np.zeros((n, 3))
    for i in range(1, n): P[i] = P[i - 1] + np.array([0, math.cos(a[i]), math.sin(a[i])]) * L / (n - 1)
    P[:, 2] -= P[:, 2].min(); v = np.concatenate([P + [-w / 2, 0, 0], P + [w / 2, 0, 0]]); f = [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)]; x0, y0 = cell % 4 / 4, 1 - (cell // 4 + 1) / 3; uv = [(x0 + .002, y0 + .33 * (1 - q)) for q in t] + [(x0 + .247, y0 + .33 * (1 - q)) for q in t]; S.add(v, f, M_paper(), rotz(np.array([r.uniform(0, 6.28)])), [(x, y, z + .001)], sway=np.r_[t, t] ** 2, uv=uv)
def can(S, x, y, r, col, crush=.4):
    n, m = 14, 7; v = []; a0 = r.uniform(0, 6.28)
    for i, (rr, z) in enumerate([(.0, 0), (.024, 0), (.032, .008), (.033, .03), (.033, .06), (.033, .10), (.027, .118), (.026, .12), (.0, .118)]):
        for j in range(n): t = 2 * math.pi * j / n; k = 1 - crush * (.5 + .5 * math.cos(t * 1 - a0 + z * 30)) * math.sin(max(0, min(1, z / .12)) * math.pi); v.append((rr * k * math.cos(t) + crush * .012 * math.sin(z * 60), rr * k * math.sin(t), z * (1 - crush * .25)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(8) for j in range(n)]; mats = [paint("alu", (.55, .55, .56), .35, .9, .35) if i in (0, 1, 6, 7) else col for i in range(8) for j in range(n)]; M = rotz(np.array([r.uniform(0, 6.28)])) @ rotx(np.array([math.pi / 2])) @ rotz(np.array([r.uniform(0, 6.28)])); low = np.einsum("ij,nj->ni", M[0], np.array(v))[:, 2].min(); S.add(v, f, mats, M, [(x, y, -low)])
def model(name, obj, col, loc, rot=(0, 0, 0), scale=1.0, dust=.5, newname=None):
    """bring one CC0 Poly Haven object in, packed textures"""
    p = f"{AS}{name}/{name}.blend"
    with bpy.data.libraries.load(p) as (s, d): d.objects = [o for o in s.objects if o == obj]
    o = d.objects[0]; col.objects.link(o); o.parent = None; o.matrix_world = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(scale, 4); o.name = newname or "DECAY_" + obj; o.data.name = o.name
    for m in dk.mats(o):
        m.name = "DECAY_" + m.name
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE" and n.image and not n.image.packed_file: n.image.pack()
        if dust: dk.dust(m, dust, side=.15)
    return o
def drop_to(o, z=0.0): bpy.context.view_layer.update(); o.location.z += z - min((o.matrix_world @ Vector(c)).z for c in o.bound_box)

def gumballs(S, x, y, r):
    red, chrome, gl = paint("gum_red", (.42, .035, .025), .32, 0, .45), paint("gum_chrome", (.5, .5, .5), .28, .9, .5), None
    def g_(g): tr = g.node("ShaderNodeBsdfTransparent"); s = g.mixs(.16, dk.V(g, tr.outputs[0]), g.diffuse((.33, .30, .25))); return g.mixs(g.fresnel(1.45), s, g.glossy((1, 1, 1), .06))
    gl = lt.mat("DECAY_gum_globe", g_)
    def balls(g): c = lt.ramp(g, g.attr("rnd"), [(0, (.50, .055, .04)), (.2, (.62, .42, .05)), (.4, (.07, .20, .38)), (.55, (.10, .32, .09)), (.72, (.60, .56, .50)), (.86, (.55, .20, .04)), (.96, (.05, .04, .035))]); sun = g.sst(-.9, .9, g.dot(g.geo("Normal"), (-.8, -.35, .5))); c = g.mixc(c, (.52, .48, .41), .12 + .34 * sun); return g.mixs(g.fresnel(1.4) * .5, g.diffuse(c), g.glossy((1, 1, 1), .35))
    bm = lt.mat("DECAY_gumballs", balls); iv, if_ = ball(2)
    for k in range(3):
        X = x + (k - 1) * .27; fill = (.55, .30, .72)[k]; pipe(S, [(X, y, .03), (X, y, .62)], .022, chrome); lathe(S, [(.0, 0), (.13, 0), (.13, .015), (.05, .035), (.02, .05)], 24, chrome, (X, y, 0)); box(S, (X, y, .62), (.17, .17, .20), red, 0, .012); box(S, (X, y - .088, .66), (.10, .012, .12), chrome, 0, .004); lathe(S, [(0, 0), (.022, 0), (.022, .012), (0, .012)], 12, chrome, (X, y - .096, .755), rotx(np.array([math.pi / 2]))[0]); box(S, (X, y - .10, .665), (.05, .03, .035), chrome, 0, .003)
        lathe(S, [(.06, 0), (.105, .03), (.125, .09), (.120, .15), (.09, .205), (.05, .225)], 28, gl, (X, y, .82)); lathe(S, [(.055, 0), (.075, .01), (.065, .035), (.02, .05), (.0, .052)], 24, red, (X, y, 1.04)); n = 420; p = []
        for q in range(3000):
            a, b, c = r.uniform(-.118, .118, 3); z = .09 + c
            if a * a + b * b + (c) ** 2 < .108 ** 2 and z < .225 * fill + .015 * math.sin(a * 30): p.append((X + a, y + b, .82 + z))
            if len(p) >= n: break
        p = np.array(p); S.add(iv * .0088, if_, bm, None, p, rnd=r.random(len(p)))
    pipe(S, [(x - .33, y, .60), (x + .33, y, .60)], .012, chrome); reg("gumball machines, colours faded on the skylight side", (x, y, .8), .75, "three globes, one nearly empty")
def ball(lv):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=lv, radius=1); b.verts.ensure_lookup_table(); v = np.array([q.co[:] for q in b.verts]); f = [tuple(q.index for q in p.verts) for p in b.faces]; b.free(); return v, f
def bucket(S, x, y, r):
    ye, wr, st = paint("mop_yellow", (.50, .33, .045), .5, 0, .55), paint("wringer", (.30, .20, .035), .55, 0, .5), paint("mop_stick", (.33, .22, .12), .6, 0, .4); box(S, (x, y, .06), (.30, .42, .32), ye, .3, .02, 1.22); box(S, (x, y, .375), (.375, .52, .012), ye, .3, .004)
    c, s = math.cos(.3), math.sin(.3); w = lambda a, b, z: (x + a * c - b * s, y + a * s + b * c, z)
    for a in (-.13, .13):
        for b in (-.19, .19): lathe(S, [(0, 0), (.026, .004), (.026, .046), (0, .05)], 12, paint("wheel", (.04, .04, .04), .6), w(a, b, 0))
    box(S, w(0, .13, .38), (.28, .16, .14), wr, .3, .01, 1.05); pipe(S, [w(.10, .13, .50), w(.10, -.16, .74)], .010, wr); pipe(S, smooth_path([w(-.02, .02, .33), w(-.08, .22, .95), w(-.16, .47, 1.62)]), .0125, st); box(S, w(0, 0, .30), (.33, .46, .02), lt.mat("DECAY_mopsolid", lambda g: g.diffuse(g.mixc((.055, .048, .038), (.16, .14, .11), g.noise(g.geo("Position"), 40, 4)), 1, g.bump(g.noise(g.geo("Position"), 60, 4), .01, 1))), .3, .004)
    for k in range(60): a = r.uniform(0, 6.28); q = np.array(w(-.02, .0, .36)); d = np.array([math.cos(a), math.sin(a), 0]) * r.uniform(.03, .13); pipe(S, smooth_path([q + [0, 0, .06], q + d * .6 + [0, 0, .03], q + d + [0, 0, -.03 - .02 * r.random()]], 3), .0045, paint("mophead", (.20, .175, .14), .95, 0, .3), 4)
    reg("mop and bucket, the water gone solid", (x, y, .5), 1.2, "yellow wringer bucket, mop frozen in grey crust")
def shoe(S, x, y, z, rot, r, L=.150):
    """child's canvas shoe"""
    n = 18; secs = []; T = np.linspace(0, 1, 12); red = paint("shoe", (.24, .05, .055), .9, 0, .6); rub = paint("shoe_sole", (.34, .32, .28), .8, 0, .55); v = []
    wid = lambda t: .031 * (.80 + .35 * math.sin(math.pi * (t * .85 + .05))) * (1 if t > .06 else .8) * (1 - max(0, t - .86) * 4.2); top = lambda t: .058 - .012 * math.sin(math.pi * min(1, t / .45)) if t < .45 else .050 - (t - .45) * .055
    for t in T:
        for j in range(n): a = math.pi * j / (n - 1); v.append((wid(t) * math.cos(a), (t - .5) * L, .012 + (top(t) - .012) * math.sin(a) ** .75))
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(11) for j in range(n - 1) if not (i < 5 and 6 <= j <= 10)]; M = rotz(np.array([rot])) @ roty(np.array([.0])); S.add(v, f, red, M, [(x, y, z)]); v = []
    for zz, g in ((0, .92), (.003, 1.06), (.013, 1.08), (.015, 1.0)):
        for i in range(24): a = 2 * math.pi * i / 24; t = .5 + .5 * math.sin(a); v.append((wid(min(.98, max(.02, t))) * g * math.cos(a) * 1.08, (t - .5) * L * 1.05 * g, zz))
    f = [(i * 24 + j, i * 24 + (j + 1) % 24, (i + 1) * 24 + (j + 1) % 24, (i + 1) * 24 + j) for i in range(3) for j in range(24)]; S.add(v, f, rub, M, [(x, y, z)])
    q = lambda a, b, c: tuple(np.array([x, y, z]) + M[0] @ np.array([a, b, c]))
    for k in range(4): t = .42 + k * .075; h = top(t) + .001; pipe(S, [q(-.016, (t - .5) * L, h - .004), q(0, (t - .47) * L, h + .003), q(.016, (t - .5) * L, h - .004)], .0016, rub, 5)
    pipe(S, smooth_path([q(.014, -.01, .046), q(.04, .0, .03), q(.055, .02, .004), q(.075, .012, .002), q(.09, .03, .002)]), .0014, rub, 5); pipe(S, smooth_path([q(-.012, -.01, .046), q(-.035, -.015, .03), q(-.05, .0, .003), q(-.06, .025, .002)]), .0014, rub, 5); reg("a child's single shoe on the bench", (x, y, z + .03), .15, "red canvas, lace undone")
def bag(S, x, y, rot, r):
    """paper carrier bag on its side"""
    n = 9; w, d, h = .30, .11, .36; c1 = paint("bag", (.36, .27, .33), .8, 0, .45); from_ = lt.mn; v = []
    prof = [(-w / 2, -d / 2), (0, -d / 2), (w / 2, -d / 2), (w / 2, 0), (w / 2, d / 2), (0, d / 2), (-w / 2, d / 2), (-w / 2, 0)]
    for i in range(n):
        t = i / (n - 1)
        for px, py in prof: k = 1 + .18 * t * math.sin(px * 40 + py * 60); v.append((px * k + .012 * from_.noise(Vector((px * 9, t * 6, 1))), py * (1 - .45 * t * (abs(px) < .1)) + .022 * from_.noise(Vector((px * 11, t * 7, py * 11))), t * h))
    f = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n - 1) for j in range(8)] + [(0, 1, 2, 3), (0, 3, 4, 7), (7, 4, 5, 6)]; M = rotz(np.array([rot])) @ rotx(np.array([math.pi / 2 - .12])); low = np.einsum("ij,nj->ni", M[0], np.array(v))[:, 2].min(); S.add(v, f, c1, M, [(x, y, -low)], smooth=False); at = np.array([x, y, -low]); q = lambda a, b, c: at + M[0] @ np.array([a, b, c])
    for s in (-1, 1): pipe(S, smooth_path([q(-.07, s * .05, h - .01), q(-.05, s * .07, h + .09), q(.05, s * .07, h + .09), q(.07, s * .05, h - .01)]), .0022, paint("bag_cord", (.3, .27, .22), .9, 0, .2), 5)
    reg("a carrier bag that was put down and never picked up", (x, y, .1), .38, "mauve paper, handles still up")
def stroller(S, x, y, rot, r):
    al, cl, bk = paint("strl_tube", (.40, .40, .42), .35, .8, .45), paint("strl_cloth", (.09, .16, .25), .9, 0, .7), paint("strl_blk", (.03, .03, .03), .6, 0, .5); c, s = math.cos(rot), math.sin(rot); w = lambda a, b, z: np.array([x + a * c - b * s, y + a * s + b * c, z])
    for k in (-1, 1):
        o = .19 * k; pipe(S, smooth_path([w(-.36, o, .07), w(-.10, o * .95, .40), w(.17, o * 1.02, .82), w(.27, o, .98), w(.36, o, .99), w(.40, o, .93)], 5), .0095, al); pipe(S, [w(.24, o, .07), w(.02, o, .42), w(-.16, o * .95, .55)], .0085, al)
        for a in (-.36, .24):
            for e in (-.022, .022): lathe(S, [(.012, -.008), (.055, -.010), (.062, 0), (.055, .010), (.012, .008)], 18, bk, tuple(w(a, o + e, .062)), rotz(np.array([rot]))[0] @ rotx(np.array([math.pi / 2]))[0])
    pipe(S, [w(.0, -.19, .40), w(-.04, .19, .28)], .007, al); pipe(S, [w(.0, .19, .40), w(-.04, -.19, .28)], .007, al)
    import props2; props2.seat(sys.modules[__name__], S, w, rot, cl, bk); reg("an empty stroller, one strap torn", (x, y, .5), 1.0, "umbrella fold, dust in the lap")
def raffle(S, x, y, r):
    cp, br, vel, bd = paint("carpet", (.20, .035, .05), .95, 0, .75), paint("brassp", (.42, .29, .12), .35, .9, .4), paint("velvet", (.18, .02, .04), .95, 0, .4), paint("board", (.55, .50, .42), .7, 0, .4); lathe(S, [(0, .22), (1.72, .22), (1.75, .20), (1.75, 0)], 48, cp, (x, y, 0), smooth=False); P = []
    for k in range(6): a = k * math.pi / 3 + .3; q = np.array([x + 2.15 * math.cos(a), y + 2.15 * math.sin(a), 0]); P.append(q); lathe(S, [(0, 0), (.15, 0), (.15, .015), (.03, .035), (.018, .05), (.018, .92), (.03, .94), (.03, .97), (.0, 1.0)], 14, br, tuple(q))
    for k in range(5): a, b = P[k] + [0, 0, .90], P[k + 1] + [0, 0, .90]; t = np.linspace(0, 1, 12)[:, None]; pipe(S, a + (b - a) * t - np.array([0, 0, .32]) * 4 * t * (1 - t) * (1 if k != 2 else 0) - (np.array([0, 0, .87]) * np.clip(t * 3, 0, 1) if k == 2 else 0), .016, vel)
    reg("the raffle car's empty platform with its velvet rope", (x, y, .5), 3.6, "one rope unhooked; the car went, the platform stayed")
def grid_strips(S, x, y, z, r, n):
    """bent T-bars and hanger wire that came down with the tiles"""
    al = paint("tbar", (.50, .49, .45), .45, .3, .35); wi = paint("hwire", (.16, .13, .11), .6, .7, .1)
    for k in range(n):
        L = r.uniform(.5, 1.25); a = r.uniform(0, 6.28); c = np.array([x, y, z]) + np.r_[r.normal(0, .35, 2), .0]; t = np.linspace(-1, 1, 9); b = r.normal(0, .10); h = r.uniform(.0, .10) * (r.random() < .5); P = np.c_[t * L / 2, b * (1 - t * t) + (.10 * np.clip(t - .3, 0, 1) if r.random() < .5 else 0), .013 + h * (t + 1) / 2 + .004]; P = P @ rotz(np.array([a]))[0].T + c; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, [0, 0, 1.0]); s /= np.linalg.norm(s, axis=1)[:, None]; u = np.array([0, 0, 1.0]); fl = r.choice([-1, 1])
        for (w0, h0, w1, h1) in ((-.012, 0, .012, 0), (0, 0, 0, .026)): v = np.concatenate([P + s * w0 + u * h0 * fl, P + s * w1 + u * h1 * fl]); v[:, 2] = np.maximum(v[:, 2], z + .001); S.add(v, [(i, i + 1, 9 + i + 1, 9 + i) for i in range(8)], al, smooth=False)
    for k in range(n + 1): L = r.uniform(.2, .6); a = r.uniform(0, 6.28); q = np.array([x, y, z]) + np.r_[r.normal(0, .4, 2), .002]; pipe(S, smooth_path([q, q + [math.cos(a) * L * .4, math.sin(a) * L * .4, r.uniform(.0, .10)], q + [math.cos(a + .5) * L, math.sin(a + .5) * L, .002]], 4), .0013, wi, 4)
def coins(S, c, rad, z, n, r, mat, d=(.009, .0122), th=.0017):
    a = r.uniform(0, 6.28, n); q = rad * np.sqrt(r.uniform(.02, 1, n)); v = [(math.cos(t), math.sin(t), h) for h in (0, 1) for t in np.arange(12) * math.pi / 6] + [(0, 0, 1)]; f = [(j, (j + 1) % 12, 12 + (j + 1) % 12, 12 + j) for j in range(12)] + [(12 + j, 12 + (j + 1) % 12, 24) for j in range(12)]; s = r.uniform(*d, n); M = rotz(a) @ rotx(r.normal(0, .06, n)); M = M * np.stack([s, s, np.full(n, th)], -1)[:, None, :]; S.add(v, f, mat, M, np.stack([c[0] + q * np.cos(a * 7), c[1] + q * np.sin(a * 7), np.full(n, z)], -1), smooth=False)
def M_coin():
    def b(g): r_ = g.attr("rnd"); c = lt.ramp(g, r_, [(0, (.32, .14, .06)), (.45, (.20, .10, .05)), (.6, (.46, .43, .39)), (.85, (.12, .22, .15)), (1, (.40, .36, .30))]); n = g.noise(g.geo("Position"), 300, 3); return g.mixs(.45 * g.sst(.7, .35, n), g.diffuse(g.mixc(c, (.10, .09, .07), .5)), g.glossy(c, .28))
    return lt.mat("DECAY_coin", b)
def M_token(): return lt.mat("DECAY_token", lambda g: g.mixs(.5 * g.sst(.7, .35, g.noise(g.geo("Position"), 260, 3)), g.diffuse((.20, .14, .06)), g.glossy((.55, .38, .16), .3)))

def build(Z):
    r = R; C, K, E, F, W, U = (Soup() for _ in range(6)); by = lambda x: C if x < 7.5 else K if x < 29.5 else E
    # ---- paper. A few groups with a reason, not confetti
    G = [(9.3, -5.2, .9, (3, 3, 0, 6), 7, "receipts and flyers in front of the record store"), (13.2, 4.9, .8, (0, 8, 6), 5, "flyers by the video store door"), (20.4, 5.2, .7, (8, 8, 8, 1), 8, "beach brochures spilled from Faraway Travel"), (25.2, 4.7, 1.2, (5, 5, 5, 0), 10, "strips of arcade tickets"), (10.1, 5.3, .5, (7, 4, 4), 6, "pretzel coupons"), (5.6, -2.9, .7, (1, 1, 0), 5, "mall maps under the directory"), (28.0, -3.9, .9, (0, 11, 2), 5, "newspaper blown against the escalator"), (21.4, -5.2, .8, (0, 0, 6), 4, "sale flyers"), (3.4, -6.0, .6, (2, 6), 4, "napkins near the bench"), (33.8, -4.3, .8, (0, 11, 6), 5, "flyers behind the escalator")]
    import paper3; q3 = np.random.default_rng(1996)
    for x, y, sp, cells, n, note in G:
        S = by(x)
        for k in range(n):
            c = int(q3.choice(cells)); px, py = x + q3.normal(0, sp * .6), y + q3.normal(0, sp * .45); py = math.copysign(min(abs(py), 5.85 if px > 8 else 6.7), py); wet = float(lt.fmap(np.array([px]), np.array([py]))[0][0]) > -.4
            if c in (3, 4) and not wet: receipt(S, c, px, py, 0, q3, q3.uniform(.16, .42), .072, q3.uniform(1.5, 7))
            elif c in (3, 4): paper3.leaf_(S, paper3.M_wet(), c, px, py, .072, q3.uniform(.16, .34), q3, [], .0003, .6)
            elif c == 5: paper3.leaf_(S, paper3.M_wet() if wet else paper3.M_dry(), 5, px, py, .052, .30, q3, [] if wet else [(0, 1, q3.uniform(-.4, .5), q3.uniform(.2, 1.4), q3.uniform(.004, .06))], .0006, 0)
            else: paper3.one(S, c, px, py, q3, wet)
        reg(note, (x, y, .02), sp * 1.6, "paper: soaked, folded, rolled or torn, no two alike")
    paper3.extra(by, q3, reg)
    sheet(K, 9, 15.0, -5.72, .0, .14, .19, r, .8, rot=.4); reg("a note: Gone to say goodbye. Back in 5 minutes.", (15.0, -5.72, .02), .19, "fell off the record store's door"); sheet(C, 10, 2.95, -6.45, .462, .21, .28, r, .5, rot=1.9); reg("a child's drawing: ME AT THE MALL", (2.95, -6.45, .46), .28, "on the court bench")
    sheet(K, 2, 20.15, 4.62, .462, .29, .385, r, 1.4, rot=1.75); reg("The Eastlight Shopper: Mall to close after 13 years", (20.15, 4.62, .46), .38, "newspaper on the gallery bench")
    # ---- cans, straws, caps
    CO = [paint("can_teal", (.05, .20, .20), .4, .3, .5), paint("can_orange", (.42, .13, .03), .4, .3, .5), paint("can_mauve", (.25, .12, .24), .4, .3, .5)]
    for k, (x, y) in enumerate([(9.0, -4.3), (12.7, 5.2), (14.4, -4.3), (19.7, -4.9), (21.7, 5.0), (24.6, 5.4), (27.9, 5.5), (28.9, -2.4), (5.0, -6.3), (2.6, -6.1), (30.7, 2.6), (31.9, -3.7)]): can(by(x), x, y, r, CO[k % 3], r.uniform(.15, .75)); reg("a crushed can", (x, y, .03), .12, "invented brand, colours only") if k % 3 == 0 else None
    for k in range(34): x, y = r.uniform(8, 29), r.choice([-1, 1]) * r.uniform(3.4, 5.8); a = r.uniform(0, 3.14); L = .19; pipe(by(x), [(x, y, .004), (x + L * math.cos(a), y + L * math.sin(a), .004)], .003, paint(f"straw{k%2}", ((.52, .47, .42), (.45, .16, .14))[k % 2], .5, 0, .3), 6)
    # ---- ceiling metal at the falls
    for x, y, t, fz in lt.FALLS: grid_strips((by(x) if x > -10.5 else W) if fz == 0 else U, x, y, fz, r, 1 + t)
    for x, y in ((47.2, 3.8), (55.2, -5.2), (60.2, 5.8)): grid_strips(F, x, y, 4.8, r, 3)
    reg("bent ceiling grid and hanger wire among the fallen tiles", (11.7, -4.6, .05), 1.2, "under its real hole")
    # ---- fountain: coins, a skin of dirty water, leaves on it
    fx, fy = ct.FOUNTAIN; reg("coins in the fountain, wishes nobody collected (SHELL's, under its water)", (fx, fy - .9, .10), .024, "")      # SHELL owns the bowl, the coins and the water at z .315

    a = r.uniform(0, 6.28, 90); q = 1.26 - r.exponential(.16, 90).clip(0, .7); lt.leaves(C, fx + q * np.cos(a), fy + q * np.sin(a), np.full(90, .3155), flat=np.ones(90, bool), wet=np.ones(90, bool))
    coins(K, (24.6, 4.6), 1.5, .001, 46, r, M_token(), (.0115, .0115), .002); reg("arcade tokens in the dust", (24.6, 4.6, 0), .023, "46 of them, thickest at the entrance")
    # ---- things people left
    shoe(K, 16.55, -4.72, .462, 2.1, r); bucket(K, 18.15, -5.50, r); gumballs(K, 19.2, 5.72, r); bag(K, 13.75, 4.55, 2.4, r); stroller(K, 22.35, 5.15, -2.5, r); raffle(C, -5.6, -2.2, r)
    import props2; props2.umbrella(sys.modules[__name__], K, 24.6, -5.0, .9, r)
    # ---- CC0 models
    try:
        o = model("WetFloorSign_01", "WetFloorSign_01", Z["CONC"], (10.0, -3.05, 0), (0, 0, .5), 1.0, .45); drop_to(o, -.001); reg("the WET FLOOR sign, standing in an actual puddle", (10.0, -3.05, .3), .63, "with its reflection")
        o = model("wheelchair_01", "wheelchair_01", Z["COURT"], (7.35, -5.95, 0), (0, 0, 2.2), 1.0, .7); drop_to(o); reg("the mall's courtesy wheelchair by the payphones", (7.35, -5.95, .5), 1.1, "")
        o = model("cardboard_box_01", "cardboard_box_01", Z["COURT"], (6.45, -3.95, 0), (0, 0, .35), 1.0, .55); drop_to(o); reg("the lost-property box under the directory", (6.45, -3.95, .2), .5, "")
        o = model("trashbag", "trashbag", Z["ESC"], (30.9, -4.9, 0), (0, 0, 1.0), 1.0, .6); drop_to(o)
        o2 = o.copy(); o2.name = "DECAY_trashbag2"; Z["ESC"].objects.link(o2); o2.location = (31.5, -5.2, 0); o2.rotation_euler = (0, 0, 2.9); o2.scale = (.9, 1.05, .85); drop_to(o2)
        for k, a in enumerate(("ladder_section_01",)): o = model("ladder_sectioned_01", a, Z["CONC"], (27.7, -5.62, 0), (-.30, 0, 0), 1.15, .5); drop_to(o); reg("a ladder under an open ceiling: somebody meant to fix it", (27.7, -5.6, 1.1), 2.4, "")
        o = model("plastic_broom", "plastic_broom", Z["CONC"], (12.35, 5.72, 0), (.16, 0, .3), 1.0, .5); drop_to(o); reg("a broom leaning on the pier", (12.35, 5.7, .6), 1.2, "")
        o = model("round_spectacles", "round_spectacles", Z["CONC"], (20.55, 4.66, .463), (0, 0, 2.4), .92, .35); drop_to(o, .461); reg("reading glasses beside the newspaper", (20.55, 4.66, .47), .14, "")
    except Exception as ex: import traceback; traceback.print_exc()
    # ---- first cup of the thread: beside the fountain
    cp = ct.ROOT + "/seats/TABLE/out/cup.blend"
    try:
        with bpy.data.libraries.load(cp) as (s, d): d.objects = [n for n in s.objects if n.startswith("CUP_dusty")]; print("cup objects", [n for n in s.objects][:30])
        for o in d.objects: Z["COURT"].objects.link(o); o.location = Vector((3.78, 1.36, .452)) if o.parent is None else o.location; o.rotation_euler.z = 2.2 if o.parent is None else o.rotation_euler.z
        reg("CUP THREAD 1: the old Eastlight cup on the fountain rim", (3.78, 1.36, .5), .09, "the same print as the last shot")
    except Exception as ex: print("cup", ex)
    for S, n, z in ((C, "COURT", "COURT"), (K, "CONC", "CONC"), (E, "ESC", "ESC"), (F, "FOOD", "FOOD"), (W, "WEST", "WEST"), (U, "UPPER", "UPPER")):
        o = S.obj(f"DECAY_props_{n}", Z[z], True)
        if o: pl.sway(o, Flutter=.010, Bend=0, Z0=0, Height=1, Speed=2.2, Calm=.0); print("props", n, S.tris(), len(S.mats))
    json.dump(REG, open(ct.ROOT + "/seats/DECAY/out/details.json", "w"), indent=0); print("details", len(REG))
def skin(g):
    P = g.geo("Position"); n = g.noise(P, 5, 4, .62); film = g.sst(.42, .66, n) * .55; tr = g.node("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.42, .40, .32, 1); s = g.mixs(film, dk.V(g, tr.outputs[0]), g.diffuse(g.mixc((.10, .085, .062), (.055, .07, .03), g.noise(P, 13, 3)))); return g.mixs(g.fresnel(1.333), s, g.glossy((1, 1, 1), .01 + film * .3, g.bump(g.noise(P, 6, 1), .0002, .6)))
