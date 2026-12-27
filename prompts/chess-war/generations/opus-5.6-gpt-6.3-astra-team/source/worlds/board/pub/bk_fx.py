"""rigid things that fly: everything is a geometry-nodes instance driven by the frame number (no caches, no changing meshes)"""
import bpy, numpy as np, math, army, gate
from gate import E, node, out, put, vm, vec, xyz
import bk_lands as L
def pcloud(name, P, **at):
    """mesh of loose points with attributes"""
    me = bpy.data.meshes.new(name); P = np.asarray(P, np.float32); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel())
    for k, v in at.items():
        v = np.asarray(v); ty = "INT" if v.dtype.kind in "iu" else ("FLOAT_VECTOR" if v.ndim == 2 else "FLOAT"); a = me.attributes.new(k, ty, "POINT"); a.data.foreach_set("vector" if v.ndim == 2 else "value", v.astype(np.int32 if ty == "INT" else np.float32).ravel())
    me.update(); return me
def tree(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree")
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    return g, g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
def at(g, name, ty="FLOAT"): n = g.nodes.new("GeometryNodeInputNamedAttribute"); n.data_type = ty; n.inputs["Name"].default_value = name; return E(g, n.outputs["Attribute"])
def frame(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")
def variants(name, meshes):
    """a hidden collection of variants to pick from"""
    c = bpy.data.collections.new(name)
    for i, m in enumerate(meshes): o = bpy.data.objects.new("%s_%04d" % (name, i), m); c.objects.link(o)
    return c
def instance(g, geo, coll, idx, rot, scale, sel=None):
    ci = node(g, "GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    n = node(g, "GeometryNodeInstanceOnPoints"); g.links.new(geo, n.inputs["Points"]); g.links.new(ci.outputs[0], n.inputs["Instance"]); n.inputs["Pick Instance"].default_value = True; put(g, idx, n.inputs["Instance Index"]); put(g, rot, n.inputs["Rotation"]); put(g, scale, n.inputs["Scale"])
    if sel is not None: put(g, sel, n.inputs["Selection"])
    return n.outputs[0]
def axis_angle(g, ax, an): return out(node(g, "FunctionNodeAxisAngleToRotation", {"Axis": ax, "Angle": an}))
def rot_mul(g, a, b):
    """first a, then b (world)"""
    return out(node(g, "FunctionNodeRotateRotation", {"Rotation": a, "Rotate By": b}, rotation_space="GLOBAL"))
def setpos(g, geo, p): n = node(g, "GeometryNodeSetPosition", {"Position": p}); g.links.new(geo, n.inputs[0]); return n.outputs[0]
def burst(name, coll, meshes, p0, v, t0, size, floor=None, grav=.022, drag=.02, life=None, spin=.25, seed=1, grow=0., idx=None, near=0.):
    """ballistic pieces: they appear at frame t0, fly with v (units per frame), fall, stay on the floor. grav in units per frame^2"""
    k = len(p0); r = np.random.default_rng(seed); t0 = np.broadcast_to(np.asarray(t0, float), k); size = np.broadcast_to(np.asarray(size, float), k); ax = r.normal(size=(k, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; fl = np.broadcast_to(-1e4 if floor is None else floor, k); lf = np.broadcast_to(1e4 if life is None else life, k)
    me = pcloud(name, p0, v=np.asarray(v, float), t0=t0, sz=size, ax=ax, sp=r.uniform(-1, 1, k)*spin, fl=fl, lf=lf, ix=(r.integers(0, len(meshes), k) if idx is None else idx).astype(np.int32)); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    g, i, u = tree("GN_"+name); t = (frame(g)-at(g, "t0")).max(0.); d = (t*drag+1.)**-1.; P = E(g, node(g, "GeometryNodeInputPosition").outputs[0]); q = vm(g, "ADD", P, vm(g, "SCALE", at(g, "v", "FLOAT_VECTOR"), t*d)); x, y, z = xyz(g, q); z = z-t*t*(grav*.5)*d; f = at(g, "fl"); on = z.gt(f)
    alive = (frame(g)-at(g, "t0")).gt(0.)*(at(g, "lf")-t).gt(0.); sc = at(g, "sz")*(1.+t*grow)*((at(g, "lf")-t)*.15).min(1.); an = at(g, "sp")*t*(on*.0+1.)
    if near: sc = sc*lens(g, vec(g, x, y, z.max(f)), near, near*2.2)
    geo = setpos(g, i.outputs[0], vec(g, x, y, z.max(f))); geo = instance(g, geo, variants(name+"_v", meshes), at(g, "ix", "INT"), axis_angle(g, at(g, "ax", "FLOAT_VECTOR"), an), vec(g, sc, sc, sc), alive); g.links.new(geo, u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = g; return o
CAM = None
def lens(g, pos, near=2.2, far=5.):
    """0 .. 1: things fade to nothing before they fill the lens (needs fx.CAM)"""
    if CAM is None: return E(g, node(g, "ShaderNodeValue").outputs[0])*0.+1.
    o = node(g, "GeometryNodeObjectInfo", transform_space="ORIGINAL"); o.inputs["Object"].default_value = CAM; d = vm(g, "DISTANCE", pos, E(g, o.outputs["Location"]), o=1); return ((d-near)/(far-near)).max(0.).min(1.)
def rocks(name, mat, n=5, seed=3, sub=2, col=(.05, .035, .025), rough=.5, emi=0.):
    """broken stones: a rough ball cut by random planes, with chipped edges. emi > 0: still glowing in the cracks (material land)"""
    r = []; sub = 4 if sub >= 3 else sub; v, f = L.ico(sub)
    for i in range(n):
        g = np.random.default_rng(seed*31+i); q = v*(1+.28*L._vnoise(v*1.3+i*4.7, seed))[:, None]
        if sub > 1:
            for _ in range(13): d = g.normal(size=3); d /= np.linalg.norm(d); q = q-np.maximum(q@d-g.uniform(.50, .86), 0)[:, None]*d
            q = q*(1+rough*(.10*L._vnoise(q*3.1+i, seed)+(.055*L._vnoise(q*7.3+i, seed+1)+.03*L._vnoise(q*15.+i, seed+2))*(sub > 2)))[:, None]
        q = q*g.uniform(.62, 1.15, 3); me = army.mesh("%s_%d" % (name, i), q, [f], [mat], None, True, 32); a = me.attributes.new("col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.tile((*col, 1.), len(q)).astype(np.float32)); r.append(me)
        if emi: a = me.attributes.new("emi", "FLOAT", "POINT"); a.data.foreach_set("value", np.full(len(q), emi, np.float32))
    return r
def emit(name, col, strength):
    m, n = army._begin(name)
    if n is None: return m
    army._end(n, n("ShaderNodeEmission", Color=(*col, 1), Strength=strength)); return m
def storm(name, coll, shards, pts, tA, dA, tB, dB, centre=(0, 0, 26), seed=3, S=1.):
    """shards that leave P0/R0 at tA, whirl round the board and lock into P2/R2 at tB+dB. pts: dict of arrays P0, R0 (axis*angle), P2, R2, ix, far (1 = was not on the board)"""
    k = len(pts["P0"]); r = np.random.default_rng(seed); ax = r.normal(size=(k, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; rad = r.uniform(30, 78, k)*(1+.25*pts["far"]); ph = r.uniform(0, 2*math.pi, k); zz = r.uniform(4, 52, k)
    me = pcloud(name, pts["P0"], P2=pts["P2"], R0=pts["R0"], R2=pts["R2"], ax=ax, sp=r.uniform(4, 11, k)*np.sign(r.normal(size=k)), rad=rad, ph=ph, zz=zz, tA=np.broadcast_to(tA, k)*1., tB=np.broadcast_to(tB, k)*1., far=pts["far"]*1., ix=pts["ix"].astype(np.int32)); o = bpy.data.objects.new(name, me); coll.objects.link(o)
    g, i, u = tree("GN_"+name); f = frame(g); a = ((f-at(g, "tA"))/dA).max(0.).min(1.); e1 = 1.-(1.-a)*(1.-a)*(1.-a); b = ((f-at(g, "tB"))/dB).max(0.).min(1.); e2 = b*b*b*(b*(b*6.-15.)+10.); e2 = e2*b
    P0 = E(g, node(g, "GeometryNodeInputPosition").outputs[0]); w = at(g, "ph")+(f-1686.)*.030; R = at(g, "rad")*(1.+(1.-e1)*at(g, "far")*3.2); st = vec(g, w.cos()*R+centre[0], w.sin()*R+centre[1], at(g, "zz")+(w*3.).sin()*3.)
    m1 = vm(g, "ADD", vm(g, "SCALE", P0, 1.-e1), vm(g, "SCALE", st, e1)); m2 = vm(g, "ADD", vm(g, "SCALE", m1, 1.-e2), vm(g, "SCALE", at(g, "P2", "FLOAT_VECTOR"), e2))
    def aa(n): v = at(g, n, "FLOAT_VECTOR"); return axis_angle(g, v, vm(g, "LENGTH", v, o=1))
    mix = node(g, "ShaderNodeMix"); mix.data_type = "ROTATION"; ins = [q for q in mix.inputs if q.enabled]; put(g, e2, ins[0]); put(g, aa("R0"), ins[1]); put(g, aa("R2"), ins[2]); mr = E(g, [q for q in mix.outputs if q.enabled][0]); sp = axis_angle(g, at(g, "ax", "FLOAT_VECTOR"), at(g, "sp")*e1*(1.-e2))
    vis = (1.-(at(g, "far")*(f-at(g, "tA")).gt(0.)*-1.+at(g, "far"))).gt(.5); geo = setpos(g, i.outputs[0], m2); geo = instance(g, geo, variants(name+"_v", shards), at(g, "ix", "INT"), rot_mul(g, mr, sp), vec(g, S, S, S), vis); g.links.new(geo, u.inputs[0]); o.modifiers.new("gn", "NODES").node_group = g; return o
