"""B3 THE SPEARS (ARMY): what belongs to this beat only: breath hanging over the men, snow dust the arrow tears off hats and shoulders. Crowd = core/army.py. Pure functions of the film frame."""
import bpy, math, json
import numpy as np
from mathutils import Vector
RANGE = (120, 864)
ZONES = (('B', 4, 25.5, 11, .80, 120, 335), ('M', 25.5, 48, 9, .75, 230, 452), ('A', 78, 90, 16, .42, 480, 864))      # name, x from, to, |y| below, share of the men, film frames
def nt(m): m.use_nodes = True; m.node_tree.nodes.clear(); return m.node_tree
def breath_mat(S):
    """soft torn cloud on a card; lit by the scene (from behind = glow), alpha from noise that crawls with the world clock"""
    m = bpy.data.materials.get("ARMY_breath")
    if m: return m
    m = bpy.data.materials.new("ARMY_breath"); t = nt(m); N, L = t.nodes, t.links
    def n(ty, **k):
        q = N.new(ty)
        for a, v in k.items(): setattr(q, a, v)
        return q
    def M(op, a, b=None, c=None, clamp=False):
        q = n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    uv = n('ShaderNodeAttribute'); uv.attribute_name = 'cuv'; sp = n('ShaderNodeSeparateXYZ'); L.new(uv.outputs['Vector'], sp.inputs[0]); r = n('ShaderNodeAttribute', attribute_type='INSTANCER'); r.attribute_name = 'rnd'; ck = S.clock(t, 'tw'); ck = ck.outputs[0] if hasattr(ck, 'outputs') else ck
    co = n('ShaderNodeCombineXYZ'); L.new(sp.outputs[0], co.inputs[0]); L.new(sp.outputs[1], co.inputs[1]); L.new(M('MULTIPLY_ADD', ck, .8, M('MULTIPLY', r.outputs['Fac'], 40.)), co.inputs[2])
    ns = n('ShaderNodeTexNoise'); L.new(co.outputs[0], ns.inputs['Vector']); ns.inputs['Scale'].default_value = 1.7; ns.inputs['Detail'].default_value = 5; ns.inputs['Roughness'].default_value = .62; ns.inputs['Distortion'].default_value = .9
    x, y = sp.outputs[0], sp.outputs[1]; d = M('SQRT', M('ADD', M('POWER', M('ABSOLUTE', M('MULTIPLY', x, 1.05)), 2), M('POWER', M('ABSOLUTE', M('MULTIPLY', y, 1.15)), 2))); e = M('SUBTRACT', M('SUBTRACT', 1., d, clamp=True), M('MULTIPLY', M('SUBTRACT', .60, ns.outputs[0]), 1.9)); mr = n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); L.new(e, mr.inputs[0]); mr.inputs[1].default_value = .05; mr.inputs[2].default_value = 1.05; a = M('MULTIPLY', mr.outputs[0], M('MULTIPLY_ADD', M('FRACT', M('MULTIPLY', r.outputs['Fac'], 9.7)), .20, .21)); lim = M('MULTIPLY', a, M('MULTIPLY', M('SUBTRACT', 1., d, clamp=True), 3., clamp=True))
    df, tr, tp, a1, a2, o = n('ShaderNodeBsdfDiffuse'), n('ShaderNodeBsdfTranslucent'), n('ShaderNodeBsdfTransparent'), n('ShaderNodeMixShader'), n('ShaderNodeMixShader'), n('ShaderNodeOutputMaterial'); df.inputs[0].default_value = (.80, .82, .85, 1); tr.inputs[0].default_value = (.70, .80, .93, 1); a1.inputs[0].default_value = .7; L.new(df.outputs[0], a1.inputs[1]); L.new(tr.outputs[0], a1.inputs[2]); L.new(lim, a2.inputs[0]); L.new(tp.outputs[0], a2.inputs[1]); L.new(a1.outputs[0], a2.inputs[2]); L.new(a2.outputs[0], o.inputs[0]); return m
def card(S):
    c = bpy.data.collections.get("ARMY_breathcard")
    if c: return c
    c = bpy.data.collections.new("ARMY_breathcard"); me = bpy.data.meshes.new("ARMY_card"); me.from_pydata([(0, -1, -1), (0, 1, -1), (0, 1, 1), (0, -1, 1)], [], [(0, 1, 2, 3)]); a = me.attributes.new('cuv', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]); me.materials.append(breath_mat(S)); o = bpy.data.objects.new("ARMY_card", me); o.visible_shadow = False; c.objects.link(o); return c
def breath(S, A):
    men, sp, fl, meta = A.layout()
    for tag, x0, x1, yw, share, a, b in ZONES:
        if not S.needs(a, b): continue
        r = np.random.default_rng(91 + ord(tag) - ord("B")); P, sc, ro, rn = [], [], [], []
        for m in men[(np.abs(men[:, 1]) < yw) & (men[:, 0] > x0) & (men[:, 0] < x1)]:
            if r.random() > share: continue
            s = meta["soldiers"][int(m[4])]; c, q = math.cos(m[2]), math.sin(m[2]); hx, hy, hz = np.array(s["hat"]) * m[3]; z = float(S.ground_z(float(m[0]), float(m[1])))
            for k in range(1 + (r.random() < .5)):        # the fresh cloud at the mouth, an older thinner one higher and downwind
                f = .22 + .30 * k + r.uniform(0, .12); x = hx + f; P.append((m[0] + c * x - q * hy + r.normal(0, .03), m[1] + q * x + c * hy + .10 * k + r.normal(0, .04), z + hz - .14 + .16 * k + r.uniform(-.03, .06))); sc.append((.19 + .15 * k) * r.uniform(.8, 1.6)); ro.append((r.uniform(-.5, .5), r.uniform(-.25, .25), r.uniform(-.4, .4))); rn.append(r.random())
        if tag == 'B':        # the men who turn their heads: the cloud stays where they breathed out
            for q in json.load(open(A.P(A.FILES[3]))):
                c, w = math.cos(q["yaw"]), math.sin(q["yaw"])
                for j in range(1, len(q["keys"])):
                    k = q["keys"][j]; m_, f_ = np.array(k["mouth"]), np.array(k["fwd"]); p = m_ + f_ * r.uniform(.10, .24) + [0, .05 * j, .02 * j]; P.append((q["at"][0] + c * p[0] - w * p[1], q["at"][1] + w * p[0] + c * p[1], q["z"] + p[2])); sc.append(r.uniform(.11, .19)); ro.append((r.uniform(-.5, .5), r.uniform(-.25, .25), r.uniform(-.4, .4))); rn.append(r.random())
        P = np.array(P); C = np.array([S.cam_at(f).loc for f in range(a, min(b, 846))]); d = np.array([np.linalg.norm(C - p, axis=1).min() for p in P]); k = d > np.array(sc) * 1.3 + .22
        o = A.points(S, "B3_breath" + tag, P[k], dict(rot=np.array(ro)[k], scl=np.array(sc)[k], idx=np.zeros(k.sum(), int), ph=np.array(rn)[k] * 6, amp=np.zeros(k.sum()), frq=np.ones(k.sum()), ext=np.zeros(k.sum()), off=np.zeros((k.sum(), 3)), b=np.zeros(k.sum()), rnd=np.array(rn)[k])); o.modifiers.new("inst", 'NODES').node_group = A.tree(S, "B3_breath" + tag, card(S) if tag == "B" else thin(S, "ARMY_breath" + tag, .40), False); S.show([o], a, b); print("B3 breath", tag, int(k.sum()))
def steam(S, A):
    """warm breath of hundreds of men: thin torn layers that hang over the hats and catch the fire behind them"""
    r = np.random.default_rng(311); n = 74; X = r.uniform(9, 44, n); Y = r.normal(0, 1, n) * np.interp(X, [9, 25, 44], [4.5, 7., 11.]); Z = np.array([float(S.ground_z(float(x), float(y))) for x, y in zip(X, Y)]) + r.uniform(1.72, 2.75, n); sc = r.uniform(.55, 1.5, n) * np.interp(X, [9, 25, 44], [.75, 1., 1.5]); P = np.c_[X, Y, Z]
    C = np.array([S.cam_at(f).loc for f in range(150, 335)]); d = np.array([np.linalg.norm(C - p, axis=1).min() for p in P]); k = d > sc * 1.25 + .5
    c = thin(S, "ARMY_steam", .34)
    q = A.points(S, "B3_steam", P[k], dict(rot=np.c_[r.uniform(-.3, .3, n), r.uniform(-.15, .15, n), r.uniform(-.3, .3, n)][k], scl=sc[k], idx=np.zeros(k.sum(), int), ph=r.random(n)[k] * 6, amp=np.zeros(k.sum()), frq=np.ones(k.sum()), ext=np.zeros(k.sum()), off=np.zeros((k.sum(), 3)), b=np.zeros(k.sum()), rnd=r.random(n)[k])); q.modifiers.new("inst", 'NODES').node_group = A.tree(S, "B3_steam", c, False); S.show([q], 150, 335); print("B3 steam", int(k.sum()))
def thin(S, name, f):
    """a card of its own with the same torn cloud, f times as dense"""
    c = bpy.data.collections.new(name + "card"); src = card(S).objects[0]; me = src.data.copy(); me.name = name; m = breath_mat(S).copy(); m.name = name; me.materials.clear(); me.materials.append(m); o = src.copy(); o.data = me; o.name = name; c.objects.link(o); STEAM(m, f); return c
def STEAM(m, f):
    N, L = m.node_tree.nodes, m.node_tree.links; o = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); mx = o.inputs[0].links[0].from_node; s = mx.inputs[0]; q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = f
    if s.links: L.new(s.links[0].from_socket, q.inputs[0]); L.new(q.outputs[0], s)
def slide(S, A):
    """the snow on two hats lets go: clods and dust pour over the rim, slowly like everything else"""
    men, sp, fl, meta = A.layout(); r = np.random.default_rng(23); P0, V, T0, sz = [], [], [], []
    for x0, sd, f0 in ((13.4, 1, 205), (17.9, -1, 236)):
        c = [m for m in men if abs(m[0] - x0) < 1.1 and .45 < m[1] * sd < 1.25 and meta["soldiers"][int(m[4])]["outfit"]["hat"] not in ("helm", "none")]
        if not c: print("slide: nobody at", x0); continue
        m = min(c, key=lambda m: abs(m[0] - x0) + abs(abs(m[1]) - .75)); s = meta["soldiers"][int(m[4])]; h = np.array(s["hat"]) * m[3]; co, q = math.cos(m[2]), math.sin(m[2]); C = np.array([m[0] + co * h[0] - q * h[1], m[1] + q * h[0] + co * h[1], float(S.ground_z(float(m[0]), float(m[1]))) + h[2]]); n = 2600; a = math.pi - sd * .5 + r.normal(0, .36, n); R = .215 - .05 * r.random(n) ** 2
        P0.append(np.stack([C[0] + R * np.cos(a), C[1] + R * np.sin(a), C[2] + .010 + .012 * r.random(n)], 1)); T0.append(f0 + 26 * r.random(n) ** 1.4 + 9 * np.abs(a - math.pi + sd * .5)); u = r.uniform(.02, .10, n); V.append(np.stack([u * np.cos(a), u * np.sin(a), -r.uniform(.00, .05, n)], 1)); sz.append(.0009 + .0052 * r.random(n) ** 7); print("slide: hat", s["outfit"]["hat"], "at", C.round(2), "from f", f0)
    if not P0: return
    P0, V, T0, sz = np.concatenate(P0), np.concatenate(V), np.concatenate(T0), np.concatenate(sz); g = bpy.data.node_groups.new("B3_slide", 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links
    def at(nm, ty='FLOAT'): q = N.new('GeometryNodeInputNamedAttribute'); q.data_type = ty; q.inputs['Name'].default_value = nm; return next(o for o in q.outputs if o.enabled and o.name == 'Attribute')
    def M(op, a, b=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    ck = S.clock(g, 'f'); ck = ck.outputs[0] if hasattr(ck, 'outputs') else ck; t = M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', ck, at('t0')), 0.), 1 / 24.); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(at('vel', 'FLOAT_VECTOR'), sc.inputs[0]); L.new(t, sc.inputs['Scale']); fall = N.new('ShaderNodeCombineXYZ'); L.new(M('MULTIPLY', M('MULTIPLY', t, t), -.075), fall.inputs[2]); ad = N.new('ShaderNodeVectorMath'); L.new(sc.outputs[0], ad.inputs[0]); L.new(fall.outputs[0], ad.inputs[1])
    sp_ = N.new('GeometryNodeSetPosition'); L.new(ad.outputs[0], sp_.inputs['Offset']); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); L.new(gi.outputs[0], sp_.inputs['Geometry']); m2p = N.new('GeometryNodeMeshToPoints'); L.new(sp_.outputs[0], m2p.inputs['Mesh']); L.new(M('MULTIPLY', at('sz'), M('GREATER_THAN', t, 0.)), m2p.inputs['Radius']); s_ = N.new('GeometryNodeSetMaterial'); L.new(m2p.outputs[0], s_.inputs['Geometry']); grains(S); s_.inputs['Material'].default_value = bpy.data.materials["B3_grain"]; L.new(s_.outputs[0], go.inputs[0])
    o = A.points(S, "B3_slide", P0, dict(t0=T0, vel=V, sz=sz)); o.modifiers.new("d", 'NODES').node_group = g; S.show([o], 195, 335)
def grains(S):
    """irregular snow grains 1-3 mm"""
    c = bpy.data.collections.get("B3_grains")
    if c: return c
    c = bpy.data.collections.new("B3_grains"); m = S.mat("B3_grain", (.78, .80, .83), .6); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Transmission Weight"].default_value = .35
    for i in range(4):
        r = np.random.default_rng(i); me = bpy.data.meshes.new(f"B3_g{i}"); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.)
        for v in bm.verts: v.co *= .55 + .6 * abs(math.sin(v.co.x * (3 + i) + v.co.y * 5.1 + i) * math.cos(v.co.z * 4.3 + i * 2)); 
        bm.to_mesh(me); bm.free(); me.materials.append(m); c.objects.link(bpy.data.objects.new(f"B3_g{i}", me))
    return c
def dust(S, A):
    """The arrow's wake: grains lift off the hats it has just skimmed. t = film frames since the point was above; path eases out (air drag)."""
    men, sp, fl, meta = A.layout(); r = np.random.default_rng(17); F = np.arange(150, 330); TX = np.array([S.path.tip(f) for f in F]); P0, V, T0, sz = [], [], [], []
    for m in men[(np.abs(men[:, 1]) < 1.15) & (men[:, 0] > 5) & (men[:, 0] < 26)]:
        s = meta["soldiers"][int(m[4])]; h = np.array(s["hat"]) * m[3]; c, q = math.cos(m[2]), math.sin(m[2]); z = float(S.ground_z(float(m[0]), float(m[1]))); C = np.array([m[0] + c * h[0] - q * h[1], m[1] + q * h[0] + c * h[1], z + h[2] + .03]); f0 = float(np.interp(C[0], TX[:, 0], F)); gap = abs(C[1]) + .5 * max(0, S.path.tip(f0)[2] - C[2]); n = int(520 * math.exp(-(gap / .42) ** 2)); a = r.random(n) * 6.283; R = .21 * np.sqrt(r.random(n))
        p = np.stack([C[0] + R * np.cos(a), C[1] + R * np.sin(a), C[2] + .085 * (1 - R / .21)], 1); up = r.gamma(2., .05, n); P0.append(p); T0.append(f0 + (p[:, 0] - C[0]) / .16 + r.exponential(3., n)); V.append(np.stack([r.gamma(2., .075, n), (p[:, 1]) * r.uniform(-.2, .5, n) + r.normal(0, .035, n), up], 1)); sz.append(.0007 + .0012 * r.random(n) ** 3)
    if not P0: return
    P0, V, T0, sz = np.concatenate(P0), np.concatenate(V), np.concatenate(T0), np.concatenate(sz); n = len(P0); g = bpy.data.node_groups.new("B3_dust", 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links
    def at(nm, ty='FLOAT'): q = N.new('GeometryNodeInputNamedAttribute'); q.data_type = ty; q.inputs['Name'].default_value = nm; return next(o for o in q.outputs if o.enabled and o.name == 'Attribute')
    def M(op, a, b=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    ck = S.clock(g, 'f'); ck = ck.outputs[0] if hasattr(ck, 'outputs') else ck; t = M('MAXIMUM', M('SUBTRACT', ck, at('t0')), 0.); e = M('SUBTRACT', 1., M('EXPONENT', M('MULTIPLY', t, -1 / 16.))); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; L.new(at('vel', 'FLOAT_VECTOR'), sc.inputs[0]); L.new(e, sc.inputs['Scale']); sp_ = N.new('GeometryNodeSetPosition'); L.new(sc.outputs[0], sp_.inputs['Offset']); gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); L.new(gi.outputs[0], sp_.inputs['Geometry'])
    m2p = N.new('GeometryNodeMeshToPoints'); L.new(sp_.outputs[0], m2p.inputs['Mesh']); L.new(M('MULTIPLY', at('sz'), M('GREATER_THAN', t, 0.)), m2p.inputs['Radius']); sm = N.new('GeometryNodeSetMaterial'); L.new(m2p.outputs[0], sm.inputs['Geometry']); grains(S); sm.inputs['Material'].default_value = bpy.data.materials["B3_grain"]; L.new(sm.outputs[0], go.inputs[0])
    o = A.points(S, "B3_dust", P0, dict(t0=T0, vel=V, sz=sz)); o.modifiers.new("d", 'NODES').node_group = g; S.show([o], 160, 335); print("B3 dust grains", n)
def build(S):
    A = S.mod("army")
    breath(S, A)
    if S.needs(160, 335): dust(S, A); steam(S, A); slide(S, A)
