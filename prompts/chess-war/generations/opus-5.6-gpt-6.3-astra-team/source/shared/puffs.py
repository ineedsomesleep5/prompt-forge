"""PUFFS: soft smoke, dust and powder snow from real volumetric puffs (tex\\puff_*.exr: 4 shapes x 16 ages, lit from six sides), relit by YOUR sun. Owner: pawn. Imports nothing from any world.
    import puffs
    puffs.puffs("KN_avalanche", cam, kind="snow", pos=P, v=V, born=B, life=L, s0=S0, s1=S1, sun=(-.6, -.3, .4), sun_energy=5, sun_color=(1, .8, .6), sky=(.10, .16, .30), ground=0.)
- pos (N,3) m, v (N,3) m per frame, born (N) frame, life (N) frames, s0 / s1 (N) size in m at birth / death. The puff brakes in the air (drag) and rises by `rise` m per frame.
- sun = direction TO the sun; sun_energy / sun_color = the values of your sun lamp; sky = colour (radiance) of your sky seen from the ground: without it the shadow side is black.
- kind: "smoke" (dark, thick), "dust" (warm, thin), "snow" (bright powder). Override with albedo=(r,g,b), density=0..1, a0=0..1 (0 = starts as a hard ball, .4 = starts already torn and soft).
- glow=(r,g,b) puts fire into young puffs (keep it <= 1.3: AgX turns strong red into salmon), glow_time = how fast it dies (1 slow, 3 fast).
- stretch > 1 pulls a puff along its flight. ground = height where the card fades out softly (no hard cut). near = puffs closer than this to the lens vanish softly.
- frames / clock: film frames and your own world time per frame (slow motion). Default clock = film frame.
LOOK: many big (s1 5-15 x the thing that throws them), thin (density .3-.5), overlapping. Single small dense ones look like cotton balls. Needs transparent bounces 64 (ask director): with fewer, thick clouds get black hard edges at the back. Cards cast no shadow. Cost: about 0.5-1.5 s for a few hundred in view."""
import bpy, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
KIND = {"smoke": dict(albedo=(.17, .15, .145), density=.90, a0=0.), "dust": dict(albedo=(.80, .56, .34), density=.46, a0=.42), "snow": dict(albedo=(.93, .95, 1.), density=.62, a0=.30)}
class _N:
    def __init__(s, tree): s.t = tree
    def set(s, i, v):
        if isinstance(v, bpy.types.Node): v = next(o for o in v.outputs if o.enabled)
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        else: i.default_value = v
    def n(s, typ, inp=None, out=None, **p):
        d = s.t.nodes.new(typ)
        for k, v in p.items(): setattr(d, k, v)
        for k, v in (inp or {}).items(): s.set(d.inputs[k], v)
        return d if out is None else d.outputs[out]
    def m(s, op, a, b=None):
        d = s.t.nodes.new("ShaderNodeMath"); d.operation = op; s.set(d.inputs[0], a)
        if b is not None: s.set(d.inputs[1], b)
        return d.outputs[0]
    def v(s, op, a, b=None, scale=None):
        d = s.t.nodes.new("ShaderNodeVectorMath"); d.operation = op; s.set(d.inputs[0], a)
        if b is not None: s.set(d.inputs[1], b)
        if scale is not None: s.set(d.inputs["Scale"], scale)
        return d.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH") else d.outputs[0]
    def mix(s, f, a, b, kind="FLOAT"):
        d = s.t.nodes.new("ShaderNodeMix"); d.data_type = kind; i = {"FLOAT": 2, "RGBA": 6}[kind]; s.set(d.inputs[0], f); s.set(d.inputs[i], a); s.set(d.inputs[i+1], b); return d.outputs[{"FLOAT": 0, "RGBA": 2}[kind]]
    def rng(s, x, a, b, c=0., d=1.):
        n = s.t.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
        for i, v in enumerate((x, a, b, c, d)): s.set(n.inputs[i], v)
        return n.outputs[0]
    def xyz(s, x, y, z): return s.n("ShaderNodeCombineXYZ", {0: x, 1: y, 2: z}, 0)
    def sep(s, v): return s.n("ShaderNodeSeparateXYZ", {0: v}).outputs
    def ramp(s, f, stops):
        d = s.t.nodes.new("ShaderNodeValToRGB"); r = d.color_ramp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = (*c, 1)
        s.set(d.inputs[0], f); return d.outputs[0]
    def attr(s, name, vec=False): return s.n("GeometryNodeInputNamedAttribute", {"Name": name}, data_type="FLOAT_VECTOR" if vec else "FLOAT").outputs["Attribute"]
    def store(s, geo, name, val): return s.n("GeometryNodeStoreNamedAttribute", {"Geometry": geo, "Name": name, "Value": val}, 0, data_type="FLOAT", domain="POINT")
def _clock(tree, name, frames, vals):
    d = tree.nodes.new("ShaderNodeValue"); d.name = name; o = d.outputs[0]
    for f, x in ((frames[0], vals[0]), (frames[-1], vals[-1])): o.default_value = float(x); o.keyframe_insert("default_value", frame=float(f))
    act = tree.animation_data.action; fc = None
    for l in act.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for c in bag.fcurves:
                    if '"%s"' % name in c.data_path: fc = c
    fc.keyframe_points.clear(); fc.keyframe_points.add(len(frames)); co = np.empty(2*len(frames), np.float32); co[0::2] = frames; co[1::2] = vals; fc.keyframe_points.foreach_set("co", co); fc.keyframe_points.foreach_set("interpolation", [1]*len(frames)); fc.extrapolation = "LINEAR"; fc.update(); return o
def _img(k):
    im = bpy.data.images.get("puff_%d.exr" % k) or bpy.data.images.load(os.path.join(HERE, "tex", "puff_%d.exr" % k)); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.use_fake_user = False; return im
def material(name, sun, sun_energy=5., sun_color=(1, 1, 1), sky=(.05, .06, .08), albedo=(.8, .8, .8), density=.6, a0=0., glow=None, glow_time=1.5, ground=None, near=2., haze=None):
    """haze: optional function(node_tree, shader_socket) -> shader_socket with your distance fog"""
    m = bpy.data.materials.new(name)
    if hasattr(m, "use_nodes") and not m.use_nodes: m.use_nodes = True
    m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; t = _N(m.node_tree); out = t.n("ShaderNodeOutputMaterial"); at = lambda n: t.n("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name=n).outputs["Fac"]
    uv = t.sep(t.n("ShaderNodeUVMap").outputs[0]); age, seed, roll = t.m("MINIMUM", t.m("MAXIMUM", at("puff_age"), 0.), 1.), at("puff_seed"), at("puff_roll"); var = t.m("FLOOR", t.m("MULTIPLY", seed, 3.9999)); fr = t.m("MULTIPLY", t.mix(t.m("POWER", age, .8), a0, 1.), 14.999); f0 = t.m("FLOOR", fr); w = t.m("SUBTRACT", fr, f0)
    def tex(k):
        r = []
        for d in (0., 1.):
            i = t.m("ADD", t.m("MULTIPLY", var, 16.), t.m("ADD", f0, d)); row = t.m("FLOOR", t.m("DIVIDE", i, 8.)); cl = t.m("SUBTRACT", i, t.m("MULTIPLY", row, 8.)); e = t.n("ShaderNodeTexImage", {"Vector": t.xyz(t.m("DIVIDE", t.m("ADD", cl, uv[0]), 8.), t.m("DIVIDE", t.m("ADD", row, uv[1]), 8.), 0.)}, interpolation="Linear", extension="EXTEND"); e.image = _img(k); r.append(e)
        return t.mix(w, r[0].outputs[0], r[1].outputs[0], "RGBA"), t.mix(w, r[0].outputs[1], r[1].outputs[1])
    A, al = tex(0); B, _ = tex(1); inv = t.m("DIVIDE", 1., t.m("MAXIMUM", al, .04)); A, B = t.v("SCALE", A, scale=inv), t.v("SCALE", B, scale=inv)
    def local(d):                                                   # world direction -> card (x right, y up, z to the lens), turned with the card
        s = np.array(d, float); s = s/np.linalg.norm(s); q = t.sep(t.n("ShaderNodeVectorTransform", {0: tuple(s)}, 0, vector_type="VECTOR", convert_from="WORLD", convert_to="CAMERA")); c, k = t.m("COSINE", roll), t.m("SINE", roll)
        return t.xyz(t.m("ADD", t.m("MULTIPLY", q[0], c), t.m("MULTIPLY", q[1], k)), t.m("SUBTRACT", t.m("MULTIPLY", q[1], c), t.m("MULTIPLY", q[0], k)), t.m("MULTIPLY", q[2], -1.))
    lit = lambda L: t.m("ADD", t.v("DOT_PRODUCT", A, t.v("MAXIMUM", L, (0., 0., 0.))), t.v("DOT_PRODUCT", B, t.v("MAXIMUM", t.v("SCALE", L, scale=-1.), (0., 0., 0.))))
    k = sun_energy/math.pi*1.5; c = t.v("ADD", t.v("SCALE", tuple(a*b*k for a, b in zip(albedo, sun_color)), scale=lit(local(sun))), t.v("SCALE", tuple(a*b*2.6 for a, b in zip(albedo, sky)), scale=t.m("ADD", lit(local((0, 0, 1))), .10)))
    if glow:
        h, _ = tex(2); c = t.v("ADD", c, t.v("MULTIPLY", t.ramp(t.m("MULTIPLY", t.m("MULTIPLY", t.m("MULTIPLY", t.sep(h)[0], inv), 1.5), t.m("POWER", t.m("SUBTRACT", 1., age), glow_time)), [(0, (0, 0, 0)), (.12, (.04, .003, 0)), (.34, (.34, .042, .003)), (.60, (1., .24, .018)), (.82, (2.4, 1.15, .22)), (1, (7., 4.8, 1.8))]), tuple(glow)))
    a = t.m("MULTIPLY", t.m("MULTIPLY", al, t.m("MULTIPLY", t.rng(age, 0., .10), t.m("POWER", t.m("SUBTRACT", 1., age), 1.25))), density); a = t.m("MULTIPLY", a, t.rng(t.n("ShaderNodeCameraData").outputs["View Distance"], near, near*4.))
    if ground is not None: a = t.m("MULTIPLY", a, t.rng(t.m("SUBTRACT", t.sep(t.n("ShaderNodeNewGeometry").outputs["Position"])[2], ground), 0., t.m("MULTIPLY", at("puff_size"), .28)))
    e = t.n("ShaderNodeEmission", {0: c, 1: 1.}); s = haze(m.node_tree, e.outputs[0]) if haze else e.outputs[0]; mx = t.n("ShaderNodeMixShader", {0: a, 1: t.n("ShaderNodeBsdfTransparent"), 2: s}); m.node_tree.links.new(mx.outputs[0], out.inputs[0]); return m
def puffs(name, cam, pos, v, born, life, s0, s1, sun, kind="dust", mat=None, frames=None, clock=None, drag=.16, rise=0., stretch=1., spin=.35, seed=4, **look):
    """-> object. look = arguments of material() (they override the preset of the kind)"""
    sc = bpy.context.scene; n = len(pos); near = look.get("near", 2.); mat = mat or material(name, sun, **{**KIND[kind], **look}); frames = np.arange(sc.frame_start-2, sc.frame_end+3) if frames is None else np.asarray(frames); clock = frames if clock is None else np.asarray(clock); rg = np.random.default_rng(seed)
    a8 = [math.radians(22.5+45*k) for k in range(8)]; o8 = [(.5*math.cos(x), .5*math.sin(x), 0) for x in a8]; me = bpy.data.meshes.new(name+"_card"); me.from_pydata(o8, [], [tuple(range(8))]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", [q for x, y, _ in o8 for q in (x+.5, y+.5)]); me.materials.append(mat); card = bpy.data.objects.new(name+"_card", me)
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(pos, np.float32).ravel()); me.attributes.new("v", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(v, np.float32).ravel())
    for k, x in dict(born=born, life=life, s0=s0, s1=s1, puff_seed=rg.random(n), r0=rg.uniform(-1, 1, n)).items(): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.broadcast_to(np.asarray(x, np.float32), (n,)).copy())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True; g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); t = _N(g); gi, go = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    cmp = lambda op, a, b: t.n("FunctionNodeCompare", {0: a, 1: b}, 0, data_type="FLOAT", operation=op); orr = lambda a, b: t.n("FunctionNodeBooleanMath", {0: a, 1: b}, 0, operation="OR"); drop = lambda q, s: t.n("GeometryNodeDeleteGeometry", {"Geometry": q, "Selection": s}, 0, domain="POINT")
    ag = t.m("SUBTRACT", _clock(g, "clock", frames, clock), t.attr("born")); k = t.m("DIVIDE", ag, t.attr("life")); geo = drop(gi.outputs[0], orr(cmp("LESS_THAN", k, 0.), cmp("GREATER_THAN", k, .93))); size = t.mix(t.m("POWER", t.m("MAXIMUM", k, 0.), .45), t.attr("s0"), t.attr("s1"))
    ci = t.n("GeometryNodeObjectInfo", {"Object": cam}, transform_space="ORIGINAL"); inv = t.n("FunctionNodeInvertRotation", {0: ci.outputs["Rotation"]}, 0); vc = t.sep(t.n("FunctionNodeRotateVector", {"Vector": t.attr("v", True), "Rotation": inv}, 0)); roll = t.m("ADD", t.m("ARCTAN2", vc[1], vc[0]) if stretch != 1. else t.m("MULTIPLY", t.attr("r0"), math.pi), t.m("MULTIPLY", t.m("MULTIPLY", t.attr("r0"), k), spin))
    for nm, x in (("puff_age", k), ("puff_size", size), ("puff_roll", roll)): geo = t.store(geo, nm, x)
    go_ = t.m("DIVIDE", t.m("SUBTRACT", 1., t.m("EXPONENT", t.m("MULTIPLY", ag, -drag))), drag); off = t.v("ADD", t.v("SCALE", t.attr("v", True), scale=go_), t.xyz(0., 0., t.m("MULTIPLY", ag, rise))); geo = t.n("GeometryNodeSetPosition", {"Geometry": geo, "Offset": off}, 0)
    d = t.sep(t.n("FunctionNodeRotateVector", {"Vector": t.v("SUBTRACT", t.n("GeometryNodeInputPosition", out=0), ci.outputs["Location"]), "Rotation": inv}, 0)); dep = t.m("MULTIPLY", d[2], -1.); sz = t.attr("puff_size"); wide = t.m("ADD", t.m("MULTIPLY", t.m("MAXIMUM", dep, 0.), 1.25), sz); geo = drop(geo, orr(orr(cmp("LESS_THAN", dep, near), cmp("GREATER_THAN", t.m("ABSOLUTE", d[0]), wide)), cmp("GREATER_THAN", t.m("ABSOLUTE", d[1]), wide)))
    rot = t.n("FunctionNodeRotateRotation", {0: t.n("FunctionNodeEulerToRotation", {0: t.xyz(0., 0., t.attr("puff_roll"))}, 0), 1: ci.outputs["Rotation"]}, 0, rotation_space="GLOBAL"); i = t.n("GeometryNodeInstanceOnPoints", {"Points": geo, "Instance": t.n("GeometryNodeObjectInfo", {"Object": card}, "Geometry"), "Rotation": rot, "Scale": t.xyz(t.m("MULTIPLY", sz, stretch), t.m("DIVIDE", sz, stretch**.35), sz)}, 0)
    g.links.new(i, go.inputs[0]); o.modifiers.new(name, "NODES").node_group = g; o.visible_shadow = False; o.visible_diffuse = False; return o
if __name__ == "__main__":                                          # test picture: smoke, dust, snow (tests in worlds\pawn\tests)
    import sys; sys.path[:0] = [HERE]; import ramgate; ramgate.enter(heavy=False); import look
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.location = (0, -46, 5.); cam.rotation_euler = (math.radians(94), 0, 0); cam.data.lens = 26; cam.data.clip_end = 5000; S = Vector((-.75, .35, .42)); l = bpy.data.lights.new("s", "SUN"); l.energy = 6.; l.color = (1., .80, .58); o = bpy.data.objects.new("s", l); o.rotation_euler = S.to_track_quat("Z", "Y").to_euler(); s.collection.objects.link(o)
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.10, .15, .26, 1)
    bpy.ops.mesh.primitive_plane_add(size=4000); mm = bpy.data.materials.new("g"); mm.use_nodes = True; next(n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.12, .10, .09, 1); bpy.context.object.data.materials.append(mm); r = np.random.default_rng(1)
    L = dict(sun=tuple(S), sun_energy=6., sun_color=(1., .80, .58), sky=(.10, .15, .26))
    n = 160; b = r.uniform(-60, 46, n); puffs("T_smoke", cam, np.stack([-17+r.normal(0, .7, n), r.normal(0, .7, n), 0*b+.5], -1), np.stack([r.normal(.10, .05, n), r.normal(0, .05, n), r.uniform(.45, .8, n)], -1), b, r.uniform(60, 110, n), r.uniform(1.5, 3, n), r.uniform(7, 13, n), kind="smoke", glow=(1.2, 1.2, 1.2), glow_time=3., rise=.10, drag=.05, **L)
    n = 260; x = r.uniform(-9, 7, n); puffs("T_dust", cam, np.stack([x, r.uniform(-6, 6, n), 0*x+.6], -1), np.stack([r.uniform(-.05, .3, n), r.normal(0, .1, n), r.uniform(.03, .22, n)], -1), r.uniform(5, 45, n), r.uniform(40, 80, n), r.uniform(1.5, 3., n), r.uniform(6, 12, n), kind="dust", stretch=1.5, ground=0., **L)
    n = 420; u = r.random(n); x = 9+17*u; puffs("T_snow", cam, np.stack([x, r.uniform(-5, 8, n), .6+9*u+r.normal(0, .5, n)], -1), np.stack([-r.uniform(.2, .7, n), -r.uniform(0, .2, n), r.uniform(-.05, .25, n)], -1), r.uniform(10, 46, n), r.uniform(40, 70, n), r.uniform(2, 3.5, n), r.uniform(6, 11, n), kind="snow", stretch=1.25, ground=0., **L)
    look.apply(s, "pawn"); look.gpu(s); s.frame_set(50); s.cycles.transparent_max_bounces = 64; q = s.render; q.resolution_x, q.resolution_y, q.resolution_percentage = 1600, 800, 100; s.cycles.samples = 64; q.filepath = os.path.join(os.path.dirname(HERE), "worlds", "pawn", "tests", "puffs.png"); q.image_settings.file_format = "PNG"; import time; T = time.time(); bpy.ops.render.render(write_still=True); print("PUFFS test picture %.1fs" % (time.time()-T))
