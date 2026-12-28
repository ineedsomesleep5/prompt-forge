"""WAVE spray: point clouds of real drops. bound(): drops that hang round a moving mesh. fly(): drops with drag, wind and gravity, worked out from the frame number."""
from wv_lib import *
def _pts(n, t, geom, sel, rad, mat_):
    p = n("GeometryNodeMeshToPoints", out=None); t.links.new(geom, p.inputs["Mesh"]); n.put(p.inputs["Radius"], rad)
    if sel is not None: n.put(p.inputs["Selection"], sel)
    s = n("GeometryNodeSetMaterial", out=None); t.links.new(p.outputs[0], s.inputs["Geometry"]); s.inputs["Material"].default_value = mat_; return s.outputs[0]
def _cloud(name, P, c, **at_):
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co", np.asarray(P, np.float32).ravel()); [attr(me, k, v) for k, v in at_.items()]; me.update(); return obj(name, me, c)
def bound(name, src, vi, off, r, mat_, c, fade=None):
    """src: moving mesh object, vi: vertex of src each drop belongs to, off: offset in metres, r: radius. fade = [(frame, k)...] scales the radius"""
    o = _cloud(name, off, c, vi=np.asarray(vi, float), r=r); t, n, g = gn(name); oi = n("GeometryNodeObjectInfo", out=None, transform_space="RELATIVE"); oi.inputs["Object"].default_value = src
    s = n("GeometryNodeSampleIndex", out=None, data_type="FLOAT_VECTOR", domain="POINT"); t.links.new(oi.outputs["Geometry"], s.inputs["Geometry"]); t.links.new(n("GeometryNodeInputPosition"), s.inputs["Value"]); t.links.new(n("FunctionNodeFloatToInt", nattr(n, "vi", False), rounding_mode="ROUND"), s.inputs["Index"])
    sp = n("GeometryNodeSetPosition", out=None); t.links.new(g, sp.inputs["Geometry"]); n.put(sp.inputs["Offset"], s.outputs[0]); rad = nattr(n, "r", False)
    if fade: v = n("ShaderNodeValue"); n.last.name = "WV_fade"; key(t, 'nodes["WV_fade"].outputs[0].default_value', *zip(*fade)); rad = n.m("MULTIPLY", rad, v)
    gnout(n, _pts(n, t, sp.outputs[0], n.m("GREATER_THAN", rad, .004), rad, mat_)); addgn(o, t); return o
def fly(name, p0, v0, t0, life, r, mat_, c, vt=(-9., 0., -7.), k=.9, loop=True, drift=(0, 0, 0), stop=None, dup=1, dj=(0., 0.)):
    """p0 metres, v0 m/s, t0 birth frame, life frames, vt = speed at the end (wind and fall), k = drag per second. loop: born again and again. stop = [(frame, seconds)...] own clock instead of the film's"""
    o = _cloud(name, p0, c, v0=v0, t0=t0, life=life, r=r); t, n, g = gn(name); fr = n("GeometryNodeInputSceneTime", out=None).outputs["Frame"]
    if stop: fr = n("ShaderNodeValue"); n.last.name = "WV_clock"; key(t, 'nodes["WV_clock"].outputs[0].default_value', *zip(*stop))
    v0_ = nattr(n, "v0")
    if dup > 1:                                 # every stored drop becomes dup drops, scattered by dj = (metres, metres per second)
        de = n("GeometryNodeDuplicateElements", out=None, domain="POINT"); t.links.new(g, de.inputs["Geometry"]); de.inputs["Amount"].default_value = dup; g = de.outputs[0]
        pick = lambda c, nm: ([q for q in c if q.enabled and q.name == nm] or [c[nm]])[0]
        def rnd(seed, k): x = n("FunctionNodeRandomValue", out=None, data_type="FLOAT_VECTOR"); pick(x.inputs, "Min").default_value = (-k,)*3; pick(x.inputs, "Max").default_value = (k,)*3; pick(x.inputs, "Seed").default_value = seed; return pick(x.outputs, "Value")
        jp = rnd(1, dj[0]); v0_ = n.v("ADD", v0_, rnd(2, dj[1]))
    a = n.m("SUBTRACT", fr, nattr(n, "t0", False)); lf = nattr(n, "life", False); a = n.m("FLOORED_MODULO", a, lf) if loop else a; s = n.m("DIVIDE", a, 30.); q = n.m("DIVIDE", a, lf); e = n.m("DIVIDE", n.m("SUBTRACT", 1., n.m("EXPONENT", n.m("MULTIPLY", s, -k))), k)
    d = n.v("ADD", n.sc(n.v("SUBTRACT", v0_, vt), e), n.sc(vt, s)); d = n.v("ADD", d, n.sc(drift, n.m("DIVIDE", fr, 30.))) if any(drift) else d
    if dup > 1: d = n.v("ADD", d, jp)
    sp = n("GeometryNodeSetPosition", out=None); t.links.new(g, sp.inputs["Geometry"]); n.put(sp.inputs["Offset"], d); rad = n.m("MULTIPLY", nattr(n, "r", False), n.m("MULTIPLY", n.mr(q, 0., .06), n.mr(q, 1., .72)))
    gnout(n, _pts(n, t, sp.outputs[0], n.m("MULTIPLY", n.m("GREATER_THAN", q, 0.), n.m("LESS_THAN", q, 1.)), rad, mat_)); addgn(o, t); return o
def powr(R, n, a, b, p=2.4):
    """radii between a and b, many small ones"""
    u = R.random(n); return (a**(1-p)+u*(b**(1-p)-a**(1-p)))**(1/(1-p))
def around(V, F, n, R, spread, tip=None, s=None):
    """n drops round a tube mesh: vertex index and offset. spread: metres; tip: weight towards s = 1"""
    w = np.ones(len(V)) if tip is None else .15+np.asarray(s)**tip; vi = R.choice(len(V), n, p=w/w.sum()); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b-a, c-a); N_ = np.zeros_like(V); [np.add.at(N_, F[:, i], fn) for i in range(4)]; N_ = nrm(N_); return vi, N_[vi]*(np.abs(R.normal(0, 1, n))**1.6*spread)[:, None]+R.normal(0, .35*spread, (n, 3))
def still(name, P, r, mat_, c, off=None, keys=None):
    """drops that stand still; with off and keys = [(frame, 1..0)] they first fly there from P+off"""
    o = _cloud(name, P, c, r=r, **({} if off is None else dict(off=off))); t, n, g = gn(name)
    if off is not None: v = n("ShaderNodeValue"); n.last.name = "WV_rise"; key(t, 'nodes["WV_rise"].outputs[0].default_value', *zip(*keys)); sp = n("GeometryNodeSetPosition", out=None); t.links.new(g, sp.inputs["Geometry"]); n.put(sp.inputs["Offset"], n.sc(nattr(n, "off"), v)); g = sp.outputs[0]
    gnout(n, _pts(n, t, g, None, nattr(n, "r", False), mat_)); addgn(o, t); return o
def swirl(name, d, m, mat_, c):
    """drops torn off the foam arms of the whirlpool: they turn with it and hang just over its funnel (same turning and depth as the pool)"""
    o = _cloud(name, np.zeros((m, 3)), c, rr=d["rr"][:m], th=d["th"][:m], h=d["h"][:m], r=d["r"][:m]); t, n, g = gn(name); T_ = n.m("DIVIDE", n("GeometryNodeInputSceneTime", out=None).outputs["Frame"], 30.); rr = nattr(n, "rr", False)
    a = n.m("MULTIPLY", n.m("SUBTRACT", nattr(n, "th", False), n.m("MULTIPLY", n.m("SUBTRACT", T_, 13.), n.m("ADD", .07, n.m("DIVIDE", 4.6, n.m("ADD", rr, 12.))))), 6.2831853); dp = n("ShaderNodeValue"); n.last.name = "WV_depth"; key(t, 'nodes["WV_depth"].outputs[0].default_value', np.arange(366, 396, 3), [float(smooth(368, 393, f)) for f in np.arange(366, 396, 3)])
    z = n.m("ADD", n.m("DIVIDE", n.m("MULTIPLY", dp, -92*(1+(14/74)**1.7)), n.m("ADD", 1., n.m("POWER", n.m("DIVIDE", rr, 74.), 1.7))), n.m("MULTIPLY", nattr(n, "h", False), dp)); sp = n("GeometryNodeSetPosition", out=None); t.links.new(g, sp.inputs["Geometry"]); n.put(sp.inputs["Offset"], n("ShaderNodeCombineXYZ", n.m("MULTIPLY", rr, n.m("COSINE", a)), n.m("MULTIPLY", rr, n.m("SINE", a)), z))
    gnout(n, _pts(n, t, sp.outputs[0], None, n.m("MULTIPLY", nattr(n, "r", False), dp), mat_)); addgn(o, t); return o
