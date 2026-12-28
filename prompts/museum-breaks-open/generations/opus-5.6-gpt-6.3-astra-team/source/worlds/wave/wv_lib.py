"""WAVE helpers: scene, meshes, nodes (copied from my kit of the raindrop film, adapted). Owner: WAVE"""
import math, os, sys, numpy as np
import bpy
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = r"D:\Blender Videos\museum"; SH = os.path.join(ROOT, "shared")
for p in (HERE, SH):
    if p not in sys.path: sys.path.insert(0, p)
from wv_num import *
F0, F1, FP0 = 151, 420, 121
# --- scene helpers
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name); p = parent or bpy.context.scene.collection
    if c.name not in p.children: p.children.link(c)
    return c
def link(o, c): c.objects.link(o); return o
def mesh(name, v, f, mats=(), smooth_=True, mi=None, uv=None):
    """v Nx3, f: array Mx3/Mx4 or list of arrays"""
    me = bpy.data.meshes.new(name); fs = f if isinstance(f, (list, tuple)) and len(f) and isinstance(f[0], np.ndarray) and f[0].ndim == 2 else [np.asarray(f)]
    fs = [np.asarray(a, np.int32) for a in fs if len(a)]; v = np.asarray(v, np.float32); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel())
    if not fs:
        for m in mats: me.materials.append(m)
        me.update(); return me
    loops = np.concatenate([a.ravel() for a in fs]); tot = np.concatenate([np.full(len(a), a.shape[1], np.int32) for a in fs]); st = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
    me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops); me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", st)
    me.polygons.foreach_set("use_smooth", np.full(len(tot), smooth_))
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    if uv is not None: u = me.uv_layers.new(name="UVMap"); u.uv.foreach_set("vector", np.asarray(uv, np.float32).ravel())
    me.update(calc_edges=True); return me
def obj(name, data, c, loc=None): o = bpy.data.objects.new(name, data); c.objects.link(o); o.location = loc or (0, 0, 0); return o
def attr(me, name, a, dom="POINT"):
    a = np.asarray(a, np.float32); v = a.ndim == 2; t = me.attributes.new(name, "FLOAT_VECTOR" if v else "FLOAT", dom); t.data.foreach_set("vector" if v else "value", a.ravel())
def grid_faces(nu, nv, wrap=False):
    i, j = np.meshgrid(np.arange(nu if wrap else nu-1), np.arange(nv-1), indexing="ij"); a = i*nv+j; b = ((i+1) % nu)*nv+j; return np.stack([a, b, b+1, a+1], -1).reshape(-1, 4)
def key(o, path, frames, vals, index=-1):
    """linear keys on every given frame"""
    ad = o.animation_data or o.animation_data_create(); act = ad.action or bpy.data.actions.new("WV_"+o.name[:40]); ad.action = act; vals = np.asarray(vals, float); vals = vals[:, None] if vals.ndim == 1 else vals
    for k in range(vals.shape[1]):
        fc = act.fcurve_ensure_for_datablock(o, path, index=k if index < 0 else index); fc.keyframe_points.clear(); fc.keyframe_points.add(len(frames))
        fc.keyframe_points.foreach_set("co", np.stack([np.asarray(frames, float), vals[:, k]], -1).ravel()); fc.keyframe_points.foreach_set("interpolation", np.ones(len(frames), np.int32)); fc.update()
# --- node helper: N(tree) then n("Type", in0, in1, name=value)
class N:
    def __init__(s, t): s.t = t; s.x = 0
    def __call__(s, ty, *a, out=0, **k):
        n = s.t.nodes.new(ty); s.x += 1; n.location = (s.x % 40*180, -(s.x//40)*300)
        for p in list(k):
            if hasattr(n, p) and p not in n.inputs: setattr(n, p, k.pop(p))
        ins = [i for i in n.inputs if i.enabled]
        for i, v in enumerate(a):
            if v is not None: s.put(ins[i], v)
        for p, v in k.items(): s.put(n.inputs[p.replace("_", " ")] if p.replace("_", " ") in n.inputs else n.inputs[p], v)
        n_out = [o for o in n.outputs if o.enabled]; s.last = n; return n_out[out] if n_out and out is not None else n
    def put(s, i, v):
        if v is None: return
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], i)
        else:
            try: i.default_value = v
            except Exception: i.default_value = (*v, 1) if hasattr(v, "__len__") and len(v) == 3 else (v,)*len(i.default_value)
    def m(s, op, a, b=None, c=None, clamp=False): return s("ShaderNodeMath", a, b, c, operation=op, use_clamp=clamp)
    def v(s, op, a, b=None, c=None): return s("ShaderNodeVectorMath", a, b, c, operation=op)
    def sc(s, v, k): return s("ShaderNodeVectorMath", v, k, operation="SCALE")
    def ramp(s, f, *st, interp="LINEAR"):
        n = s("ShaderNodeValToRGB", f, out=None); e = n.color_ramp; e.interpolation = interp
        while len(e.elements) < len(st): e.elements.new(.5)
        for i, (p, c) in enumerate(st): e.elements[i].position = p; e.elements[i].color = (c, c, c, 1) if not hasattr(c, "__len__") else (*c, 1)[:4]
        return n.outputs[0]
    def mr(s, v, a, b, c=0., d=1., it="SMOOTHSTEP"): return s("ShaderNodeMapRange", v, a, b, c, d, interpolation_type=it)
    def mix(s, f, a, b, bt="MIX"):
        n = s.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = bt; s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
def mat(name, disp="BUMP"):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); n = N(m.node_tree); m.displacement_method = disp; m.cycles.emission_sampling = "NONE"; return m, n
def mout(n, surf, disp=None):
    o = n("ShaderNodeOutputMaterial", out=None); n.put(o.inputs[0], surf)
    if disp is not None: n.put(o.inputs[2], disp)
def simple(name, col, rough=.6, **k):
    m, n = mat(name); mout(n, n("ShaderNodeBsdfPrincipled", Base_Color=(*col, 1), Roughness=rough, **k)); return m
def gn(name):
    t = bpy.data.node_groups.new(name, "GeometryNodeTree"); t.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); t.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = N(t); gi = n("NodeGroupInput", out=None); return t, n, gi.outputs[0]
def gnout(n, g): o = n("NodeGroupOutput", out=None); n.t.links.new(g, o.inputs[0])
def nattr(n, name, vec=True): return n("GeometryNodeInputNamedAttribute", data_type="FLOAT_VECTOR" if vec else "FLOAT", Name=name)
def addgn(o, t, name="WV_gn"): m = o.modifiers.new(name, "NODES"); m.node_group = t; return m
def append(path, names=None, kind="objects"):
    with bpy.data.libraries.load(path) as (a, b): setattr(b, kind, [n for n in getattr(a, kind) if names is None or names(n)])
    return [o for o in getattr(b, kind) if o]
def ico(sub):
    import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=sub, radius=1); v = np.array([x.co for x in b.verts]); f = np.array([[l.index for l in q.verts] for q in b.faces]); b.free(); return v, f
def image(path, cs="Non-Color"):
    im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = cs; return im
def tex(n, im, vec, out=0, **k): x = n("ShaderNodeTexImage", out=None, image=im, **k); n.put(x.inputs[0], vec); return x.outputs[out]
def show(o, a, b):
    """visible only in frames a..b"""
    ad = o.animation_data or o.animation_data_create(); act = ad.action or bpy.data.actions.new("WV_vis_"+o.name[:40]); ad.action = act; fr = [(FP0-2, a > FP0-2), (a, False), (b+1, True)]
    for p in ("hide_render", "hide_viewport"):
        fc = act.fcurve_ensure_for_datablock(o, p)
        for f, v in fr: k = fc.keyframe_points.insert(f, float(v)); k.interpolation = "CONSTANT"
# --- playing back positions that numpy worked out: attributes k0, k1, ... on the points, one every `step` frames from f0 on
def store_keys(me, arrs, name="k"):
    for i, a in enumerate(arrs): attr(me, name+str(i), a)
def play_group(f0, step, cnt):
    nm = "WV_play_%g_%g_%d" % (f0, step, cnt); g = bpy.data.node_groups.get(nm)
    if g: return g
    g = bpy.data.node_groups.new(nm, "GeometryNodeTree"); I = g.interface.new_socket; g.is_modifier = True
    I("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); I("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n = N(g); gi = [n("NodeGroupInput", out=None).outputs[0], float(f0), float(step), float(cnt)]; fr = n("GeometryNodeInputSceneTime", out=None).outputs["Frame"]
    t = n("ShaderNodeClamp", n.m("DIVIDE", n.m("SUBTRACT", fr, gi[1]), gi[2]), 0., gi[3]-1.001); i0 = n.m("FLOOR", t); w = n.m("SUBTRACT", t, i0); last = gi[3]-1.
    def at(k):
        i = n("ShaderNodeClamp", n.m("ADD", i0, float(k)), 0., last); s = n("FunctionNodeValueToString", out=None); s.data_type = "INT"; g.links.new(n("FunctionNodeFloatToInt", i, rounding_mode="ROUND"), [q for q in s.inputs if q.enabled][0])
        j = n("GeometryNodeStringJoin", out=None); a = n("FunctionNodeInputString", out=None); a.string = "k"; g.links.new(s.outputs[0], j.inputs["Strings"]); g.links.new(a.outputs[0], j.inputs["Strings"])
        q = n("GeometryNodeInputNamedAttribute", out=None, data_type="FLOAT_VECTOR"); g.links.new(j.outputs[0], q.inputs["Name"]); return q.outputs["Attribute"]
    p = [at(k) for k in (-1, 0, 1, 2)]; w2 = n.m("MULTIPLY", w, w); w3 = n.m("MULTIPLY", w2, w); c = lambda a, b, d, e: n.m("ADD", n.m("ADD", n.m("MULTIPLY", w3, a), n.m("MULTIPLY", w2, b)), n.m("ADD", n.m("MULTIPLY", w, d), e))
    cs = [c(-.5, 1., -.5, 0.), c(1.5, -2.5, 0., 1.), c(-1.5, 2., .5, 0.), c(.5, -.5, 0., 0.)]; r = None
    for a, b in zip(p, cs): q = n.sc(a, b); r = q if r is None else n.v("ADD", r, q)
    sp = n("GeometryNodeSetPosition", out=None); g.links.new(gi[0], sp.inputs["Geometry"]); g.links.new(r, sp.inputs["Position"]); o = n("NodeGroupOutput", out=None); g.links.new(sp.outputs[0], o.inputs[0]); return g
def play(o, f0, step, cnt): m = o.modifiers.new("WV_play", "NODES"); m.node_group = play_group(f0, step, cnt); return m

def keyattr(n, idx, name="k"):
    """reads the point attribute <name><idx>, idx = float socket"""
    s = n("FunctionNodeValueToString", out=None); s.data_type = "INT"; n.t.links.new(n("FunctionNodeFloatToInt", idx, rounding_mode="ROUND"), [q for q in s.inputs if q.enabled][0]); j = n("GeometryNodeStringJoin", out=None); a = n("FunctionNodeInputString", out=None); a.string = name; n.t.links.new(s.outputs[0], j.inputs["Strings"]); n.t.links.new(a.outputs[0], j.inputs["Strings"]); q = n("GeometryNodeInputNamedAttribute", out=None, data_type="FLOAT_VECTOR"); n.t.links.new(j.outputs[0], q.inputs["Name"]); return q.outputs["Attribute"]
DATA = os.path.join(HERE, "data") if os.path.isdir(os.path.join(HERE, "data")) else os.path.join(HERE, "dev", "data"); _dc = {}
def D(name):
    """geometry worked out by wv_geo.py"""
    if name not in _dc: z = np.load(os.path.join(DATA, name+".npz")); _dc[name] = {k: z[k] for k in z.files}
    return _dc[name]
def geom(name, src, mats_, c, a=None, b=None, f0=0, step=1, **more):
    """mesh object from data/<src>.npz; K = moving keys, V = still"""
    d = D(src); K = d.get("K"); V = d["V"] if K is None else K[len(K)//2]; me = mesh(name, V, d["F"], mats_); [attr(me, k, v) for k, v in {**d, **more}.items() if k not in ("K", "V", "F", "when")]; o = obj(name, me, c)
    if "when" in d: f0, step = float(d["when"][0]), float(d["when"][1])
    if K is not None: store_keys(me, K); play(o, f0, step, len(K))
    if a is not None: show(o, a, b)
    return o
