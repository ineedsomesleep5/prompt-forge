"""wheat patches as meshes (numpy) and the field that places them (geometry nodes)"""
import bpy, numpy as np, math
import pn_core as C
from pn_nodes import NT, material, geogroup, add_mod, key_path

class Soup:
    def __init__(s): s.V, s.F, s.A, s.n = [], [], [], 0
    def add(s, v, f, a):
        """v (m, k, 3) = m copies of a k-vertex part, f (q, 3 or 4) faces, a (m, k, 3): part colour data"""
        m, k = v.shape[:2]; s.V.append(v.reshape(-1, 3)); s.A.append(a.reshape(-1, 3)); f = np.asarray(f); s.F.append((f[None]+(np.arange(m)*k)[:, None, None]+s.n).reshape(-1, f.shape[1])); s.n += m*k
    def mesh(s, name, mat):
        V = np.concatenate(s.V).astype(np.float32); A = np.concatenate(s.A).astype(np.float32); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel())
        lo = np.concatenate([f.ravel() for f in s.F]).astype(np.int32); tot = np.concatenate([np.full(len(f), f.shape[1]) for f in s.F]); me.loops.add(len(lo)); me.loops.foreach_set("vertex_index", lo); me.polygons.add(len(tot)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(tot)[:-1]].astype(np.int32))
        me.update(calc_edges=False); me.shade_smooth(); at = me.attributes.new("w", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", A.ravel()); me.materials.append(mat); return me

def tube_faces(rings, k): return np.array([(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(rings-1) for j in range(k)])
def stalks(rng, n, size, lod, flat=False, wide=1., soft=0.):
    """attribute w = (part: 0 stem .5 leaf 1 ear, height 0..1, random per stalk)"""
    S = Soup(); x, y = rng.uniform(-size/2, size/2, n)+rng.normal(0, soft*size, n), rng.uniform(-size/2, size/2, n)+rng.normal(0, soft*size, n); h = rng.normal(1.12, .085, n); rnd = rng.random(n); az = rng.uniform(0, 2*np.pi, n); bend = np.abs(rng.normal(.10, .07, n))
    dx, dy = np.cos(az), np.sin(az)
    if flat:                                                        # pressed down: lies towards +y, a loose golden mat
        lie = rng.normal(math.pi/2, .38, n); dx, dy = np.cos(lie), np.sin(lie); lift = rng.uniform(.01, .20, n)*(rng.random(n) < .85)+.02; tip = np.abs(rng.normal(0, .10, n))
    def axis(t):
        """centre line at parameter t (m,) -> (n, m, 3)"""
        t = np.asarray(t, float)[None]
        if flat: r = h[:, None]*t; z = lift[:, None]*np.sin(np.clip(t, 0, 1)*2.2)+tip[:, None]*t*t+.015; return np.stack([x[:, None]+dx[:, None]*r, y[:, None]+dy[:, None]*r, z], -1)
        b = bend[:, None]*(t**2+1.6*np.clip(t-.86, 0, 1)*2.2); return np.stack([x[:, None]+dx[:, None]*b, y[:, None]+dy[:, None]*b, h[:, None]*(t-.35*np.clip(t-.90, 0, 1)*(bend[:, None]*6))], -1)
    side = np.stack([-dy, dx, 0*dx], -1); up = np.zeros((n, 3)); up[:, 2] = 1.; fwd = np.stack([dx, dy, 0*dx], -1)
    if flat: u1, u2 = side, up
    else: u1, u2 = side, fwd
    def part(ts, rad, k, p, f=None, tw=None):
        ax = axis(ts); a = np.arange(k)/k*2*np.pi; a = a[None]+(tw[:, None] if tw is not None else 0); ring = np.cos(a)[..., None]*u1[:, None]+np.sin(a)[..., None]*u2[:, None]             # (n, k, 3)
        v = (ax[:, :, None]+ring[:, None]*np.asarray(rad)[None, :, None, None]).reshape(n, -1, 3); at = np.zeros_like(v); at[..., 0] = p; at[..., 1] = np.repeat(np.asarray(ts), k)[None]; at[..., 2] = rnd[:, None]; S.add(v, tube_faces(len(ts), k), at)
    r = .0024*wide
    if lod == 0:
        part([0, .3, .6, .86], [r*1.25, r*1.1, r, r*.75], 3, 0.)
        # the ear: spikelets in two rows, set in a braid, with awns
        E0, E1 = .86, .965; q = 9; c = np.linspace(E0, E1, q)
        base = np.array([(0, 0, -1), (.62, 0, -.15), (0, .62, -.15), (-.62, 0, -.15), (0, -.62, -.15), (0, 0, 1.15)], float); fc = [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)]
        t1 = axis([.99])[:, 0]-axis([.86])[:, 0]; t1 /= np.linalg.norm(t1, axis=1)[:, None]; s1 = np.cross(t1, np.where(np.abs(t1[:, 2:3]) < .8, [[0, 0, 1.]], [[1., 0, 0]])); s1 /= np.linalg.norm(s1, axis=1)[:, None]; s2 = np.cross(t1, s1); w = rng.uniform(0, 2*np.pi, n); s1, s2 = np.cos(w)[:, None]*s1+np.sin(w)[:, None]*s2, -np.sin(w)[:, None]*s1+np.cos(w)[:, None]*s2
        ax = axis(c)
        for i in range(q):
            for sd in (-1, 1):
                sc = 1-.35*abs(i/(q-1)-.35); L = .0125*sc; W = .0088*sc*wide**.3; o = ax[:, i]+s1*(sd*.0062*sc)+t1*(.0035*sd)
                out = t1*.93+s1*(sd*.36); out /= np.linalg.norm(out, axis=1)[:, None]; sx = np.cross(out, s2)
                v = o[:, None]+base[None, :, :1]*W*.62*sx[:, None]*1.0+base[None, :, 1:2]*W*.8*s2[:, None]+base[None, :, 2:3]*L*out[:, None]; at = np.zeros_like(v); at[..., 0] = 1; at[..., 1] = np.linspace(.86, 1, 6)[None]; at[..., 2] = rnd[:, None]; S.add(v, fc, at)
                if i % 2 == 0 or i > 5:                             # awn: one long thin blade
                    l = rng.uniform(.055, .10, n); d = t1*.96+s1*(sd*.20)+s2*rng.normal(0, .08, n)[:, None]; b = o+out*L; v = np.stack([b-s2*.00055*wide, b+s2*.00055*wide, b+d*l[:, None]], 1); at = np.zeros_like(v); at[..., 0] = .9; at[..., 1] = 1; at[..., 2] = rnd[:, None]; S.add(v, [(0, 1, 2)], at)
    else:
        k = 3 if lod == 1 else 3; part([0, .45, .87] if lod == 1 else [0, .88], [r*1.3*wide, r*1.15*wide, r*wide][:3 if lod == 1 else 2], k, 0.)
        part([.85, .885, .93, 1.0], [r*1.2, .0082*wide**.7, .0078*wide**.7, .001], 4 if lod == 1 else 3, 1.)
        if lod == 1:
            b = axis([.94])[:, 0]; tp = axis([1.0])[:, 0]; d = tp-b; d /= np.linalg.norm(d, axis=1)[:, None]
            for i in range(4): j = rng.normal(0, .16, (n, 3)); e = (d+j)*rng.uniform(.07, .12, n)[:, None]; v = np.stack([b-side*.0012*wide, b+side*.0012*wide, b+e], 1); at = np.zeros_like(v); at[..., 0] = .9; at[..., 1] = 1; at[..., 2] = rnd[:, None]; S.add(v, [(0, 1, 2)], at)
    if lod < 2:                                                     # dry leaves
        for i in range(2 if lod == 0 else 1):
            q = rng.random(n) < (.75 if lod == 0 else .5); m = int(q.sum())
            if not m: continue
            t0 = rng.uniform(.25, .65, m); a0 = axis([0])[:, 0]; T = rng.uniform(0, 2*np.pi, m); D = np.stack([np.cos(T), np.sin(T), 0*T], -1); N = np.stack([-np.sin(T), np.cos(T), 0*T], -1); L = rng.uniform(.16, .34, m); ts = np.linspace(0, 1, 5); P = np.stack([axis([v])[k, 0] for k, v in zip(np.nonzero(q)[0], t0)]) if m < 400 else (axis([.45])[q, 0])
            rise = np.where(flat, .15, 1.)*np.stack([1.1*ts-1.9*ts**2], 0); c = P[:, None]+D[:, None]*(L[:, None]*ts[None]*.8)[..., None]; c[..., 2] += L[:, None]*rise*.8; c[..., 2] = np.maximum(c[..., 2], .01); wd = .0055*wide*np.array([.7, 1, .9, .55, .03]); v = np.concatenate([c-N[:, None]*wd[None, :, None], c+N[:, None]*wd[None, :, None]], 1); at = np.zeros_like(v); at[..., 0] = .5; at[..., 1] = t0[:, None]; at[..., 2] = rnd[q][:, None]; S.add(v, [(j, j+1, j+6, j+5) for j in range(4)], at)
    return S
def poppy(rng, k=2):
    """red poppies: bowl of four crumpled petals on a hairy stem. w = (2 petal / 3 heart / .5 stem, radius, random)"""
    S = Soup()
    for _ in range(k):
        x, y = rng.uniform(-.4, .4, 2); h = rng.uniform(1.02, 1.32); a = rng.uniform(0, 6.28); tilt = rng.uniform(.1, .5); r0 = rng.random(); ts = np.linspace(0, 1, 6); b = .10*ts**2; ax = np.stack([x+np.cos(a)*b, y+np.sin(a)*b, h*ts], -1); an = np.arange(3)/3*6.283
        v = (ax[:, None]+np.stack([np.cos(an), np.sin(an), 0*an], -1)[None]*.0026).reshape(1, -1, 3); at = np.zeros_like(v); at[..., 0] = .5; at[..., 1] = .5; at[..., 2] = r0; S.add(v, tube_faces(6, 3), at)
        top = ax[-1]; ex = np.array([-np.sin(a), np.cos(a), 0]); n = np.array([np.cos(a)*np.sin(tilt), np.sin(a)*np.sin(tilt), np.cos(tilt)]); ey = np.cross(n, ex); R = rng.uniform(.038, .055)
        for p in range(4):
            c0 = p*np.pi/2+rng.normal(0, .12)+r0*6; nr, na = 7, 9; rr = np.linspace(.05, 1, nr); aa = np.linspace(-1, 1, na)*(.95 if p % 2 else 1.05); RR, AA = np.meshgrid(rr, aa, indexing="ij"); th = c0+AA*(.35+.65*RR**.5)
            rad = R*RR*(1-.18*AA**4+.05*np.sin(AA*9+p)); z = R*(.95*RR**1.7*(.55 if p % 2 else .75)+.10*np.sin(AA*13+p*2+r0*9)*RR**2+.05*np.sin(AA*29+p)*RR**3)
            v = (top+ex*(rad*np.cos(th))[..., None]+ey*(rad*np.sin(th))[..., None]+n*(z)[..., None]).reshape(1, -1, 3); at = np.zeros_like(v); at[..., 0] = 2; at[..., 1] = RR.ravel(); at[..., 2] = r0; S.add(v, [(i*na+j, i*na+j+1, (i+1)*na+j+1, (i+1)*na+j) for i in range(nr-1) for j in range(na-1)], at)
        an = np.arange(7)/7*6.283; rg = [(0, .006), (.008, .009), (.013, .006), (.015, 0.0005)]; v = np.concatenate([top+n*z0+ex*(np.cos(an)*r1)[:, None]+ey*(np.sin(an)*r1)[:, None] for z0, r1 in rg]).reshape(1, -1, 3); at = np.zeros_like(v); at[..., 0] = 3; at[..., 2] = r0; S.add(v, tube_faces(4, 7), at)
    return S

def wheat_material(haze):
    m, t, out = material("PN_wheat"); a = t.n("ShaderNodeAttribute", attribute_name="w").outputs["Vector"]; part, h, r = t.sep(a)
    ri = t.n("ShaderNodeObjectInfo").outputs["Random"]; pos = t.n("ShaderNodeNewGeometry").outputs["Position"]
    big = t.n("ShaderNodeTexNoise", {"Vector": pos, "Scale": .045, "Detail": 3.}, 0); v = t.m("ADD", t.m("MULTIPLY", r, .6), t.m("MULTIPLY", ri, .4))
    stem = t.ramp(v, [(0, (.50, .31, .085)), (.5, (.74, .50, .16)), (1, (.86, .66, .27))]); stem = t.mix(t.rng(h, .0, .55, 1., 0.), stem, (.13, .10, .04, 1), "RGBA")
    ear = t.ramp(v, [(0, (.74, .44, .095)), (.5, (.94, .65, .18)), (1, (.98, .80, .34))]); col = t.mix(t.rng(part, .7, .85), stem, ear, "RGBA")
    col = t.mix(t.rng(big, .35, .65), t.mix(.35, col, (.50, .30, .10, 1), "RGBA", "MULTIPLY"), col, "RGBA")
    pet = t.mix(t.rng(h, .10, .30), (.012, .002, .004, 1), t.mix(r, (.40, .008, .003, 1), (.58, .035, .006, 1), "RGBA"), "RGBA"); col = t.mix(t.rng(part, 1.5, 1.6), col, pet, "RGBA"); col = t.mix(t.rng(part, 2.5, 2.6), col, (.03, .045, .012, 1), "RGBA")
    ed, sn = C.edge(C.tau(C.FR)); kv = lambda n, v: (setattr(t.t.nodes.new("ShaderNodeValue"), "name", n), key_path(m.node_tree, 'nodes["%s"].outputs[0].default_value' % n, C.FR, v), m.node_tree.nodes[n].outputs[0])[-1]
    dy = t.m("SUBTRACT", kv("edge", ed), t.m("ABSOLUTE", t.sep(pos)[1])); w = t.m("DIVIDE", t.m("SUBTRACT", dy, t.m("MULTIPLY", kv("since", np.clip(sn, 0, 100)), 2.6)), 2.6); ring = t.m("MULTIPLY", t.m("EXPONENT", t.m("MULTIPLY", t.m("MULTIPLY", w, w), -1.)), kv("ringk", np.where((sn >= 0) & (C.tau(C.FR) < 262), np.exp(-np.clip(sn, 0, 99)/11.), 0)))      # the shock ring runs through the ears as a band of light
    import pn_sky; bu = pn_sky.burnt(t, pos); lie = t.m("GREATER_THAN", t.m("ABSOLUTE", t.sep(pos)[1]), kv("edge2", ed)); col = t.mix(t.m("MULTIPLY", t.m("MULTIPLY", bu[0], lie), .75), col, t.v("MULTIPLY", col, (.50, .62, .95)), "RGBA"); col = t.mix(t.m("MULTIPLY", t.m("MULTIPLY", bu[1], lie), t.mix(r, .72, .97)), col, (.030, .022, .019, 1), "RGBA"); dull = t.m("MULTIPLY", t.m("MAXIMUM", t.m("MULTIPLY", bu[0], .6), bu[1]), lie)
    col = t.mix(t.m("MULTIPLY", pn_sky.frost(t, m.node_tree, pos), .90), col, (.80, .90, 1., 1), "RGBA")
    p = t.n("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": t.mix(dull, .42, .72), "Specular IOR Level": t.mix(dull, .35, .05), "Emission Color": (1., .56, .13, 1), "Emission Strength": t.m("MULTIPLY", ring, 1.5)}); tr = t.n("ShaderNodeBsdfTranslucent", {"Color": col}); mx = t.n("ShaderNodeMixShader", {0: t.mix(t.rng(part, 1.5, 1.6), .34, .5), 1: p.outputs[0], 2: tr.outputs[0]})
    t.link(haze(t, mx.outputs[0]), out.inputs[0]); return m

def lib(name, meshes):
    c = bpy.data.collections.new(name)
    for i, me in enumerate(meshes): o = bpy.data.objects.new("%s_%02d" % (name, i), me); c.objects.link(o)
    return c
def points(name, co, **attrs):
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    for k, v in attrs.items():
        v = np.asarray(v, np.float32); q = me.attributes.new(k, "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT", "POINT"); q.data.foreach_set("vector" if v.ndim == 2 else "value", v.ravel())
    if "id" not in me.attributes: me.attributes.new("id", "INT", "POINT").data.foreach_set("value", np.arange(len(co), dtype=np.int32)+1)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

class G(NT):
    """geometry node helpers"""
    def attr(s, name, vec=False): return s.n("GeometryNodeInputNamedAttribute", {"Name": name}, data_type="FLOAT_VECTOR" if vec else "FLOAT").outputs["Attribute"]
    def key(s, name, vals):
        n = s.t.nodes.new("ShaderNodeValue"); n.name = n.label = name; key_path(s.t, 'nodes["%s"].outputs[0].default_value' % name, C.FR, np.asarray(vals, float)); return n.outputs[0]
    def coll(s, c): return s.n("GeometryNodeCollectionInfo", {"Collection": c, "Separate Children": True, "Reset Children": True}, transform_space="ORIGINAL").outputs[0]
    def rnd(s, a, b, seed):
        """stable per point: hangs on the id attribute"""
        n = s.n("FunctionNodeRandomValue", data_type="FLOAT"); i = [x for x in n.inputs if x.enabled]; q = {x.name: x for x in i}; q["Min"].default_value = a; q["Max"].default_value = b; q["Seed"].default_value = seed; return next(o for o in n.outputs if o.enabled)
    def cam(s, cam):
        """position in camera space: x right, y up, depth forward, distance"""
        i = s.n("GeometryNodeObjectInfo", {"Object": cam}, transform_space="ORIGINAL"); d = s.v("SUBTRACT", s.n("GeometryNodeInputPosition", out=0), i.outputs["Location"]); inv = s.n("FunctionNodeInvertRotation", {0: i.outputs["Rotation"]}, 0)
        q = s.sep(s.n("FunctionNodeRotateVector", {"Vector": d, "Rotation": inv}, 0)); return q[0], q[1], s.m("MULTIPLY", q[2], -1.), s.v("LENGTH", d)
    def drop(s, geo, sel): return s.n("GeometryNodeDeleteGeometry", {"Geometry": geo, "Selection": sel}, 0, domain="POINT")
    def bool(s, op, a, b): n = s.t.nodes.new("FunctionNodeBooleanMath"); n.operation = op; s.set(n, 0, a); s.set(n, 1, b); return n.outputs[0]
    def cmp(s, op, a, b): n = s.t.nodes.new("FunctionNodeCompare"); n.data_type = "FLOAT"; n.operation = op; s.set(n, 0, a); s.set(n, 1, b); return n.outputs[0]

def field(cam, haze, quality=1.):
    """standing wheat: 1 m cells near, 5 m cells far; pressed straw on the light squares; poppies"""
    rng = np.random.default_rng(5); m = wheat_material(haze); d = quality
    L0 = lib("PN_wheat_L0", [stalks(rng, int(120*d), 1., 0, soft=.12).mesh("PN_w0_%d" % i, m) for i in range(4)]); L1 = lib("PN_wheat_L1", [stalks(rng, int(120*d), 1., 1, wide=1.25, soft=.14).mesh("PN_w1_%d" % i, m) for i in range(5)])
    L2 = lib("PN_wheat_L2", [stalks(rng, int(1550*d), 5., 2, wide=2.3, soft=.13).mesh("PN_w2_%d" % i, m) for i in range(4)]); PP = lib("PN_poppy", [poppy(rng, k).mesh("PN_pop_%d" % i, m) for i, k in enumerate((1, 1, 2, 3))])
    F1 = lib("PN_straw_1", [stalks(rng, int(150*d), 1.15, 1, True, 1.2).mesh("PN_s1_%d" % i, m) for i in range(5)])
    print("wheat faces: L0 %d L1 %d L2 %d poppy %d straw %d" % tuple(len(c.objects[0].data.polygons) for c in (L0, L1, L2, PP, F1)))
    e, since = C.edge(C.tau(C.FR)); T = C.tau(C.FR); q = np.arange(-1, 1.01)
    x, y = [v.ravel() for v in np.meshgrid(np.arange(-300, 175)+.5, np.arange(-92, 92)+.5, indexing="ij")]; P1 = np.stack([x, y, 0*x], -1)+np.c_[rng.uniform(-.12, .12, (len(x), 2)), 0*x]
    x, y = [v.ravel() for v in np.meshgrid(np.arange(-840, 1200, 5)+2.5, np.arange(-50, 50, 5)+2.5, indexing="ij")]; P2 = np.stack([x, y, 0*x], -1)
    def grp(name, coll, near, far, flat, thin=None, zs=1.):
        g, t, gi, go = geogroup(name); t = G(g); geo = gi.outputs[0]; X, Y, D, R = t.cam(cam); pos = t.n("GeometryNodeInputPosition", out=0); px, py, _ = t.sep(pos); ay = t.m("ABSOLUTE", py); edge = t.key("edge", e); sn = t.key("since", np.clip(since, 0, 100)); tm = t.key("tau", T)
        lim = lambda v, k, o: t.cmp("GREATER_THAN", t.m("ABSOLUTE", v), t.m("ADD", t.m("MULTIPLY", t.m("MAXIMUM", D, 0.), k), o)); out = t.bool("OR", lim(X, .95, 4. if far < 200 else 9.), lim(Y, 1.2, 5. if far < 200 else 12.)); out = t.bool("OR", out, t.cmp("LESS_THAN", D, -3.)); out = t.bool("OR", out, t.bool("OR", t.cmp("LESS_THAN", R, near), t.cmp("GREATER_EQUAL", R, far)))
        if flat:
            chk = t.m("FLOORED_MODULO", t.m("ADD", t.m("FLOOR", t.m("DIVIDE", px, 10.)), t.m("FLOOR", t.m("DIVIDE", py, 10.))), 2.); out = t.bool("OR", out, t.cmp("LESS_THAN", ay, edge)); out = t.bool("OR", out, t.bool("AND", t.cmp("LESS_THAN", chk, .5), t.cmp("GREATER_THAN", t.rnd(0., 1., 4), .13)))
        else: out = t.bool("OR", out, t.cmp("GREATER_THAN", ay, edge))
        import pn_cam; gx, gy = pn_cam.GATE_C[:2]; box = t.bool("AND", t.cmp("LESS_THAN", t.m("ABSOLUTE", t.m("SUBTRACT", px, gx)), 6.6 if far < 200 else 8.), t.cmp("LESS_THAN", t.m("ABSOLUTE", t.m("SUBTRACT", py, gy)), 6.6 if far < 200 else 8.)); out = t.bool("OR", out, t.bool("AND", box, t.cmp("GREATER_THAN", t.key("open", (C.FR >= 384).astype(float)), .5)))
        if thin is not None: out = t.bool("OR", out, t.cmp("GREATER_THAN", t.rnd(0., 1., 9), t.rng(t.n("ShaderNodeTexNoise", {"Vector": pos, "Scale": .07, "Detail": 2.}, 0), .45, .70, thin[0], thin[1])))
        geo = t.drop(geo, out); n = len(coll.objects)
        inst = t.n("GeometryNodeInstanceOnPoints", {"Points": geo, "Instance": t.coll(coll), "Pick Instance": True, "Instance Index": t.m("FLOOR", t.rnd(0., n-.001, 3))})
        if flat:                                                    # the shock wave of the hero's landing (tau 292) combs the straw outwards
            rx, ry = t.m("SUBTRACT", px, 5.), t.m("SUBTRACT", py, 5.); rr = t.m("MAXIMUM", t.v("LENGTH", t.xyz(rx, ry, 0.)), .5); w = t.m("DIVIDE", t.m("SUBTRACT", rr, t.m("MULTIPLY", t.m("SUBTRACT", tm, C.T0+13.), 6.)), 7.); pl = t.m("MULTIPLY", t.m("EXPONENT", t.m("MULTIPLY", t.m("MULTIPLY", w, w), -1.)), t.m("GREATER_THAN", tm, C.T0+12.))
            yaw = t.m("MULTIPLY", t.rnd(-1., 1., 5), .5); shx = t.m("DIVIDE", t.m("MULTIPLY", rx, t.m("MULTIPLY", pl, 2.2)), rr); shy = t.m("DIVIDE", t.m("MULTIPLY", ry, t.m("MULTIPLY", pl, 2.2)), rr); sz = t.m("MULTIPLY", t.rnd(.7, 1.25, 6), t.m("ADD", 1., t.m("MULTIPLY", pl, 2.6)))
        else:
            yaw = t.rnd(0., 6.283, 8) if far < 20 or zs != 1. else t.m("ADD", t.m("MULTIPLY", t.m("FLOOR", t.rnd(0., 3.999, 8)), math.pi/2), t.rnd(-.06, .06, 13)); k = t.rnd(.88, 1.10, 6); sz = t.m("MULTIPLY", k, zs)
            gust = t.n("ShaderNodeTexNoise", {"Vector": t.v("SUBTRACT", t.v("MULTIPLY", pos, (.055, .075, 0.)), t.xyz(t.m("MULTIPLY", tm, .030), t.m("MULTIPLY", tm, .006), t.m("MULTIPLY", tm, .006))), "Scale": 1., "Detail": 3., "Roughness": .55}, 0); gu = t.rng(gust, .32, .70, .02, .50)
            fl = t.m("MULTIPLY", t.m("SINE", t.m("ADD", t.m("MULTIPLY", tm, .55), t.m("MULTIPLY", t.rnd(0., 6.28, 12), 1.))), .05)
            dist = t.m("SUBTRACT", edge, ay); ring = t.m("DIVIDE", t.m("SUBTRACT", dist, t.m("MULTIPLY", sn, 2.6)), 4.5); pulse = t.m("MULTIPLY", t.m("EXPONENT", t.m("MULTIPLY", t.m("MULTIPLY", ring, ring), -1.)), t.m("EXPONENT", t.m("MULTIPLY", sn, -.085))); push = t.m("MULTIPLY", t.m("MULTIPLY", pulse, 1.05 if far < 200 else .45), t.m("MULTIPLY", t.m("SIGN", py), -1.))
            shx = t.m("ADD", gu, fl); shy = t.m("ADD", t.m("MULTIPLY", gu, .18), push); sz = t.m("MULTIPLY", sz, t.m("SUBTRACT", 1., t.m("MULTIPLY", t.m("ABSOLUTE", push), .45)))
        cap = t.n("GeometryNodeStoreNamedAttribute", {"Geometry": geo, "Name": "m0", "Value": t.xyz(yaw, shx, shy)}, 0, data_type="FLOAT_VECTOR", domain="POINT"); cap = t.n("GeometryNodeStoreNamedAttribute", {"Geometry": cap, "Name": "m1", "Value": sz}, 0, data_type="FLOAT", domain="POINT")
        g.links.new(cap, inst.inputs["Points"]); a = t.sep(t.attr("m0", True)); c, s = t.m("COSINE", a[0]), t.m("SINE", a[0]); pp = t.sep(t.n("GeometryNodeInputPosition", out=0))
        mt = t.n("FunctionNodeCombineMatrix", {0: c, 1: s, 4: t.m("MULTIPLY", s, -1.), 5: c, 8: a[1], 9: a[2], 10: t.attr("m1"), 12: pp[0], 13: pp[1], 14: pp[2]}); st = t.n("GeometryNodeSetInstanceTransform", {0: inst.outputs[0]}); g.links.new(mt.outputs[0], st.inputs["Transform"]); g.links.new(st.outputs[0], go.inputs[0]); return g
    o = points("PN_field_near", P1); add_mod(o, grp("PN_wheat_near", L0, 0., 13., False)); o = points("PN_field_mid", P1); add_mod(o, grp("PN_wheat_mid", L1, 13., 62., False))
    o = points("PN_field_far", P2); add_mod(o, grp("PN_wheat_far", L2, 62., 900., False)); o = points("PN_poppies", P1); add_mod(o, grp("PN_poppy_near", PP, 0., 110., False, (.02, .55)))
    o = points("PN_straw", P1); add_mod(o, grp("PN_straw_near", F1, 11., 75., True)); F0 = lib("PN_straw_0", [stalks(rng, int(150*d), 1.1, 0, True, 1.).mesh("PN_s0_%d" % i, m) for i in range(4)]); o = points("PN_straw_close", P1); add_mod(o, grp("PN_straw_close", F0, 0., 11., True))
