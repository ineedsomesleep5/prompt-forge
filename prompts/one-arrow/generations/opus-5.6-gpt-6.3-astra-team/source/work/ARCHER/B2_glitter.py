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
    toward = M('ADD', .35, M('MULTIPLY', M('MAXIMUM', M('MULTIPLY', dot(ld, g.outputs["Incoming"]), -1.), 0.), 1.)); rnd = M('POWER', g.outputs["Random Per Island"], 2.2); st = M('ADD', M('MULTIPLY', base, M('ADD', .35, M('MULTIPLY', rnd, 2.2))), M('MULTIPLY', M('MULTIPLY', M('ADD', f1, f2), toward), M('MULTIPLY', rnd, glint)))
    b.inputs["Emission Color"].default_value = (1., .74, .48, 1); L(st, b.inputs["Emission Strength"]); m.cycles.emission_sampling = 'NONE'; return m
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
def flight(S, src, tag):
    g = bpy.data.node_groups.new("ARCHER_fly_" + tag, 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes; L = g.links.new; i, o = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); ck = S.clock(g, "tw")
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
    """all crystals: dict kind -> arrays. Pure numpy, seeded"""
    import path
    B = dict(np.load(os.path.join(ROOT, 'work', 'ARCHER', 'bow.npz'))); Q = dict(np.load(os.path.join(ROOT, 'work', 'ARCHER', 'burst.npz'))); r = np.random.default_rng(12); NB = int(B['NB']); sub = B['sub'].astype(float); nf = len(sub); T = np.array([path.tw(97 + .125 * i) for i in range(nf)]); T0 = T[0]; V = np.gradient(sub, T, axis=0); kx = int(round((float(B['fexit']) - 97) / .125)); Tx = T[kx]; out = dict(hoar=[], grain=[], lump=[])
    BY = .019
    def put(kind, p, v, t0, size, drag): n = len(p); out[kind].append(dict(p0=p, v0=v, t0=np.broadcast_to(np.asarray(t0, float), (n,)).copy(), s=np.asarray(size, float) * np.ones(n), drag=np.asarray(drag, float) * np.ones(n)))
    def rod(nodes, n, t, y, kick, share, side, sz, drag=(9, 40), kind='grain'):
        """crystals leaving a moving line (string or stave): they keep a share of its speed and get a small push off its surface"""
        j = r.uniform(0, len(nodes) - 1.001, n); a = j.astype(int); w = (j - a)[:, None]; i = np.clip(np.searchsorted(T, t), 0, nf - 1); X = sub[i, nodes[a]] * (1 - w) + sub[i, nodes[a + 1]] * w; U = V[i, nodes[a]] * (1 - w) + V[i, nodes[a + 1]] * w
        z = X[:, 1]; yy = y * np.clip(np.abs(z - 1.5) / .5, 0, 1) if side == 's' else np.full(n, y); ph = r.uniform(0, 6.283, n); d = np.stack([np.cos(ph), np.sin(ph), r.normal(0, .35, n)], 1); rad = .0012 if side == 's' else .013
        p = np.stack([X[:, 0], yy, z], 1) + d * rad; v = np.stack([U[:, 0], 0 * z, U[:, 1]], 1) * share[:, None] + d * kick[:, None] * r.lognormal(0, .5, n)[:, None]; put(kind, p, v, t, sz, r.uniform(*drag, n))
    st = NB + np.arange(sub.shape[1] - NB); bo = np.arange(NB); LN = lambda n, m, s: r.lognormal(math.log(m), s, n)
    # string: the first jerk leaves a standing curtain where the string was; it sheds on the way; at the stop the rest shoots on
    n = 46000; rod(st, n, T0 + r.exponential(.0010, n), BY, r.uniform(.15, .9, n), r.beta(1.2, 5, n) * .5, 's', LN(n, 0.00050, .55), kind='hoar')
    n = 15000; rod(st, n, T0 + r.uniform(0, 1, n) ** .8 * (Tx - T0), BY, r.uniform(.2, 1.2, n), r.beta(1.2, 4, n) * .6, 's', LN(n, 0.00048, .5), kind='hoar')
    n = 22000; rod(st, n, Tx + r.exponential(.0006, n), BY, r.uniform(.3, 2.6, n), r.beta(1.5, 3, n) * .5, 's', LN(n, 0.00050, .55), (15, 60), kind='hoar')
    # stave: shaken off by the shock, once when it starts and hard when the string stops it
    n = 15000; rod(bo, n, T0 + .0006 + r.exponential(.0030, n), BY, r.uniform(.2, 1.5, n), r.uniform(.2, .9, n), 'b', LN(n, 0.00055, .6))
    n = 26000; rod(bo, n, Tx + r.exponential(.0016, n), BY, r.uniform(.4, 2.8, n), r.uniform(.2, .9, n), 'b', LN(n, 0.00058, .62))
    n = 420; rod(bo, n, Tx + r.exponential(.002, n), BY, r.uniform(.3, 1.6, n), r.uniform(.2, .8, n), 'b', LN(n, .0013, .45), (3, 9), 'lump')
    # the man: gloves first, the wave runs up the arms into guards and helmet
    for k, delay, sp, m, back in (('gloveR', .0006, 1.5, 3, (-4.5, -.4, .5)), ('gloveL', .0010, 1.2, 2, (.9, 0, -.2)), ('sleeveR', .0040, .9, 2, (-1.6, -.2, .2)), ('sleeveL', .0045, .8, 2, (.4, 0, 0)), ('sode', .0070, .9, 2, (0, -.3, .2)), ('helm', .0090, .5, 2, (0, 0, .1)), ('snow', .0060, .5, 2, (0, -.25, .25))):
        if k + '_p' not in Q: continue
        p = np.repeat(Q[k + '_p'], m, 0).astype(float); nn = np.repeat(Q[k + '_n'], m, 0); n = len(p); p += r.normal(0, .0015, (n, 3)); v = nn * (sp * r.gamma(1.6, .55, n))[:, None] + r.normal(0, .22 * sp, (n, 3)) + np.array(back) * (r.beta(1.5, 3, n))[:, None]; put('grain', p + nn * .001, v, T0 + delay * r.uniform(.6, 1.6, n) + r.exponential(.0022, n), LN(n, 0.00050, .58), r.uniform(8, 38, n))
        q = r.choice(len(Q[k + '_p']), dict(snow=520, sode=130, helm=90).get(k, 60)); p = Q[k + '_p'][q].astype(float); nn = Q[k + '_n'][q]; n = len(p); put('lump', p + nn * .002, nn * r.uniform(.2, 1.1, n)[:, None] + np.array(back) * r.uniform(.1, .6, n)[:, None] + r.normal(0, .15, (n, 3)), T0 + delay + r.exponential(.004, n), LN(n, .0017, .5), r.uniform(2.5, 8, n))
    res = {}
    for kind, L in out.items():
        D = {k: np.concatenate([x[k] for x in L]) for k in L[0]}; n = len(D['s']); s = np.clip(D.pop('s'), .00015, .0050 if kind == 'lump' else .0026); D['size'] = s[:, None] * np.stack([np.ones(n), r.uniform(.5, 1., n), r.uniform(.5, 1.3, n)], 1); D['wind'] = np.array([[-.35, 1.5, 0]]) * np.clip(D['drag'] / 20, 0, 1)[:, None] * r.uniform(.4, 1., (n, 1)); D['r0'] = r.uniform(0, 6.283, (n, 3)); D['spin'] = r.normal(0, 90. if kind == 'grain' else 30., (n, 3)); D['pick'] = r.integers(0, 7, n)
        res[kind] = clean(D)
    return res
def clean(D):
    """nothing may touch the lens"""
    import path, cam; bad = np.zeros(len(D['t0']), bool); sz = D['size'].max(1)
    for f in np.arange(97, 150, 1.):
        t = path.tw(f) - D['t0']; k = D['drag']; tt = np.maximum(t, 0); e = (1 - np.exp(-k * tt)) / k; vt = D['wind'].copy(); vt[:, 2] -= 9.81 / k; p = D['p0'] + (D['v0'] - vt) * e[:, None] + vt * tt[:, None]; c = np.array(cam.at(f)['loc']); bad |= (t > 0) & (np.linalg.norm(p - c, axis=1) < .12 + sz * 30)
    return {k: v[~bad] for k, v in D.items()}
def lamp(S, name, loc, target, size, power, color, size_y=None):
    o = S.area("ARCHER_" + name, loc, target, size, power, color, size_y); o["look_keep"] = 1; return o
def build(S):
    c = bpy.data.collections.new("ARCHER_B2"); S.scene.collection.children.link(c); src = {}
    for kind, mats in (("hoar", [ice("ARCHER_hoar_clear", (.93, .96, 1.), .12, .75, 1.5, 36.), ice("ARCHER_hoar_white", (.86, .90, .95), .35, .25, 1.1, 24.)]), ("grain", [ice("ARCHER_ice_clear", (.93, .96, 1.), .12, .75), ice("ARCHER_ice_white", (.86, .90, .95), .35, .25)]), ("lump", [ice("ARCHER_snowlump", (.82, .85, .88), .6, .0, .03, 0.)])):
        k = bpy.data.collections.new("ARCHER_src_" + kind); src[kind] = k; [crystal(f"ARCHER_{kind}{i}", 31 + i, mats[i % len(mats)], k, kind == 'lump') for i in range(7)]
    obs = []
    for kind, D in emit().items():
        n = len(D["t0"]); me = bpy.data.meshes.new("ARCHER_FLY_" + kind); me.vertices.add(n); me.vertices.foreach_set("co", D["p0"].astype('f').ravel())
        for k, v in D.items(): t = 'INT' if k == "pick" else 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR'; a = me.attributes.new(k, t, 'POINT'); a.data.foreach_set("vector" if t == 'FLOAT_VECTOR' else "value", v.astype('i' if t == 'INT' else 'f').ravel())
        o = bpy.data.objects.new(me.name, me); c.objects.link(o); o.modifiers.new("FLY", 'NODES').node_group = flight(S, src[kind], kind); obs.append(o); print("B2", kind, n)
    S.show(obs, 98, 190); S.made["B2"] = obs
