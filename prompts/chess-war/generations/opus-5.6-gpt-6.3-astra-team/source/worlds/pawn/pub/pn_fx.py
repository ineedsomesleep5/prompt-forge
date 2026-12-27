"""lightning, everything that flies up when the stone comes down, the trapdoor into the ice world"""
import bpy, math, sys, numpy as np
import pn_core as C, pn_cam, pn_sky
from pn_nodes import NT, material, geogroup, add_mod, key_path
from pn_wheat import G, lib, points, stalks
from pn_burst import flyers, flight, unit, GR
def bolt(rng, a, b, r, depth=0, out=None, t0=0., jag=.11):
    """branching polyline from a to b -> list of (points, radius, start time, end time)"""
    out = [] if out is None else out; P = np.array([a, b], float); s = np.linalg.norm(P[1]-P[0])*jag
    for _ in range(7 if depth == 0 else 5):
        m = (P[1:]+P[:-1])/2+rng.normal(0, 1, (len(P)-1, 3))*s*np.array([1, 1, .55]); Q = np.empty((len(P)+len(m), 3)); Q[0::2] = P; Q[1::2] = m; P = Q; s *= .52
    out.append((P, r, t0, t0+(1-t0)*1.)); n = len(P)
    if depth < 3:
        for _ in range([8, 4, 2][depth]):
            i = int(rng.uniform(.08, .85)*n); d = np.array(b)-np.array(a); L = np.linalg.norm(d)*rng.uniform(.14, .46)*(1-.5*i/n); k = unit(d)*1.1+rng.normal(0, .50, 3); k[2] = -abs(k[2])*.9; bolt(rng, P[i], P[i]+unit(k)*L, r*.42, depth+1, out, t0+(1-t0)*i/n, jag)
    return out
def bolt_mesh(name, B, mat):
    V, F, A = [], [], []; n = 0
    for P, r, t0, t1 in B:
        k = 4; m = len(P); rad = r*np.linspace(1, .25, m)*(1+.5*np.sin(np.arange(m)*.9+r*7)*np.sin(np.arange(m)*.23)); an = np.arange(k)/k*2*np.pi+.7; ring = np.stack([np.cos(an), np.sin(an), 0*an], -1)
        d = np.gradient(P, axis=0); d = unit(d); s1 = unit(np.cross(d, [[.3, .8, .1]])); s2 = np.cross(d, s1); v = P[:, None]+(np.cos(an)[None, :, None]*s1[:, None]+np.sin(an)[None, :, None]*s2[:, None])*rad[:, None, None]
        V.append(v.reshape(-1, 3)); A.append(np.repeat(np.linspace(t0, min(1., t1), m), k)); F += [(n+i*k+j, n+i*k+(j+1) % k, n+(i+1)*k+(j+1) % k, n+(i+1)*k+j) for i in range(m-1) for j in range(k)]; n += m*k
    V = np.concatenate(V); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.attributes.new("t", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(A).astype(np.float32)); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; return o
def show(o, spans):
    """visible only in [(first, last), ...]"""
    ev = {100: True}
    for a, b in spans: ev[a] = False; ev[b+1] = True
    for f, h in ev.items(): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def lightning():
    rng = np.random.default_rng(12)
    def mat(name, grow, bright):
        m, t, out = material(name); a = t.n("ShaderNodeAttribute", attribute_name="t").outputs["Fac"]; g = t.t.nodes.new("ShaderNodeValue"); g.name = "grow"; key_path(m.node_tree, 'nodes["grow"].outputs[0].default_value', C.FR, grow); b = t.t.nodes.new("ShaderNodeValue"); b.name = "bright"; key_path(m.node_tree, 'nodes["bright"].outputs[0].default_value', C.FR, bright)
        tip = t.rng(t.m("SUBTRACT", g.outputs[0], a), 0., .10, 2.6, 1.); e = t.n("ShaderNodeEmission", {0: (.78, .74, 1., 1), 1: t.m("MULTIPLY", b.outputs[0], tip)}); tr = t.n("ShaderNodeBsdfTransparent"); mx = t.n("ShaderNodeMixShader", {0: t.m("GREATER_THAN", g.outputs[0], a), 1: tr.outputs[0], 2: e.outputs[0]}); t.link(mx.outputs[0], out.inputs[0]); return m
    fl = pn_sky.flash(C.FR); one = np.ones(len(C.FR))
    # 1: far behind the armies, from the cloud at the top edge down to the horizon, between the giant queen and king
    bolt(rng, (900, 7000, 7600), (0, 6000, 3560), 4.6)              # (keeps the other bolts as they are)
    o = bolt_mesh("PN_bolt_king", bolt(np.random.default_rng(105), (-1900, 7900, 13000), (-1050, 7900, 0), 6., jag=.085), mat("PN_bolt_1", one*2, 34*np.clip(fl, .0, 1)+2)); show(o, [(171, 174), (183, 189)])
    o = bolt_mesh("PN_bolt_b", bolt(rng, (9500, 1500, 5200), (9000, 700, 0), 7.), mat("PN_bolt_2", one*2, 34*np.clip(fl, 0, 1)+2)); show(o, [(211, 214), (240, 243)])
    # 3: the slow one. It grows across the whole sky behind the capture while time stands still
    f = C.FR; grow = .10+1.0*np.clip((f-279)/66., 0, 1)**.8; br = np.where(f < 346, 15., 30.)*np.exp(-np.clip(f-349, 0, 99)/2.)
    m = mat("PN_bolt_3", grow, br); o = bolt_mesh("PN_bolt_slow1", bolt(rng, (-900, 7600, 7800), (700, 7000, 300), 5.2, jag=.14), m); show(o, [(279, 356)]); o = bolt_mesh("PN_bolt_slow2", bolt(rng, (-6200, 6200, 6500), (-5200, 4300, 400), 4.6, jag=.14), m); show(o, [(290, 356)])
def flings():
    """clods, straw and petals thrown up by every landing near the lens"""
    rng = np.random.default_rng(3); import bmesh, pn_wheat; W = bpy.data.materials["PN_wheat"]; soil, t, out = material("PN_clod"); P = t.n("ShaderNodeTexCoord").outputs["Object"]; b = t.n("ShaderNodeBsdfPrincipled", {"Base Color": t.mix(t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 6., "Detail": 7., "Roughness": .7}, 0), (.018, .011, .007, 1), (.12, .070, .038, 1), "RGBA"), "Roughness": .92, "Specular IOR Level": .2, "Normal": t.n("ShaderNodeBump", {"Height": t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 22., "Detail": 6., "Roughness": .7}, 0), "Strength": .7, "Distance": .04}).outputs[0]}); t.link(b.outputs[0], out.inputs[0]); L = []
    for i in range(4):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=6, radius=.5)
        from mathutils import noise, Vector
        for v in b.verts: v.co *= 1+.55*noise.noise(v.co*2.2+Vector((i*7, 0, 0)))+.25*noise.noise(v.co*6+Vector((i*7, 3, 0)))+.13*noise.noise(v.co*17+Vector((i*7, 5, 0)))+.07*noise.noise(v.co*41)+.035*noise.noise(v.co*83)
        me = bpy.data.meshes.new("PN_clod_%d" % i); b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(soil); L.append(me)
    for i in range(4):                                              # single stalks, bent, centred
        s = stalks(rng, 1, .01, 0, flat=True, wide=1.6); me = s.mesh("PN_loose_%d" % i, W); co = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co -= (co.min(0)+co.max(0))/2; me.vertices.foreach_set("co", co.ravel()); L.append(me)
    for i in range(3):                                              # poppy petals
        u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7), indexing="ij"); r = np.sqrt(np.clip(1-v*v*.8, 0, 1)); z = .25*u*u+.18*v*v+.07*np.sin(u*5+i)*np.cos(v*4); V = np.stack([u*r*.5, v*.5, z*.5], -1).reshape(-1, 3); me = bpy.data.meshes.new("PN_petal_%d" % i); me.from_pydata(V.tolist(), [], [(a*7+c, a*7+c+1, (a+1)*7+c+1, (a+1)*7+c) for a in range(6) for c in range(6)]); a = me.attributes.new("w", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.tile([2., .8, i/3.], len(V)).astype(np.float32)); me.shade_smooth(); me.materials.append(W); L.append(me)
    c = lib("PN_flings", L); D = {k: [] for k in ("pos", "v", "ax", "om", "born", "rel", "land", "size", "idx", "life")}
    pose = pn_cam.poses()
    def ring(x, y, T, n, power, out_=1., rel0=0.):
        a = rng.uniform(0, 2*np.pi, n); r = C.PR*rng.uniform(.85, 1.12, n); pos = np.stack([x+np.cos(a)*r, y+np.sin(a)*r, .08+0*a], -1); w = rng.random(n); up = power*(.10+.34*w**2.2); h = power*(.10+.30*rng.random(n))*out_; v = np.stack([np.cos(a)*h, np.sin(a)*h, up], -1); kind = rng.random(n); idx = np.where(kind < .42, rng.integers(0, 4, n), np.where(kind < .965, rng.integers(4, 8, n), rng.integers(8, 11, n)))
        size = np.where(idx < 4, .05+.30*rng.random(n)**4, np.where(idx < 8, rng.uniform(.6, 1.0, n), rng.uniform(.07, .10, n))); put(pos, v, T, size, idx, rel0)
    def put(pos, v, T, size, idx, rel=0.):
        n = len(pos); T = np.broadcast_to(T, (n,)).astype(float)
        for k, x in dict(pos=pos, v=v, ax=unit(rng.normal(0, 1, (n, 3))), om=rng.uniform(.05, .5, n), born=T, rel=np.zeros(n)+rel, land=flight(pos, v, .03), size=size, idx=idx, life=np.full(n, 90.)).items(): D[k].append(np.asarray(x, float))
    for k, L_ in enumerate(C.LAND):                                 # the five slams: the pawns within sight
        f = float(C.film(L_)); cx, cy = pose(f+4)[0][:2]; e = C.GAP0-10*k
        for r in range(3):
            for i in range(int(cx//10)-(3 if k < 2 else 1), int(cx//10)+13):
                for s_ in (-1, 1):
                    y = s_*(e-5+10*r); x = i*10+5.; d = math.hypot(x-cx, y-cy); n = int(np.clip(5200/(d+8), 14, 260)/(1+r*1.5)); ring(x, y, L_, n, 1.15)
    for n_ in C.FILES:                                              # the takers come down
        T = float(C.strike(n_))
        if n_ != 0 and T < C.tau(418): ring(n_*10+5., 5., T+9., 90 if abs(n_) < 30 else 30, 1.2)
    n = 5200; r = 4+110*rng.random(n)**.7; a = rng.uniform(0, 2*np.pi, n); k = rng.random(n); w = rng.random(n)             # the shock ring throws straw and earth
    put(np.stack([5+np.cos(a)*r, 5+np.sin(a)*r, .08+0*a], -1), np.stack([np.cos(a)*(.12+.3*w), np.sin(a)*(.12+.3*w), .10+.30*w**1.5], -1), C.T0+13+r/6., np.where(k < .35, .05+.25*w**4, np.where(k < .93, rng.uniform(.6, 1., n), .085)), np.where(k < .35, rng.integers(0, 4, n), np.where(k < .93, rng.integers(4, 8, n), rng.integers(8, 11, n))))
    n = 1300; T0 = C.T0-4; g = np.stack([rng.uniform(-12, 22, n), rng.uniform(-11, 9, n), rng.uniform(1., 11., n)], -1); kind = rng.random(n); idx = np.where(kind < .45, rng.integers(4, 8, n), np.where(kind < .52, rng.integers(8, 11, n), rng.integers(0, 4, n)))   # hanging in the air around the capture
    put(g, np.stack([rng.normal(0, .05, n), rng.normal(0, .05, n), rng.uniform(.02, .12, n)], -1), T0, np.where(idx < 4, .015+.05*rng.random(n)**2, np.where(idx < 8, rng.uniform(.45, .9, n), rng.uniform(.06, .10, n))), idx)
    d = {k: np.concatenate(x) for k, x in D.items()}; q = (np.abs(d["pos"][:, 0]-pn_cam.GATE_C[0]) < 9) & (np.abs(d["pos"][:, 1]-pn_cam.GATE_C[1]) < 9) & (d["born"] > C.T0); d = {k: x[~q] for k, x in d.items()}; hz = (d["idx"] < 4) & (d["born"] > 245) & (d["born"] < C.T0+6) & (np.abs(d["pos"][:, 0]) < 34) & (np.abs(d["pos"][:, 1]) < 24); d["size"] = np.where(hz, np.minimum(d["size"], .02+.10*d["size"]/.35), d["size"]); print("FLINGS", len(d["born"])); flyers("PN_flings", c, d, fade=1-C.ss(389, 397, C.FR), near=.7)
def trapdoor(cam):
    """the light square (-8, -1) breaks along its edge and swings down on the near side; behind it only the next world"""
    import gate
    X, (cx, cy, _), S = 421, pn_cam.GATE_C, pn_cam.GATE_S; h = S/2; root = bpy.data.objects.new("PN_gate", None); bpy.context.scene.collection.objects.link(root); root.location = (cx, cy, 0)
    dep = 14.; V = [(-h, -h, -.45), (h, -h, -.45), (h, h, -.45), (-h, h, -.45), (-h, -h, -dep), (h, -h, -dep), (h, h, -dep), (-h, h, -dep)]; me = bpy.data.meshes.new("PN_shaft"); me.from_pydata(V, [], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(gate.plate_material(X, 2.2)); box = bpy.data.objects.new("PN_shaft", me); box["gate_X"] = X; bpy.context.scene.collection.objects.link(box); box.parent = root; box.visible_shadow = False; show(box, [(391, 430)])
    import army; w = .55; rim = bpy.data.objects.new("PN_rim", gate._rim_mesh("PN_rim", S, w, .9)); bpy.context.scene.collection.objects.link(rim); rim.parent = root; from_ = __import__("pn_army"); rim.data.materials.append(from_.scaled(army.marble(1))); md = rim.modifiers.new("b", "BEVEL"); md.width = .05; md.segments = 2; show(rim, [(384, 430)]); rim.location = (0, 0, -.35)
    key_path(rim, "location", C.FR, -.75+.62*C.ss(384, 390, C.FR), 2)
    # the lid: a thick slab of field
    hinge = bpy.data.objects.new("PN_hinge", None); bpy.context.scene.collection.objects.link(hinge); hinge.parent = root; hinge.location = (h, 0, 0); f = C.FR; a = np.clip((f-390)/11., 0, 1); ang = -math.radians(96)*a**2.1; ang += math.radians(9)*np.where(f > 401, np.exp(-(f-401)/5.)*np.sin((f-401)*.9), 0); sh = np.where((f > 384) & (f < 391), .012*np.sin(f*2.7), 0); hinge.rotation_mode = "XYZ"; key_path(hinge, "rotation_euler", f, ang+sh, 1)
    b = h-.03; me = bpy.data.meshes.new("PN_lid"); me.from_pydata([(-2*b, -b, .03), (0, -b, .03), (0, b, .03), (-2*b, b, .03), (-2*b, -b, -.8), (0, -b, -.8), (0, b, -.8), (-2*b, b, -.8)], [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); me.materials.append(bpy.data.materials["PN_ground"]); lid = bpy.data.objects.new("PN_lid", me); bpy.context.scene.collection.objects.link(lid); lid.parent = hinge; show(lid, [(384, 412)])
def build(cam, haze): lightning(); flings(); trapdoor(cam)
