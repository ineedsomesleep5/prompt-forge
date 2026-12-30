"""B1 THE DRAW (ARCHER): B at full draw behind the arrowhead. B and his bow live here for B1 + B2 (f1-170)."""
import bpy, math, os, sys
from mathutils import Vector, Matrix
RANGE = (1, 190)
def lamp(S, name, loc, target, size, power, color, size_y=None):
    o = S.area("ARCHER_" + name, loc, target, size, power, color, size_y); o["look_keep"] = 1; return o
def key(sock, S, fn, a, b):
    """linear keys on a node socket, one per frame"""
    for f in range(a, b + 1): sock.default_value = fn(f); sock.keyframe_insert('default_value', frame=f)
    ad = sock.id_data.animation_data
    for la in ad.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for q in fc.keyframe_points: q.interpolation = 'LINEAR'
def steam(S, p, d, wind, at, n=9, size=1.0, strength=1., name="ARCHER_breath", f0=-12, f1=78, lead=.12, rate=1., rise=20, out=46):
    """one long breath out between the teeth: soft slices that face the lens; density is a pure function of place and world time since f0.
    p = lips, d = jet, wind = m/s, at = camera position the slices look at"""
    import armour_kit as K, path; d = Vector(d).normalized(); up = Vector((0, 0, 1)); sx = d.cross(up).normalized(); sz = sx.cross(d); inv = Matrix((d, sx, sz)); w = inv @ Vector(wind)
    m = bpy.data.materials.new(name); k = K.NT(m); a = k.n('ShaderNodeAttribute'); a.attribute_name = 'bco'; T0 = path.tw(max(1, f0)) - lead      # the breath is already on its way in frame 1
    tv = k.n('ShaderNodeValue'); key(tv.outputs[0], S, lambda f: max(0., path.tw(f) - T0) * rate, max(0, f0 - 1), f1 + 2); T = tv.outputs[0]
    pv = k.n('ShaderNodeValue'); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., (x - a) / (b - a)))); key(pv.outputs[0], S, lambda f: strength * ss(f0, f0 + rise, f) * (1 - ss(out, f1, f)), max(0, f0 - 1), f1 + 2)
    s = k.n('ShaderNodeSeparateXYZ'); k.set(s.inputs[0], a.outputs['Vector']); x, y, z = s.outputs; xp = k.m('MAXIMUM', x, 0.)
    age = k.m('ADD', k.m('MULTIPLY', xp, .55), k.m('MULTIPLY', k.m('MULTIPLY', xp, xp), 2.4))      # seconds since the air at x left the lips (slowing jet)
    y2 = k.m('SUBTRACT', y, k.m('MULTIPLY', age, w.y * .42)); z2 = k.m('SUBTRACT', z, k.m('ADD', k.m('MULTIPLY', age, .22), 0.))      # wind takes it, warmth lifts it
    adv = k.n('ShaderNodeCombineXYZ'); k.set(adv.inputs[0], k.m('SUBTRACT', x, k.m('MULTIPLY', T, .42))); k.set(adv.inputs[1], k.m('SUBTRACT', y2, k.m('MULTIPLY', T, .05))); k.set(adv.inputs[2], k.m('SUBTRACT', z2, k.m('MULTIPLY', T, .06)))
    wn = k.n('ShaderNodeTexNoise'); k.set(wn.inputs['Vector'], adv.outputs[0]); wn.inputs['Scale'].default_value = 9; wn.inputs['Detail'].default_value = 3
    off = k.vm('SCALE', k.vm('SUBTRACT', wn.outputs[1], (.5, .5, .5))); off.node.inputs['Scale'].default_value = .085; Q = k.vm('ADD', adv.outputs[0], off); n1 = k.noise(Q, 22, 6, .6); n2 = k.noise(Q, 7.5, 2, .5)
    # two jets: left and right of the clenched teeth, melting into one
    def jet(o): r = k.m('SQRT', k.m('ADD', k.m('POWER', k.m('SUBTRACT', y2, o), 2.), k.m('MULTIPLY', k.m('MULTIPLY', z2, z2), 1.5))); R = k.m('ADD', .015, k.m('MULTIPLY', xp, .36)); return k.ss(k.m('ADD', k.m('DIVIDE', r, R), k.m('MULTIPLY', k.m('SUBTRACT', n2, .5), 1.5)), 1.15, .15)
    body = k.m('MAXIMUM', jet(.020), jet(-.018)); front = k.ss(k.m('SUBTRACT', x, k.m('ADD', k.m('MULTIPLY', k.m('SUBTRACT', 1., k.m('EXPONENT', k.m('MULTIPLY', T, -4.5))), .40), k.m('MULTIPLY', k.m('SUBTRACT', n2, .5), .12))), .02, -.07)
    dil = k.m('POWER', k.m('DIVIDE', .06, k.m('ADD', .06, xp)), .8); wisp = k.m('POWER', k.ss(n1, .30, .70), 1.3); den = k.m('MULTIPLY', k.m('MULTIPLY', body, front), k.m('MULTIPLY', k.m('MULTIPLY', wisp, dil), k.ss(x, -.006, .012)))
    al = k.m('MULTIPLY', k.m('MULTIPLY', den, pv.outputs[0]), 34. / n, clamp=True); em = k.n('ShaderNodeEmission'); lit = k.ss(z2, -.08, .12); k.set(em.inputs[0], k.mix(lit, (1., .60, .34), (.92, .80, .72))); k.set(em.inputs[1], k.m('ADD', .30, k.m('MULTIPLY', lit, .55)))
    tr = k.n('ShaderNodeBsdfTransparent'); mx = k.n('ShaderNodeMixShader'); o = k.n('ShaderNodeOutputMaterial'); k.set(mx.inputs[0], k.m('MINIMUM', al, .42))      # below .5: the depth pass must look through the breath, or the haze of the grade cuts holes in it
    k.t.links.new(tr.outputs[0], mx.inputs[1]); k.t.links.new(em.outputs[0], mx.inputs[2]); k.t.links.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    mid = p + d * .30 + Vector(wind) * .035; v = (mid - Vector(at)).normalized(); a1 = v.cross(up).normalized(); a2 = a1.cross(v); V, F, B = [], [], []
    for i in range(n):
        o_ = mid + v * ((n - 1) / 2 - i) / (n - 1) * .24
        for u, h in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = o_ + a1 * u * size / 2 + a2 * h * size / 2; V.append(q); B.append(inv @ (q - p))
        F.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); at_ = me.attributes.new('bco', 'FLOAT_VECTOR', 'POINT')
    for i, b in enumerate(B): at_.data[i].vector = b
    me.materials.append(m); ob = bpy.data.objects.new(name, me); S.scene.collection.objects.link(ob)
    for q in ('visible_diffuse', 'visible_shadow', 'visible_glossy', 'visible_transmission'): setattr(ob, q, False)
    S.show([ob], f0, f1 + 1); return ob
def build(S):
    c = S.append("publish/SAM_B_DRAW.blend", "SAM_B_DRAW"); b = S.append("publish/BOW.blend", "BOW")
    ky = lamp(S, "KEY", (5.2, -2.6, 1.3), (.1, .1, 1.6), 1.3, 260, (1, .50, .20)); S.key(ky.data, "energy", {124: 260., 150: 65.})        # the burning field he looks at, near enough to shape the mask
    lamp(S, "RIM", (-2.0, 1.7, 2.3), (.0, .1, 1.6), .35, 60, (1, .46, .17))        # torch of his own camp behind him
    lamp(S, "BACK", (.9, 2.9, 2.35), (.35, .0, 1.5), .5, 95, (1, .52, .22))        # second torch beyond the bow: lights the crystals through
    g = lamp(S, "EYES", (3.3, -1.25, 1.50), (.1, .1, 1.62), .11, 12, (1, .62, .32)); mc = bpy.data.collections.new("ARCHER_maskonly")      # a small hard fire far down the field, for the mask alone: glints in the eyes and on the gold teeth
    for o in c.all_objects:
        if o.get("part") == "MASK": mc.objects.link(o)
    g.light_linking.receiver_collection = mc
    mk = lamp(S, "MASKKEY", (3.5, 2.75, 2.75), (.1, .1, 1.60), .38, 300, (1, .52, .22)); S.key(mk.data, "energy", {1: 300., 62: 300., 95: 430.}); mk.light_linking.receiver_collection = mc; mk.light_linking.blocker_collection = hb = bpy.data.collections.new("ARCHER_headonly")      # for the mask: a smaller fire from his left and a little above. Cuts the forms, puts the eyes in the shadow of the brow
    for o in c.all_objects:
        if o.get("part") in ("MASK", "KABUTO"): hb.objects.link(o)
    nm = bpy.data.collections.new("ARCHER_notmask"); [nm.objects.link(o) for o in mc.objects]; ky.light_linking.receiver_collection = nm      # KEY keeps lighting everything else
    for q in nm.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    w = lamp(S, "GLINT", (3.97, 1.50, .74), (.1, .1, 1.58), .6, 400, (1, .72, .46)); wc = bpy.data.collections.new("ARCHER_eyesonly"); S.key(w.data, "energy", {1: 1700., 45: 1250., 66: 420.}); w.visible_diffuse = False; w.visible_transmission = False      # the same fire seen in the wet of the eyes: mirror light only
    for o in c.all_objects:
        if o.get("part") == "MASK" and "_eye" in o.name: wc.objects.link(o)
    w2 = lamp(S, "GLINT_COLD", (.10, 3.10, .72), (.1, .1, 1.58), .45, 108, (.78, .88, 1.)); S.key(w2.data, "energy", {1: 108., 45: 84., 66: 72.}); w2.visible_diffuse = False; w2.visible_transmission = False; w2.light_linking.receiver_collection = wc; w2.light_linking.blocker_collection = wc      # and the snow light beside him
    w.light_linking.receiver_collection = wc; w.light_linking.blocker_collection = wc      # direction found by search: the brow lets the balls mirror only what lies below eye level, this spot is seen in every frame f1-108
    rig = next(o for o in c.all_objects if o.type == 'ARMATURE' and 'who' in o); S.scene.frame_set(30); bpy.context.view_layer.update(); pb = rig.pose.bones['head']; H = rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()
    import cam; steam(S, H @ Vector((0, -.176, 1.562)), H.to_3x3() @ Vector((.02, -1, -.10)), (-.35, 1.5, 0), cam.at(30)["loc"])
    steam(S, H @ Vector((0, -.176, 1.562)), H.to_3x3() @ Vector((.02, -1, -.16)), (-.35, 1.5, 0), cam.at(107)["loc"], strength=.9, name="ARCHER_breath2", f0=99, f1=132, lead=0., rate=9., rise=7, out=116)      # held through the draw, let go with the shot
    S.show([o for o in b.all_objects if "hoar_string" in o.name], 1, 98)      # thrown off at the release: B2 has it in the air from f98
    S.made["B"] = list(c.all_objects); S.made["BOW"] = list(b.all_objects)
