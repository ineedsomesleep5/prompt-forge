"""beats of the opening: crown of spray, lens drops, furniture in the flood, side pictures that wake up, the boat.  Owner: hall"""
from hall_water import *
from hall_water import _gn
import bmesh, importlib
def key_vis(o, spans):
    """visible only in [(first, last), ...]"""
    F = sorted({-31, *[a for a, b in spans], *[b+1 for a, b in spans]})
    for f in F: h = not any(a <= f <= b for a, b in spans); o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    gate.set_interp(o, "CONSTANT", "hide")
def key_path(o, fn, f0, f1, step=1):
    """fn(f) -> (loc, quaternion, scale)"""
    o.rotation_mode = "QUATERNION"; prev = None
    for f in range(f0, f1+1, step):
        l, q, s = fn(f); q = q.copy()
        if prev is not None and prev.dot(q) < 0: q.negate()
        prev = q; o.location = l; o.rotation_quaternion = q; o.scale = (s,)*3 if not hasattr(s, "__len__") else s
        for d in ("location", "rotation_quaternion", "scale"): o.keyframe_insert(d, frame=f)
    gate.set_interp(o, "LINEAR", "location"); gate.set_interp(o, "LINEAR", "rotation"); gate.set_interp(o, "LINEAR", "scale")
from mathutils import Quaternion
# ---------------------------------------------------------------- crown of spray: closed form, millions of drops in fingers
T_HIT = 1.36
def crown_points(n=1_100_000, seed=3, jets=90):
    r = np.random.default_rng(seed); a = r.uniform(0, 2*np.pi, jets); R = r.uniform(.4, 1., jets)**.5; sg = r.choice((-1, 1), jets); bx = sg*r.uniform(2.6, 8.8, jets); by = r.uniform(-31, -9, jets); up = r.uniform(7, 24, jets)*(.75+.35*np.abs(bx)/8.8); ox = sg*r.uniform(.3, 3.2, jets); oy = r.normal(0, 2.4, jets)-1.; w = up**1.3*r.uniform(.4, 1.3, jets); j = r.choice(jets, n, p=w/w.sum())
    u = r.random(n)**.75; wd = .10+.55*r.random(jets)[j]*(1-u)**.5; P0 = np.stack([bx[j]+r.normal(0, 1, n)*wd, by[j]+r.normal(0, 1, n)*wd, np.full(n, .1)], 1); k = u*(1+.05*r.normal(0, 1, n)); sw = np.sin(u*7+a[j]*5)*.10*up[j]*.35
    V = np.stack([ox[j]*k+sw*np.cos(a[j]*3)+r.normal(0, .55, n), oy[j]*k+sw*np.sin(a[j]*3)+r.normal(0, .55, n), up[j]*k+r.normal(0, .5, n)], 1); t0 = T_HIT+r.uniform(0, .10, n)+.05*R[j]; rad = .004+.016*r.random(n)**5+.05*(r.random(n) < .010)*r.random(n)**2
    me = bpy.data.meshes.new(P+"crown"); me.vertices.add(n); me.vertices.foreach_set("co", P0.astype(np.float32).ravel())
    for k_, d in (("rad", rad), ("t0", t0)): me.attributes.new(k_, "FLOAT", "POINT").data.foreach_set("value", d.astype(np.float32))
    me.attributes.new("v0", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", V.astype(np.float32).ravel()); me.materials.append(m_foamdrop()); return me
def add_crown(c, n=1_100_000):
    b = obj(P+"crown", crown_points(n), c); g, gi, go = _gn(P+"crown_fly"); T = curve_value(g, "tau", tau, 30, 125)-gattr(g, "t0"); p0 = out(node(g, "GeometryNodeInputPosition")); v = gattr(g, "v0", "FLOAT_VECTOR"); age = T.max(0); dr = (1-(age*-.42).exp())*(1/.42); p = vm(g, "ADD", vm(g, "ADD", p0, vm(g, "SCALE", v, dr)), vec(g, 0, 0, age*age*-4.2)); z = xyz(g, p)[2]
    st = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], st.inputs[0]); put(g, p, st.inputs["Position"]); de = node(g, "GeometryNodeDeleteGeometry", {0: st.outputs[0]}); bad = node(g, "FunctionNodeBooleanMath", operation="OR"); put(g, T.gt(0)._m("SUBTRACT", 1)._m("ABSOLUTE").gt(.5), bad.inputs[0]); put(g, (z*-1).gt(0), bad.inputs[1]); g.links.new(bad.outputs[0], de.inputs["Selection"])
    mp = node(g, "GeometryNodeMeshToPoints"); g.links.new(de.outputs[0], mp.inputs["Mesh"]); put(g, gattr(g, "rad"), mp.inputs["Radius"]); g.links.new(drop_skin(g, mp.outputs[0]), go.inputs[0]); b.modifiers.new("fly", "NODES").node_group = g; key_vis(b, [(36, 112)]); return b
# ---------------------------------------------------------------- drops like lenses
def drop_meshes(n=6, seed=2):
    L = []; r = np.random.default_rng(seed)
    for i in range(n):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1.); c = r.normal(0, 1, (4, 3)); a = r.uniform(.03, .13, 4)*(1. if i else .3); sx = [1., 1.3, .80, 1.6, 1.15, 1.4][i % 6]
        for v in b.verts: d = v.co.normalized(); k = 1+sum(a[q]*math.cos((q+2)*math.acos(max(-1, min(1, float(np.dot(d, c[q]/np.linalg.norm(c[q]))))))) for q in range(4)); k *= 1+.35*max(0., d.z)**3*(sx > 1.2); v.co = Vector((d.x*k/sx**.5, d.y*k/sx**.5, d.z*k*sx))
        me = bpy.data.meshes.new(P+"drop_%d" % i); b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(m_drop()); L.append(me)
    return L
def add_lens_drops(c, axis, n=95, seed=11, f0=44, f1=88, yr=(-24.6, -15.)):
    """axis(y) -> (x, z) of the camera path; no drop comes nearer than .33 m + its radius"""
    r = np.random.default_rng(seed); M = drop_meshes(); L = []; tc = tau(64)
    for i in range(n):
        R = float(np.clip(.010*np.exp(r.exponential(.62)), .010, .058)); y = r.uniform(*yr); a = r.uniform(0, 2*np.pi); d = .55+R*9.+abs(r.normal(0, 1.2)); x, z = axis(y); P1 = Vector((x+math.cos(a)*d, y, max(.5, z+math.sin(a)*d*1.1))); V = Vector((r.normal(0, 1.)+math.cos(a)*1.2, r.normal(-.6, 1.2), r.normal(1.8, 1.6))); ax = Vector(r.normal(0, 1, 3)).normalized(); w = r.uniform(-4, 4); o = obj(P+"lens_%d" % i, M[i % len(M)], c); q0 = Quaternion(ax, r.uniform(0, 6))
        def fn(f, P1=P1, V=V, ax=ax, w=w, q0=q0, R=R): t = tau(f)-tc; return P1+V*t+Vector((0, 0, -4.9*t*t)), Quaternion(ax, w*t+f*.012) @ q0, R*min(1, max(0.001, (f-f0+1)/8))
        key_path(o, fn, f0, f1); key_vis(o, [(f0, f1)]); L.append(o)
    return L
# ---------------------------------------------------------------- furniture
def front_time(y): return .72-y*.028 if y > -23 else 1.36+(-23-y)/14.
def swept(home, rot, seed, heavy=1.):
    """tau -> (loc, quat, 1): stands still until the flood comes, is thrown, then rides on it"""
    r = np.random.default_rng(seed); t0 = front_time(home[1])+r.uniform(0, .08); V = Vector((r.normal(0, 2.6) if abs(home[0]) > 1 else r.choice((-1, 1))*r.uniform(4.5, 7), -r.uniform(7, 13)/heavy**.3, r.uniform(4, 10.5)/heavy**.4)); ax = Vector(r.normal(0, 1, 3)+np.array([1.2, 0, 0])).normalized(); w = r.uniform(3, 8)*r.choice((-1, 1))/heavy**.5; q0 = rot.copy(); h = r.uniform(.7, 1.3); ph = r.uniform(0, 6)
    def fn(t):
        d = t-t0
        if d <= 0: return Vector(home), q0, 1.
        p = Vector(home)+V*d+Vector((0, 0, -4.9*d*d)); u = min(1, d/1.3)
        if p.z < h or d > V.z/4.9*.9+.35: k = min(1, max(0, (d-V.z/9.8)/.45)); z = h+.28*math.sin(3.1*d+ph)+.12*math.sin(7*d+ph*2); p.z = max(z, p.z) if k < 1 else z; p.z = p.z if k >= 1 else max(z*k+p.z*(1-k), .15)
        p.x = max(-9.1, min(9.1, p.x)); return p, Quaternion(ax, w*(d if d < 1 else 1+.35*(d-1))) @ q0, 1.
    return fn
def sweep_furniture(H, clock=tau, f0=1, f1=150):
    i = 0
    for grp, hv in (("bench", 2.4), ("post", 1.), ("rope", .8)):
        for o in H[grp]:
            i += 1
            if o.location.y < -52: continue
            fn = swept(o.location.copy(), o.rotation_euler.to_quaternion(), i, hv); key_path(o, lambda f: fn(clock(f)), f0, f1, 1)
# ---------------------------------------------------------------- sunflowers
@cached
def m_petal():
    m, nt = mat("petal"); uv = out(node(nt, "ShaderNodeTexCoord"), 2); u, v, _ = xyz(nt, uv); n = noise(nt, vec(nt, u*2, v*26), 3., 4.); c = mix(nt, u.step(.0, .55), (.62, .16, .008), (.95, .50, .015)); c = vm(nt, "SCALE", c, n.step(.2, .8, .72, 1.12)); s = pbsdf(nt, Base_Color=c, Roughness=.55, Normal=bump(nt, n, .35, .012)); t = node(nt, "ShaderNodeBsdfTranslucent", {0: vm(nt, "MULTIPLY", c, (1.1, .85, .4))}); mx = node(nt, "ShaderNodeMixShader", {0: .38, 1: s.outputs[0], 2: t.outputs[0]}); o = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]; nt.links.new(mx.outputs[0], o.inputs[0]); return m
@cached
def m_green():
    m, nt = mat("green"); p = opos(nt); n = noise(nt, p, 6., 5.); pbsdf(nt, Base_Color=mix(nt, n, (.035, .075, .012), (.13, .20, .035)), Roughness=.6, Sheen_Weight=.4, Normal=bump(nt, noise(nt, p, 45., 4.), .5, .01)); return m
@cached
def m_seed():
    m, nt = mat("seed"); r = xyz(nt, opos(nt)); d = (r[0]*r[0]+r[1]*r[1]).sqrt(); n = noise(nt, opos(nt), 30., 3.); pbsdf(nt, Base_Color=mix(nt, (d+(n-.5)*.1).step(.10, .42), (.030, .034, .008), mix(nt, n, (.10, .035, .006), (.42, .17, .015))), Roughness=.8); return m
def flower_mesh(name, seed=0, lod=0):
    """sunflower head, radius about 1 with petals, looks to +z, centre of the disc = origin"""
    r = np.random.default_rng(seed); parts = []; mi = []; uv = []
    def pt(L, W, nu, nv, tw): u = np.linspace(0, 1, nu)[:, None]; v = np.linspace(-1, 1, nv)[None]; w = W*np.sin(np.pi*np.clip(u, 0, 1)**.70*.97+.03)**.8; y = v*w; x = L*u+0*v; z = L*(.16*np.sin(u*2.6)-.30*u**2.4*tw)+.35*np.abs(y)*(1-.6*u)+.012*L*np.cos(v*9)*u; return np.stack([x+0*y, y, z+0*y], -1).reshape(-1, 3), frame._grid(nu, nv), np.stack([np.broadcast_to(u, z.shape), np.broadcast_to(v*.5+.5, z.shape)], -1).reshape(-1, 2)
    nu, nv = (12, 7) if lod == 0 else (6, 4)
    for ring, (n, L, t0) in enumerate(((21, .60, .10), (21, .54, .42), (17, .44, .70))):
        for k in range(n):
            v, f, q = pt(L*r.uniform(.82, 1.12), r.uniform(.075, .10), nu, nv, r.uniform(.2, 1.5)); a = 2*np.pi*(k+.5*ring+r.uniform(-.25, .25))/n; p = frame._tr((v, f, np.zeros(len(v))), rot=0, tilt=t0+r.uniform(-.12, .16)); p = frame._tr((p[0]+np.array([.40, 0, .02*ring]), p[1], p[2]), rot=a); parts.append(p); mi += [0]*len(f); uv.append(q)
    N = 900 if lod == 0 else 160; ga = np.pi*(3-5**.5); bv, bf, bc = frame.ball(1., 2, 2.2)
    for k in range(N): rr = .45*np.sqrt((k+.5)/N); a = k*ga; h = .10*(1-(rr/.45)**2)+.05*np.exp(-((rr-.33)/.06)**2)+r.uniform(-.006, .006); s = .0115*(1 if lod == 0 else 2.2)*(.8+.7*rr/.45); parts.append((bv*s+np.array([rr*np.cos(a), rr*np.sin(a), h]), bf, bc)); mi += [1]*len(bf); uv.append(np.zeros((len(bv), 2)))
    nu, nv = 8, 40; u = np.linspace(0, 1, nu)[:, None]; a = np.linspace(0, 2*np.pi, nv)[None]; rd = .47*np.sin(np.pi*(.5-.5*u))**.5+.05; z = .03-.26*u; parts.append((np.stack([rd*np.cos(a), rd*np.sin(a), z+0*a], -1).reshape(-1, 3), frame._grid(nu, nv), np.zeros(nu*nv))); mi += [2]*len(frame._grid(nu, nv)); uv.append(np.zeros((nu*nv, 2)))
    for k in range(18): v, f, q = pt(.30, .07, 6, 4, 1.8); p = frame._tr((v, f, np.zeros(len(v))), tilt=-.35); p = frame._tr((p[0]+np.array([.38, 0, -.06]), p[1], p[2]), rot=2*np.pi*k/18); parts.append(p); mi += [2]*len(f); uv.append(q)
    v, f, c = frame._cat(parts); me = frame._to_mesh(name, v, f, c, [m_petal(), m_seed(), m_green()], mi); l = me.uv_layers.new(name="UVMap"); q = np.concatenate(uv).astype(np.float32); l.data.foreach_set("uv", q[np.asarray(f).ravel()].ravel()); return me
def stem_mesh(name, R, ang=1.75, th=.085, seed=0):
    """an arc of a circle of radius R round the local y axis, ends at angle 0 (x = R), with leaves"""
    r = np.random.default_rng(seed); n, k = 48, 10; parts = []; a = np.linspace(-ang, 0, n)[:, None]; b = np.linspace(0, 2*np.pi, k+1)[None]; rr = R+th*np.cos(b); parts.append((np.stack([rr*np.cos(a), th*np.sin(b)+0*a, rr*np.sin(a)], -1).reshape(-1, 3), frame._grid(n, k+1), np.zeros(n*(k+1))))
    for i in range(4):
        t = -ang*(.12+.2*i); u = np.linspace(0, 1, 14)[:, None]; v = np.linspace(-1, 1, 9)[None]; Lf = r.uniform(.8, 1.2); w = .42*Lf*np.sin(np.pi*u**.6*.98+.02)**.9; x = Lf*u+0*v; y = v*w; z = .25*np.sin(u*2.5)-.35*u**2+.25*np.abs(y); q = frame._tr((np.stack([x, y, z+0*y], -1).reshape(-1, 3), frame._grid(14, 9), np.zeros(14*9)), rot=(1 if i % 2 else -1)*1.3+r.uniform(-.4, .4), tilt=.3); c, s = math.cos(t), math.sin(t); V = q[0]; V = np.stack([V[:, 2], V[:, 1], V[:, 0]], 1); parts.append((np.stack([c*(R+V[:, 0])-s*V[:, 2], V[:, 1], s*(R+V[:, 0])+c*V[:, 2]], 1), q[1], q[2]))
    v, f, c = frame._cat(parts); return frame._to_mesh(name, v, f, c, [m_green()])
def add_sunflowers(H, c, t_wake=80, clock=None, f1=150, size=1.):
    """they shoot out of their picture on arcs"""
    root = H["pic_sunflowers"]; HM = [flower_mesh(P+"sunfl_%d" % i, i) for i in range(3)]; S = [stem_mesh(P+"stem_%d" % i, R, seed=i) for i, R in enumerate((2.2, 3.0, 3.9))]; r = np.random.default_rng(6); L = []
    for i in range(13):
        k = i % 3; R = (2.2, 3.0, 3.9)[k]; az = 2*np.pi*i/13+r.uniform(-.2, .2); e = obj(P+"sf_%d" % i, None, c, (math.cos(az)*.7, math.sin(az)*.9+.2, -.12)); e.parent = root; e.scale = (size,)*3; hd = r.uniform(.62, 1.0); t0 = t_wake+r.uniform(0, 9)
        # local: z = out of the wall; the arc starts perpendicular to the wall and bends to the azimuth
        B = Matrix.Rotation(az, 4, "Z"); st = obj(P+"sf_stem_%d" % i, S[k], c); st.parent = e; h = obj(P+"sf_head_%d" % i, HM[i % 3], c); h.parent = st; h.location = (R, 0, 0); h.rotation_euler = (0, math.radians(-12), 0); h.scale = (hd,)*3
        def fn(f, t0=t0, R=R, B=B, amax=r.uniform(.95, 1.45), ph=r.uniform(0, 6)):
            u = min(1, max(0, (f-t0)/17.)); g = 1-(1-u)**3; g = g+.09*math.sin(u*9)*(1-u); a = amax*g+.02*math.sin(f*.23+ph)*g; M = B @ Matrix.Translation((R, 0, 0)) @ Matrix(((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Rotation(-a, 4, "Y"); return M.to_translation(), M.to_quaternion(), 1.
        key_path(st, fn, t_wake-1, min(f1, t_wake+45)); key_vis(st, [(t_wake, f1)]); key_vis(h, [(t_wake, f1)]); L += [st, h]
    return L
# ---------------------------------------------------------------- any thrown matter by formula: water off the boat, sparks of the stars
@cached
def m_spark(kind="gold"):
    C = {"gold": (1., .50, .10), "red": (1., .16, .03), "white": (1., .85, .55)}[kind]; m, nt = mat("spark"); e = node(nt, "ShaderNodeEmission", {0: (*C, 1), 1: 7.}); node(nt, "ShaderNodeOutputMaterial", {0: e.outputs[0]}); return m
def ballistic(name, c, P0, V, fb, rad, life, material, spans, grav=9.81, drag=.35, shrink=True, clock=None, amax=.0062, clear=.0105, thin=None, vary=False, free=None):
    """points: born at film frame fb at P0 with velocity V (m/s), age in seconds; clock(f) = own time (then fb is in the same units, seconds)"""
    n = len(P0); me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(P0, np.float32).ravel())
    for k, d in (("rad", rad), ("fb", fb), ("life", life)): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.broadcast_to(np.asarray(d, np.float32), (n,)).copy())
    me.attributes.new("v0", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(V, np.float32).ravel()); me.materials.append(material); b = obj(name, me, c); g, gi, go = _gn(name)
    fr = E(g, node(g, "GeometryNodeInputSceneTime").outputs["Frame"]) if clock is None else curve_value(g, "clock", *clock); a = (fr-gattr(g, "fb"))*(1/30. if clock is None else 1.); lf = gattr(g, "life"); v = gattr(g, "v0", "FLOAT_VECTOR"); ag = a.max(0); dr = (1-(ag*-drag).exp())*(1/drag); p = vm(g, "ADD", vm(g, "ADD", out(node(g, "GeometryNodeInputPosition")), vm(g, "SCALE", v, dr)), vec(g, 0, 0, ag*ag*(-.5*grav))); z = xyz(g, p)[2]
    st = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], st.inputs[0]); put(g, p, st.inputs["Position"]); de = node(g, "GeometryNodeDeleteGeometry", {0: st.outputs[0]}); o1 = node(g, "FunctionNodeBooleanMath", operation="OR"); o2 = node(g, "FunctionNodeBooleanMath", operation="OR"); put(g, (a*-1).gt(0), o1.inputs[0]); put(g, (a-lf).gt(0), o1.inputs[1]); g.links.new(o1.outputs[0], o2.inputs[0]); put(g, (z*-1).gt(0), o2.inputs[1]); g.links.new(o2.outputs[0], de.inputs["Selection"])
    r = gattr(g, "rad"); r = r*(1-(ag/lf)*(ag/lf)) if shrink else r; r = r if thin is None else r*curve_value(g, "thin", lambda f_: float(np.interp(f_, [k_[0] for k_ in thin], [k_[1] for k_ in thin])), thin[0][0], thin[-1][0]); mp = node(g, "GeometryNodeMeshToPoints"); g.links.new(de.outputs[0] if free is None else sight_free(g, de.outputs[0], (gattr(g, "rad")*3771.3)._m("FRACT"), *free), mp.inputs["Mesh"]); put(g, r, mp.inputs["Radius"]); sm = node(g, "GeometryNodeSetMaterial", {"Material": material}); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0] if "foamdrop" not in material.name else drop_skin(g, mp.outputs[0], clear, amax, vary=vary), go.inputs[0]); b.modifiers.new("fly", "NODES").node_group = g; key_vis(b, spans); return b
def add_shafts(c, spans, k=1.):
    """moonlight as cold shafts through the glass roof: thin sheets of light along the moon's direction"""
    m, nt = mat("shaft"); uv = out(node(nt, "ShaderNodeTexCoord"), 2); u, v, _ = xyz(nt, uv); n = noise(nt, vec(nt, u*5+opos(nt)._m("ADD", 0) if False else u*5, v*.6, xyz(nt, opos(nt))[1]*.3), 1.6, 4., .6); e = node(nt, "ShaderNodeEmission", {0: (.42, .60, 1., 1), 1: ((u-.5).abs().step(.5, .12)*v.step(0, .22)*v.step(1., .55)*n.step(.32, .75)*.055*k)}); t = node(nt, "ShaderNodeBsdfTransparent"); a = node(nt, "ShaderNodeAddShader", {0: e.outputs[0], 1: t.outputs[0]}); node(nt, "ShaderNodeOutputMaterial", {0: a.outputs[0]}); m.name = P+"shaft_m"; d = Vector((-5.5, -11., -18.)).normalized(); V, F, U = [], [], []; r = np.random.default_rng(3)
    for i in range(20): y = -1.5-1.5*2*i+r.uniform(-.4, .4); x0 = r.uniform(-4.6, 1.5); w = r.uniform(1.4, 3.6); o = len(V); L_ = 21; a = Vector((x0, y, 19.3)); b = Vector((x0+w, y, 19.3)); V += [a, b, b+d*L_, a+d*L_]; F.append((o, o+1, o+2, o+3)); U += [(0, 1), (1, 1), (1, 0), (0, 0)]
    q = obj(P+"shafts", mesh(P+"shafts", V, F, m, uv=U), c); q.visible_shadow = q.visible_diffuse = q.visible_glossy = q.visible_transmission = False; key_vis(q, spans); return q
def add_breach(c, C0):
    """frames 40..49: we are inside the wave.  Its skin seen from below: a net of foam, light from above breaks through between, the gold of the hall flickers in it; it sinks past the lens at 47-48 and the hall is there again"""
    nx, ny = 300, 460; xs = np.linspace(-8.5, 8.5, nx); ys = np.linspace(-4., 17., ny); X, Y = np.meshgrid(xs, ys, indexing="ij"); kx = np.fft.fftfreq(nx)*nx; ky = np.fft.fftfreq(ny)*ny; KX, KY = np.meshgrid(kx, ky, indexing="ij"); K_ = np.hypot(KX, KY*.8); K_[0, 0] = 1; r = np.random.default_rng(37); h = np.fft.ifft2(np.fft.fft2(r.normal(size=(nx, ny)))*K_**-1.75*(K_ > 1.5)*np.exp(-(K_/70.)**2)).real; h = h/h.std(); h = h+.25*np.maximum(0, h)**2
    Z = 1.45-.30*np.maximum(0, Y)+.26*h; me = frame._to_mesh(P+"breach", np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32), frame._grid(nx, ny), np.zeros(nx*ny), [m_breach()]); o = obj(P+"breach", me, c); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    for f, y, z in ((37, 2.8, .95), (39, 2.2, .75), (42, 1.0, .30), (45, -.3, -.15), (46, -.8, -.50), (47, -1.3, -1.10), (48, -1.8, -2.00), (49, -2.2, -2.90), (50, -2.6, -3.60)): o.location = (C0[0], C0[1]+y, C0[2]+z); o.keyframe_insert("location", frame=f)
    gate.set_interp(o, "LINEAR"); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; key_vis(o, [(38, 45)]); return o
def add_film(sh=0, fast=False):      # fast (storm): three frames instead of four, the end has a bright rim of foam and bends less
    _E = ((45, 46, 47, 48, 49), (2.6, 1.7, .55, -2.4, -2.6)) if fast else ((45, 46, 47, 48, 49), (2.6, 1.7, .55, -.45, -2.2)); _L = ((44, 45, 46, 47), (.42, .42, 0., -1.2)) if fast else ((44, 45, 46), (.42, .42, 0.))
    """frames 45..48: we come up through the skin of the water.  A film of water runs down over the lens and bends the hall behind it: skylight above, golden frame in the middle; light from above in the foam, dark below; its torn upper edge sinks through the picture and the hall is clear"""
    cam = bpy.context.scene.camera; m, nt = mat("film"); x, y, _ = xyz(nt, opos(nt)); X = x*(1/.18); Y = y*(1/.225); cv = lambda n, F, V: curve_value(nt, n, lambda f: float(np.interp(f-sh, F, V)), 43+sh, 51+sh); fr = curve_value(nt, "film_f", lambda f: f-sh-43., 43+sh, 51+sh)
    d = cv("film_edge", *_E)+(noise(nt, vec(nt, X*1.6, fr*.15, 0), 1., 4., .6)-.5)*1.3-Y; on = d.step(0, .015)
    hh = noise(nt, vec(nt, X, Y*.55+fr*.30, fr*.05), 1.25, 3., .5)+noise(nt, vec(nt, X*4.2, Y*.9+fr*.55, 3.), 1., 3., .5)*.20+d.step(0, .26)*.30; hh = hh*cv("film_bend", (46, 47), (1., .70)) if fast else hh; nm = bump(nt, hh, 1., .010); q = vec(nt, X, Y*.8+fr*.30, 0); A, B_ = foam_tex(nt, q, 1.9), foam_tex(nt, q, .62, (.37, .11, .2)); la = A[0]*.6+B_[0]*.4; bub = A[1]*.45+B_[1]*.55
    f = ((la-(1-(cv("film_foam", (44, 45, 46, 47, 48, 49), (.60, .46, .36, .28, .24, .2))-Y*.08)))*9.+.5).clamp(); f = f.max(d.step(.34, .05)*cv("film_rim", (46, 47), (0., 1.))*(la-.30).step(0, .22)) if fast else f; top = (Y-cv("film_low", *_L)).step(-1.1, 1.05); foam = node(nt, "ShaderNodeEmission", {0: vm(nt, "SCALE", mix(nt, top, (.03, .12, .16), (.95, 1.2, 1.35)), bub*.95+.30), 1: 1.})
    rf = node(nt, "ShaderNodeBsdfRefraction", {0: mix(nt, Y.step(-1.1, .2), (.16, .40, .46), (.90, .985, 1.)), 1: 0., 2: 1.333, "Normal": nm}); gl = node(nt, "ShaderNodeEmission", {0: (.60, .86, 1., 1), 1: top*top*top*cv("film_glow", (44, 45, 46, 47, 48), (2., 1.9, .75, .28, 0.))*(noise(nt, vec(nt, X*2.4+Y*.5, fr*.2, 1.), 1., 3., .5).step(.25, .75)*.8+.2)}); ad = node(nt, "ShaderNodeAddShader", {0: rf.outputs[0], 1: gl.outputs[0]})
    m1 = node(nt, "ShaderNodeMixShader", {0: f*.92, 1: ad.outputs[0], 2: foam.outputs[0]}); m2 = node(nt, "ShaderNodeMixShader", {0: on, 1: node(nt, "ShaderNodeBsdfTransparent").outputs[0], 2: m1.outputs[0]}); node(nt, "ShaderNodeOutputMaterial", {0: m2.outputs[0]})
    o = obj(P+"film", mesh(P+"film", [(-.24, -.30, 0), (.24, -.30, 0), (.24, .30, 0), (-.24, .30, 0)], [(0, 1, 2, 3)], m), bpy.context.scene.collection); o.parent = cam; o.location = (0, 0, -.06); o.scale = (.2,)*3; o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False; key_vis(o, [(45+sh, (47 if fast else 48)+sh)]); return o
@cached
def m_breach():
    m, nt = mat("breach"); p = opos(nt); x, y, _ = xyz(nt, p); q = vec(nt, x, y*.72, 0); q = vm(nt, "ADD", q, vm(nt, "SCALE", vm(nt, "SUBTRACT", noise(nt, q, .7, 4., .55, 1), (.5, .5, .5)), .55)); t = curve_value(nt, "t", lambda f: f/30., 38, 53)
    A, B_, C_ = foam_tex(nt, q, 4.1), foam_tex(nt, q, 1.35, (.37, .11, .2)), foam_tex(nt, q, .46, (.17, .61, .4)); lace = A[0]*.40+B_[0]*.34+C_[0]*.26; bub = A[1]*.30+B_[1]*.40+C_[1]*.30; ed = lace-(.46-(noise(nt, q, .60, 6., .66)-.5)*1.25); f = (ed*8.+.5).clamp(); body = (ed*2.6).clamp()
    dx, dy = x-.9, (y-5.0)*.62; r = (dx*dx+dy*dy).sqrt(); L = (r*-.42).exp(); hot = (r*-1.15).exp(); ca = 1-((noise(nt, vm(nt, "ADD", q, vec(nt, 0, 0, t*2.2)), 1.7, 3., .55)-.5)*5.).abs().min(1); ca = ca*ca*ca
    wat = vm(nt, "SCALE", mix(nt, L.step(.10, .85), (.008, .155, .225), (.62, 1., 1.)), .20+L*1.5+hot*4.5+ca*(.25+2.2*L)); foa = vm(nt, "SCALE", mix(nt, body*(1-hot*.8), (.80, 1.02, 1.06), (.075, .235, .315)), (.26+L*1.45+hot*1.5)*(bub*1.1+.30)); gd = noise(nt, vec(nt, x*1.1+ca*.4, y*.5+ca*.4, t*2.), 1.6, 5., .62).step(.56, .74)*(x.abs().step(1.2, 4.))*(ca*.9+.35); col_ = vm(nt, "ADD", mix(nt, f, wat, foa), vm(nt, "SCALE", (1., .56, .15), gd*(1-f*.85)*1.5))
    rev = (curve_value(nt, "front", lambda f_: float(np.interp(f_, (37, 38, 39, 40, 41), (-1., 1.3, 3.6, 10., 40.))), 37, 53)+(noise(nt, vec(nt, x*.8, y*.5, 0), 1., 5., .65)-.5)*3.2-y).step(0, .12)      # the lip comes over us from above
    op = curve_value(nt, "open", lambda f_: min(1., max(0., (f_-43.5)/2.5)), 38, 53); em = node(nt, "ShaderNodeEmission", {0: col_, 1: curve_value(nt, "dim", lambda f_: float(np.interp(f_, (42, 45, 46, 47, 48), (1., .60, .85, .85, .5))), 38, 53)}); mx = node(nt, "ShaderNodeMixShader", {0: 1-(1-(1-f*(1-op*.25))*op*.94)*rev, 1: em.outputs[0], 2: node(nt, "ShaderNodeBsdfTransparent").outputs[0]}); node(nt, "ShaderNodeOutputMaterial", {0: mx.outputs[0]}); return m
def wet_floor(y0=-4.4):
    """a film of water runs out from under the pouring wave: mirror, darker stone, rings that run towards the lens (frames -14 .. 46)"""
    m = m_floor(); nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); src = lambda k: bs.inputs[k].links[0].from_socket
    c, ro, nm = src("Base Color"), E(nt, src("Roughness")), src("Normal"); p = opos(nt); x, y, z = xyz(nt, p); d = (y0-y); t = curve_value(nt, "wet_t", lambda f: f/30., -31, 60); R = curve_value(nt, "wet_r", lambda f: -2+9.5*min(1, max(0, (f+16)/18.))+max(0, f-2)*.22, -31, 60)
    w = (d+(noise(nt, vec(nt, x, y*.6, 0), .55, 5., .6)-.5)*5.).step(R, R-1.1); far = (d.max(0)*-.16).exp(); a = noise(nt, vec(nt, x*.5, y*.5, t*.4), 1., 3.)*7.
    h = (((d*7.5-t*26+a).sin()*.55+(d*13-t*37+a*1.7).sin()*.25)*far+noise(nt, vec(nt, x*1.6, y*1.6-t*1.5, t*1.7), 1.6, 5., .6)*.9)*w; b = node(nt, "ShaderNodeBump", {"Height": h, "Strength": .42, "Distance": .020, "Normal": nm})
    put(nt, b.outputs[0], bs.inputs["Normal"]); put(nt, ro*(1-w)+w*.012, bs.inputs["Roughness"]); put(nt, mix(nt, w*.55, c, (.004, .012, .015)), bs.inputs["Base Color"])
