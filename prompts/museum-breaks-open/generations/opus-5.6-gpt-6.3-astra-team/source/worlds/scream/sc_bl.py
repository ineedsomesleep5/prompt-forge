"""SCREAM: Blender side helpers: meshes from numpy, geometry node groups (bridge, rings, bands), small material language"""
import bpy, os, sys, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, 'shared')]
import gate; from gate import E, node, out, put, xyz, vec, vm, keyed, fcurves, set_interp
import sc_path as P
E.__rtruediv__ = lambda s, o: (s**-1)*o
def quads(nr, nc, wrap=False):
    i, j = np.mgrid[0:nr-1, 0:nc-(0 if wrap else 1)]; q = i*nc+j; w = i*nc+(j+1) % nc; return np.stack([q, w, w+nc, q+nc], -1).reshape(-1, 4)
def col(name="SC_world"):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def mesh(name, v, f, mat=None, smooth=True, attrs=None, coll=None, link=True):
    """v (n,3), f (m,3|4) numpy -> object, fast"""
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32); f = np.asarray(f, np.int32); n = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, n, dtype=np.int32)); me.polygons.foreach_set("use_smooth", np.full(len(f), bool(smooth)))
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32); t = "FLOAT" if a.ndim == 1 else "FLOAT_VECTOR" if a.shape[1] == 3 else "FLOAT2"; me.attributes.new(k, t, "POINT").data.foreach_set("value" if a.ndim == 1 else "vector", a.ravel())
    me.update(calc_edges=True); me.validate()
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    if link: (coll or col()).objects.link(o)
    return o
def add_attr(o, name, a):
    a = np.asarray(a, np.float32); o.data.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a.ravel())
def vis(o, a, b):
    """object renders only in frames a..b"""
    for f, h in ((a-1, True), (a, False), (b, False), (b+1, True)): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree
def finish(nt, sh, disp=None):
    o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(sh if isinstance(sh, bpy.types.NodeSocket) else sh.outputs[0], o.inputs[0])
    if disp is not None: put(nt, disp, o.inputs[2])
def noise(nt, p, scale, detail=5, rough=.5, w=None, k=0, dist=0.):
    n = node(nt, "ShaderNodeTexNoise", noise_dimensions="4D" if w is not None else "3D"); put(nt, p, n.inputs["Vector"]); put(nt, scale, n.inputs["Scale"]); put(nt, detail, n.inputs["Detail"]); put(nt, rough, n.inputs["Roughness"]); put(nt, dist, n.inputs["Distortion"])
    if w is not None: put(nt, w, n.inputs["W"])
    return out(n, k)
def ramp(nt, f, stops):
    n = node(nt, "ShaderNodeValToRGB"); c = n.color_ramp; put(nt, f, n.inputs[0])
    while len(c.elements) < len(stops): c.elements.new(.5)
    for e, (x, k) in zip(c.elements, stops): e.position = x; e.color = (*k, 1) if len(k) == 3 else k
    return out(n, 0)
def mixc(nt, k, a, b, mode="MIX"):
    n = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type=mode); put(nt, k, n.inputs[0]); put4(nt, a, n.inputs[6]); put4(nt, b, n.inputs[7]); return out(n, 2)
def put4(nt, v, s): put(nt, (*v, 1.) if isinstance(v, (tuple, list)) and len(v) == 3 else v, s)
def attr(nt, name, k=2):  # 2 = fac, 1 = vector, 0 = colour
    return out(node(nt, "ShaderNodeAttribute", attribute_name=name), k)
def frame_v(nt, name="frame"):
    """a Value node that carries the frame number (shader trees), keyed linear so it needs no driver"""
    n = nt.nodes.get(name)
    if n: return E(nt, n.outputs[0])
    return keyed(nt, name, [(600, 600.), (1000, 1000.)], "LINEAR")
# ---------------------------------------------------------------- geometry nodes
def gn(name, ins=()):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True; g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); S = {}
    for n, t, d in ins:
        s = g.interface.new_socket(n, in_out="INPUT", socket_type={"f": "NodeSocketFloat", "v": "NodeSocketVector", "o": "NodeSocketObject", "m": "NodeSocketMaterial", "b": "NodeSocketBool"}[t]); S[n] = s
        if d is not None: s.default_value = d
    gi, go = node(g, "NodeGroupInput"), node(g, "NodeGroupOutput"); return g, gi, go, {n: (E(g, gi.outputs[n]) if t != "o" and t != "m" else gi.outputs[n]) for n, t, _ in ins}, S
def nattr(g, n, t="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": n}, data_type=t))
def now(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")
def pos(g): return out(node(g, "GeometryNodeInputPosition"))
def setpos(g, geo, p):
    n = node(g, "GeometryNodeSetPosition"); g.links.new(geo, n.inputs[0]); put(g, p, n.inputs["Position"]); return n.outputs[0]
def modifier(o, g, name="SC", **vals):
    m = o.modifiers.new(name, "NODES"); m.node_group = g
    for s in g.interface.items_tree:
        if s.item_type == "SOCKET" and s.in_out == "INPUT" and s.name in vals: getattr(m.properties.inputs, s.identifier).value = vals[s.name]
    return m
def key_input(o, m, name, keys, interp="LINEAR"):
    i = next(s.identifier for s in m.node_group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT" and s.name == name)
    pa = 'modifiers["%s"].properties.inputs.%s.value' % (m.name, i)
    for f, v in keys: getattr(m.properties.inputs, i).value = float(v); o.keyframe_insert(pa, frame=f)
    set_interp(o, interp, pa)
def lerp3(g, k, a, b): return vm(g, "ADD", vm(g, "SCALE", a, 1-k), vm(g, "SCALE", b, k))
def dot(g, a, b): return vm(g, "DOT_PRODUCT", a, b, o=1)
def length(g, a): return vm(g, "LENGTH", a, o=1)
def nrm(g, a): return vm(g, "NORMALIZE", a)
def table_sample(g, geo, idx, names):
    """linear lookup of vector attributes on the points of geo"""
    i0 = idx._m("FLOOR"); fr = idx-i0; R = []
    for n in names:
        a = []
        for off in (0, 1):
            s = node(g, "GeometryNodeSampleIndex", data_type="FLOAT_VECTOR", domain="POINT", clamp=True); g.links.new(geo, s.inputs["Geometry"]); put(g, nattr(g, n, "FLOAT_VECTOR"), s.inputs["Value"]); put(g, i0+off, s.inputs["Index"]); a.append(out(s))
        R.append(lerp3(g, fr, *a))
    return R
def env(g, f, a0, a1, b0, b1): return f.step(a0, a1)*(1-f.step(b0, b1))
def train(g, r, f, lam, T, t0, sharp=3.):
    """crests that run outward from r = 0, first one leaves at frame t0"""
    ph = r/lam-(f-t0)/T; c = (ph*2*math.pi).cos()*.5+.5; front = (r-(f-t0)*(lam/T)).step(-lam*.1, lam*.35, 1., 0.); return (c**sharp)*front
def bridge_group():
    g, gi, go, I, _ = gn("SC_bridge", [("Table", "o", None)]); f = now(g); p = pos(g); x, s, h = xyz(g, p); pc = nattr(g, "pc", "FLOAT_VECTOR"); cx, cs, _ = xyz(g, pc); kind = nattr(g, "kind"); rnd = nattr(g, "rnd")
    fx, fs = .66, 1.05; en = env(g, f, P.OPEN, P.OPEN+9, P.TEAR-24, P.TEAR-6)
    def w(sv):
        r = ((cx-fx)**2+(sv-fs)**2).sqrt(); return train(g, r, f, 5.2, 8., P.OPEN+1, 2.)*en*r.step(.25, 1.2)*((1+r*.022)**-1)
    A = .42; w0 = w(cs); sl = (w(cs+.35)-w(cs-.35))*(A/.7); jump = w0*(A*(.75+rnd*.5))+(s-cs)*sl; roll = (x-cx)*(rnd-.5)*w0*1.4
    r2 = ((x-fx)**2+(s-fs)**2).sqrt(); fr = (r2-(f-P.OPEN)*.9).step(-1, 2, 1., 0.)*en*r2.step(.4, 3.); arg = (r2/4.6-f/7.5)*2*math.pi; hw = (h/1.0).clamp()
    rl, rv = arg.sin()*fr*hw*.20, (arg*1.0+1.3).sin()*fr*hw*.26+w0*.0; isp = kind.step(.4, .6, 1., 0.)
    x = x+rl*(1-isp); h = h+jump*isp+roll*isp+rv*(1-isp)
    sh = env(g, f, P.TEAR-12, P.TEAR-4, P.TEAR+6, P.TEAR+22)*(s-P.S0).step(-14, 4); h = h+(s*2.1+f*1.9).sin()*.10*sh                         # it trembles before it tears
    # boards tear off one after the other and fly past the lens
    q1, q2, q3 = (rnd*97.31)._m("FRACT"), (rnd*53.77)._m("FRACT"), (rnd*31.13)._m("FRACT"); sel = isp*q1.gt(.85)*(cs-3).step(0, .5)*(cs-46).step(0, .5, 1., 0.); t = ((f-(P.OPEN+9+q2*36.+cs*.12)).max(0))*sel; ds, dx = s-cs, x-cx; an, bn = t*(.07+q3*.13), t*(.05+q2*.10); lx, lh = dx*bn.cos(), ds*an.sin()+dx*bn.sin(); rr = (t/9.).min(1)*((q1*41.7)._m("FRACT")-.5)*4.4+t*(q2-.5)*.10; s = cs+ds*an.cos()-t*(.42+q3*.30); x = cx+lx*rr.cos()-lh*rr.sin()+t*(q3-.5)*.24; h = h+lh*rr.cos()+lx*rr.sin()+t*(.36+q2*.10)-t*t*.0052
    se = float(P.SEND)-.5; lo = (cs-(se-44)).step(0, 40)*(rnd*1.7-.35+(cs-(se-30))/60).step(.25, .55)*isp*f.step(842, 872, 0., 1., "SMOOTHERSTEP"); r1, r2_, r3 = (rnd*173.3).sin(), (rnd*297.1).sin(), (rnd*411.7).sin()   # planks come off the end of the coil and hang still in the silence
    ta, tb = lo*r1*2.6, lo*r2_*1.5; ds, dx = s-cs, x-cx; s = cs+ds*ta.cos()+lo*r3*2.5; x = cx+dx*tb.cos()+lo*r2_*5.; h = h+ds*ta.sin()+dx*tb.sin()+lo*(r1*5.+1.)
    k = f*0+((f-(P.TEAR-9)-(s-P.S0)*.075)/17).step(0, 1, 0., 1., "SMOOTHERSTEP"); k = k*(s-P.S0).gt(0)
    oi = node(g, "GeometryNodeObjectInfo", transform_space="ORIGINAL"); g.links.new(I["Table"], oi.inputs[0]); P1, T1, N1, X1 = table_sample(g, oi.outputs["Geometry"], (s-P.S0).max(0)/.1, ("P", "T", "N", "X"))
    P0 = vm(g, "ADD", tuple(P.B0), vm(g, "SCALE", tuple(P.D), s)); pp = lerp3(g, k, P0, P1); nn = nrm(g, lerp3(g, k, tuple(P.N), N1)); xx = nrm(g, lerp3(g, k, tuple(P.EX), X1))
    q = vm(g, "ADD", vm(g, "ADD", pp, vm(g, "SCALE", xx, x)), vm(g, "SCALE", nn, h)); g.links.new(setpos(g, gi.outputs[0], q), go.inputs[0]); return g
def table_object():
    n = len(P.TS); o = mesh("SC_table", P.TP, np.zeros((0, 4), np.int32), attrs={"P": P.TP, "T": P.TT, "N": P.TN, "X": P.TX}); o.hide_render = True; return o
def rings_group():
    """concentric walls of water around Center"""
    g, gi, go, I, _ = gn("SC_rings", [("Center", "v", (0, 0, 0)), ("Start", "f", 745.), ("Wavelength", "f", 16.), ("Period", "f", 8.), ("Height", "f", 2.), ("Fade in", "f", 10.), ("End", "f", 900.), ("Falloff", "f", .004), ("Sharp", "f", 3.)])
    f = now(g); p = pos(g); x, y, z = xyz(g, p); c = xyz(g, I["Center"]); r = ((x-c[0])**2+(y-c[1])**2).sqrt(); en = f.step(I["Start"], I["Start"]+I["Fade in"])*(1-f.step(I["End"]-20, I["End"]))
    n = out(node(g, "ShaderNodeTexNoise", {"Vector": vm(g, "SCALE", p, .02), "Scale": 1., "Detail": 2.}), 0); w = train(g, r+(n-.5)*3., f, I["Wavelength"], I["Period"], I["Start"], I["Sharp"])*en*I["Height"]/(1+r*I["Falloff"])
    sa = node(g, "GeometryNodeStoreNamedAttribute", {"Name": "ring"}, data_type="FLOAT", domain="POINT"); g.links.new(gi.outputs[0], sa.inputs["Geometry"]); put(g, w/I["Height"], sa.inputs["Value"])
    g.links.new(setpos(g, sa.outputs[0], vec(g, x, y, z+w)), go.inputs[0]); return g
def open_group():
    """landscape mouth: position + open * amount, plus a tremor"""
    g, gi, go, I, _ = gn("SC_open", [("Open", "f", 0.), ("Shake", "f", 0.)]); f = now(g); a = nattr(g, "open", "FLOAT_VECTOR"); p = pos(g); L = length(g, a); sh = vec(g, (f*2.9).sin(), (f*3.7+1).sin(), (f*2.3+2).sin())
    g.links.new(setpos(g, gi.outputs[0], vm(g, "ADD", vm(g, "ADD", p, vm(g, "SCALE", a, I["Open"])), vm(g, "SCALE", sh, I["Shake"]))), go.inputs[0]); return g
def band_group():
    """SC_band: a closed ribbon (mesh x = 0..1 along, y,z = unit cross-section) laid along a curve. Used in the world and in the escape piece"""
    g, gi, go, I, S = gn("SC_band", [("Curve", "o", None), ("Width", "f", 60.), ("Thickness", "f", 14.), ("Front", "f", 1.), ("Tip", "f", .08), ("Flow", "f", .5), ("Fold start", "f", .7), ("Fold", "f", 0.), ("Fold length", "f", 60.), ("Face", "v", (0, -1, 0)), ("Use curve normal", "f", 0.), ("Seed", "f", 0.), ("Tail", "f", 0.)])
    f = now(g); s, cy, cz = xyz(g, pos(g)); oi = node(g, "GeometryNodeObjectInfo", transform_space="RELATIVE"); g.links.new(I["Curve"], oi.inputs[0]); L = out(node(g, "GeometryNodeCurveLength")); g.links.new(oi.outputs["Geometry"], L.s.node.inputs[0])
    fr_ = I["Front"]*(1.12)-(out(node(g, "ShaderNodeTexNoise", {"Vector": vec(g, cy*1.9+I["Seed"]*3.7, I["Seed"], 0), "Scale": 1., "Detail": 3.}), 0)-.2).max(0)*.26*I["Front"]*(1-I["Front"]*.6); s1 = s.min(fr_).max(I["Tail"]); tip = (((fr_-s)/I["Tip"]).clamp()*((s-I["Tail"])/I["Tip"]+.0).clamp()*1.).sqrt()
    c = node(g, "GeometryNodeSampleCurve", {"Factor": s1}, mode="FACTOR", use_all_curves=True); g.links.new(oi.outputs["Geometry"], c.inputs[0]); rad = nattr(g, "radius"); put(g, rad, c.inputs["Value"]); w = out(c, 0); cp, ct, cn = out(c, 1), out(c, 2), out(c, 3)
    b = lerp3(g, I["Use curve normal"], nrm(g, vm(g, "CROSS_PRODUCT", ct, I["Face"])), vm(g, "CROSS_PRODUCT", ct, cn)); b = nrm(g, b); n = nrm(g, vm(g, "CROSS_PRODUCT", b, ct)); m = s1*L; fl = f*I["Flow"]
    W = I["Width"]; n1 = out(node(g, "ShaderNodeTexNoise", {"Vector": vec(g, (m-fl)/W*.9, cy*.4+I["Seed"]*7.3, cz*.2), "Scale": 1., "Detail": 3.}), 0)-.5; n2 = out(node(g, "ShaderNodeTexNoise", {"Vector": vec(g, (m-fl)/W*2.0, cy*2.4+I["Seed"]*3.1, cz*.6), "Scale": 1., "Detail": 4.}), 0)-.5
    sg = cy._m("SIGN"); y = (cy+n1*.50*sg+n2*.10)*W*.5*w*tip; z = (cz*(1+n2*1.4)+n1*.8+n2*1.1+(cy*4+I["Seed"]*5+(m-fl)/W*.5).sin()*.22)*I["Thickness"]*.5*w*(tip*.7+.3*tip.gt(0))
    fk = (s1-I["Fold start"]).step(0, .12)*I["Fold"]; z = z+(((m-fl*.6)/I["Fold length"]*2*math.pi).sin())*fk; along = (((m-fl*.6)/I["Fold length"]*2*math.pi).cos())*fk*.35
    q = vm(g, "ADD", vm(g, "ADD", cp, vm(g, "SCALE", ct, along)), vm(g, "ADD", vm(g, "SCALE", b, y), vm(g, "SCALE", n, z))); geo = gi.outputs[0]
    for nm, v in (("m", m), ("cy", cy), ("cz", cz), ("s1", s1)):
        sa = node(g, "GeometryNodeStoreNamedAttribute", {"Name": nm}, data_type="FLOAT", domain="POINT"); g.links.new(geo, sa.inputs["Geometry"]); put(g, v, sa.inputs["Value"]); geo = sa.outputs[0]
    g.links.new(setpos(g, geo, q), go.inputs[0]); return g
def pour_group(Ns):
    """the curtain of sky: every column of the grid runs down its own path (fall, slope, fjord); Front 0..1 = how far, with long drips"""
    g, gi, go, I, _ = gn("SC_pour", [("Table", "o", None), ("Front", "f", 0.), ("Thickness", "f", 16.), ("Flow", "f", 2.), ("Seed", "f", 0.), ("Drips", "f", .16), ("Tail", "f", 0.)]); f = now(g); s, u, ln = nattr(g, "s"), nattr(g, "u"), nattr(g, "len"); idx = out(node(g, "GeometryNodeInputIndex")); col_ = (idx/Ns)._m("FLOOR")
    nz = lambda *v, d=3.: out(node(g, "ShaderNodeTexNoise", {"Vector": vec(g, *v), "Scale": 1., "Detail": d}), 0)-.5
    dr = nz(u*11., I["Seed"], 0, d=2.)*.45+nz(u*46., I["Seed"]+4, 0, d=3.)*.62*(I["Front"].step(.05, .40)*.7+.3)+(nz(u*170., I["Seed"]+9, 0, d=2.).max(0)**1.3)*.9*I["Front"].step(.15, .60); dr = dr+nz(u*38., f*.030, I["Seed"]+77, d=2.)*.10; F = I["Front"]*(1+dr*I["Drips"]*3.4)-I["Drips"]*(1-I["Front"])*.12; s1 = s.min(F).max(0); tip = ((F-s)/.010).clamp().sqrt()
    oi = node(g, "GeometryNodeObjectInfo", transform_space="ORIGINAL"); g.links.new(I["Table"], oi.inputs[0]); i0 = (s1*(Ns-1))._m("FLOOR").min(Ns-2); fr = s1*(Ns-1)-i0; R = []
    for nm in ("P", "n", "q"):
        q = []
        for off in (0, 1): sa = node(g, "GeometryNodeSampleIndex", data_type="FLOAT_VECTOR", domain="POINT", clamp=True); g.links.new(oi.outputs["Geometry"], sa.inputs["Geometry"]); put(g, nattr(g, nm, "FLOAT_VECTOR"), sa.inputs["Value"]); put(g, col_*Ns+i0+off, sa.inputs["Index"]); q.append(out(sa))
        R.append(lerp3(g, fr, *q))
    m = (s1-I["Front"])*760.-f*I["Flow"]; wu = nz(u*7., m*.003, I["Seed"]+20)*.05; a1, a2 = nz((u+wu)*30., m*.0030, I["Seed"], d=2.), nz((u+wu)*120., m*.007, I["Seed"]+2., d=3.); pl = ((u+wu)*85.+a1*3+f*.035).sin(); big = nz((u+wu)*9., m*.0062, I["Seed"]+40, d=2.); fold = ((m*.050)+a1*9+big*14+u*30).sin()*s1.step(.16, .27)*s1.step(.62, .40)*(big*2.4+.5).clamp(); bead = (((F-s)/.022)**2*-1).exp()
    gr_ = s1.step(.02, .30); ht = (a1*2.0+big*2.6+pl*.20+a2*.26)*(.45+.55*gr_)+fold*.50; lnd, rdg, _z = xyz(g, R[2]); stm = nz((u+wu)*42., m*.0016, I["Seed"]+60, d=3.); th = I["Thickness"]*tip*((.55+ht+bead*.75)*(1-lnd)+(.10+ht*.55+stm*2.6-rdg*.85+bead*.8)*lnd*.62)*s.step(.0, .10)
    st = gi.outputs[0]
    for nm, v in (("m", m), ("cz", ht), ("s1", s-I["Tail"]*1.12), ("fr", F-s), ("seed", I["Seed"])):
        sa = node(g, "GeometryNodeStoreNamedAttribute", {"Name": nm}, data_type="FLOAT", domain="POINT"); g.links.new(st, sa.inputs["Geometry"]); put(g, v, sa.inputs["Value"]); st = sa.outputs[0]
    g.links.new(setpos(g, st, vm(g, "ADD", R[0], vm(g, "SCALE", nrm(g, R[1]), th))), go.inputs[0]); return g
def band_mesh(name, n=400, m=48, mat=None, coll=None):
    s = np.linspace(0, 1, n); a = np.linspace(0, 2*np.pi, m, endpoint=False); c, d = np.cos(a), np.sin(a); y = np.sign(c)*np.abs(c)**.55; z = np.sign(d)*np.abs(d)**1.0; V = np.stack([np.repeat(s, m), np.tile(y, n), np.tile(z, n)], 1); i, j = np.mgrid[0:n-1, 0:m]; k = i*m+j; k2 = i*m+(j+1) % m
    return mesh(name, V, np.stack([k, k2, k2+m, k+m], -1).reshape(-1, 4), mat, coll=coll)
def curve(name, pts, rad=None, tilt=None, coll=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("NURBS"); sp.points.add(len(pts)-1); sp.use_endpoint_u = True; sp.order_u = 4; cu.resolution_u = 16
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1.); sp.points[i].radius = rad[i] if rad else 1.; sp.points[i].tilt = tilt[i] if tilt else 0.
    o = bpy.data.objects.new(name, cu); (coll or col()).objects.link(o); o.hide_render = True; return o
TREES = os.path.join(os.path.dirname(ROOT), "eldermere", "modules", "trees_conifer", "lib", "conifers.blend")
def tree_collection(names, lod="far"):
    """conifers of our own earlier film (READ ONLY library, appended = copied into this file), every one normalised to height 1"""
    c = bpy.data.collections.new("SC_trees_"+lod); want = ["conifer_%s_%s" % (n, lod) for n in names]
    with bpy.data.libraries.load(TREES, link=False) as (src, dst): dst.objects = [n for n in want if n in src.objects]; print("TREES", dst.objects, "missing", [n for n in want if n not in src.objects], [n for n in src.objects if lod in n][:12] if len(dst.objects) < len(want) else "")
    for o in dst.objects: o.modifiers.clear(); h = max(1e-3, o.get("height", 0) or max(v[2] for v in o.bound_box)); o.parent = None; o.matrix_world = Matrix.Scale(1/h, 4); o.name = "SC_"+o.name; c.objects.link(o)
    return c
def scatter(name, T, coll_):
    """instances on points: T = x, y, z, size, turn, variant"""
    o = mesh(name, T[:, :3], np.zeros((0, 4), np.int32), attrs={"size": T[:, 3], "turn": T[:, 4], "pick": T[:, 5]}); g, gi, go, I, _ = gn(name); ci = node(g, "GeometryNodeCollectionInfo", {"Separate Children": True, "Reset Children": False}); ci.inputs["Collection"].default_value = coll_; mp = node(g, "GeometryNodeMeshToPoints"); g.links.new(gi.outputs[0], mp.inputs[0])
    ip = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": True}); g.links.new(mp.outputs[0], ip.inputs["Points"]); g.links.new(ci.outputs[0], ip.inputs["Instance"]); put(g, nattr(g, "pick"), ip.inputs["Instance Index"]); put(g, vec(g, 0., 0., nattr(g, "turn")), ip.inputs["Rotation"]); sz = nattr(g, "size"); put(g, vec(g, sz, sz, sz), ip.inputs["Scale"]); g.links.new(ip.outputs[0], go.inputs[0]); modifier(o, g); return o
def ship_mesh(name, mat_h, mat_s, L=16.):
    """small two-masted ship, real length L, waterline z = 0, bow +X"""
    V, F, K = [], [], []
    def add(v, f, k): F.append(np.asarray(f)+sum(len(a) for a in V)); V.append(np.asarray(v, float)); K.extend([k]*len(f))
    xs = np.linspace(-.5, .5, 15); prof = np.array([(0, -.09), (.55, -.05), (.9, .02), (1., .085), (.92, .09), (.85, .07), (0, .07)]); v = []
    for x in xs: b = .125*(1-abs(x*2)**2.6)**.7+.002; sh = .035*(x*2)**2; v += [(x*(1+.06*max(0, z_*8)), y*b, z_+sh*(z_ > 0)) for y, z_ in prof]+[(x*(1+.06*max(0, z_*8)), -y*b, z_+sh*(z_ > 0)) for y, z_ in prof[::-1]]
    n = 14; f = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(14) for j in range(n)]; add(np.array(v)*L, f, 0)
    def rod(p, q, r0, r1, k=0, m=8):
        p, q = np.array(p, float), np.array(q, float); d = P.unit(q-p); a = P.unit(np.cross(d, (0.3, .8, .52))); b = np.cross(d, a); t = np.linspace(0, 2*np.pi, m, endpoint=False); c = np.outer(np.cos(t), a)+np.outer(np.sin(t), b); add(np.concatenate([p+c*r0, q+c*r1])*L, [(i, (i+1) % m, m+(i+1) % m, m+i) for i in range(m)], k)
    for x, h in ((.17, .92), (-.17, .84)):
        rod((x, 0, .05), (x-.02, 0, h), .012, .005)
        for z_, w in ((.40, .25), (.60, .20), (.76, .14)): z2 = z_*h/.92; rod((x+.012, -w, z2), (x+.012, w, z2), .006, .006); rod((x+.014, -w*.94, z2-.018), (x+.014, 0, z2-.03), .012, .022, 1); rod((x+.014, w*.94, z2-.018), (x+.014, 0, z2-.03), .012, .022, 1)
    rod((.44, 0, .11), (.72, 0, .22), .010, .004); o = mesh(name, np.concatenate(V), np.concatenate(F), None, smooth=False); o.data.materials.append(mat_h); o.data.materials.append(mat_s); o.data.polygons.foreach_set("material_index", np.array(K, np.int32)); return o
# ---------------------------------------------------------------- the bridge mesh, straight, local (x across, y = s along, z over the deck)
def box(c, d, bev, rng=None, jit=0.):
    """bevelled box: 24 vertices"""
    hx, hy, hz = d[0]/2, d[1]/2, d[2]/2; b = min(bev, hx*.6, hz*.6); v = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): v += [(sx*hx, sy*(hy-b), sz*(hz-b)), (sx*(hx-b), sy*hy, sz*(hz-b)), (sx*(hx-b), sy*(hy-b), sz*hz)]
    return np.array(v)+np.array(c)
_BF = None
def box_faces():
    global _BF
    if _BF is None:
        import bmesh; b = bmesh.new()
        for q in box((0, 0, 0), (2, 2, 2), .3): b.verts.new(q)
        b.verts.index_update(); b.verts.ensure_lookup_table(); r = bmesh.ops.convex_hull(b, input=list(b.verts)); bmesh.ops.dissolve_limit(b, angle_limit=.05, verts=b.verts, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.recalc_face_normals(b, faces=b.faces); _BF = np.array([[v.index for v in f.verts] for f in b.faces]); b.free()
    return _BF
def bridge_mesh(name, s0=-92., s1=None, seed=3, wl=-2.62, wr=1.07, post=2.35, mat=None, coll=None, rail_mat=None):
    s1 = s1 or P.SEND-.5; rng = np.random.default_rng(seed); V, F, PC, K, RND, DIM = [], [], [], [], [], []; bf = box_faces(); n = 0
    def add(v, f, pc, kind, r, dim=(0, 0, 0)):
        nonlocal n; DIM.append(np.repeat([dim], len(v), 0)); V.append(v); F.append(f+n); PC.append(np.repeat([pc], len(v), 0)); K.append(np.full(len(v), kind, np.float32)); RND.append(np.full(len(v), r)); n += len(v)
    x = wl
    while x < wr-.08:                                                    # planks lie along the bridge like in the picture, 1.7 to 2.6 m, each one its own key
        w = rng.uniform(.17, .235); w = min(w, wr-x); s = s0+rng.uniform(-2, 0)
        while s < s1:
            l = rng.uniform(1.7, 2.6); l = min(l, s1-s+.01); r = rng.random(); segs = 5; c = (x+w/2, s+l/2, -.03+rng.normal()*.004); v = box((0, 0, 0), (w-.014, l-.012, .058), .007)
            t = rng.normal()*.004; v[:, 2] += v[:, 0]*rng.normal()*.03; v[:, 0] += v[:, 1]*rng.normal()*.002; add(v+np.array(c), bf, (c[0], c[1], 0), 0., r, (w, l, 0)); s += l
        x += w
    m = 0
    def beam(xc, hc, w, h, L=3.0, kind=1.):                               # rails and stringers: many short rings so that they bend
        nonlocal n; ss = np.arange(s0, s1, .22); b = .012; pr = np.array([(-w/2, -h/2+b), (-w/2, h/2-b), (-w/2+b, h/2), (w/2-b, h/2), (w/2, h/2-b), (w/2, -h/2+b), (w/2-b, -h/2), (-w/2+b, -h/2)]); k = len(pr); v = np.zeros((len(ss), k, 3)); v[:, :, 0] = xc+pr[:, 0]; v[:, :, 1] = ss[:, None]; v[:, :, 2] = hc+pr[:, 1]
        i, j = np.mgrid[0:len(ss)-1, 0:k]; a = i*k+j; c = i*k+(j+1) % k; q = np.stack([a, a+k, c+k, c], -1).reshape(-1, 4); f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); v = v.reshape(-1, 3); add(v, f, (xc, 0, 0), kind, rng.random())
    for xr in (wr-.12, wl+.12):
        beam(xr, .93, .15, .065); beam(xr, .56, .055, .14); beam(xr, .22, .05, .13)
        for s in np.arange(s0+.8, s1, post): add(box((xr, s, .42), (.11, .11, .98), .012), bf, (xr, s, 0), 2., rng.random())
    for xs in np.linspace(wl+.3, wr-.3, 4): beam(xs, -.21, .16, .28)
    for s in np.arange(s0+.4, s1, post): add(box(((wl+wr)/2, s, -.42), (wr-wl+.3, .2, .16), .015), bf, ((wl+wr)/2, s, 0), 1., rng.random())
    V = np.concatenate(V); o = mesh(name, V, np.concatenate(F), mat, smooth=False, attrs={"pc": np.concatenate(PC), "kind": np.concatenate(K), "rnd": np.concatenate(RND), "loc": V, "dim": np.concatenate(DIM)}, coll=coll); return o

def ember_group():
    """glowing ash that climbs through the air, hangs still when the silence comes and is sucked into the mouth at the second scream. Attributes c (home), rnd"""
    g, gi, go, I, _ = gn("SC_embers", [("Target", "v", (0, 0, 0))]); f = now(g); p, c, r = pos(g), nattr(g, "c", "FLOAT_VECTOR"), nattr(g, "rnd"); k = (f-850).max(0).min(18); t = f.min(868)-k*k/36.; w = (t-810.)
    a, b_ = (r*61.7).sin(), (r*37.3).cos(); d = vec(g, (t*.11+r*40).sin()*1.1+w*a*.05, (t*.09+r*70).sin()*1.1+w*b_*.05, w*(.10+.16*(r*19.1)._m("FRACT"))); c1 = vm(g, "ADD", c, d); s = ((f-P.SCREAM2-(r*7.7)._m("FRACT")*7)/9.).step(0, 1, 0., 1., "SMOOTHSTEP"); c2 = lerp3(g, s*s, c1, I["Target"])
    on = f.step(792, 806)*(1-s.step(.8, 1.)); q = vm(g, "ADD", c2, vm(g, "SCALE", vm(g, "SUBTRACT", p, c), on)); g.links.new(setpos(g, gi.outputs[0], q), go.inputs[0]); return g

def bird_group():
    """gulls: gliding slowly in the silence, scattered by the second scream. Attributes c (home), dir, w (-1..1 wing), ph"""
    g, gi, go, I, _ = gn("SC_birds", [("Center", "v", (0, 0, 0))]); f = now(g); p, c, d = pos(g), nattr(g, "c", "FLOAT_VECTOR"), nattr(g, "dir", "FLOAT_VECTOR"); w, ph = nattr(g, "w"), nattr(g, "ph"); sc = ((f-P.SCREAM2-2)/26.).max(0)**1.5
    beat = (f*(.42+sc*.5)+ph*40).sin(); gl = ((f*.035+ph*17).sin()).step(-.2, .5)*(1-sc.step(0, .1)); fl = beat*(1-gl)*.55+gl*.16; aw = w.abs(); z = aw*fl+(aw-.45).max(0)*(fl*.5-.18)
    t = f-870.; away = nrm(g, vm(g, "SUBTRACT", c, I["Center"])); q = vm(g, "ADD", vm(g, "ADD", p, vm(g, "SCALE", d, t*.20+(t*.05+ph*9).sin()*1.2)), vm(g, "ADD", vec(g, 0., 0., z*1.1+(t*.07+ph*21).sin()*.8), vm(g, "SCALE", away, sc*70.))); g.links.new(setpos(g, gi.outputs[0], q), go.inputs[0]); return g
