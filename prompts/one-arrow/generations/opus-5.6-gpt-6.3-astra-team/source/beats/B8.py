"""Effects round the catch (B7 from f766) and B8 REAL TIME. Owner: CATCH. Everything is a pure function of the film frame; loose things run on path.tw (world seconds)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core'))
from common import *
import numpy as np, catch as C, path as PT, armour_kit as K, cam, fire as FB
RANGE = (700, 864)
WIND = np.array([-.35, 1.5, 0.]); G = np.array([0, 0, -9.81])
def lin(idb):
    import shot
    for fc in shot.fcurves(idb):
        for q in fc.keyframe_points: q.interpolation = 'LINEAR'
def octa():
    v = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); f = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); return v, f
def swarm(S, name, KF, pos, size, mat, seed, a, b, streak=None):
    """N grains, pos(f) -> (N,3): one shape key per frame of KF, linear between"""
    r = np.random.default_rng(seed); n = len(size); v, f = octa(); ax = r.normal(0, 1, (n, 3, 3)); q, _ = np.linalg.qr(ax); V0 = np.einsum('vk,nkj->nvj', v * 1., q * (size[:, None] * r.uniform(.35, 1.3, (n, 3)))[:, :, None]); V0 *= r.uniform(.55, 1.25, (n, 6, 1))
    if streak is not None:      # drawn motion: thin spindles along the way of half a frame, no blur samples needed
        L = np.linalg.norm(streak, axis=1, keepdims=True); d = streak / L; e1 = np.cross(d, [0, 0, 1.]); e1 /= np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(d, e1); V0 = v[None, :, 2:3] * (streak / 2)[:, None] + (v[None, :, 0:1] * e1[:, None] + v[None, :, 1:2] * e2[:, None]) * size[:, None, None] + (1 - np.abs(v[None, :, 2:3])) * e2[:, None] * L[:, None] * r.uniform(-.07, .07, (n, 1, 1))
    F = (f[None] + np.arange(n)[:, None, None] * 6).reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata((V0 + pos(KF[0])[:, None]).reshape(-1, 3).tolist(), [], F.tolist()); me.materials.append(mat); o = bpy.data.objects.new(name, me); S.scene.collection.objects.link(o); o.shape_key_add(name='b')
    if streak is not None: q = me.attributes.new('tail', 'FLOAT', 'POINT'); q.data.foreach_set('value', np.tile(v[:, 2] * .5 + .5, n).astype(np.float32))
    for j, kf in enumerate(KF[1:], 1): o.shape_key_add(name=f'k{j}').data.foreach_set('co', (V0 + pos(kf)[:, None]).astype(np.float32).ravel())
    for j in range(1, len(KF)):
        k = me.shape_keys.key_blocks[f'k{j}']; fr = sorted({f for f in (KF[j - 1], KF[j], KF[j + 1] if j + 1 < len(KF) else KF[j] + 50, KF[0] - 1, KF[-1] + 50)})
        for f in fr: k.value = float(f == KF[j] or (j == len(KF) - 1 and f > KF[j])); k.keyframe_insert('value', frame=f)
    lin(me.shape_keys); S.show([o], a, b); return o
def lit(S, o):
    """into A's collection: LOOK's lamps for A shine on it too"""
    c = S.info.get('A')
    if c and o.name not in c.objects: c.objects.link(o)
    return o
def frostdust(S):
    """rime that jumps off glove, plates, sleeve and shaft when the fist stops the arrow"""
    d = np.load(P('core', 'catch_dust.npz')); r = np.random.default_rng(8); k = d['k']; i = np.concatenate([r.permutation(np.nonzero(k == 0)[0])[:5200], r.permutation(np.nonzero(k == 1)[0])[:900]]); p = d['p'][i].astype(float); N = d['n'][i].astype(float); p[:, 0] -= .030; nh = len(p); ib = np.nonzero(k == 2)[0]; p = np.concatenate([p, d['p'][ib]]); N = np.concatenate([N, d['n'][ib]])
    ns = 1500; x = C.X768 + .10 - r.uniform(0, .42, ns) ** 1.0; a = r.uniform(0, 2 * np.pi, ns); R = np.stack([np.zeros(ns), np.cos(a), np.sin(a)], 1); p = np.concatenate([p, np.stack([x, np.zeros(ns), np.full(ns, 1.60)], 1) + R * .0046]); N = np.concatenate([N, R]); n = len(p); brow = np.zeros(n, bool); brow[nh:nh + len(ib)] = True
    late = r.uniform(0, 1, n) ** 2 * 5; t0 = np.array([PT.tw(767.2 + q) for q in late]); sp = r.lognormal(-.25, .85, n)[:, None]; v = (N * .8 + r.normal(0, .50, (n, 3)) + [.45, 0, .30]) * sp * 9.; size = np.clip(r.lognormal(math.log(.00020), .62, n), .00007, .00052); drag = 55 + .040 / size; v[brow] = v[brow] * [.45, .45, .25] - [0, 0, 1.6]
    def pos(f):
        t = np.maximum(0, PT.tw(f) - t0)[:, None]; k_ = drag[:, None]; e = (1 - np.exp(-k_ * t)) / k_; give = np.minimum(1, np.maximum(0, (min(f, 767.4 + C.STOP) - 767.4) / C.STOP)); q = p + (v - WIND) * e + WIND * t + G * .5 * t * t * .5; q[:, 0] += np.where(brow, 0, np.where(t[:, 0] <= 0, C.fist_x(f) - C.X768, (np.array([C.fist_x(767.2 + z) for z in late]) - C.X768))); return q
    m = bpy.data.materials.new('CATCH_rimedust'); k = K.NT(m); g = k.n('ShaderNodeNewGeometry').outputs['Random Per Island']; ash = k.m('GREATER_THAN', g, .82); k.out(Base_Color=k.mix(ash, (.80, .86, .92), (.030, .027, .025)), Roughness=k.f(g, .08, .6), IOR=1.31, Transmission_Weight=k.f(ash, .15, 0.), Specular_IOR_Level=.8)
    KF = [766, 767, 768, 769, 770, 771, 773, 775, 778, 782, 787, 794, 804, 816, 817, 818, 819, 820, 821, 822, 824]; return lit(S, swarm(S, 'CATCH_rimedust', KF, pos, size, m, 3, 766, 824))
def value(S, k, name, fn):
    n = k.n('ShaderNodeValue'); n.name = name
    for f in S.span(): n.outputs[0].default_value = fn(f); n.outputs[0].keyframe_insert('default_value', frame=f)
    lin(k.t); return n.outputs[0]
def card(S, name, o_, u, v, w, h, mat):
    o_, u, v = Vector(o_), Vector(u).normalized(), Vector(v).normalized(); me = bpy.data.meshes.new(name); me.from_pydata([o_ - u * w / 2, o_ + u * w / 2, o_ + u * w / 2 + v * h, o_ - u * w / 2 + v * h], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for i, q in enumerate(((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))): uv.data[i].uv = q
    me.materials.append(mat); o = bpy.data.objects.new(name, me); S.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; return o
def smoke(S):
    """a hair-thin thread of friction smoke from the front of the fist: hangs still, torn away when time comes back"""
    c = Vector(cam.at(796)['loc']); at = Vector((79.742, -.002, 1.6045)); view = (at - c).normalized(); up = Vector((0, 0, 1)); right = view.cross(up).normalized()
    m = bpy.data.materials.new('CATCH_smoke'); k = K.NT(m); uv = k.n('ShaderNodeUVMap').outputs[0]; s = k.n('ShaderNodeSeparateXYZ'); k.set(s.inputs[0], uv); u, v = s.outputs[0], s.outputs[1]; T = value(S, k, 'T', lambda f: min(1., max(0, f - 769) / 26.) + max(0, f - 795) * .004 if f < 817 else 1 + (PT.tw(f) - PT.tw(817)) * 14)
    d = None
    for j, (a, w0) in enumerate(((1., .0007), (-.8, .0004), (.45, .0010))):
        cb = k.n('ShaderNodeCombineXYZ'); k.set(cb.inputs[0], k.m('SUBTRACT', k.m('MULTIPLY', v, 22.), k.m('MULTIPLY', T, .55))); k.set(cb.inputs[1], 3.1 * j); n = k.noise(cb.outputs[0], 1.6, 3, .55); cx = k.m('MULTIPLY', k.m('MULTIPLY', k.m('SUBTRACT', n, .5), k.m('MULTIPLY', v, .9)), a); cx = k.m('ADD', cx, k.m('MULTIPLY', v, -.22))
        w = k.m('ADD', w0, k.m('MULTIPLY', k.m('MULTIPLY', v, v), 1.1)); e = k.m('DIVIDE', k.m('SUBTRACT', u, cx), w); g = k.m('EXPONENT', k.m('MULTIPLY', k.m('MULTIPLY', e, e), -1.)); g = k.m('MULTIPLY', g, k.m('DIVIDE', w0 * 1.6, w)); d = g if d is None else k.m('ADD', d, g)
    front = k.ss(k.m('SUBTRACT', v, k.m('MULTIPLY', T, .062)), .004, -.022); br = k.ss(k.noise(k.vm('ADD', uv, (.3, .1, 0)), 160, 4, .6), .25, .65, .35, 1.); a = k.m('MULTIPLY', k.m('MULTIPLY', k.m('MULTIPLY', d, front), br), k.m('MULTIPLY', k.ss(v, .078, .045), k.ss(T, 3.2, 1.0)), clamp=True); a = k.m('MULTIPLY', a, .34)
    em = k.n('ShaderNodeEmission'); em.inputs[0].default_value = (.60, .72, .95, 1); em.inputs[1].default_value = .34; tr = k.n('ShaderNodeBsdfTransparent'); mx = k.n('ShaderNodeMixShader'); o = k.n('ShaderNodeOutputMaterial'); k.set(mx.inputs[0], a); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], o.inputs[0])
    ob = card(S, 'CATCH_smoke', at, right, up, .075, .08, m); S.show([ob], 769, 826); return ob
def powder(S):
    c = Vector(cam.at(780)['loc']); at = Vector((79.70, .01, 1.545)); view = (at - c).normalized(); right = view.cross(Vector((0, 0, 1))).normalized(); m = bpy.data.materials.new('CATCH_powder'); k = K.NT(m); uv = k.n('ShaderNodeUVMap').outputs[0]; s = k.n('ShaderNodeSeparateXYZ'); k.set(s.inputs[0], uv); T = value(S, k, 'T', lambda f: 0. if f < 767.2 else 1 - math.exp(-(PT.tw(f) - PT.tw(767.2)) / .0040) if f < 817 else 1 + (PT.tw(f) - PT.tw(817)) * 9)
    x = s.outputs[0]; y = k.m('SUBTRACT', s.outputs[1], .058); r = k.m('SQRT', k.m('ADD', k.m('MULTIPLY', x, x), k.m('MULTIPLY', k.m('MULTIPLY', y, y), 1.7))); R = k.m('ADD', .030, k.m('MULTIPLY', T, .065)); q = k.vm('SCALE', uv); q.node.inputs['Scale'].default_value = 1.; cb = k.n('ShaderNodeCombineXYZ'); k.set(cb.inputs[0], k.m('DIVIDE', x, R)); k.set(cb.inputs[1], k.m('DIVIDE', y, R)); n1 = k.noise(cb.outputs[0], 2.6, 6, .66, .7); n2 = k.noise(cb.outputs[0], 1.1, 3, .5)
    rr = k.m('ADD', k.m('DIVIDE', r, R), k.m('MULTIPLY', k.m('SUBTRACT', n2, .5), 1.1)); a = k.m('MULTIPLY', k.ss(rr, 1.15, .35), k.m('POWER', k.ss(n1, .36, .80), 1.3)); a = k.m('MULTIPLY', a, k.m('MULTIPLY', k.m('MULTIPLY', k.ss(T, .0, .15), k.ss(T, 2.2, 1.)), .72), clamp=True)
    df = k.n('ShaderNodeBsdfTranslucent'); df.inputs[0].default_value = (.80, .86, .92, 1); d2 = k.n('ShaderNodeBsdfDiffuse'); d2.inputs[0].default_value = (.80, .86, .92, 1); ad = k.n('ShaderNodeMixShader'); k.t.links.new(df.outputs[0], ad.inputs[1]); k.t.links.new(d2.outputs[0], ad.inputs[2]); tr = k.n('ShaderNodeBsdfTransparent'); mx = k.n('ShaderNodeMixShader'); o = k.n('ShaderNodeOutputMaterial'); k.set(mx.inputs[0], a); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(ad.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], o.inputs[0])
    ob = lit(S, card(S, 'CATCH_powder_sleeve', Vector((79.735, 0, 1.60)) + C.ELB * .26 + view * .10 - Vector((0, 0, .10)), right, Vector((0, 0, 1)), .36, .23, m)); S.show([ob], 767, 823)
    for j, dz in enumerate((.035, .085)): ob = lit(S, card(S, f'CATCH_powder{j}', at + view * dz, right, Vector((0, 0, 1)), .30, .19, m)); S.show([ob], 767, 823)
def screen(f, sx, sy, z, base=None):
    e = cam.at(f if base is None else base); k = 36 / e['lens']; r, u, d, l = (np.array(e[q]) for q in ('right', 'up', 'dir', 'loc')); return l + d * z + r * (sx - .5) * k * z - u * (sy - .5) * k * 9 / 16 * z
def ember_look(S, me, m):
    """a crumb of glowing soot, .3 mm long: blurred by its own speed it is a thin hot thread (the first one was a .7 mm ball = an orange pill at full size). Core yellow-white, edge orange-red"""
    bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4, radius=1.); me.clear_geometry(); bm.to_mesh(me); bm.free(); co = np.array([v.co for v in me.vertices]); x, y, z = co.T
    co *= (1 + .26 * np.sin(x * 2.6 + 1) * np.cos(y * 3.1) + .17 * np.sin(z * 5 + 2 + x * 3) + .09 * np.sin(y * 9 + z * 7))[:, None]; co *= EMBER; me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.shade_smooth(); me.update()
    k = K.NT(m); p = k.n('ShaderNodeTexCoord').outputs['Object']; n = k.noise(p, 7000, 4, .7); lw = k.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; core = k.m('MULTIPLY', k.ss(lw.outputs['Facing'], .80, .12), k.ss(n, .30, .62, .35, 1.)); T = value(S, k, 'T', lambda f: .8 + .2 * math.sin(f * .31) + .12 * math.sin(f * .83 + 1))
    k.out(Base_Color=(.02, .015, .012), Roughness=.9, Emission_Color=k.mix(core, (1., .085, .010), (1., .40, .095)), Emission_Strength=k.m('MULTIPLY', T, k.f(core, 5., 52.)))
EMBER = np.array([.000165, .000115, .000095])
def ember(S):
    """the only thing that moves f778-816: one spark, a soft disc near the lens, sharp for a moment under the eye"""
    # right / out / up from the eye in cm: seen from the lens it comes in from lower right, passes under the eye and dies away over the point
    W = [(774, 9.5, 9.5, -4.6), (786, 5.6, 5.6, -3.0), (798, 2.0, 3.4, -1.95), (808, -.9, 2.9, -1.75), (817, -3.9, 3.0, -1.3)]; xs = [w[0] for w in W]; g = [C._pchip(xs, [w[i] for w in W]) for i in (1, 2, 3)]; Rr, Oo = np.array([.772, -.634, 0]), np.array([-.634, -.772, 0])
    def at(f):
        q = min(f, 816.); p = np.array(C.EYE) + .01 * (Rr * g[0](q) + Oo * g[1](q) + np.array([0, 0, g[2](q) + .10 * math.sin(q * .37 + 1)]))
        if f > 816: t = PT.tw(f) - PT.tw(816); p = p + (WIND + [0, 0, .5]) * t + np.array([.03 * math.sin(t * 60), 0, .02 * math.sin(t * 47)]) * min(1, t * 9)
        return p
    r = np.random.default_rng(5); me = bpy.data.meshes.new('CATCH_ember'); m = bpy.data.materials.new('CATCH_ember'); ember_look(S, me, m); me.materials.append(m)
    o = bpy.data.objects.new('CATCH_ember', me); S.scene.collection.objects.link(o); l = bpy.data.lights.new('CATCH_ember_l', 'POINT'); l.color = (1., .33, .07); l.energy = .0075; l.shadow_soft_size = .0009; lo = bpy.data.objects.new('CATCH_ember_l', l); lo['look_keep'] = 1; S.scene.collection.objects.link(lo); lo.visible_camera = False
    for f in S.span():
        x = at(f); o.location = x; o.keyframe_insert('location', frame=f); lo.location = x; lo.keyframe_insert('location', frame=f); q = min(f, 816) + (PT.tw(f) - PT.tw(816)) * 90 * (f > 816); o.rotation_euler = (q * .11, q * .07 + 1, q * .05); o.keyframe_insert('rotation_euler', frame=f)
    lin(o); lin(lo); S.show([o, lo], 774, 832); return o
def flick(t):
    """fire: 1 +- , t in world seconds"""
    return 1 + .30 * math.sin(t * 23 + 1.3) * math.sin(t * 9.1) + .20 * math.sin(t * 41 + .4) + .13 * math.sin(t * 67 + 2) + .16 * math.sin(t * 13.7)
def kick(S):
    """a burning cart on the camera side: low warm light on iron and glove, and the flame A's eye mirrors"""
    at = Vector((79.88, .0, 1.60)); L = Vector((79.05, -.95, 1.12)); l = bpy.data.lights.new('CATCH_KICK', 'AREA'); l.shape = 'ELLIPSE'; l.size, l.size_y = .32, .5; l.color = (1., .40, .115); o = bpy.data.objects.new('CATCH_KICK', l); o['look_keep'] = 1; S.scene.collection.objects.link(o); o.location = L; o.rotation_euler = (at - L).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = False
    if S.info.get('A'): o.light_linking.receiver_collection = S.info['A']
    S.bake(l, 'energy', lambda f: 5.5 * max(.25, 1 + .5 * (FB.rhythm(f) - 1) + .35 * (flick(PT.tw(f)) - 1) * C.ss(816.5, 819, f)) * C.ss(700, 745, f)); return o
def flame(S):
    """only mirrors see it: one flame in front of him, so the cornea carries a small living light at the edge of the pupil"""
    def spot(n, f):
        c = Vector((79.9078, 0, 1.60)); n = Vector(n).normalized(); p0 = c + n * .0078; v = (Vector(cam.at(f)['loc']) - p0).normalized(); r = (n * 2 * n.dot(v) - v).normalized(); at = p0 + r * 1.25; X = r.cross(Vector((0, 0, 1))).normalized(); return at, X, X.cross(r).normalized()
    at, X, Z = spot((-1, -.52, .13), 806)
    # after the blink he looks into the lens: then the castle stands in the pupil itself (it changes place behind the closed lid)
    y2, p2 = C.gaze(841); y2 -= math.radians(5.); p2 += math.radians(1.5); at2, X2, Z2 = spot((-math.cos(y2) * math.cos(p2), -math.sin(y2) * math.cos(p2), math.sin(p2)), 841)
    m = bpy.data.materials.new('CATCH_flame'); k = K.NT(m); uv = k.n('ShaderNodeUVMap').outputs[0]; s = k.n('ShaderNodeSeparateXYZ'); k.set(s.inputs[0], uv); x, y = s.outputs[0], s.outputs[1]; T = value(S, k, 'T', lambda f: PT.tw(f)); M_ = lambda *a: k.m('MULTIPLY', *a); A_ = lambda *a: k.m('ADD', *a); D_ = lambda *a: k.m('SUBTRACT', *a)
    # the castle on fire: black tower with three roofs in front of its own flames
    def box(u0, hw, v0, v1): return M_(k.ss(k.m('ABSOLUTE', D_(x, u0)), hw + .003, hw - .003), M_(k.ss(y, v0 - .003, v0 + .003), k.ss(y, v1 + .003, v1 - .003)))
    def roof(u0, lo, hi, v0, v1):
        q = k.m('DIVIDE', D_(y, v0), v1 - v0); w = A_(hi, M_(lo - hi, k.m('POWER', k.m('MAXIMUM', D_(1., q), 0.), 1.7))); return M_(k.ss(D_(k.m('ABSOLUTE', D_(x, u0)), w), .004, -.004), M_(k.ss(q, -.06, .02), k.ss(q, 1.05, .98)))
    sil = None
    for q in (box(0, 1., -.1, .085), box(0, .125, .08, .20), roof(0, .180, .100, .195, .250), box(0, .090, .24, .315), roof(0, .140, .070, .310, .362), box(0, .058, .355, .415), roof(0, .105, .012, .410, .485), box(-.27, .080, .08, .15), roof(-.27, .115, .050, .147, .190), box(.25, .060, .08, .165), roof(.25, .095, .030, .160, .210)): sil = q if sil is None else k.m('MAXIMUM', sil, q)
    win = None
    for u0, v0 in ((-.075, .13), (-.025, .13), (.035, .13), (.08, .135), (-.045, .275), (.015, .275), (.055, .28), (-.02, .38), (.025, .38), (-.28, .11), (.25, .12)): q = box(u0, .012, v0, v0 + .030); win = q if win is None else k.m('MAXIMUM', win, q)
    cb = k.n('ShaderNodeCombineXYZ'); k.set(cb.inputs[0], M_(x, 7.)); k.set(cb.inputs[1], D_(M_(y, 4.), M_(T, 6.))); k.set(cb.inputs[2], M_(T, 1.6)); n1 = k.noise(cb.outputs[0], 1.4, 4, .58); n2 = k.noise(cb.outputs[0], 3.6, 3, .55)
    H = A_(.16, M_(.50, k.m('EXPONENT', M_(M_(x, x), -9.)))); e = D_(A_(M_(n1, 1.25), M_(n2, .35)), A_(k.m('DIVIDE', y, H), .02)); fire = k.ss(e, -.10, .55); glow = M_(k.m('EXPONENT', M_(A_(M_(x, x), M_(D_(y, .22), D_(y, .22))), -14.)), .9)
    b_ = A_(M_(k.m('POWER', fire, 1.6), 15.), M_(glow, 1.6)); b_ = M_(b_, D_(1., M_(sil, .97))); b_ = A_(b_, M_(win, k.f(n2, 4., 15.))); edge = M_(k.ss(k.m('ABSOLUTE', x), .50, .34), M_(k.ss(y, .0, .05), k.ss(y, .74, .60)))
    em = k.n('ShaderNodeEmission'); k.set(em.inputs[0], k.mix(k.ss(b_, 1., 12.), (1., .19, .025), (1., .50, .15))); k.set(em.inputs[1], M_(b_, value(S, k, 'B', lambda f: 1.15 * (1 + .35 * C.ss(835, 840, f)) * max(.3, FB.rhythm(f) + .3 * (flick(PT.tw(f)) - 1) * C.ss(816.5, 819, f))))); tr = k.n('ShaderNodeBsdfTransparent'); mx = k.n('ShaderNodeMixShader'); o = k.n('ShaderNodeOutputMaterial'); k.set(mx.inputs[0], M_(edge, k.ss(A_(b_, M_(sil, 2.)), .02, .5))); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE' if hasattr(m, 'cycles') else None
    ob = card(S, 'CATCH_flame', at - Z * .27, X, Z, 1.02, .76, m); ob.visible_camera = False; ob.visible_diffuse = False; ob.visible_transmission = False; ob.visible_shadow = False; ob.visible_glossy = True; S.show([ob], 700, 864)
    B = lambda a, x, z, k_: Matrix.Translation(a) @ Matrix((x, x.cross(z).normalized() * -1, z)).transposed().to_4x4() @ Matrix.Diagonal((k_, k_, k_, 1)); M1, M2 = B(at, X, Z, 1.), B(at2, X2, Z2, 1.36); ob.data.transform(B(at, X, Z, 1.).inverted()); ob.rotation_mode = 'QUATERNION'
    for f in S.span():
        l_, q_, s_ = (M1 if f < 835 else M2).decompose(); ob.location, ob.rotation_quaternion, ob.scale = l_, q_, s_; [ob.keyframe_insert(c_, frame=f) for c_ in ('location', 'rotation_quaternion', 'scale')]
    import shot
    for fc in shot.fcurves(ob):
        for q in fc.keyframe_points: q.interpolation = 'CONSTANT'
    return ob
def cone(k, a, b):
    """0 where the sight line runs closer than a metres past his eye, 1 from b on: nothing of ours crosses the iris"""
    g = k.n('ShaderNodeNewGeometry'); d = k.n('ShaderNodeVectorMath', operation='SUBTRACT'); d.inputs[0].default_value = (79.901, 0., 1.60); k.set(d.inputs[1], g.outputs['Position']); c = k.n('ShaderNodeVectorMath', operation='CROSS_PRODUCT'); k.set(c.inputs[0], d.outputs[0]); k.set(c.inputs[1], g.outputs['Incoming']); q = k.n('ShaderNodeVectorMath', operation='LENGTH'); k.set(q.inputs[0], c.outputs[0]); return k.ss(q.outputs['Value'], a, b)
def puff(S, nm='CATCH_breath', fp=822, fc=832, d=(-.40, -.12, .90), clock=None, a0=817, a1=864, gain=.80, light=.60, size=1., depth=(-.006, .020)):
    """the breath he held: bursts out of the mask when time comes back"""
    clock = clock or (lambda f: max(0., PT.tw(f) - PT.tw(817.2))); pz, D = C.solve(fp); import samurai as SM; W = SM.place_matrix(pz) @ D['head']; lips = W @ Vector((.012, -.178, 1.580)); d = Vector(d).normalized(); n = 5; up = Vector((0, 0, 1)); sx = d.cross(up).normalized(); sz = sx.cross(d); cl = Vector(cam.at(fc)['loc'])
    m = bpy.data.materials.new(nm); k = K.NT(m); a_ = k.n('ShaderNodeAttribute'); a_.attribute_name = 'bco'; s = k.n('ShaderNodeSeparateXYZ'); k.set(s.inputs[0], a_.outputs['Vector']); x, y, z = s.outputs; T = value(S, k, 'T', clock)
    L = k.m('MULTIPLY', .34, k.m('SUBTRACT', 1., k.m('EXPONENT', k.m('MULTIPLY', T, -3.4)))); dr = k.m('MULTIPLY', T, .34)      # wind carries the cloud to his right
    adv = k.n('ShaderNodeCombineXYZ'); k.set(adv.inputs[0], k.m('SUBTRACT', x, k.m('MULTIPLY', L, .82))); k.set(adv.inputs[1], k.m('ADD', y, k.m('MULTIPLY', dr, .5))); k.set(adv.inputs[2], k.m('SUBTRACT', z, k.m('MULTIPLY', T, .12))); w = k.n('ShaderNodeTexNoise'); k.set(w.inputs['Vector'], adv.outputs[0]); w.inputs['Scale'].default_value = 17; w.inputs['Detail'].default_value = 3; off = k.vm('SCALE', k.vm('SUBTRACT', w.outputs[1], (.5, .5, .5))); off.node.inputs['Scale'].default_value = .055; Q = k.vm('ADD', adv.outputs[0], off)
    n1 = k.noise(Q, 34, 6, .62); n2 = k.noise(Q, 12, 2, .5); dz = k.m('SUBTRACT', z, k.m('MULTIPLY', k.m('MULTIPLY', x, x), 1.5)); dy = k.m('ADD', y, k.m('MULTIPLY', x, dr)); rr = k.m('DIVIDE', k.m('SQRT', k.m('ADD', k.m('MULTIPLY', dy, dy), k.m('MULTIPLY', dz, dz))), k.m('ADD', .014, k.m('MULTIPLY', k.m('MAXIMUM', x, 0.), .33)))
    body = k.ss(k.m('ADD', rr, k.m('MULTIPLY', k.m('SUBTRACT', n2, .5), 1.4)), 1.15, .25); fr = k.ss(k.m('SUBTRACT', x, k.m('ADD', L, k.m('MULTIPLY', k.m('SUBTRACT', n2, .5), .10))), 0., -.045); nose = k.m('MULTIPLY', k.ss(x, -.004, .012), k.ss(k.m('ADD', x, .03), k.m('MULTIPLY', k.m('MAXIMUM', k.m('SUBTRACT', T, .45), 0.), .30), k.m('ADD', .05, k.m('MULTIPLY', k.m('MAXIMUM', k.m('SUBTRACT', T, .45), 0.), .55)))); wisp = k.m('POWER', k.ss(n1, .34, .74), 1.3); dil = k.m('POWER', k.m('DIVIDE', .035, k.m('ADD', .035, k.m('MAXIMUM', x, 0.))), .5)
    al = k.m('MULTIPLY', k.m('MULTIPLY', k.m('MULTIPLY', k.m('MULTIPLY', body, fr), nose), k.m('MULTIPLY', wisp, dil)), k.m('MULTIPLY', k.m('MULTIPLY', gain, k.ss(T, .0, .24)), k.ss(T, 1.15, .45, .06, 1.)), clamp=True)
    ea = k.n('ShaderNodeAttribute'); ea.attribute_name = 'edge'; es = k.n('ShaderNodeSeparateXYZ'); k.set(es.inputs[0], ea.outputs['Vector']); al = k.m('MULTIPLY', al, k.m('MULTIPLY', k.ss(es.outputs[0], .52, .30), k.ss(k.m('ABSOLUTE', es.outputs[1]), .32, .18))); al = k.m('MULTIPLY', al, cone(k, .011, .030)) if fp > 800 else al
    if fp > 800: pz_ = k.n('ShaderNodeSeparateXYZ'); k.set(pz_.inputs[0], k.n('ShaderNodeNewGeometry').outputs['Position']); al = k.m('MULTIPLY', al, k.ss(pz_.outputs[2], 1.578, 1.600, .15, 1.))      # low down the nose would cut it like a sheet of cloth      # the card never shows its edge
    em = k.n('ShaderNodeEmission'); k.set(em.inputs[0], k.mix(k.ss(z, -.05, .08), (.92, .82, .76), (.62, .78, 1.))); em.inputs[1].default_value = light; tr = k.n('ShaderNodeBsdfTransparent'); mx = k.n('ShaderNodeMixShader'); ou = k.n('ShaderNodeOutputMaterial'); k.set(mx.inputs[0], al); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], ou.inputs[0])
    vw = ((lips + d * .15) - cl).normalized(); X = (d - vw * d.dot(vw)).normalized(); Y = X.cross(vw).normalized(); V = []; F = []; B = []; ED = []
    for j in range(n):
        o_ = lips + vw * (depth[0] + j * depth[1])      # all of it behind the arrow head
        for a, b in ((-.06, -.34), (.56, -.34), (.56, .34), (-.06, .34)):
            q = o_ + X * a + Y * b; e = q - lips; V.append(q); ED.append((a, b, 0)); B.append((e.dot(d), e.dot(sx), e.dot(sz)))
        F.append(tuple(range(4 * j, 4 * j + 4)))
    me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); at = me.attributes.new('bco', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array(B, np.float32).ravel()); at = me.attributes.new('edge', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array(ED, np.float32).ravel()); me.materials.append(m); o = bpy.data.objects.new(nm, me); S.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; S.show([o], a0, a1); return o
def rush(S):
    """real time: sparks and flakes tear past the lens"""
    r = np.random.default_rng(12); n = 60; t0 = PT.tw(816.4); e = cam.at(832); l, d, R, U = (np.array(e[q]) for q in ('loc', 'dir', 'right', 'up')); tc = t0 + r.uniform(.02, 1.25, n); v = WIND * r.uniform(1.2, 2.6, (n, 1)) + r.normal(0, .28, (n, 3)) + [0, 0, .35]; z = r.uniform(.34, 1.5, n); p = l + d * z[:, None] + R * (r.uniform(-.34, .34, n) * z)[:, None] + U * (r.uniform(-.2, .2, n) * z)[:, None]
    fr = [f for f in range(815, 850)]
    m = bpy.data.materials.new('CATCH_sparks'); k = K.NT(m); g = k.n('ShaderNodeNewGeometry').outputs['Random Per Island']; em = k.n('ShaderNodeEmission'); k.set(em.inputs[0], k.mix(g, (1., .20, .03), (1., .42, .10))); k.set(em.inputs[1], k.m('MULTIPLY', k.f(g, 3., 12.), k.m('POWER', k.attr('tail'), 1.6))); o = k.n('ShaderNodeOutputMaterial'); tr = k.n('ShaderNodeBsdfTransparent'); mx = k.n('ShaderNodeMixShader'); k.set(mx.inputs[0], cone(k, .022, .034)); k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], o.inputs[0])
    if S.needs(816, 850): swarm(S, 'CATCH_sparks', fr, lambda f: p + v * (PT.tw(f) - tc)[:, None] + np.stack([.02 * np.sin(31 * (PT.tw(f) - tc) + np.arange(n)), 0 * tc, .02 * np.sin(23 * (PT.tw(f) - tc) + 2 * np.arange(n))], 1), r.uniform(.00012, .00026, n) * (.5 + z), m, 4, 816, 850, streak=v / 24 * .42).cycles.use_motion_blur = False
def bokeh(S):
    """B8, real time: FOUR burning flakes in the whole shot (DIRECTOR 21:43), drawn as the streak of half a frame: each its own size, light and speed, hot at the head, broken towards the tail. Left third only, none after f834 but one faint one leaving at the lower left edge"""
    #   first, last frame, way over the picture (0..1 from the left, from the top), bend, thickness in picture widths, light, metres from the lens
    W = [(818.2, 822.0, (.34, 1.10), (-.12, .42), .055, .0056, 5.2, .138), (823.6, 826.6, (.15, 1.08), (-.09, .58), -.020, .0028, 3.6, .162), (828.4, 833.2, (.37, 1.12), (-.16, .70), .040, .0092, 2.3, .112), (840.2, 843.8, (.17, 1.09), (-.10, .80), .015, .0036, 1.5, .150)]
    for i, (a, b, p, q, bow, w, light, z) in enumerate(W):
        f0, f1 = int(a) - 1, int(b) + 2
        if not S.needs(f0, f1): continue
        m = bpy.data.materials.new(f'CATCH_bokeh{i}'); k = K.NT(m); sp = k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0], k.n('ShaderNodeUVMap').outputs[0]); u, v = sp.outputs[0], sp.outputs[1]; cx = k.n('ShaderNodeCombineXYZ'); k.set(cx.inputs[0], k.m('MULTIPLY', u, 3.2)); cx.inputs[1].default_value = 7.3 * i + 1.9; k.set(cx.inputs[2], k.m('MULTIPLY', v, .55)); n = k.noise(cx.outputs[0], 1.7, 3, .6)
        v_ = k.m('ADD', v, k.m('MULTIPLY', k.m('SUBTRACT', n, .5), .16)); th = k.m('ADD', .10, k.m('MULTIPLY', k.m('MULTIPLY', k.ss(u, -.5, .22), k.ss(u, .52, .20, .55, 1.)), .15)); x = k.m('DIVIDE', v_, th); core = k.m('MULTIPLY', k.m('EXPONENT', k.m('MULTIPLY', k.m('MULTIPLY', x, x), -1.6)), k.ss(k.m('ABSOLUTE', v), .49, .36)); ends = k.m('MULTIPLY', k.ss(u, .49, .22), k.m('POWER', k.ss(u, -.49, .30), 1.2)); br = k.ss(n, .34, .60, .10, 1.)
        em = k.n('ShaderNodeEmission'); k.set(em.inputs[0], k.mix(k.ss(u, -.3, .4), (1., .13, .014), (1., .27, .045))); k.set(em.inputs[1], k.m('MULTIPLY', k.m('MULTIPLY', core, k.m('MULTIPLY', ends, br)), light)); tr = k.n('ShaderNodeBsdfTransparent'); ad = k.n('ShaderNodeAddShader'); o_ = k.n('ShaderNodeOutputMaterial'); k.t.links.new(tr.outputs[0], ad.inputs[0]); k.t.links.new(em.outputs[0], ad.inputs[1]); k.t.links.new(ad.outputs[0], o_.inputs[0]); m.cycles.emission_sampling = 'NONE'
        me = bpy.data.meshes.new(f'CATCH_bokeh{i}'); C4 = ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)); me.from_pydata([(*c, 0) for c in C4], [], [(0, 1, 2, 3)]); u_ = me.uv_layers.new(name='UVMap'); [setattr(u_.data[j], 'uv', c) for j, c in enumerate(C4)]; me.materials.append(m); o = bpy.data.objects.new(me.name, me); S.scene.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; o.rotation_mode = 'QUATERNION'
        def at(f):      # gusts: never the same speed twice
            t = (f - a) / (b - a); t = t + .055 * math.sin(5.1 * t + 2.3 * i); return np.array([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - bow * math.sin(math.pi * t) + .012 * math.sin(9. * t + i)])
        last = None
        for f in range(f0, f1 + 1):
            ca = cam.at(f); c = at(f); d = (at(f + .5) - at(f - .5)) * [1, -9 / 16]; L = np.linalg.norm(d); an = math.atan2(d[1], d[0]); k_ = 36 / ca['lens'] * z; Q = Quaternion(ca['quat']) @ Quaternion((0, 0, 1), an)
            if last is not None and last.dot(Q) < 0: Q.negate()
            last = Q; o.location = screen(f, c[0], c[1], z); o.rotation_quaternion = Q; o.scale = (k_ * (L * .88 + 2. * w), k_ * w * 3.4 * (1 + .14 * math.sin(f * 2.1 + i)), 1); [o.keyframe_insert(c_, frame=f) for c_ in ('location', 'rotation_quaternion', 'scale')]
        lin(o); o.cycles.use_motion_blur = False; S.show([o], f0, f1)
def build(S):
    if S.needs(700, 748): puff(S, 'CATCH_breath_wait', 718, 720, (-.52, .38, .36), lambda f: max(0., f - 703.) * .026, 703, 748, 1.0, .56, depth=(-.16, .025))      # seen from the front: the cards must hang before the mask, not behind it
    kick(S); flame(S)
    if S.needs(766, 826): frostdust(S); powder(S); smoke(S); ember(S)
    if S.needs(815, 850): puff(S); rush(S); bokeh(S)
