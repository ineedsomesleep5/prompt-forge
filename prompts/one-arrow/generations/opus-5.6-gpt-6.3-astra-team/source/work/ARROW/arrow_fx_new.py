"""what the arrow leaves behind: frost dust shed at the release (arrow clock). Owner ARROW. Used by core/arrow.py"""
import bpy, math, random, os, sys, arrow as A, path
def _gn(S, name, clock):
    """points of a mesh fly: position = c + v (1 - exp(-k t))/k + g t^2/2 + local * alive;  attributes c v (vectors) t0 k life (floats), local = own position"""
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes; L = g.links
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); sp = N.new('GeometryNodeSetPosition'); L.new(gi.outputs[0], sp.inputs['Geometry']); L.new(sp.outputs[0], go.inputs[0])
    def at(n, ty): k = N.new('GeometryNodeInputNamedAttribute'); k.data_type = ty; k.inputs['Name'].default_value = n; return next(o for o in k.outputs if o.enabled and o.name == 'Attribute')
    def m(op, a, b=0.):
        k = N.new('ShaderNodeMath'); k.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): k.inputs[i].default_value = v
            else: L.new(v, k.inputs[i])
        return k.outputs[0]
    def vm(op, a, b):
        k = N.new('ShaderNodeVectorMath'); k.operation = op; L.new(a, k.inputs[0]); L.new(b, k.inputs['Scale'] if op == 'SCALE' else k.inputs[1]); return k.outputs[0]
    ck = S.clock(g, clock); ck = ck.outputs[0] if hasattr(ck, 'outputs') else ck; t0, k, life = at('t0', 'FLOAT'), at('k', 'FLOAT'), at('life', 'FLOAT'); t = m('MAXIMUM', m('SUBTRACT', ck, t0), 0.); e = m('DIVIDE', m('SUBTRACT', 1., m('EXPONENT', m('MULTIPLY', m('MULTIPLY', k, t), -1.))), k)
    al = m('MULTIPLY', m('MINIMUM', m('DIVIDE', t, 2e-5), 1.), m('MAXIMUM', m('SUBTRACT', 1., m('DIVIDE', t, life)), 0.)); pos = N.new('GeometryNodeInputPosition').outputs[0]
    p = vm('ADD', at('c', 'FLOAT_VECTOR'), vm('SCALE', at('v', 'FLOAT_VECTOR'), e)); p = vm('ADD', p, vm('SCALE', pos, m('POWER', al, .5))); L.new(p, sp.inputs['Position']); return g
def flakes(name, rows, mat, S, clock):
    """rows: (centre, velocity, t0, k, life, size, seed)"""
    V, F, at = [], [], dict(c=[], v=[], t0=[], k=[], life=[], glit=[])
    for c, v, t0, k, life, sz, sd in rows:
        r = random.Random(sd); ax = [r.gauss(0, 1) for _ in range(3)]; l = math.sqrt(sum(a * a for a in ax)); ax = [a / l for a in ax]; h = (0, 0, 1) if abs(ax[2]) < .9 else (1, 0, 0); a = [ax[1] * h[2] - ax[2] * h[1], ax[2] * h[0] - ax[0] * h[2], ax[0] * h[1] - ax[1] * h[0]]; l = math.sqrt(sum(q * q for q in a)); a = [q / l for q in a]; b = [ax[1] * a[2] - ax[2] * a[1], ax[2] * a[0] - ax[0] * a[2], ax[0] * a[1] - ax[1] * a[0]]; el = r.uniform(.25, 1.); o = len(V); n = 6
        for j in range(n): w = 6.283 * j / n; q = r.uniform(.75, 1.2); V.append([sz * q * (a[i] * math.cos(w) + el * b[i] * math.sin(w)) for i in range(3)])
        V.append([ax[i] * sz * .22 for i in range(3)]); V.append([-ax[i] * sz * .22 for i in range(3)])
        for j in range(n): F.append((o + j, o + (j + 1) % n, o + n)); F.append((o + (j + 1) % n, o + j, o + n + 1))
        for k_, x in (('c', c), ('v', v)): at[k_] += list(x) * (n + 2)
        for k_, x in (('t0', t0), ('k', k), ('life', life), ('glit', r.random() ** 4)): at[k_] += [x] * (n + 2)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for k_ in ('c', 'v'): me.attributes.new(k_, 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", at[k_])
    for k_ in ('t0', 'k', 'life', 'glit'): me.attributes.new(k_, 'FLOAT', 'POINT').data.foreach_set("value", at[k_])
    me.materials.append(mat); o = bpy.data.objects.new(name, me); S.scene.collection.objects.link(o); md = o.modifiers.new("FLY", 'NODES'); md.node_group = _gn(S, name + "_GN", clock); return o
def ice():
    """powder of frost: matt, cold white; attribute glit = 1 for the few grains that catch the sky"""
    m = bpy.data.materials.get("ARROW_ICE")
    if m: return m
    m = bpy.data.materials.new("ARROW_ICE"); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Base Color"].default_value = (.82, .83, .85, 1); b.inputs["Roughness"].default_value = .8; b.inputs["Specular IOR Level"].default_value = .12
    N, L = m.node_tree.nodes, m.node_tree.links; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'glit'; mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; L.new(at.outputs['Fac'], mu.inputs[0]); mu.inputs[1].default_value = 2.4; mu.inputs[2].default_value = 1.20; b.inputs["Emission Color"].default_value = (.86, .925, 1., 1); L.new(mu.outputs[0], b.inputs["Emission Strength"]); return m
def grains(name, c, v, t0, k, life, sz, glit, ring, mat, S, clock, seed):
    """many small irregular bodies at once (numpy): a ring of corners and two poles, every corner displaced"""
    import numpy as np
    g = np.random.default_rng(seed); n = len(c); ax = g.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; h = np.where(np.abs(ax[:, 2:]) < .9, (0., 0., 1.), (1., 0., 0.)); a = np.cross(ax, h); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(ax, a); m = ring + 2
    w = 2 * np.pi * (np.arange(ring) + g.uniform(-.28, .28, (n, ring))) / ring; q = g.uniform(.55, 1.35, (n, ring)); el = g.uniform(.35, 1., (n, 1)); R = q[..., None] * (np.cos(w)[..., None] * a[:, None] + (el * np.sin(w))[..., None] * b[:, None]) + ax[:, None] * g.uniform(-.25, .25, (n, ring, 1)); H = g.uniform(.15, .6, (n, 2, 1)) * np.array([[[1.], [-1.]]]) * ax[:, None]
    V = np.concatenate([R, H], 1) * sz[:, None, None]; T = np.array([t for i in range(ring) for t in ((i, (i + 1) % ring, ring), ((i + 1) % ring, i, ring + 1))]); F = (np.arange(n)[:, None, None] * m + T[None]).reshape(-1)
    me = bpy.data.meshes.new(name); me.vertices.add(n * m); me.vertices.foreach_set("co", V.astype('f4').ravel()); me.loops.add(len(F)); me.loops.foreach_set("vertex_index", F.astype('i4')); me.polygons.add(len(F) // 3); me.polygons.foreach_set("loop_start", np.arange(0, len(F), 3, dtype='i4')); me.update(calc_edges=True)
    for nm, x in (("c", c), ("v", v)): me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", np.repeat(x, m, 0).astype('f4').ravel())
    for nm, x in (("t0", t0), ("k", k), ("life", life), ("glit", glit)): me.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set("value", np.repeat(x, m).astype('f4'))
    me.materials.append(mat); o = bpy.data.objects.new(name, me); S.scene.collection.objects.link(o); md = o.modifiers.new("FLY", 'NODES'); md.node_group = _gn(S, name + "_GN", clock); return o
def frost_burst(S):
    """the frost of the night leaves the shaft: fine powder that hangs in the air as a thin veil, some small clumps, very few glints"""
    import numpy as np
    T0 = path.EV["release"]; fr = np.arange(T0, T0 + 100, .25); ta = np.array([path.ta(f) for f in fr]); ro = np.array([A.roll(f) for f in fr]); sg = np.linspace(.10, .985, 48); P = np.array([[A.point(f, s) for s in sg] for f in fr]); W = np.gradient(P, axis=0) / np.maximum(np.gradient(ta), 1e-6)[:, None, None]; W = np.clip(W, -70, 70); out = []
    for name, n, med, sig, top, ring, share, seed in (("ARROW_FROSTDUST", 92000, 1.75e-4, .40, 4.0e-4, 3, .03, 77), ("ARROW_FROSTCLUMPS", 1100, 3.4e-4, .50, 1.1e-3, 5, .03, 78)):
        g = np.random.default_rng(seed); q_ = np.linspace(.10, .985, 900); de = np.exp(1.5 * sum(np.sin(q_ * w0 + p0) * a0 for w0, p0, a0 in ((23, .4, .6), (57, 2.1, .7), (131, 4.4, .6), (290, 1.3, .45)))); de = np.cumsum(de); s = np.interp(g.random(n), de / de[-1], q_); an = np.where(g.random(n) < .6, g.normal(1.9, .8, n), g.uniform(0, 2 * np.pi, n));      # rime lies in patches, more of it on the upper side
        kick = np.abs(g.normal(size=n)); t0 = np.where(g.random(n) < .72, 2e-4 + g.exponential(.0035, n), g.uniform(0, .05, n)); fi = np.clip(np.interp(t0, ta, np.arange(len(ta))), 0, len(ta) - 1.01); i = fi.astype(int); u = fi - i; si = (s - sg[0]) / (sg[1] - sg[0]); j = np.clip(si.astype(int), 0, len(sg) - 2); w = si - j
        lin = lambda X: ((X[i, j] * (1 - w)[:, None] + X[i, j + 1] * w[:, None]) * (1 - u)[:, None] + (X[i + 1, j] * (1 - w)[:, None] + X[i + 1, j + 1] * w[:, None]) * u[:, None]); r_ = an + np.interp(fi, np.arange(len(ro)), ro); d = np.stack([np.zeros(n), np.cos(r_), np.sin(r_)], 1)
        sz = np.minimum(np.exp(g.normal(math.log(med), sig, n)), top); o_ = .5 + (3.2 if ring == 3 else 4.5) * kick; v = lin(W) * np.stack([g.uniform(.35, .95, n), np.full(n, .8), np.full(n, .8)], 1) + d * o_[:, None] + g.normal(0, .3, (n, 3)) + (o_ * .55)[:, None] * np.stack([sum(np.sin(s * w0 + an * m0 + p0 + 2.1 * i0) * a0 for w0, m0, p0, a0 in ((38, 1, .3, .9), (97, 2, 1.7, .8), (210, 1, 4., .6))) for i0 in range(3)], 1)      # neighbours fly together: wisps, not fur
        out.append(grains(name, lin(P) + d * (A.R + 1e-4), v, t0, 28. * (2.2e-4 / sz) ** .7 + 8, g.uniform(.007, .024, n), sz, (g.random(n) < share).astype('f4'), ring, ice(), S, 'ta', seed + 5))
    S.show(out, T0, 190); return out[0]
def smoke(S):
    """after the burning banner: thin threads of smoke that trail off the hot spots of the shaft, gone when the air is clean"""
    import numpy as np
    f0, f1 = path.EV["banner_through"] - 6, 612; sys_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work", "ARROW"); sys.path.insert(0, sys_p) if sys_p not in sys.path else None; from ntree import NT
    t = NT("ARROW_SMOKE"); uv = t.n('ShaderNodeSeparateXYZ', Vector=t.n('ShaderNodeUVMap').outputs[0]); u, v = uv.outputs[0], uv.outputs[1]; ck = S.clock(t.t, lambda f: path.tip(f)[0]); o = t.n('ShaderNodeTexCoord').outputs['Object']
    mv = t.n('ShaderNodeCombineXYZ', X=t.mul(ck.outputs[0], 1.0)).outputs[0]; q = t.vmul(t.n('ShaderNodeVectorMath', dict(operation='ADD'), i0=o, i1=mv).outputs[0], (13., 120., 120.)); n = t.noise(q, 1., 6., .62, .8); n2 = t.noise(t.vmul(q, (.35, .5, .5)), 1., 2., .5)
    lw = t.n('ShaderNodeLayerWeight', Blend=.5).outputs['Facing']; fc = t.math('POWER', t.math('SUBTRACT', 1., lw, clamp=True), 1.7); al = t.mul(t.mul(fc, t.ramp(t.add(n, t.mul(t.math('SUBTRACT', n2, .5), .9)), .37, .60)), t.mul(t.ramp(u, 0., .02), t.ramp(u, 1., .15))); ag = S.clock(t.t, lambda f: .92 * A._lerp([(f0, 0.), (f0 + 8, 1.), (545, .80), (588, .52), (600, .25), (f1 - 4, 0.)], f)); th = t.attr('th'); hug = S.clock(t.t, lambda f: A._lerp([(f0, 1.), (524, 1.), (548, 0.), (f1, 0.)], f)); al = t.math('MINIMUM', t.mul(al, t.mul(ag.outputs[0], t.mixf(th, t.mul(hug.outputs[0], .85), 1.05))), .85)      # th = the one thread that rises from the last ember
    d = t.n('ShaderNodeMixShader', i0=.5, i1=t.n('ShaderNodeBsdfDiffuse', Color=t.mix(th, (.30, .28, .27), (.10, .10, .105))), i2=t.n('ShaderNodeBsdfTranslucent', Color=t.mix(th, (.86, .82, .76), (.15, .15, .155)))).outputs[0]; d = t.n('ShaderNodeAddShader', i0=d, i1=t.n('ShaderNodeEmission', Color=(1., .80, .62), Strength=t.mul(t.add(.03, t.mul(t.ramp(u, .22, .0), .30)), t.mixf(th, 1., .22)))).outputs[0]; mat = t.done(t.n('ShaderNodeMixShader', i0=al, i1=t.n('ShaderNodeBsdfTransparent'), i2=d))
    V, F, U = [], [], []; r = np.random.default_rng(8)
    TH = []
    for s0, ln, w, ri in ((.127, .42, .42, .085), (.052, .60, 1.2, .060), (.095, .55, .8, .060), (.135, .75, 1.1, .060), (.29, .8, 1.2, .060), (.44, .8, 1.1, .060), (.60, .7, 1.2, .060)):
        m, k = 70, 14; x = np.linspace(0, 1, m); a0 = r.uniform(0, 6.28); wy = sum(r.normal() * np.sin(x * fq * 6.28 + r.uniform(0, 6.28)) / fq for fq in (.7, 1.6, 3.1)); wz = sum(r.normal() * np.sin(x * fq * 6.28 + r.uniform(0, 6.28)) / fq for fq in (.6, 1.4, 2.9)); cy = np.cos(a0) * .004 + (wy - wy[0]) * .016 * x ** .8 * w; cz = np.sin(a0) * .004 + (wz - wz[0]) * .016 * x ** .8 * w + ri * x ** 1.1; R = .0030 + .024 * x ** .62 * w if ri < .07 else .0008 + .0062 * x ** .8; b = len(V)
        for i in range(m):
            for j in range(k): an = 6.2832 * j / k; V.append((-s0 - x[i] * ln, cy[i] + R[i] * math.cos(an) * (1 + .3 * math.sin(3 * x[i] * 6 + j)), cz[i] + R[i] * math.sin(an))); U.append((x[i], j / k)); TH.append(1. if ri > .07 else 0.)
        for i in range(m - 1):
            for j in range(k): F.append((b + i * k + j, b + i * k + (j + 1) % k, b + (i + 1) * k + (j + 1) % k, b + (i + 1) * k + j))
    me = bpy.data.meshes.new("ARROW_SMOKE"); me.from_pydata(V, [], F); me.update(); me.attributes.new("th", 'FLOAT', 'POINT').data.foreach_set("value", TH); l = me.uv_layers.new(name="UV")
    for lp in me.loops: l.data[lp.index].uv = U[lp.vertex_index]
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); o = bpy.data.objects.new("ARROW_SMOKE", me); S.scene.collection.objects.link(o); fr = [x / 2 for x in range(2 * int(f0) - 4, 2 * f1 + 5)]
    for i in range(3): A._keys(o, "location", fr, [path.tip(f)[i] for f in fr], i)
    A._keys(o, "rotation_euler", fr, [-A._rot(f) for f in fr], 1); o.visible_shadow = False; S.show([o], f0, f1); return o
def hot():
    m = bpy.data.materials.get("ARROW_SPARK_HOT")
    if m: return m
    m = bpy.data.materials.new("ARROW_SPARK_HOT"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); e, o, at, mu = N.new('ShaderNodeEmission'), N.new('ShaderNodeOutputMaterial'), N.new('ShaderNodeAttribute'), N.new('ShaderNodeMath')
    at.attribute_name = 'glit'; mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = 34.; mu.inputs[2].default_value = 9.; L.new(at.outputs['Fac'], mu.inputs[0]); L.new(mu.outputs[0], e.inputs[1]); e.inputs[0].default_value = (1., .30, .055, 1); L.new(e.outputs[0], o.inputs[0]); return m
def spark_trail(S):
    """after the burning banner the smouldering shaft and feathers shed sparks: they brake in the air and stream back past the lens"""
    r = random.Random(404); f0 = path.EV["banner_through"] - 8; rows = []
    for i in range(620):
        f = f0 + 92 * r.random() ** 1.7; s = r.choice((r.uniform(.10, .30), r.uniform(.25, .98), r.uniform(.84, .98))); w = r.uniform(0, 6.283); p = A.point(f, s, A.R + (r.uniform(.002, .016) if s > .84 else 2e-4), w); ro = A.roll(f) + w; out = abs(r.gauss(0, 1.3)) + .25
        v = (55. * r.uniform(.86, .985), out * math.cos(ro) + r.gauss(0, .5), out * math.sin(ro) + r.gauss(0, .5) + .35); rows.append((p, v, path.ta(f), r.uniform(16., 75.), r.uniform(.022, .11), min(6.5e-4, math.exp(r.gauss(math.log(2.1e-4), .5))), 9000 + i))
    o = flakes("ARROW_SPARKTRAIL", rows, hot(), S, 'ta'); o.visible_shadow = False; S.show([o], f0, 612); return o
def build(S):
    out = []
    if S.needs(path.EV["banner_through"] - 8, 612): out.append(spark_trail(S))
    if S.needs(path.EV["banner_through"] - 6, 612): out.append(smoke(S))
    if S.needs(path.EV["release"], 190): out.append(frost_burst(S))
    return [o for o in out if o]
def _try(fn, S):
    """an extra never takes the rest down with it"""
    try: return fn(S)
    except Exception as e: import traceback; traceback.print_exc(); S.warn(f"arrow_fx {fn.__name__}: {e!r}")
