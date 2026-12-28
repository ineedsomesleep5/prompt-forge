"""LILIES: mesh writer and the opening flower (geometry nodes), used by the world and by the escape pieces"""
import bpy, math, numpy as np
import ll_geo as G
from gate import E, put, node, out, vec, vm, xyz, set_interp
def put_attr(me, k, v): v = np.asarray(v); ty = "FLOAT_VECTOR" if v.ndim == 2 else "INT" if v.dtype.kind == "i" else "FLOAT"; me.attributes.new(k, ty, "POINT").data.foreach_set("vector" if v.ndim == 2 else "value", v.astype("i" if ty == "INT" else "f").ravel())
def mesh(name, parts, mats, smooth=True):
    """parts of ll_geo -> mesh datablock with UVMap, tb and the extra attributes"""
    parts = list(parts); V = np.concatenate([p["V"] for p in parts]); of = np.cumsum([0]+[len(p["V"]) for p in parts]); loops = np.concatenate([(p["F"]+o).ravel() for p, o in zip(parts, of)]); tot = np.concatenate([np.full(len(p["F"]), p["F"].shape[1]) for p in parts]); mi = np.concatenate([np.full(len(p["F"]), p["mat"]) for p in parts])
    me = bpy.data.meshes.new("LL_"+name); me.vertices.add(len(V)); me.loops.add(len(loops)); me.polygons.add(len(tot)); me.vertices.foreach_set("co", V.astype("f").ravel()); me.loops.foreach_set("vertex_index", loops.astype("i")); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(tot)[:-1]].astype("i")); me.polygons.foreach_set("material_index", mi.astype("i")); me.polygons.foreach_set("use_smooth", np.full(len(tot), smooth)); me.update(calc_edges=True)
    u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.concatenate([p["UV"] for p in parts])[loops].astype("f").ravel()); put_attr(me, "tb", np.concatenate([p["tb"] for p in parts]))
    for k in parts[0]["extra"]: put_attr(me, k, np.concatenate([p["extra"][k] for p in parts]))
    for m in mats: me.materials.append(m)
    return me
def opening_parts(seed, n_petals, nu, nv, stamens, lod=1):
    """petals with their opening numbers + stamens (attribute pc.y = 0 marks them: they keep their own shape and spread with the flower)"""
    L = G.flower_parts(G.flower_spec(seed, n_petals), nu, nv, seed); r = G.rng(seed+7)
    for i in range(stamens):
        w = (i+.5)/stamens; az = i*2.39996; s = .27*(1-.30*w)*r.uniform(.85, 1.1); Rm = G.rotz(az)@G.roty((.95-.75*w))
        for q in G.stamen(int(seed*13+r.integers(0, 6)), w, 20 if lod == 0 else 7, 0 if lod == 0 else 1): q = G.xform(q, Rm, (math.cos(az)*.085*(1-.5*w), math.sin(az)*.085*(1-.5*w), .02), s); q["mat"] += 2; n = len(q["V"]); z = np.zeros((n, 3)); q["extra"] = dict(pa=z, pb=z, pc=z, pd=z); L.append(q)
    return L
def linear(g, name="open"): set_interp(g, "LINEAR", 'nodes["%s"]' % name)
def open_group(name, k0=None, rc=1., sway=None):
    """k0(g) -> openness 0..1 as an expression; default: a value node called "open" that can be keyed"""
    g = bpy.data.node_groups.new("LL_"+name, "GeometryNodeTree"); g.is_modifier = True
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    gi, go = node(g, "NodeGroupInput"), node(g, "NodeGroupOutput"); at = lambda n: xyz(g, out(node(g, "GeometryNodeInputNamedAttribute", {"Name": n}, data_type="FLOAT_VECTOR"))); (u, y, h), (A1, B1, A2), (B2, L, r0), (az, dl, z0) = at("pa"), at("pb"), at("pc"), at("pd")
    if k0: k0 = k0(g)
    else: n = g.nodes.new("ShaderNodeValue"); n.name = "open"; n.outputs[0].default_value = 1.; k0 = E(g, n.outputs[0])
    k = (k0*1.55-dl).step(0, 1); A_ = A1+(A2-A1)*k
    if sway: A_ = A_+sway(g, az, u, k)
    B_ = B1+(B2-B1)*k; B_ = B_+(1-B_.abs().step(0, .002))*.002; a = A_+B_*u; r = r0*(rc+k*(1-rc)); X = r+L*(a.sin()-A_.sin())/B_-a.sin()*h; Z = z0+L*(A_.cos()-a.cos())/B_+a.cos()*h; Y = y*(k*.38+.62); c, s = az.cos(), az.sin()
    p = out(node(g, "GeometryNodeInputPosition")); q = xyz(g, p); kk = k0.step(.25, .95)*.72+.28; stam = L.abs().step(.0001, .001, 1., 0.); P = vec(g, X*c-Y*s, X*s+Y*c, Z); P = out(node(g, "ShaderNodeMix", {0: stam, 4: P, 5: vec(g, q[0]*kk, q[1]*kk, q[2])}, data_type="VECTOR"), 1)
    sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Position": P}); sn = node(g, "GeometryNodeStoreNamedAttribute", {"Geometry": out(sp), "Name": "nn", "Value": vec(g, a.sin()*c*-1, a.sin()*s*-1, a.cos())}, data_type="FLOAT_VECTOR", domain="POINT"); g.links.new(sn.outputs[0], go.inputs[0]); return g
def wings(g, p, f):
    """the four wings of the dragonfly beat (attribute wing: +-1 front pair, +-2 hind pair)"""
    w = out(node(g, "GeometryNodeInputNamedAttribute", {"Name": "wing"}, data_type="FLOAT")); s = w._m("SIGN"); on = w.abs().gt(.5); an = s*((f*2.05+w.abs()*1.5).sin()*.62+.16)*on; y0, z0 = s*.035*on, on*.048; dy, dz = p[1]-y0, p[2]-z0; return vec(g, p[0], y0+dy*an.cos()-dz*an.sin(), z0+dy*an.sin()+dz*an.cos())
def swim(g, p, f, phase=0.): a = p[0]*-1+.5; return vec(g, p[0], p[1]+(a*a*.095+.010)*(a*5.2-f*.30+phase).sin(), p[2])
