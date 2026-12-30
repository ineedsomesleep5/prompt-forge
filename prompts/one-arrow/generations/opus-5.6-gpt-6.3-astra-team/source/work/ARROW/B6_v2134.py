"""B6 THE OTHER ARROW. Owner ARROW. Both points meet at x = 64 (f602); the foe's shaft is split along the grain by our head and opens round the lens.
Everything runs on p = how deep our point is inside the foe's shaft (metres, 0 at f602) = the arrow clock."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import bpy, arrow as A, path
from mathutils import Vector, Matrix, Quaternion
RANGE = (545, 690); F0 = path.EV["points_meet"]
def p_of(f): return (1 + A.FOE_K) * (path.tip(f)[0] - 64.)
def _ss(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def head_pose(f):
    """foe's point: (loc relative to the foe origin, quaternion); local frame of core/arrow.py turned to face -X"""
    p = p_of(f); ro = A.roll(F0); e = Vector((0, -math.sin(ro), math.cos(ro))); e = e if e.y < 0 else -e; s = Vector((1, 0, 0)); ax = e.cross(s).normalized(); base = Quaternion((0, 0, 1), math.pi); piv = Vector((.092, 0, 0))
    if p <= 0: return Vector((0, 0, 0)), Quaternion((1, 0, 0), -1.7 * A.foe_dx(f)) @ base @ Quaternion((1, 0, 0), .5)
    base = base @ Quaternion((1, 0, 0), .5); P1 = .086; th = lambda q: math.asin(min(.50, .0046 * _ss(0, .005, q) / max(.0945 - q, 1e-4))); q = min(p, P1); a = th(q); t = max(0., p - P1) / 107.; dec = (1 - math.exp(-45 * t)) / 45
    mid = Vector((.055, 0, 0)); r0 = Quaternion(-ax, a); c0 = piv + e * (.0035 * _ss(.04, P1, p)) + r0 @ (mid - piv)          # first it levers round its socket, then flies off turning round its own middle
    rot = Quaternion(Vector((.25, .1, .1)).normalized(), 170. * dec) @ Quaternion(-ax, a + 330. * dec); return c0 + e * (17. * dec) + s * (7. * dec) + Vector((0, 0, 5. * dec)) - rot @ mid, rot @ base
def build(S):
    c = S.append("publish/ARROW_SPLIT.blend", "ARROW_SPLIT"); h = S.append("publish/ARROW_SPLIT.blend", "ARROW_FOE_POINT")
    if not c or not h: return
    ps = list(c["ps"]); n = len(ps); F = [x / 2 for x in range(2 * (RANGE[0] - 3), 2 * (RANGE[1] + 3) + 1)]; S.scene.cycles.transparent_max_bounces = max(S.scene.cycles.transparent_max_bounces, 24)
    def fac(f):
        p = max(0., min(ps[-2], p_of(f))); i = max(0, min(n - 2, next((k for k in range(n - 1) if ps[k + 1] >= p), n - 2))); return (i + (p - ps[i]) / (ps[i + 1] - ps[i])) / (n - 1)
    e = bpy.data.objects.new("ARROW_SPLIT_ROOT", None); S.scene.collection.objects.link(e); T = [A.foe_tip(f) for f in F]; fc = [fac(f) for f in F]; vis = lambda o, a, b: S.show([o], a, b)
    for i in range(3): A._keys(e, "location", F, [t[i] for t in T], i)
    A._keys(e, "rotation_euler", F, [-1.7 * max(0., A.foe_dx(f)) for f in F], 0)
    for o in list(c.all_objects):
        o.parent = e; md = o.modifiers["CACHE"]; md.filepath = os.path.join(A.path.__file__ and os.path.dirname(os.path.dirname(os.path.abspath(A.__file__))), "publish", "arrow", o.name.split("ARROW_SPLIT_")[1].split(".")[0] + ".pc2")
        A._keys(o, 'modifiers["CACHE"].eval_factor', F, fc); vis(o, *( (F0, 640) if "SPARKS" in o.name else RANGE))
        if "SPARKS" in o.name: A._keys(o, '["glow"]', [F0 - 1, F0, F0 + 1.5, F0 + 8, F0 + 26, 640], [0, 0, 1.6, 1., .25, 0]); o.visible_shadow = False
    for o in list(h.all_objects):
        o["nolod"] = 1
        o.rotation_mode = 'QUATERNION'; P = [head_pose(f) for f in F]; q0 = None; Q = []
        for _, q in P: q = q if q0 is None or q.dot(q0) >= 0 else -q; q0 = q; Q.append(q)
        for i in range(3): A._keys(o, "location", F, [t[i] + p[0][i] for t, p in zip(T, P)], i)
        for i in range(4): A._keys(o, "rotation_quaternion", F, [q[i] for q in Q], i)
        vis(o, *RANGE)
    l = bpy.data.lights.new("ARROW_FLASH", 'POINT'); l.shadow_soft_size = .0025; l.color = (1, .74, .46); lo = bpy.data.objects.new("ARROW_FLASH", l); lo['look_keep'] = 1; S.scene.collection.objects.link(lo); lo.location = (64., -.004, A.foe_tip(F0)[2] + .004)
    A._keys(l, "energy", [F0 - 1, F0 - .1, F0 + .8, F0 + 2.5, F0 + 6, F0 + 14], [0, 0, .9, .35, .08, 0.]); S.show([lo], F0 - 1, F0 + 15)
    # the glint that gives it away: a facet of the foe's point catches the bright horizon for a moment
    m = bpy.data.materials.new("ARROW_GLINT"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); ou = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], ou.inputs[0]); em.inputs[0].default_value = (1., .80, .54, 1)
    A._keys(nt, f'nodes["{em.name}"].inputs[1].default_value', [545, 549, 552, 555, 558, 562, 565, 569, 573, 577, 586], [0, 0, 24, 60, 22, 70, 24, 14, 60, 14, 0])
    # a small hot facet; the four rays are hair-thin and die toward their tips (st = share of the light), never a drawn star
    r = .55; V = [(0, 0, r), (0, 0, -r), (r, 0, 0), (0, r, 0), (-r, 0, 0), (0, -r, 0)]; FC = [(0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 2), (1, 3, 2), (1, 4, 3), (1, 5, 4), (1, 2, 5)]; SH = [1.] * 6
    for (dy, dz), l_, w_ in (((.08, 1.), 2.6, .055), ((-.08, -1.), 2.0, .055), ((1., -.06), 4.2, .05), ((-1., .06), 3.4, .05)):
        o_ = len(V); V += [(-.5, 0, 0), (-.5, -dz * w_, dy * w_), (-.5, dz * w_, -dy * w_), (-.5, dy * l_ * .35, dz * l_ * .35), (-.5, dy * l_, dz * l_)]; SH += [.24, .16, .16, .030, 0.]; FC += [(o_, o_ + 1, o_ + 3), (o_, o_ + 3, o_ + 2), (o_ + 1, o_ + 4, o_ + 3), (o_ + 3, o_ + 4, o_ + 2)]
    me = bpy.data.meshes.new("ARROW_GLINT"); me.from_pydata(V, [], FC); me.materials.append(m); me.attributes.new("st", 'FLOAT', 'POINT').data.foreach_set("value", SH)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'st'; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(at.outputs['Fac'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
    g = bpy.data.objects.new("ARROW_GLINT", me); g['nolod'] = 1; g['look_keep'] = 1; S.scene.collection.objects.link(g); g.rotation_mode = 'QUATERNION'; g.visible_shadow = False; S.show([g], 549, 586); q = [549, 552, 555, 558, 562, 565, 569, 573, 577, 586]; sz = [.0003, .0012, .0024, .0011, .0022, .0010, .0007, .0017, .0006, .0002]
    for i in range(3): A._keys(g, 'scale', q, sz, i)
    # the point itself is metres away and far out of focus (a glint there would swell to a fat aperture disc): this one sits on the line lens -> point, in the plane of focus, so it stays a pinprick
    GL = []; GQ = []; gF = [x / 2 for x in range(2 * 547, 2 * 588 + 1)]
    for f in gF:
        k = S.cam_at(f); L = Vector(k.loc); fw = Vector(k.fwd); d = Vector(A.foe_tip(f)) + Vector((.030, -.0032, .0026)) - L; GL.append(L + d * (k.focus / max(.05, d.dot(fw)))); u = Vector(k.up); GQ.append(Matrix((fw, -Vector(k.right), u)).transposed().to_quaternion())
    for i in range(1, len(GQ)):
        if GQ[i].dot(GQ[i - 1]) < 0: GQ[i] = -GQ[i]
    for i in range(3): A._keys(g, "location", gF, [x[i] for x in GL], i)
    for i in range(4): A._keys(g, "rotation_quaternion", gF, [x[i] for x in GQ], i)
    # one soft light flies along with the foe so that his white feathers and the shaft stand out of the snow until the points meet
    l = bpy.data.lights.new("ARROW_FOE_LIGHT", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .9, .15; l.color = (1., .93, .84); lo = bpy.data.objects.new("ARROW_FOE_LIGHT", l); lo['look_keep'] = 1; S.scene.collection.objects.link(lo)
    for i, d in enumerate((.62, -.34, .40)): A._keys(lo, "location", F, [t[i] + d for t in T], i)
    lo.rotation_euler = Vector((0, .34, -.40)).to_track_quat('-Z', 'X').to_euler(); A._keys(l, "energy", [545, 549, 560, 590, 600, 606], [0., 2.4, 4.5, 4., 2., 0.]); S.show([lo], 546, 606)
    # soft light from behind the lens, seen by the split bamboo only (light linking): the pale fresh wood opens bright against the blue snow
    l = bpy.data.lights.new("ARROW_FLOWER_LIGHT", 'AREA'); l.shape = 'DISK'; l.size = .5; l.color = (.93, .96, 1.); lo = bpy.data.objects.new("ARROW_FLOWER_LIGHT", l); lo['look_keep'] = 1; S.scene.collection.objects.link(lo); lo.rotation_mode = 'QUATERNION'
    rc = bpy.data.collections.new("ARROW_FLOWER_LIT"); [rc.objects.link(o) for o in c.all_objects if "SPARKS" not in o.name]; lo.light_linking.receiver_collection = rc; q0 = None; Q = []; X = []
    for f in F:
        k = S.cam_at(f); fw, up, ri = Vector(k.fwd), Vector(k.up), Vector(k.right); X.append(Vector(k.loc) - fw * .25 + up * .38 - ri * .22); q = (Vector(k.loc) + fw * .45 - X[-1]).to_track_quat('-Z', 'Y'); q = q if q0 is None or q.dot(q0) >= 0 else -q; q0 = q; Q.append(q)
    for i in range(3): A._keys(lo, "location", F, [x[i] for x in X], i)
    for i in range(4): A._keys(lo, "rotation_quaternion", F, [q[i] for q in Q], i)
    A._keys(l, "energy", [F0 - 1, F0 + 3, F0 + 24, 668, 690], [0., 2.8, 3.4, 3.4, 0.]); S.show([lo], F0 - 1, 690)
    # edge light for the key moment: a long strip light above and behind the clash, only on both heads and the bamboo
    l = bpy.data.lights.new("ARROW_CLASH_RIM", 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = .9, .10; l.color = (.86, .93, 1.); lo = bpy.data.objects.new("ARROW_CLASH_RIM", l); lo['look_keep'] = 1; S.scene.collection.objects.link(lo); lo.rotation_mode = 'QUATERNION'
    rr = bpy.data.collections.new("ARROW_CLASH_LIT"); [rr.objects.link(o) for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith("ARROW_A_") or (o.name in rc.objects) or o.name in h.all_objects)]; lo.light_linking.receiver_collection = rr; X = []; Q = []; q0 = None
    for f in F:
        k = S.cam_at(f); t = Vector(path.tip(f)); fw, up = Vector(k.fwd), Vector(k.up); X.append(t + Vector((.12, 0, 0)) + fw * .42 + up * .46); d = t + Vector((.12, 0, 0)) - X[-1]; z = -d.normalized(); x = (Vector((1, 0, 0)) - z * z.x).normalized(); q = Matrix((x, z.cross(x), z)).transposed().to_quaternion(); q = q if q0 is None or q.dot(q0) >= 0 else -q; q0 = q; Q.append(q)
    for i in range(3): A._keys(lo, "location", F, [x[i] for x in X], i)
    for i in range(4): A._keys(lo, "rotation_quaternion", F, [q[i] for q in Q], i)
    A._keys(l, "energy", [588, 598, 606, 616, 628, 650], [0., 3., 5., 4., 1.2, 0.]); S.show([lo], 588, 660)
