"""STARRY: small bpy helpers on top of shared/gate.py's node language"""
import bpy, math, os, sys, numpy as np
R = r"D:\Blender Videos\museum\worlds\starry"; T = R+r"\tex"; W = R+r"\work"
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), r"D:\Blender Videos\museum\shared"]
import gate; from gate import E, put, node, out, xyz, vec, vm, keyed, fcurves
def put(nt, v, sock):
    """gate.put that also takes rgb for rgba sockets and xyz for vectors"""
    if isinstance(v, E): nt.links.new(v.s, sock)
    elif isinstance(v, bpy.types.NodeSocket): nt.links.new(v, sock)
    elif isinstance(v, bpy.types.Node): nt.links.new(v.outputs[0], sock)
    else:
        if hasattr(v, "__len__") and sock.type == "RGBA" and len(v) == 3: v = (*v, 1.)
        if hasattr(v, "__len__") and not isinstance(v, str): v = tuple(float(q) for q in v)
        sock.default_value = v
gate.put = put                                                              # only in this process
PH = r"D:\Blender Videos\eldermere\downloads\polyhaven"
def col(): return bpy.context.scene.collection
def link(o, c=None): (c or col()).objects.link(o); return o
def mesh(name, v, f, mats=(), mi=None, uv=None, attrs=None, smooth=False):
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32)
    if isinstance(f, np.ndarray):
        n, k = f.shape; me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(n*k); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n*k, k, dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata(v.tolist(), [], f)
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    if uv is not None: me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.asarray(uv, np.float32).ravel())
    for k, (dom, a) in (attrs or {}).items():
        a = np.asarray(a, np.float32); t = "FLOAT" if a.ndim == 1 else "FLOAT_VECTOR"; me.attributes.new(k, t, dom).data.foreach_set("value" if a.ndim == 1 else "vector", a.ravel())
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update(); return me
def obj(name, data, c=None): return link(bpy.data.objects.new(name, data), c)
def points(name, P, attrs): return obj(name, mesh(name, P, [], attrs={k: ("POINT", v) for k, v in attrs.items()}))
def curves(name, P, attrs=None, cattrs=None, mat=None):
    """P (n, k, 3) -> hair curves object data"""
    n, k = P.shape[:2]; c = bpy.data.hair_curves.new(name); c.add_curves([k]*n); c.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel())
    cattrs = dict(cattrs or {}); attrs = dict(attrs or {})
    if "heat" in cattrs: attrs["ht"] = np.repeat(np.asarray(cattrs.pop("heat"), float), k).reshape(n, k)          # "heat" is a reserved name in Cycles (volumes) and reads 0 on strands: it is stored as "ht"
    for dom, D in (("POINT", attrs), ("CURVE", cattrs)):
        for q, a in D.items():
            a = np.asarray(a, np.float32); vec_ = a.ndim == (3 if dom == "POINT" else 2) and a.shape[-1] == 3; h = c.attributes.get(q) or c.attributes.new(q, "FLOAT_VECTOR" if vec_ else "FLOAT", dom); h.data.foreach_set("vector" if vec_ else "value", a.ravel())
    if mat: c.materials.append(mat)
    return c
def mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None: m.use_nodes = True
    m.node_tree.nodes.clear(); m.cycles.emission_sampling = "NONE"; return m, m.node_tree
def surf(nt, sh):
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(sh.outputs[0] if hasattr(sh, "outputs") else sh, o.inputs[0])
def fbm(nt, p, scale, detail=5., rough=.55, w=None, dist=0.):
    n = node(nt, "ShaderNodeTexNoise", {"Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}, noise_dimensions="4D" if w is not None else "3D"); put(nt, p, n.inputs["Vector"])
    if w is not None: put(nt, w, n.inputs["W"])
    return out(n)
def ramp(nt, x, stops, interp="LINEAR"):
    d = node(nt, "ShaderNodeValToRGB"); r = d.color_ramp; r.interpolation = interp
    while len(r.elements) < len(stops): r.elements.new(.5)
    for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = (*c, 1)
    put(nt, x, d.inputs[0]); return out(d)
def mixc(nt, k, a, b, blend="MIX"):
    d = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend); put(nt, k, d.inputs[0])
    for v, i in ((a, 6), (b, 7)): put(nt, (*v, 1.) if isinstance(v, tuple) and len(v) == 3 else v, d.inputs[i])
    return E(nt, d.outputs[2])
def attr(nt, name, kind="GEOMETRY", o="Fac"): n = node(nt, "ShaderNodeAttribute", attribute_name=name, attribute_type=kind); return E(nt, n.outputs[o])
def image(path, noncolor=True, cs=None):
    im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = cs or ("Non-Color" if noncolor else "sRGB"); return im
def tex(nt, path, uv, noncolor=True, interp="Linear", ext="REPEAT", cs=None): n = node(nt, "ShaderNodeTexImage", interpolation=interp, extension=ext); n.image = image(path, noncolor, cs); put(nt, uv, n.inputs[0]); return n
def ph(a, k, r="2k"): return os.path.join(PH, a, r, "%s_%s_%s.jpg" % (a, k, r))
def bsdf(nt, **k):
    n = node(nt, "ShaderNodeBsdfPrincipled")
    for a, v in k.items(): put(nt, (*v, 1.) if isinstance(v, tuple) and len(v) == 3 else v, n.inputs[a.replace("_", " ")])
    return n
def clock(nt, name="frame", keys=((300, 300), (800, 800))):
    n = nt.nodes.get(name)
    return E(nt, n.outputs[0]) if n else keyed(nt, name, keys, "LINEAR")
def emis(nt, c, s=1.): return node(nt, "ShaderNodeEmission", {0: c, 1: s})
def additive(nt, em):
    a = node(nt, "ShaderNodeAddShader"); nt.links.new(em.outputs[0], a.inputs[0]); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], a.inputs[1]); return a
def bake(idb, path, f, V):
    """dense linear keys. V (F,) or (F, k)"""
    V = np.asarray(V, float); V = V[:, None] if V.ndim == 1 else V; scal = V.shape[1] == 1 and not hasattr(idb.path_resolve(path), "__len__")
    setattr(idb, path, float(V[0, 0]) if scal else V[0].tolist()); idb.keyframe_insert(path, frame=float(f[0]))
    for c in fcurves(idb):
        if c.data_path != path: continue
        v = V[:, c.array_index]; keep = np.ones(len(f), bool)
        if len(f) > 2: keep[1:-1] = ~((np.abs(v[1:-1]-v[:-2]) < 1e-7) & (np.abs(v[1:-1]-v[2:]) < 1e-7))
        c.keyframe_points.clear(); n = int(keep.sum()); c.keyframe_points.add(n); q = np.empty(2*n, np.float32); q[0::2] = np.asarray(f)[keep]; q[1::2] = v[keep]; c.keyframe_points.foreach_set("co", q); c.keyframe_points.foreach_set("interpolation", [1]*n); c.update()
def show(o, a, b):
    """visible only in frames a..b"""
    for f, h in ((a-1, True), (a, False), (b, False), (b+1, True)): o.hide_render = h; o.keyframe_insert("hide_render", frame=f)
    gate.set_interp(o, "CONSTANT", "hide_render")
# ---- geometry nodes
def gtree(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    return g, node(g, "NodeGroupInput"), node(g, "NodeGroupOutput")
def ga(g, n, vector=False): return E(g, node(g, "GeometryNodeInputNamedAttribute", {"Name": n}, data_type="FLOAT_VECTOR" if vector else "FLOAT").outputs[0])
def gframe(g): return E(g, node(g, "GeometryNodeInputSceneTime").outputs["Frame"])
def add(g, a, b): return vm(g, "ADD", a, b)
def sc(g, a, k): return vm(g, "SCALE", a, k)
def mod(o, g): m = o.modifiers.new(g.name, "NODES"); m.node_group = g; return o
def store(g, geo, name, v, vector=False, dom="POINT"):
    n = node(g, "GeometryNodeStoreNamedAttribute", {"Name": name}, data_type="FLOAT_VECTOR" if vector else "FLOAT", domain=dom); g.links.new(geo, n.inputs["Geometry"]); put(g, v, n.inputs["Value"]); return n.outputs[0]
def instancer(g, geo, coll, idx, rot, scale):
    """instances of the children of a collection, picked by idx"""
    ci = node(g, "GeometryNodeCollectionInfo", {"Collection": coll, "Separate Children": True, "Reset Children": True}); n = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": True}); g.links.new(geo, n.inputs["Points"]); g.links.new(ci.outputs[0], n.inputs["Instance"]); put(g, idx, n.inputs["Instance Index"]); put(g, rot, n.inputs["Rotation"]); put(g, scale, n.inputs["Scale"]); return n.outputs[0]
def hidden(name):
    c = bpy.data.collections.new(name); return c                 # never linked to the scene: only instanced
def fat(r, n, p, top=4.5):
    """many thin, few thick, never a worm"""
    return np.minimum((1-r.random(n))**-p, top)
def clear_of_lens(P, C, dmin, every=1):
    """mask of the strands (n, k, 3) that stay dmin away from the lens path C (m, 3)"""
    from numpy import full
    ok = full(len(P), True); Q = P[:, ::every]
    for c in C: ok &= (((Q-c)**2).sum(2) > dmin*dmin).all(1)
    return ok
