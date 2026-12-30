"""B2 THE RELEASE (ARCHER): the hoar on string, stave, gloves, sleeves and helmet is thrown off when 35 kg let go. Seen by a high-speed camera, about 1/40.
Every crystal flies on its own ballistic path with drag on the world clock path.tw; nothing is random per frame. Realised in one mesh per kind: constant topology, clean motion blur."""
import bpy, os, math, sys
import numpy as np
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RANGE = (97, 230)
LAMP = (.9, 2.9, 2.35)      # B1's BACK lamp: the torch the crystals are seen against
def ice(name, col, rough, trans, base=.16, glint=24.):
    """ice against a fire: a weak white body, light let through, and hard flashes when a turning face passes the mirror angle (worked out here: no fireflies, few samples)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.31
    def n(t, op=None, *a):
        x = nt.nodes.new(t)
        if op: x.operation = op
        for i, v in enumerate(a):
            if v is None: continue
            (setattr(x.inputs[i], "default_value", v) if isinstance(v, (int, float, tuple)) else L(v, x.inputs[i]))
        return x
    g = n("ShaderNodeNewGeometry"); ld = n("ShaderNodeVectorMath", 'NORMALIZE', n("ShaderNodeVectorMath", 'SUBTRACT', LAMP, g.outputs["Position"]).outputs[0]).outputs[0]; h = n("ShaderNodeVectorMath", 'NORMALIZE', n("ShaderNodeVectorMath", 'ADD', ld, n("ShaderNodeVectorMath", 'SCALE', g.outputs["Incoming"]).outputs[0]).outputs[0]).outputs[0]
    t = n("ShaderNodeVectorMath", 'NORMALIZE', n("ShaderNodeVectorMath", 'SUBTRACT', ld, g.outputs["Incoming"]).outputs[0]).outputs[0]      # light bent through a plate: strongest looking into the fire
    M = lambda op, *a: n("ShaderNodeMath", op, *a).outputs[0]; dot = lambda a, b_: n("ShaderNodeVectorMath", 'DOT_PRODUCT', a, b_).outputs["Value"]; f1 = M('POWER', M('ABSOLUTE', dot(g.outputs["Normal"], h)), 40.); f2 = M('POWER', M('ABSOLUTE', dot(g.outputs["Normal"], t)), 26.)
    toward = M('ADD', .35, M('MULTIPLY', M('MAXIMUM', M('MULTIPLY', dot(ld, g.outputs["Incoming"]), -1.), 0.), 1.)); rnd = M('MULTIPLY', M('GREATER_THAN', g.outputs["Random Per Island"], .90), g.outputs["Random Per Island"]); st = M('ADD', M('MULTIPLY', base, M('ADD', .35, M('MULTIPLY', rnd, 2.2))), M('MULTIPLY', M('MULTIPLY', M('ADD', f1, f2), toward), M('MULTIPLY', rnd, glint)))
    b.inputs["Emission Color"].default_value = (.92, .95, 1., 1); L(st, b.inputs["Emission Strength"]); m.cycles.emission_sampling = 'NONE'; return m
GLOW = .42      # own light of the dust (stands for the dusk sky it scatters); ARROW uses the same level
def rime(name="ARCHER_rime"):
    """fine rime: matt, cold white, light goes through; three grains in a hundred catch the light"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    d, t, e, a1, mx, o, g, c, ml = (N("ShaderNode" + k) for k in ("BsdfDiffuse", "BsdfTranslucent", "Emission", "AddShader", "MixShader", "OutputMaterial", "NewGeometry", "Math", "Math"))
    d.inputs[0].default_value = (.82, .83, .85, 1); t.inputs[0].default_value = (.82, .83, .85, 1); mx.inputs[0].default_value = .55; e.inputs[0].default_value = (.92, .94, .98, 1)
    c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .97; L(g.outputs["Random Per Island"], c.inputs[0]); ml.operation = 'MULTIPLY_ADD'; L(c.outputs[0], ml.inputs[0]); ml.inputs[1].default_value = 2.4; ml.inputs[2].default_value = GLOW; L(ml.outputs[0], e.inputs[1])
    L(d.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2]); L(mx.outputs[0], a1.inputs[0]); L(e.outputs[0], a1.inputs[1]); L(a1.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def speck(name, seed, mat, coll):
    """four faces: smaller than a pixel, only its light counts"""
    r = np.random.default_rng(seed); v = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)]) * .62 * r.uniform(.6, 1.25, (4, 3)); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], [(0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)]); me.materials.append(mat); o = bpy.data.objects.new(name, me); coll.objects.link(o); return o
def crystal(name, seed, mat, coll, lump=False):
    """unit crystal: a broken plate or needle (few faces), or a small snow lump"""
    import bmesh
    r = np.random.default_rng(seed); bm = bmesh.new()
    if lump:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.); ax = r.uniform(.55, 1., 3)
        for v in bm.verts: v.co = Vector([v.co[i] * ax[i] for i in range(3)]) * (1 + .32 * math.sin(v.co.x * 5 + seed) * math.cos(v.co.y * 6 + seed * 2) + r.normal(0, .07))
    else:
        n = int(r.integers(4, 7)); th = r.uniform(.10, .30); st = r.uniform(.35, 1.); a = np.sort(r.uniform(0, 6.283, n)) * .5 + np.arange(n) / n * 6.283 * .5 + np.arange(n) / n * 3.1416; ring = [bm.verts.new((math.cos(q) * r.uniform(.7, 1.1), math.sin(q) * st * r.uniform(.7, 1.1), r.normal(0, .05))) for q in a]; t = bm.verts.new((r.normal(0, .1), r.normal(0, .1), th)); u = bm.verts.new((r.normal(0, .1), r.normal(0, .1), -th))
        for i in range(n): bm.faces.new((ring[i], ring[(i + 1) % n], t)); bm.faces.new((ring[(i + 1) % n], ring[i], u))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    if lump: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o
def dust(t):
    """the clock of the dust: world time, but once the shot is out (f107) it runs on faster, so that the dust is seen to slow, hang, drift off with the wind and sink. Birth times go through it too"""
    import path; d = np.maximum(0., np.asarray(t, float) - path.tw(107)); return t + 1.8 * d * d / (d + .004)
def flight(S, src, tag):
    g = bpy.data.node_groups.new("ARCHER_fly_" + tag, 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes; L = g.links.new; i, o = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); import path; ck = S.clock(g, lambda f: float(dust(path.tw(f))))
    def at(n, t): a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = t; a.inputs["Name"].default_value = n; return next(s for s in a.outputs if s.enabled and s.name == "Attribute")
    def mt(op, *a):
        m = N.new("ShaderNodeMath"); m.operation = op
        for k, x in enumerate(a): (setattr(m.inputs[k], "default_value", x) if isinstance(x, (int, float)) else L(x, m.inputs[k]))
        return m.outputs[0]
    def vm(op, a, b=None, s=None):
        m = N.new("ShaderNodeVectorMath"); m.operation = op; L(a, m.inputs[0])
        if b is not None: L(b, m.inputs[1])
        if s is not None: L(s, m.inputs["Scale"])
        return m.outputs[0]
    t = mt('SUBTRACT', ck.outputs[0], at("t0", 'FLOAT')); on = mt('GREATER_THAN', t, 0.); t = mt('MAXIMUM', t, 0.); k = at("drag", 'FLOAT'); e = mt('DIVIDE', mt('SUBTRACT', 1., mt('EXPONENT', mt('MULTIPLY', mt('MULTIPLY', k, t), -1.))), k)
    fall = N.new("ShaderNodeCombineXYZ"); L(mt('DIVIDE', -9.81, k), fall.inputs[2]); term = vm('ADD', fall.outputs[0], at("wind", 'FLOAT_VECTOR'))
    p = vm('ADD', at("p0", 'FLOAT_VECTOR'), vm('ADD', vm('SCALE', vm('SUBTRACT', at("v0", 'FLOAT_VECTOR'), term), s=e), vm('SCALE', term, s=t)))
    m2p = N.new("GeometryNodeMeshToPoints"); L(i.outputs[0], m2p.inputs[0]); L(p, m2p.inputs["Position"]); ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = src; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ip = N.new("GeometryNodeInstanceOnPoints"); L(m2p.outputs[0], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value = True; L(at("pick", 'INT'), ip.inputs["Instance Index"])
    er = N.new("FunctionNodeEulerToRotation"); L(vm('ADD', at("r0", 'FLOAT_VECTOR'), vm('SCALE', at("spin", 'FLOAT_VECTOR'), s=t)), er.inputs[0]); L(er.outputs[0], ip.inputs["Rotation"]); L(vm('SCALE', at("size", 'FLOAT_VECTOR'), s=on), ip.inputs["Scale"])
    rl = N.new("GeometryNodeRealizeInstances"); L(ip.outputs[0], rl.inputs[0]); L(rl.outputs[0], o.inputs[0]); return g
def emit():
    """what flies: 'powder' = fine rime below one pixel, leaves in patches and wisps (neighbours fly alike); 'grain' = flat broken chips, few; 'lump' = small clumps. Pure numpy, seeded"""
    import path
    B = dict(np.load(os.path.join(ROOT, 'work', 'ARCHER', 'bow.npz'))); Q = dict(np.load(os.path.join(ROOT, 'work', 'ARCHER', 'burst.npz'))); r = np.random.default_rng(12); NB = int(B['NB']); sub = B['sub'].astype(float); nf = len(sub); T = np.array([path.tw(97 + .125 * i) for i in range(nf)]); T0 = T[0]; V = np.gradient(sub, T, axis=0); kx = int(round((float(B['fexit']) - 97) / .125)); Tx = T[kx]; out = dict(powder=[], grain=[], lump=[])
    BY = .019; LN = lambda n, m, sg: r.lognormal(math.log(m), sg, n)
    SIZE = dict(powder=lambda n: LN(n, .00018, .38), grain=lambda n: LN(n, .00036, .62), lump=lambda n: LN(n, .00095, .58)); DRAG = dict(powder=(18, 60), grain=(8, 26), lump=(2.5, 9))
    W = [(np.random.default_rng(40 + i).normal(0, 1, (5, 3)), np.random.default_rng(60 + i).uniform(0, 6.283, (5,))) for i in range(8)]
    def fld(p, k, i):
        """smooth noise of place, about -1..1: k = waves per metre"""
        w, f = W[i]; return sum(np.sin((p @ w[q]) * k * (1 + .55 * q) + f[q]) / (1 + .45 * q) for q in range(5)) / 1.9
    def put(kind, p, v, t0, size=None, drag=None): n = len(p); out[kind].append(dict(p0=p, v0=v, t0=np.broadcast_to(np.asarray(t0, float), (n,)).copy(), s=SIZE[kind](n) if size is None else size, drag=r.uniform(*(drag or DRAG[kind]), n)))
    def rod(nodes, n, t, kick, share, kind, string=True):
        """rime leaving a moving line (string or stave): sheds in patches; neighbours keep about the same share of the line's speed, so it hangs in veils and streams"""
        m = int(n * 3.2); j = r.uniform(0, len(nodes) - 1.001, m); L_ = np.stack([j / len(nodes) * 2.1, 0 * j, 0 * j], 1); dens = np.clip(.62 + .50 * fld(L_, 9., 0) + .55 * fld(L_, 31., 1), .10, 1.5) if string else np.clip(.50 + .70 * fld(L_, 9., 0) + .65 * fld(L_, 31., 1), .02, 1.6); j = r.choice(j, n, p=dens / dens.sum()); L_ = np.stack([j / len(nodes) * 2.1, 0 * j, 0 * j], 1)
        a = j.astype(int); w = (j - a)[:, None]; t = t(n) + .0011 * np.clip(fld(L_, 17., 2), -.6, 1); i = np.clip(np.searchsorted(T, t), 0, nf - 1); X = sub[i, nodes[a]] * (1 - w) + sub[i, nodes[a + 1]] * w; U = V[i, nodes[a]] * (1 - w) + V[i, nodes[a + 1]] * w
        z = X[:, 1]; yy = BY * np.clip(np.abs(z - 1.5) / .5, 0, 1) if string else np.full(n, BY); ph = 2.6 * fld(L_, 12., 3) + r.normal(0, .75, n); d = np.stack([np.cos(ph), np.sin(ph), .55 * fld(L_, 20., 4) + r.normal(0, .18, n)], 1); rad = .0013 if string else .013
        sh = np.clip(share[0] + share[1] * (.5 + .5 * fld(L_, 14., 5)) + r.normal(0, .035, n) + share[1] * r.beta(1., 5., n), 0, 1.) * (r.uniform(.30, 1., n) if string else 1.);      # no two thousand grains at one speed: they would fly as a white line
        k = (kick[0] + kick[1] * np.clip(.5 + .5 * fld(L_, 23., 6), 0, 1)) * r.lognormal(0, .38, n)
        put(kind, np.stack([X[:, 0], yy, z], 1) + d * rad, np.stack([U[:, 0], 0 * z, U[:, 1]], 1) * sh[:, None] + d * k[:, None], np.maximum(t, T0))
    st = NB + np.arange(sub.shape[1] - NB); bo = np.arange(NB); E = lambda t0, m: (lambda n: t0 + r.exponential(m, n)); go = lambda n: T0 + r.uniform(0, 1, n) ** .8 * (Tx - T0)
    # string: the first jerk leaves a hanging veil where the string was; it sheds on its way; at the stop the rest shoots on in streams
    for kind, f in (('powder', 1.), ('grain', .016), ('lump', .0022)):
        n = lambda q: int(q * f); rod(st, n(62000), E(T0, .0016), (.12, .75), (.04, .62), kind); rod(st, n(70000), go, (.15, .9), (.06, .55), kind); rod(st, n(60000), E(Tx, .0005), (.2, 1.6), (.10, .55), kind)
    # stave: shaken off by the shock, a little when it starts, hard when the string stops it
        rod(bo, n(45000), E(T0 + .0006, .0026), (.25, 1.5), (.15, .5), kind, False); rod(bo, n(85000), E(Tx, .0022), (.45, 2.8), (.20, .9), kind, False)
    # the man: gloves first, the wave runs up the arms into guards and helmet
    for k, delay, sp, m, back in (('gloveR', .0006, 1.4, 26000, (-4.0, -.4, .5)), ('gloveL', .0010, 1.0, 30000, (.9, 0, -.2)), ('sleeveR', .0040, .8, 16000, (-1.5, -.2, .2)), ('sleeveL', .0045, .7, 22000, (.4, 0, 0)), ('sode', .0070, .8, 18000, (0, -.3, .2)), ('helm', .0090, .45, 9000, (0, 0, .1)), ('snow', .0060, .45, 20000, (0, -.25, .25))):
        if k + '_p' not in Q: continue
        P0, N0 = Q[k + '_p'].astype(float), Q[k + '_n'].astype(float); dens = np.clip(.24 + 1.05 * fld(P0, 26., 0) + .6 * fld(P0, 70., 1), .003, 1.6) ** 1.35 * (.45 + .55 * np.clip(N0[:, 2] + .3, 0, 1)); dens /= dens.sum()      # patches; most of it lies on what looks up
        for kind, f in (('powder', 1.), ('grain', .012), ('lump', .010 if k == 'snow' else .0035)):
            n = int(m * f); q = r.choice(len(P0), n, p=dens); nn = N0[q]; j = r.normal(0, .0045, (n, 3)); j -= nn * (j * nn).sum(1)[:, None]; p = P0[q] + j + nn * .0012; c = np.stack([fld(p, 38., 2 + i) for i in range(3)], 1); slow = dict(powder=1., grain=1., lump=.6)[kind]
            v = nn * (sp * slow * np.clip(.55 + .6 * fld(p, 30., 5), .1, 1.4) * r.lognormal(0, .35, n))[:, None] + c * .38 * sp * slow + r.normal(0, .09 * sp, (n, 3)) + np.array(back) * (np.clip(.18 + .30 * fld(p, 22., 6), 0, 1) + .3 * r.beta(1., 5., n))[:, None]
            put(kind, p, v, T0 + delay * (1 + .5 * fld(p, 20., 7)) + r.exponential(.0020, n))
    res = {}; top = dict(powder=.00042, grain=.0019, lump=.0048)
    for kind, L in out.items():
        D = {k: np.concatenate([x[k] for x in L]) for k in L[0]}; n = len(D['s']); s_ = np.clip(D.pop('s'), .00005, top[kind]); D['size'] = s_[:, None] * np.stack([np.ones(n), r.uniform(.45, 1., n), r.uniform(.4, 1.2, n)], 1); D['wind'] = np.array([[-.35, 1.5, 0]]) * np.clip(D['drag'] / 20, 0, 1)[:, None] * r.uniform(.4, 1., (n, 1)); D['r0'] = r.uniform(0, 6.283, (n, 3)); D['spin'] = r.normal(0, 60 if kind != 'lump' else 25, (n, 3)); D['pick'] = r.integers(0, 7, n)
        res[kind] = clean(D)
    return res
def clean(D):
    """nothing may touch the lens"""
    import path, cam; bad = np.zeros(len(D['t0']), bool); sz = D['size'].max(1)
    for f in np.arange(97, 150, 1.):
        t = dust(path.tw(f)) - dust(D['t0']); k = D['drag']; tt = np.maximum(t, 0); e = (1 - np.exp(-k * tt)) / k; vt = D['wind'].copy(); vt[:, 2] -= 9.81 / k; p = D['p0'] + (D['v0'] - vt) * e[:, None] + vt * tt[:, None]; c = np.array(cam.at(f)['loc']); bad |= (t > 0) & (np.linalg.norm(p - c, axis=1) < .12 + sz * 30)
    return {k: v[~bad] for k, v in D.items()}
def lamp(S, name, loc, target, size, power, color, size_y=None):
    o = S.area("ARCHER_" + name, loc, target, size, power, color, size_y); o["look_keep"] = 1; return o
def build(S):
    c = bpy.data.collections.new("ARCHER_B2"); S.scene.collection.children.link(c); src = {}
    for kind, mats in (("powder", [rime()]), ("grain", [ice("ARCHER_ice_clear", (.93, .96, 1.), .12, .75, .08, 26.), ice("ARCHER_ice_white", (.86, .90, .95), .35, .25, .08, 14.)]), ("lump", [ice("ARCHER_snowlump", (.80, .84, .89), .7, .0, .04, 0.)])):
        k = bpy.data.collections.new("ARCHER_src_" + kind); src[kind] = k
        for i in range(7): speck(f"ARCHER_{kind}{i}", 31 + i, mats[0], k) if kind == 'powder' else crystal(f"ARCHER_{kind}{i}", 31 + i, mats[i % len(mats)], k, kind == 'lump')
    obs = []
    for kind, D in emit().items():
        D["t0"] = dust(D["t0"]); n = len(D["t0"]); me = bpy.data.meshes.new("ARCHER_FLY_" + kind); me.vertices.add(n); me.vertices.foreach_set("co", D["p0"].astype('f').ravel())
        for k, v in D.items(): t = 'INT' if k == "pick" else 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR'; a = me.attributes.new(k, t, 'POINT'); a.data.foreach_set("vector" if t == 'FLOAT_VECTOR' else "value", v.astype('i' if t == 'INT' else 'f').ravel())
        o = bpy.data.objects.new(me.name, me); c.objects.link(o); o.modifiers.new("FLY", 'NODES').node_group = flight(S, src[kind], kind); obs.append(o); print("B2", kind, n)
    # the frost is seen against a cold sky glow; the two big warm lamps of B1 leave it alone, the torch behind him (RIM) stays warm on its side
    fc = bpy.data.collections.new("ARCHER_flyonly"); [fc.objects.link(o) for o in obs]
    cb = lamp(S, "FROSTBACK", (1.3, 2.7, 2.7), (.25, .0, 1.5), .9, 160, (.88, .93, 1.)); cb.light_linking.receiver_collection = fc; S.key(cb.data, "energy", {97: 160., 130: 160., 160: 0.})
    for nm in ("ARCHER_KEY", "ARCHER_BACK"):
        q = bpy.data.objects.get(nm)
        if not q: continue
        ex = q.light_linking.receiver_collection
        if ex is None: ex = q.light_linking.receiver_collection = bpy.data.collections.new(nm + "_not")
        for o in obs:
            if o.name not in ex.objects: ex.objects.link(o)
        for z in ex.collection_objects: z.light_linking.link_state = 'EXCLUDE'
    S.show(obs, 98, 190); S.made["B2"] = obs
