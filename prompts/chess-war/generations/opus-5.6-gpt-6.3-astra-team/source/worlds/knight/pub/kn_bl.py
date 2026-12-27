"""Blender helpers: numpy -> mesh, baked points, geometry node trees"""
import bpy, numpy as np, gate
from gate import node, out, put, vm, vec, xyz, keyed, E, fcurves
from mathutils import Vector, Matrix
def col(name, link=True):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        if link: bpy.context.scene.collection.children.link(c)
    return c
def mesh(name, V, faces, mats=(), mi=None, smooth=True, attrs=None, sharp=None, uv=None):
    fs = [np.asarray(a, np.int32) for a in (faces if isinstance(faces, (list, tuple)) else [faces]) if len(a)]; V = np.asarray(V, np.float32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
    if fs:
        lo = np.concatenate([a.ravel() for a in fs]); tot = np.concatenate([np.full(len(a), a.shape[1], np.int32) for a in fs]); stt = np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32)
        me.loops.add(len(lo)); me.loops.foreach_set("vertex_index", lo); me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", stt)
        if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    for m in mats: me.materials.append(m)
    me.update(calc_edges=bool(fs))
    for k, v in (attrs or {}).items():
        v = np.asarray(v); 
        if v.ndim == 1: me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
        else: me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.astype(np.float32).ravel())
    if fs and smooth:
        me.shade_smooth()
        if sharp: me.set_sharp_from_angle(angle=sharp)
    return me
def obj(name, me, c=None, loc=None, rot=None, scale=None):
    o = bpy.data.objects.new(name, me); (c or bpy.context.scene.collection).objects.link(o)
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    if scale is not None: o.scale = (scale,)*3 if np.isscalar(scale) else scale
    return o
def tree(name): return gate_tree(name)
def gate_tree(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    return g, node(g, "NodeGroupInput"), node(g, "NodeGroupOutput")
def frame(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")
def attr(g, name, t="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": name}, data_type=t))
def show(o, a=None, b=None):
    """visible only from frame a to b (inclusive)"""
    ks = []
    if a is not None: ks += [(a-1, True), (a, False)]
    if b is not None: ks += [(b, False), (b+1, True)]
    for f, h in ks: o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    return o
def bake_obj(name, P, attrs=None):
    """P (T,N,3): all frames as one point mesh, never rendered"""
    T, N = P.shape[:2]; o = obj(name, mesh(name, P.reshape(-1, 3), [], attrs={k: v.reshape(T*N, *v.shape[2:]) for k, v in (attrs or {}).items()}), col("KN_bakes")); o.hide_render = True; return o
def sampler(g, src, f0, f1, N, step=1.):
    """-> fn(attribute or None, type): value of the baked points of this frame. Linear between bakes if step > 1"""
    oi = node(g, "GeometryNodeObjectInfo", {"Object": src}); fr = frame(g).max(f0).min(f1)-f0; idx = out(node(g, "GeometryNodeInputIndex"))+(fr/step if step != 1. else fr)*N
    def s(name=None, t="FLOAT_VECTOR"):
        n = g.nodes.new("GeometryNodeSampleIndex"); n.data_type = t; n.domain = "POINT"; n.clamp = True; g.links.new(oi.outputs["Geometry"], n.inputs["Geometry"])
        v = out(node(g, "GeometryNodeInputPosition")) if name is None else attr(g, name, t); put(g, v, n.inputs["Value"]); put(g, idx, n.inputs["Index"]); return out(n)
    return s
def baked_mesh(o, src, f0, f1, N, smooth=True):
    """the topology object o follows the baked vertex positions"""
    g, gi, go = gate_tree(o.name+"_vat"); s = sampler(g, src, f0, f1, N); sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, s(), sp.inputs["Position"]); g.links.new(sp.outputs[0], go.inputs[0]); o.modifiers.new("vat", "NODES").node_group = g; return o
def baked_instances(name, coll, P, rot, scl, idx, f0, f1, extra=None, c=None, mats=()):
    """N points x T frames; every point carries an instance of the idx-th child (alphabetical) of coll. scl 0 = not there"""
    T, N = P.shape[:2]; at = dict(rot=rot, scl=scl, idx=idx); at.update(extra or {}); src = bake_obj(name+"_bake", P, at); o = obj(name, mesh(name, np.zeros((N, 3)), []), c); g, gi, go = gate_tree(name)
    s = sampler(g, src, f0, f1, N); sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, s(), sp.inputs["Position"]); geo = sp.outputs[0]
    sc = s("scl", "FLOAT_VECTOR" if scl.ndim == 3 else "FLOAT"); 
    for k, v in (extra or {}).items():
        sa = node(g, "GeometryNodeStoreNamedAttribute", {"Name": k}, data_type="FLOAT", domain="POINT"); g.links.new(geo, sa.inputs["Geometry"]); put(g, s(k, "FLOAT"), sa.inputs["Value"]); geo = sa.outputs[0]
    ci = node(g, "GeometryNodeCollectionInfo", {"Collection": coll, "Separate Children": True, "Reset Children": True}); ip = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": True})
    si = node(g, "GeometryNodeSetID"); g.links.new(geo, si.inputs["Geometry"]); put(g, out(node(g, "GeometryNodeInputIndex")), si.inputs["ID"]); geo = si.outputs[0]          # a fixed number for every instance: the pattern of an ice block must not jump when the next one appears
    g.links.new(geo, ip.inputs["Points"]); g.links.new(ci.outputs[0], ip.inputs["Instance"]); put(g, s("idx", "FLOAT")+.01, ip.inputs["Instance Index"]); e2r = node(g, "FunctionNodeEulerToRotation"); put(g, s("rot"), e2r.inputs[0]); g.links.new(e2r.outputs[0], ip.inputs["Rotation"])
    if scl.ndim == 2: sc_ = node(g, "ShaderNodeCombineXYZ"); [put(g, sc, sc_.inputs[i]) for i in range(3)]; sc = out(sc_); ln = s("scl", "FLOAT")
    else: ln = vm(g, "LENGTH", sc, o=1)
    put(g, sc, ip.inputs["Scale"]); put(g, ln.gt(1e-4), ip.inputs["Selection"]); g.links.new(ip.outputs[0], go.inputs[0]); o.modifiers.new("inst", "NODES").node_group = g; return o
def fly(o, s_keys, g_keys, spin_keys=None):
    """shards: point attributes ctr, vel, ax, om. moves by vel*s(frame), falls by g(frame)"""
    g, gi, go = gate_tree(o.name+"_fly"); s = keyed(g, "s", s_keys); fall = keyed(g, "g", g_keys); sp_ = keyed(g, "spin", spin_keys or s_keys); c = attr(g, "ctr", "FLOAT_VECTOR"); p = out(node(g, "GeometryNodeInputPosition"))
    r = node(g, "ShaderNodeVectorRotate", {"Vector": vm(g, "SUBTRACT", p, c), "Axis": attr(g, "ax", "FLOAT_VECTOR"), "Angle": attr(g, "om")*sp_}, rotation_type="AXIS_ANGLE")
    pos = vm(g, "ADD", vm(g, "ADD", c, out(r)), vm(g, "ADD", vm(g, "SCALE", attr(g, "vel", "FLOAT_VECTOR"), s), vec(g, 0, 0, fall*-1))); st = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], st.inputs[0]); put(g, pos, st.inputs["Position"]); g.links.new(st.outputs[0], go.inputs[0]); o.modifiers.new("fly", "NODES").node_group = g; return o
def shell(V, F, N, cell, thick, seeds=None):
    """cut a surface into shells with thickness. cell = id per triangle. -> V, F, mi (0 skin, 2 broken), cid per vertex"""
    F = np.asarray(F); key = F.astype(np.int64)+cell[:, None].astype(np.int64)*len(V); u, inv = np.unique(key.ravel(), return_inverse=True); vi = (u % len(V)).astype(int); cid = (u//len(V)).astype(int); G = inv.reshape(-1, 3); n = len(u)
    out_, inn = V[vi], V[vi]-N[vi]*thick; e = np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]); ek = np.sort(e, 1); _, ix, ct = np.unique(ek[:, 0].astype(np.int64)*n+ek[:, 1], return_index=True, return_counts=True); b = e[ix[ct == 1]]
    # walls get their own vertices, so that the edge stays sharp
    W = np.stack([b[:, 0], b[:, 1]], 1); m = len(W); w0 = 2*n; VV = np.concatenate([out_, inn, out_[W[:, 0]], out_[W[:, 1]], inn[W[:, 1]], inn[W[:, 0]]]); q = w0+np.arange(m); walls = np.stack([q+m, q, q+3*m, q+2*m], 1)
    T = np.concatenate([G, G[:, ::-1]+n]); return VV, [T, walls], np.concatenate([np.zeros(len(G)), np.full(len(G)+m, 2)]).astype(np.int32), np.concatenate([cid, cid, cid[W[:, 0]], cid[W[:, 1]], cid[W[:, 1]], cid[W[:, 0]]])

def emitter(name, D, coll=None, mat=None, k=.05, warp=None, c=None):
    """thousands of particles without a bake: birth b, place p, speed v, size r, life l, gravity gr, landing time tl, spin om. The frame is the only input"""
    A = {n: v for n, v in D.items() if n not in ("p",)}; o = obj(name, mesh(name, D["p"], [], attrs=A), c); g, gi, go = gate_tree(name); fr = keyed(g, "time", warp, "LINEAR") if warp else frame(g)
    age = fr-attr(g, "b"); t = age.max(0).min(attr(g, "tl")); d = (1-(t*-k).exp())/k; l = attr(g, "l"); q = (age/l).clamp(); p = out(node(g, "GeometryNodeInputPosition")); alive = age.gt(0)*(1-age.gt(l))
    pos = vm(g, "ADD", p, vm(g, "ADD", vm(g, "SCALE", attr(g, "v", "FLOAT_VECTOR"), d), vec(g, 0, 0, attr(g, "gr")*t*t*-.5))); r = attr(g, "r")*(1-(age.max(0)/attr(g, "att")*-1).exp())*(1+attr(g, "grow")*q)*((1-q)*3.5).min(1)*alive
    sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, pos, sp.inputs["Position"]); sel = r.gt(1e-4)
    if coll:
        sa = node(g, "GeometryNodeStoreNamedAttribute", {"Name": "age"}, data_type="FLOAT", domain="POINT"); g.links.new(sp.outputs[0], sa.inputs["Geometry"]); put(g, q, sa.inputs["Value"]); sp = sa
        ci = node(g, "GeometryNodeCollectionInfo", {"Collection": coll, "Separate Children": True, "Reset Children": True}); ip = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": True, "Selection": sel}); si = node(g, "GeometryNodeSetID"); g.links.new(sp.outputs[0], si.inputs["Geometry"]); put(g, out(node(g, "GeometryNodeInputIndex")), si.inputs["ID"]); g.links.new(si.outputs[0], ip.inputs["Points"]); g.links.new(ci.outputs[0], ip.inputs["Instance"]); put(g, attr(g, "idx")+.01, ip.inputs["Instance Index"])
        e = node(g, "FunctionNodeEulerToRotation"); put(g, vm(g, "ADD", attr(g, "rot", "FLOAT_VECTOR"), vm(g, "SCALE", attr(g, "om", "FLOAT_VECTOR"), t)), e.inputs[0]); g.links.new(e.outputs[0], ip.inputs["Rotation"]); put(g, vec(g, r, r, r), ip.inputs["Scale"]); g.links.new(ip.outputs[0], go.inputs[0])
    else:
        mp = node(g, "GeometryNodeMeshToPoints", {"Selection": sel, "Radius": r}); g.links.new(sp.outputs[0], mp.inputs["Mesh"]); sm = node(g, "GeometryNodeSetMaterial", {"Material": mat}); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0], go.inputs[0])
    o.modifiers.new("emit", "NODES").node_group = g; return o
def cut_after(o, name="hit"):
    """faces vanish at their own frame (face attribute name)"""
    g, gi, go = gate_tree(o.name+"_cut"); dl = node(g, "GeometryNodeDeleteGeometry", {"Selection": frame(g).gt(attr(g, name))}, domain="FACE"); g.links.new(gi.outputs[0], dl.inputs[0]); g.links.new(dl.outputs[0], go.inputs[0]); o.modifiers.new("cut", "NODES").node_group = g; return o

def powder_cards(name, D, mat, cam, k=.035, warp=None, size=3.1):
    """camera-facing cards. D like emitter + seed, sh"""
    a8 = [np.pi/8+np.pi/4*j for j in range(8)]; o8 = np.array([(.5*np.cos(x), .5*np.sin(x), 0) for x in a8]); me = bpy.data.meshes.new(name+"_card"); me.from_pydata(o8.tolist(), [], [tuple(range(8))]); me.uv_layers.new(name="UVMap").data.foreach_set("uv", (o8[:, :2]+.5).ravel()); me.materials.append(mat); lib = col(name+"_lib", False); obj(name+"_card", me, lib)
    o = obj(name, mesh(name, D["p"], [], attrs={n: v for n, v in D.items() if n != "p"})); g, gi, go = gate_tree(name); fr = keyed(g, "time", warp, "LINEAR") if warp else frame(g)
    age = fr-attr(g, "b"); t = age.max(0).min(attr(g, "tl")); d = (1-(t*-k).exp())/k; q = (age/attr(g, "l")); alive = age.gt(0)*(1-q.gt(.999)); p = out(node(g, "GeometryNodeInputPosition")); pos = vm(g, "ADD", p, vm(g, "ADD", vm(g, "SCALE", attr(g, "v", "FLOAT_VECTOR"), d), vec(g, 0, 0, attr(g, "gr")*t*t*-.5)))
    ci = node(g, "GeometryNodeObjectInfo", {"Object": cam}); cl = out(ci, 1) if ci.outputs[1].name == "Location" else E(g, ci.outputs["Location"]); dist = vm(g, "LENGTH", vm(g, "SUBTRACT", pos, cl), o=1); r = attr(g, "r")*(1-(age.max(0)/attr(g, "att")*-1).exp())*(1+attr(g, "grow")*q.clamp())*alive*size; near = dist.step(1.8, 6.5); r = r*near
    sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, pos, sp.inputs["Position"]); sa = node(g, "GeometryNodeStoreNamedAttribute", {"Name": "age"}, data_type="FLOAT", domain="POINT"); g.links.new(sp.outputs[0], sa.inputs["Geometry"]); put(g, q.clamp(), sa.inputs["Value"])
    ip = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": False, "Selection": r.gt(1e-3)}); co = node(g, "GeometryNodeCollectionInfo", {"Collection": lib, "Separate Children": True, "Reset Children": True}); g.links.new(sa.outputs[0], ip.inputs["Points"]); g.links.new(co.outputs[0], ip.inputs["Instance"])
    rr = node(g, "FunctionNodeRotateRotation", rotation_space="LOCAL"); g.links.new(ci.outputs["Rotation"], rr.inputs[0]); e = node(g, "FunctionNodeEulerToRotation"); put(g, vec(g, 0, 0, attr(g, "roll")+attr(g, "spin")*t), e.inputs[0]); g.links.new(e.outputs[0], rr.inputs[1]); g.links.new(rr.outputs[0], ip.inputs["Rotation"]); put(g, vec(g, r, r, r), ip.inputs["Scale"]); g.links.new(ip.outputs[0], go.inputs[0]); o.modifiers.new("cards", "NODES").node_group = g
    o.visible_shadow = False; o.visible_diffuse = False; return o
