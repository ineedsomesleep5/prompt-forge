"""Dead palms, the living tree, ivy from the roof, ferns, moss, mushrooms, weeds. Leaves are geometry. Movement: node group DECAY_sway, a pure function of the frame."""
from soup import *
import litter as lt, decay as dk
from mathutils import noise as mn, Vector
R = np.random.default_rng(83)
def nrm(v): return v / (np.linalg.norm(v) + 1e-12)

def sway_group():
    """offset = sway * flutter noise per part + slow bend that grows with height. The air handler comes on at VENTS_ON."""
    g = bpy.data.node_groups.get("DECAY_sway")
    if g: return g
    g = bpy.data.node_groups.new("DECAY_sway", "GeometryNodeTree"); I = g.interface; I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    for n, d in (("Flutter", .012), ("Bend", .05), ("Z0", .5), ("Height", 6.0), ("Speed", 1.0), ("Calm", .10)): I.new_socket(n, in_out="INPUT", socket_type="NodeSocketFloat").default_value = d
    I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N, L = g.nodes, g.links
    def nd(t, **p):
        n = N.new(t)
        for k, v in p.items(): setattr(n, k, v)
        return n
    def m(op, a, b=None, vec=False):
        n = nd("ShaderNodeVectorMath" if vec else "ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if v is None: continue
            s = n.inputs["Scale"] if vec and op == "SCALE" and i == 1 else n.inputs[i]
            if isinstance(v, bpy.types.NodeSocket): L.new(v, s)
            else: s.default_value = v
        return n.outputs[0]
    gi = nd("NodeGroupInput"); O = gi.outputs; t = nd("GeometryNodeInputSceneTime").outputs["Seconds"]
    def attr(n): a = nd("GeometryNodeInputNamedAttribute", data_type="FLOAT"); a.inputs[0].default_value = n; return a.outputs[0]
    def noise4(vec, w, scale, det): n = nd("ShaderNodeTexNoise", noise_dimensions="4D"); L.new(vec, n.inputs["Vector"]); L.new(w, n.inputs["W"]); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = det; return m("SUBTRACT", n.outputs[1], (.5, .5, .5), True), n.outputs[0]
    mr = nd("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); L.new(t, mr.inputs[0]); mr.inputs[1].default_value = ct.VENTS_ON + .3; mr.inputs[2].default_value = ct.VENTS_ON + 2.6; L.new(O["Calm"], mr.inputs[3]); mr.inputs[4].default_value = 1.0
    c = nd("ShaderNodeCombineXYZ"); sid = attr("sid"); L.new(m("MULTIPLY", sid, 3.17), c.inputs[0]); L.new(m("MULTIPLY", sid, 1.31), c.inputs[1])
    f, _ = noise4(c.outputs[0], m("MULTIPLY", m("MULTIPLY", t, 1.5), O["Speed"]), 1.0, 1.5); f = m("SCALE", f, m("MULTIPLY", m("MULTIPLY", attr("sway"), O["Flutter"]), 4.0), True)
    P = nd("GeometryNodeInputPosition").outputs[0]; b, _ = noise4(P, m("MULTIPLY", m("MULTIPLY", t, .32), O["Speed"]), .22, 1.0); sp = nd("ShaderNodeSeparateXYZ"); L.new(P, sp.inputs[0]); h = m("DIVIDE", m("ABSOLUTE", m("SUBTRACT", sp.outputs[2], O["Z0"])), O["Height"]); b = m("SCALE", b, m("MULTIPLY", m("MULTIPLY", h, h), m("MULTIPLY", O["Bend"], 4.0)), True)
    tot = m("SCALE", m("ADD", f, b, True), mr.outputs[0], True); sp_ = nd("GeometryNodeSetPosition"); L.new(O["Geometry"], sp_.inputs[0]); L.new(tot, sp_.inputs["Offset"]); L.new(sp_.outputs[0], nd("NodeGroupOutput").inputs[0]); return g
def sway(o, **kw):
    if o is None: return
    md = o.modifiers.new("sway", "NODES"); md.node_group = sway_group()
    for it in md.node_group.interface.items_tree:
        if it.in_out == "INPUT" and it.name in kw: getattr(md.properties.inputs, it.identifier).value = float(kw[it.name])

# ---------- materials
PALM = [(0, (.065, .040, .020)), (.35, (.14, .088, .042)), (.7, (.24, .165, .085)), (1, (.33, .25, .145))]
GREEN = [(0, (.020, .052, .010)), (.4, (.036, .092, .014)), (.8, (.070, .135, .022)), (.94, (.16, .17, .03)), (1, (.22, .13, .03))]
def M_palm(): return lt.leaf_mat("DECAY_palm", PALM, .10, .75, .6, .12)
def M_green(): return lt.leaf_mat("DECAY_leaf_live", GREEN, .30, .10, .38, .5, .10)
def M_ivy(): return lt.leaf_mat("DECAY_ivy", [(0, (.012, .034, .010)), (.5, (.022, .058, .014)), (.85, (.05, .085, .02)), (1, (.13, .09, .03))], .15, .22, .30, .6, .06)
def M_fern(): return lt.leaf_mat("DECAY_fern", [(0, (.030, .085, .010)), (.6, (.065, .150, .018)), (.9, (.13, .15, .03)), (1, (.17, .095, .03))], .35, .0, .55, .12, .06)
def M_bark():
    def b(g): P = g.geo("Position"); n = g.noise(g.vm("MULTIPLY", P, (1, 1, .22)), 55, 4, .7); l = g.noise(P, 7, 3); c = g.mixc((.060, .046, .034), (.165, .140, .108), n); c = g.mixc(c, (.045, .062, .022), g.sst(.52, .7, l) * .6); return g.diffuse(c, 1.0, g.bump(n, .006, .9))
    return lt.mat("DECAY_bark", b)
def M_trunk():
    def b(g): P = g.geo("Position"); z = g.sep(P)[2]; n = g.noise(P, 40, 4, .7); ringz = g.sst(.10, .0, g.abs(g.m("FRACT", z * 17 + n * .5) - .5)); f = g.noise(g.vm("MULTIPLY", P, (1, 1, .12)), 130, 3, .7); c = g.mixc((.075, .055, .038), (.20, .16, .115), f * .6 + n * .4); c = g.mixc(c, (.035, .026, .018), ringz * .8); return g.diffuse(c, 1.0, g.bump(f * .6 + n * .5 - ringz, .005, .9))
    return lt.mat("DECAY_palm_trunk", b)
def M_soil():
    def b(g): P = g.geo("Position"); n = g.noise(P, 26, 5, .7); e = g.voro(g.vm("ADD", P, g.vm("SCALE", g.noise(P, 9, 2, col=True), scale=.05)), 24, "DISTANCE_TO_EDGE"); cr = g.sst(.030, .0, e) * g.sst(.50, .62, g.noise(P, 4, 3)); c = g.mixc((.022, .016, .011), (.075, .056, .038), n); c = g.mixc(c, dk.DUST, g.sst(.5, .75, g.noise(P, 5, 3)) * .4); c = g.mixc(c, (.012, .010, .008), cr); return g.diffuse(c, 1.0, g.bump(n - cr * 1.2, .008, 1.0))
    return lt.mat("DECAY_soil", b)
def M_moss():
    def b(g): P = g.geo("Position"); n = g.noise(P, 150, 3, .75); l = g.noise(P, 12, 3); c = g.mixc((.018, .040, .006), (.085, .135, .018), n * .65 + l * .35); c = g.mixc(c, (.12, .085, .035), g.sst(.58, .74, l) * .7); return g.diffuse(c, 1.0, g.bump(n, .006, 1.0))
    return lt.mat("DECAY_moss", b)
def M_cap(): return lt.mat("DECAY_mushroom", lambda g: g.mixs(g.fresnel(1.4) * .5, g.diffuse(g.mixc((.20, .11, .05), (.55, .42, .27), g.sst(.0, 1.0, uv0(g)))), g.glossy((1, 1, 1), .3)))
def uv0(g): return lt.uvn(g)[0]

# ---------- strips: anything long and thin that hangs
def strip(p, d, L, w, droop, r, seg=5, fold=.35, side=None, taper=.9):
    """leaflet from p along d that sags by droop (0 stiff, 1 limp). verts (3 per ring), faces, sway, uv"""
    P = [np.array(p, float)]; d = nrm(np.array(d, float)); dn = np.array([0, 0, -1.0]); st = L / seg; D = [d]
    for i in range(seg): d = nrm(d + dn * droop * (.35 + i / seg) + r.normal(0, .05, 3)); D.append(d); P.append(P[-1] + d * st)
    v, uv, sw = [], [], []; s0 = np.cross(D[0], [0, 0, 1.0]) if side is None else side; s0 = nrm(s0); tw = r.normal(0, .5)
    for i, (q, d) in enumerate(zip(P, D)):
        t = i / seg; s = nrm(s0 - d * s0.dot(d)); n = np.cross(s, d); a = tw * t; s, n = s * math.cos(a) + n * math.sin(a), n * math.cos(a) - s * math.sin(a); hw = w * .5 * (min(1, .25 + t * 5) * (1 - t ** 2.2 * taper))
        v += [q - s * hw + n * hw * fold, q, q + s * hw + n * hw * fold]; uv += [(-1, t), (0, t), (1, t)]; sw += [t * t] * 3
    f = [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(seg) for j in (0, 1)]; return v, f, sw, uv
def rachis(p, d, L, droop, r, n=16, kink=None):
    P = [np.array(p, float)]; d = nrm(np.array(d, float)); D = [d]; dn = np.array([0, 0, -1.0])
    for i in range(n):
        t = i / n; k = droop * (.3 + 1.1 * t)
        if kink is not None and abs(t - kink) < .5 / n: k += 1.5
        d = nrm(d + dn * k * (1 + d[2]) * .5 + r.normal(0, .025, 3)); D.append(d); P.append(P[-1] + d * L / n)
    return np.array(P), np.array(D)
def frond(S, ML, MS, p, d, L, droop, r, pairs=34, ll=.40, lw=.024, limp=.35, miss=.15, stem=.011, zmin=None, kink=None, seg=5, start=.22):
    P, D = rachis(p, d, L, droop, r, kink=kink)
    if zmin is not None: P[:, 2] = np.maximum(P[:, 2], zmin + .01 + .03 * r.random())
    v, f = tube(P, np.linspace(stem, stem * .25, len(P)), 4); S.add(v, f, MS, rnd=[r.random()]); base = r.random() * .7; V, F, W, U, Q = [], [], [], [], []; n0 = 0
    for k in range(pairs):
        t = start + (1 - start) * (k + r.random() * .5) / pairs; i = min(int(t * (len(P) - 1)), len(P) - 2); a = t * (len(P) - 1) - i; q = P[i] * (1 - a) + P[i + 1] * a; d = nrm(D[i]); s = np.cross(d, [0, 0, 1.0]); s = nrm(s) if np.linalg.norm(s) > .05 else np.array([1.0, 0, 0])
        for sg in (-1, 1):
            if r.random() < miss: continue
            l = ll * (math.sin(math.pi * min(1, (t - start) / (1 - start) * .85 + .12)) ** .6) * r.uniform(.75, 1.1) * (r.uniform(.25, .7) if r.random() < .12 else 1); dd = s * sg * r.uniform(.8, 1.1) + d * r.uniform(.35, .85) + np.array([0, 0, .25]); v, f, sw, uv = strip(q, dd, l, lw * r.uniform(.7, 1.2), limp * r.uniform(.6, 1.6), r, seg)
            if zmin is not None: v = [np.array([a_[0], a_[1], max(a_[2], zmin + r.random() * .006)]) for a_ in v]
            V += v; F += [tuple(x + n0 for x in q_) for q_ in f]; W += sw; U += uv; Q += [min(1, base + r.random() * .3)] * len(v); n0 += len(v)
    if V: S.add(V, F, ML, rnd=[base], sway=W, uv=U); S.r[-1] = np.array(Q); S.id[-1] = np.repeat(np.arange(len(V) // (3 * (seg + 1))) + S.k * 97, 3 * (seg + 1))[:len(V)]

def M_palmfloor(): return lt.leaf_mat("DECAY_palm_floor", [(0, (.040, .026, .014)), (.35, (.075, .050, .027)), (.7, (.115, .080, .044)), (1, (.150, .112, .066))], .04, .85, .75, .10)
def flatfrond(S, x, y, ang, L, r, z=.0, pairs=46, ll=.36):
    """a dead frond as it lies: heavy midrib, dense narrow leaflets pressed flat in one direction, many overlapping, some snapped"""
    n = 18; t = np.linspace(0, 1, n); bend = r.normal(0, .30); a = ang + bend * t ** 1.4; st = L / (n - 1); P = np.c_[x + np.r_[0, np.cumsum(np.cos(a[:-1]) * st)], y + np.r_[0, np.cumsum(np.sin(a[:-1]) * st)], z + .0125 - .0075 * t + .010 * np.exp(-((t - r.uniform(.3, .6)) / .12) ** 2) * r.uniform(0, 1)]
    v, f = tube(P, np.linspace(.0125, .0022, n) * np.where(t < .07, 1.7, 1), 6); S.add(v, f, M_trunk(), rnd=[r.random()])
    for k in range(pairs):
        u = .15 + .85 * (k + r.random() * .6) / pairs; u = min(u, .995); i = min(int(u * (n - 1)), n - 2); e = u * (n - 1) - i; q = P[i] * (1 - e) + P[i + 1] * e; aa = a[i]; prof = math.sin(math.pi * min(1, (u - .15) / .85 * .80 + .16)) ** .7
        for sg in (-1, 1):
            if r.random() < .07: continue
            l = ll * prof * r.uniform(.82, 1.12) * (r.uniform(.25, .65) if r.random() < .13 else 1); th = aa + sg * (math.radians(62 - 34 * u) + r.normal(0, .10)); cu = r.normal(-.05 * sg, .09); w = r.uniform(.017, .027); lay = r.uniform(.001, .009); seg = 5; v, uv = [], []; pt = q.copy()
            for j in range(seg + 1):
                c = j / seg; h = th + cu * j; d = np.array([math.cos(h), math.sin(h), 0]); s_ = np.array([-d[1], d[0], 0]); hw = w * .5 * min(1, .35 + c * 4) * (1 - c ** 2.6 * .93); zz = max(z + .0022, (q[2] - .003) * (1 - c) ** 1.6 + (z + .002 + lay) * (1 - (1 - c) ** 1.6) + r.normal(0, .0011)); m = np.array([pt[0], pt[1], zz]); v += [m - s_ * hw - [0, 0, hw * .28 * (1 - c)], m + [0, 0, .0014], m + s_ * hw - [0, 0, hw * .28 * (1 - c)]]; uv += [(-1, c), (0, c), (1, c)]; pt = pt + d * l / seg
            v = np.array(v); v[:, 2] = np.maximum(v[:, 2], z + .0012); S.add(v, [(3 * j + g, 3 * j + 3 + g, 3 * j + 4 + g, 3 * j + 1 + g) for j in range(seg) for g in (0, 1)], M_palmfloor(), rnd=[r.random()], uv=uv)
FLATS = {0: [(-5.55, 3.75, -.4, 1.35), (-5.9, 5.45, .9, 1.1)], 1: [(-5.75, -3.55, .5, 1.3)], 2: [(6.75, 4.75, -.55, 1.30), (5.15, 4.95, 3.5, 1.1)], 3: [(5.45, -4.55, 2.55, 1.25), (6.9, -4.65, .75, 1.15)], 4: [(35.75, 4.25, 3.55, 1.35), (36.15, 4.05, 4.35, 1.10), (37.4, 4.4, -.5, 1.2)]}      # palm: (x, y, direction, length)
def flats(S, i):
    for k, (fx, fy, an, L) in enumerate(FLATS[i]): flatfrond(S, fx, fy, an, L, np.random.default_rng(900 + i * 10 + k), z=.0004 + .003 * k)
def palm(S, x, y, seed, h=2.4, fronds=13, soil=.5, FL=None):
    """FL: soup for the fronds on the floor, False = none"""
    r = np.random.default_rng(seed); lean = r.normal(0, .06, 2); n = 14; t = np.linspace(0, 1, n); P = np.c_[x + lean[0] * t * h + .02 * np.sin(t * 7), y + lean[1] * t * h, soil - .05 + t * h]; v, f = tube(P, .055 * (1.25 - .45 * t) * (1 + .06 * np.sin(np.arange(n) * 2.1)), 12); S.add(v, f, M_trunk()); top = P[-1]
    for k in range(18):                                                  # sheaths and stubs of fronds that fell long ago
        a = r.uniform(0, 6.28); z = r.uniform(-.45, .04); d = np.array([math.cos(a), math.sin(a), r.uniform(.8, 2.2)]); v, f, sw, uv = strip(top + [.035 * math.cos(a), .035 * math.sin(a), z], d, r.uniform(.07, .2), .05, .02, r, 3, .6); S.add(v, f, M_palm(), uv=uv, rnd=[r.random() * .5])
    nb = max(8, int(fronds * .72)); stand = max(2, int(nb * .30))
    for k in range(nb):                                                  # two or three still stand, the rest is broken and hangs down the trunk
        a = k * 2.4 + r.normal(0, .35)
        if k < stand: d = np.array([math.cos(a), math.sin(a), r.uniform(1.0, 2.2)]); frond(S, M_palm(), M_trunk(), top + [0, 0, .0], d, r.uniform(1.15, 1.6), r.uniform(.30, .48), r, pairs=24, ll=.42, lw=.046, limp=r.uniform(.5, .85), miss=r.uniform(.12, .3), stem=.014, kink=r.uniform(.45, .7) if r.random() < .6 else None)
        elif k < nb * .6: d = np.array([math.cos(a), math.sin(a), r.uniform(.1, .7)]); frond(S, M_palm(), M_trunk(), top + [0, 0, r.uniform(-.08, .02)], d, r.uniform(1.0, 1.45), r.uniform(.7, 1.1), r, pairs=22, ll=.40, lw=.048, limp=r.uniform(.8, 1.3), miss=r.uniform(.15, .4), stem=.013, kink=r.uniform(.15, .35))
        else: d = np.array([math.cos(a) * .55, math.sin(a) * .55, -1.0]); frond(S, M_palm(), M_trunk(), top + [.05 * math.cos(a), .05 * math.sin(a), r.uniform(-.22, -.05)], d, r.uniform(.8, 1.35), .25, r, pairs=20, ll=.34, lw=.050, limp=r.uniform(.9, 1.4), miss=r.uniform(.2, .45), stem=.012)
    keep = S; S = Soup() if FL is False else FL or S; S.k = keep.k                     # the tint numbers run on as if the fronds were still in the same object
    for k in range(3):                                                   # and two or three on the floor
        a = r.uniform(0, 6.28); q = np.array([x, y, .03]) + np.array([math.cos(a), math.sin(a), 0]) * r.uniform(.8, 1.0); b = a + r.normal(0, 1.0); frond(S, M_palm(), M_trunk(), q, np.array([math.cos(b), math.sin(b), .05]), r.uniform(.8, 1.4), .02, r, pairs=20, lw=.045, limp=.9, miss=.35, zmin=.004)
    keep.k = S.k

def soil(S, x, y, rad, z, seed, moss=.0, sides=40):
    r = np.random.default_rng(seed); v, uv = [(x, y, z + .03)], []; rings = 9
    for i in range(1, rings + 1):
        for j in range(sides): a = 2 * math.pi * j / sides; q = rad * i / rings; px, py = x + q * math.cos(a), y + q * math.sin(a); v.append((px, py, z + .035 * mn.noise(Vector((px * 3, py * 3, seed))) + .02 * mn.noise(Vector((px * 11, py * 11, seed))) - .02 * (i / rings) ** 3))
    f = [(0, 1 + j, 1 + (j + 1) % sides) for j in range(sides)] + [(1 + (i - 1) * sides + j, 1 + i * sides + j, 1 + i * sides + (j + 1) % sides, 1 + (i - 1) * sides + (j + 1) % sides) for i in range(1, rings) for j in range(sides)]; S.add(v, f, M_soil())
def mound(S, m, x, y, z, rx, ry, h, seed, nseg=22, nr=7):
    v = [(x, y, z + h)]; r = np.random.default_rng(seed)
    for i in range(1, nr + 1):
        for j in range(nseg): a = 2 * math.pi * j / nseg; w = 1 + .28 * mn.noise(Vector((math.cos(a) * 1.6 + seed, math.sin(a) * 1.6, 0))); q = i / nr; px, py = x + rx * q * w * math.cos(a), y + ry * q * w * math.sin(a); v.append((px, py, z + h * (1 - q ** 2.4) * (1 + .5 * mn.noise(Vector((px * 30, py * 30, seed)))) - .004 * (i == nr)))
    f = [(0, 1 + j, 1 + (j + 1) % nseg) for j in range(nseg)] + [(1 + (i - 1) * nseg + j, 1 + i * nseg + j, 1 + i * nseg + (j + 1) % nseg, 1 + (i - 1) * nseg + (j + 1) % nseg) for i in range(1, nr) for j in range(nseg)]; S.add(v, f, m)
def mushroom(S, x, y, z, s, r, lean):
    """honey-coloured cap on a thin bent stem"""
    n = 12; pr = [(0, 1.0), (.35, .95), (.7, .72), (.95, .38), (1.0, .22), (.9, .18), (.5, .30), (.12, .34)]; h = s * r.uniform(1.5, 2.6); top = np.array([x + lean[0] * h, y + lean[1] * h, z + h]); st = [np.array([x, y, z - .01]) * (1 - t) + top * t + np.array([lean[0], lean[1], 0]) * (-h * .35 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 5)]; v, f = tube(st, s * .11, 6); S.add(v, f, M_cap(), uv=[(.9, 0)] * len(v)); v, uv = [], []
    for q, zz in pr:
        for j in range(n): a = 2 * math.pi * j / n; w = 1 + .06 * math.sin(a * 3 + x * 90); v.append((top[0] + s * .5 * q * w * math.cos(a) + lean[0] * zz * s * .2, top[1] + s * .5 * q * w * math.sin(a), top[2] + s * .42 * (zz - .3))); uv.append((q ** 2 * .8 + .1, 0))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(pr) - 1) for j in range(n)]; S.add(v, f, M_cap(), uv=uv)
def fern(S, x, y, z, s, seed, out=None, n=14):
    r = np.random.default_rng(seed)
    for k in range(n):
        a = k * 2.399 + r.normal(0, .3); d = np.array([math.cos(a), math.sin(a), r.uniform(.6, 1.9)])
        if out is not None: d = d + np.array(out) * 1.3
        frond(S, M_fern(), M_fern(), (x, y, z), d, s * r.uniform(.6, 1.1), r.uniform(.22, .4), r, pairs=30, ll=.135 * s, lw=.026 * s, limp=.18, miss=.03, stem=.0032 * s, seg=2, start=.16)
def weed(S, x, y, z, r, n=16, h=.12):
    for k in range(n): a = r.uniform(0, 6.28); v, f, sw, uv = strip((x + r.normal(0, .012), y + r.normal(0, .012), z), (math.cos(a), math.sin(a), r.uniform(1.2, 4)), h * r.uniform(.4, 1.2), r.uniform(.002, .005), r.uniform(.05, .3), r, 4); S.add(v, f, M_fern(), uv=uv, sway=sw, rnd=[r.random()])

# ---------- the living tree
def poplar_leaf(seed):
    """broad leaf with a drip tip; attached at the origin, hangs along +y, 1 m long incl. petiole (scaled later)"""
    r = np.random.default_rng(seed); nv = 5; v, uv, sw = [], [], []; prof = [.10, .82, 1.0, .72, .34, .02]; pet = .34
    for i in range(5):
        for j in range(nv + 1): u = i / 2 - 1; t = j / nv; w = .36 * prof[j]; y = pet + (1 - pet) * t - .05 * abs(u) * (j == 0); v.append((u * w, y, .10 * abs(u) ** 1.5 - .16 * t * t + .03 * math.sin(6 * t + seed) * abs(u))); uv.append((u, t)); sw.append(.35 + .65 * t)
    f = grid_faces(4, nv); n = len(v); f += [(n, n + 1, n + 3, n + 2), (n + 2, n + 3, n + 5, n + 4)]; v += [(-.008, 0, 0), (.008, 0, 0), (-.007, pet * .5, .015), (.007, pet * .5, .015), (-.007, pet, 0), (.007, pet, 0)]; uv += [(0, 0)] * 6; sw += [0, 0, .12, .12, .35, .35]; return np.array(v), f, sw, uv
def frame_from(d, up):
    """rotation with +y along d and +z near up"""
    y = nrm(d); x = np.cross(y, up); x = nrm(x) if np.linalg.norm(x) > 1e-3 else nrm(np.cross(y, [1.0, 0, 0])); z = np.cross(x, y); return np.stack([x, y, z], -1)
def tree(SB, SL, seed=7):
    r = np.random.default_rng(seed); base = np.array([*ct.TREE, .42]); hole = np.array([1.5, -2.5, 11.2]); pts = []
    def grow(p, d, L, rad, lvl):
        n = max(4, int(L / .16)); P = [p]; st = L / n
        for i in range(n):
            tl = nrm(hole - P[-1]); d = nrm(d + tl * (.05 if lvl == 0 else .10) + r.normal(0, .055 + .03 * lvl, 3) + np.array([0, 0, -.02 * (lvl == 1)])); P.append(P[-1] + d * st)
            t = (i + 1) / n
            if lvl < 3 and t > (.42 if lvl == 0 else .18) and r.random() < (.62 if lvl == 0 else .55 if lvl == 1 else .5):
                a = r.uniform(0, 6.28); s = nrm(np.cross(d, [math.cos(a), math.sin(a), .3])); b = nrm(d * r.uniform(.45, .9) + s + tl * .35); l2 = L * r.uniform(.24, .46) * (1.15 - .55 * t) if lvl == 0 else L * r.uniform(.3, .55); grow(P[-1], b, max(l2, .16), rad * (1 - t * .65) * .5, lvl + 1)
            if (lvl >= 2 or (lvl == 1 and t > .5) or (lvl == 0 and t > .86)) and L > .1:
                for q in range(4 if lvl >= 2 else 2):
                    a = r.uniform(0, 6.28); s = np.array([math.cos(a), math.sin(a), 0]); pts.append((P[-1] - d * st * r.random(), nrm(s + d * .4 + np.array([0, 0, -.55])), nrm(tl + r.normal(0, .35, 3))))
        v, f = tube(P, np.linspace(rad, rad * (.30 if lvl else .22), len(P)), (12, 7, 5, 3)[lvl]); SB.add(v, f, M_bark(), sway=[0] * len(v))
    grow(base, nrm(np.array([.05, .10, 1.0])), 6.3, .058, 0)
    for k in range(5): a = r.uniform(0, 6.28); P = [base + np.array([math.cos(a), math.sin(a), 0]) * q + np.array([0, 0, .06 - q * .11 + .02 * math.sin(q * 9)]) for q in np.linspace(.03, r.uniform(.4, .8), 7)]; v, f = tube(P, np.linspace(.035, .008, 7), 6); SB.add(v, f, M_bark())
    n = len(pts); kind = r.integers(0, 5, n)
    for k in range(5):
        i = np.nonzero(kind == k)[0]; v, f, sw, uv = poplar_leaf(k); M = np.array([frame_from(pts[j][1], pts[j][2]) for j in i]) * r.uniform(.055, .115, len(i))[:, None, None]; SL.add(v, f, M_green(), M, np.array([pts[j][0] for j in i]), sway=sw, uv=uv)
    print("tree leaves", n); return [p[0] for p in pts]
def ivy_leaf(seed):
    r = np.random.default_rng(seed); o = [(0, 0), (-.30, -.10), (-.52, .22), (-.30, .34), (-.36, .62), (-.12, .60), (0, 1.0), (.12, .60), (.36, .62), (.30, .34), (.52, .22), (.30, -.10)]; v = [(x * r.uniform(.9, 1.1), y, .12 * abs(x) - .12 * y * y) for x, y in o] + [(0, .35, .0)]; f = [(12, (i + 1) % 12, i) for i in range(12)]; uv = [(x * 1.8, y) for x, y in o] + [(0, .35)]; return np.array(v), f, uv
def ivy(SB, SL, paths, r, size=(.035, .075), dens=26, out=None):
    """stems along given polylines with alternating leaves"""
    T = [ivy_leaf(k) for k in range(4)]; buf = [[] for _ in T]
    for P in paths:
        P = np.asarray(P, float); v, f = tube(P, np.linspace(.0045, .0015, len(P)), 4); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); SB.add(v, f, M_bark(), sway=np.repeat(np.linspace(0, 1, len(P)), 4).tolist() + [1.0]); n = int(L * dens)
        for k in range(n):
            t = (k + r.random()) / n * (len(P) - 1); i = min(int(t), len(P) - 2); q = P[i] + (P[i + 1] - P[i]) * (t - i); a = r.uniform(0, 6.28); d = np.array([math.cos(a), math.sin(a), -.9]); up = np.array([math.cos(a), math.sin(a), .6]) + (0 if out is None else np.array(out) * 1.2); buf[r.integers(0, 4)].append((q + r.normal(0, .02, 3) + nrm(d) * .015, frame_from(d, up) * r.uniform(*size) * (1.1 - .5 * t / len(P)), t / len(P)))
    for (v, f, uv), b in zip(T, buf):
        if b: SL.add(v, f, M_ivy(), np.array([x[1] for x in b]), np.array([x[0] for x in b]), sway=np.linspace(.3, 1, len(v)), uv=uv)
def hang(p, L, r, n=14, spread=.10): t = np.linspace(0, 1, n); a = r.uniform(0, 6.28); return np.c_[p[0] + spread * np.sin(t * r.uniform(2, 5) + a) * t + r.normal(0, .008, n), p[1] + spread * np.cos(t * r.uniform(2, 5) + a) * t + r.normal(0, .008, n), p[2] - L * t]

def build(Z):
    C, K, E = Soup(), Soup(), Soup(); r = R
    OF = Soup()
    for i, (x, y) in enumerate(ct.PALMS):
        S = C if x < 10 else E; palm(S, x, y, 40 + i, FL=False if x < 10 else OF if y > 0 else None, h=(2.1, 2.5, 2.35, 2.7, 1.9, 2.2)[i], fronds=(12, 10, 15, 16, 9, 12)[i]); soil(S, x, y, .60, .5, i); weed(S, x + .3, y - .2, .5, r)
    for i in range(4): flats(C, i)
    o = OF.obj("DECAY_palms_ESC_oldfronds", Z["ESC"], True); sway(o, Flutter=.010, Bend=.03, Z0=.5, Height=3.0); o.hide_render = False; o.keyframe_insert("hide_render", frame=1); o.hide_render = True; o.keyframe_insert("hide_render", frame=dk.SWAP)      # D is locked with these; out of sight when they are replaced by flat ones (fset.py)
    for c_ in dk._fcurves(o):
        for k_ in c_.keyframe_points: k_.interpolation = "CONSTANT"
    sway(C.obj("DECAY_palms_COURT", Z["COURT"], True), Flutter=.010, Bend=.03, Z0=.5, Height=3.0); sway(E.obj("DECAY_palms_ESC", Z["ESC"], True), Flutter=.010, Bend=.03, Z0=.5, Height=3.0); print("palms", C.tris() + E.tris())
    B, L = Soup(), Soup(); tree(B, L); sway(B.obj("DECAY_tree_wood", Z["COURT"], True), Flutter=0, Bend=.07, Z0=.4, Height=6); sway(L.obj("DECAY_tree_leaves", Z["COURT"], True), Flutter=.016, Bend=.07, Z0=.4, Height=6, Calm=.16); print("tree", B.tris(), L.tris())
    G = Soup(); E2 = Soup(); tx, ty = ct.TREE; soil(G, tx, ty, 1.03, .45, 9, sides=48)
    for k in range(26): a = r.uniform(0, 6.28); q = r.uniform(.2, 1.02); mound(G, M_moss(), tx + q * math.cos(a), ty + q * math.sin(a), .43, r.uniform(.06, .22), r.uniform(.05, .16), r.uniform(.015, .05), k)
    for k in range(5): a = 1.35 + k * .33 + r.normal(0, .1); fern(G, tx + .70 * math.cos(a), ty + .70 * math.sin(a), .50, r.uniform(.34, .52), 60 + k, (math.cos(a) * .25, math.sin(a) * .25, .55))
    for cx, cy, n in ((tx - .50, ty + .80, 13), (tx - .90, ty + .30, 8), (tx + .3, ty + .90, 6)):
        for k in range(n): a = r.uniform(0, 6.28); q = abs(r.normal(0, .05)); mushroom(G, cx + q * math.cos(a), cy + q * math.sin(a), .47, r.uniform(.016, .042), r, (math.cos(a) * q * 5, math.sin(a) * q * 5))
    for (px, py, pr, pz_, nn) in [(tx, ty, 1.05, .46, 230)] + [(x, y, .55, .51, 70) for x, y in ct.PALMS]:         # leaves blown into the planters
        a = r.uniform(0, 6.28, nn); q = pr * np.sqrt(r.uniform(.05, 1, nn)); lt.leaves(G if px < 10 else E2, px + q * np.cos(a), py + q * np.sin(a), pz_ + r.random(nn) * .03)
    for k in range(9): a = r.uniform(0, 6.28); weed(G, tx + .9 * math.cos(a), ty + .9 * math.sin(a), .45, r, 14, .16)
    # floor weeds at the shores of old puddles, along the walls and planters
    x, y = lt.scatter(46, -9, 28, -8.6, 8.6, lambda x, y: np.clip(.9 * np.exp(-lt.obst_dist(x, y) / .05) + .5 * np.exp(-lt.wall_dist(x, y) / .05), 0, 1));
    for a, b in zip(x, y): (weed(G, a, b, 0, r, r.integers(5, 14), r.uniform(.05, .13)) if a < 7.5 else weed(K, a, b, 0, r, r.integers(5, 12), r.uniform(.04, .10)))
    # ferns where the wall stays wet: court, +Y diagonal and the -Y one behind the tree
    for k, (x, y, z, s, out) in enumerate(((-2.0, 8.7, .02, .55, (0, -1, 0)), (-2.6, 8.8, .35, .4, (0, -1, 0)), (3.9, -7.0, .02, .6, (-.7, .7, 0)), (4.35, -6.55, .5, .35, (-.7, .7, 0)), (3.2, -7.7, .02, .5, (-.7, .7, 0)), (-8.0, 6.0, .02, .5, (.7, -.7, 0)))): fern(G, x, y, z, s, 80 + k, out)
    sway(G.obj("DECAY_green_COURT", Z["COURT"], True), Flutter=.004, Bend=0, Z0=0, Height=1); E2.obj("DECAY_planterleaves_ESC", Z["ESC"]); K.obj("DECAY_weeds_CONC", Z["CONC"]); print("green", G.tris(), K.tris())
    # ivy: strands from the hole in the skylight, and a curtain over the gallery edge beside the tree
    IB, IL = Soup(), Soup(); h = np.array([1.5, -2.5, 10.9]); P = [hang(h + [r.normal(0, .55), r.normal(0, .45), r.uniform(-.2, .3)], r.uniform(1.2, 4.6), r) for _ in range(13)]
    ap = ct.COURT_VOID_AP; cx = ct.COURT_C[0]; e0 = np.array([cx + ap * .414, -ap]); e1 = np.array([cx + ap + ap * .414 - ct.VOID_Y, -ct.VOID_Y])         # the diagonal edge of the void on the -Y side
    for k in range(34): t = np.clip(r.normal(.42, .22), .02, .98); q = e0 + (e1 - e0) * t; o = nrm(np.array([-1, 1.0])) * .035; P.append(hang((q[0] + o[0], q[1] + o[1], 4.86), r.lognormal(-.25, .5), r, spread=.05))
    for k in range(9): t = np.linspace(0, 1, 16); a = r.uniform(.05, .6); b = a + r.uniform(.1, .35); q = e0 + (e1 - e0) * (a + (b - a) * t)[:, None]; P.append(np.c_[q[:, 0] - .03, q[:, 1] + .03, 4.80 + .05 * np.sin(t * 20 + k) - .25 * r.random() * t])
    ivy(IB, IL, P, r); sway(IB.obj("DECAY_ivy_stems", Z["COURT"], True), Flutter=.012, Bend=0, Z0=10, Height=6); sway(IL.obj("DECAY_ivy_leaves", Z["COURT"], True), Flutter=.012, Bend=0, Z0=10, Height=6); print("ivy", IB.tris(), IL.tris())
