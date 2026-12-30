"""B4 THE CLASH (CAM): sparks of the crossed swords, thrown mud, snow, slush and powder round the duels, all on the world clock.
fling(S, ...) can be used by others: import through S.load(P('beats','B4.py'))."""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists(os.path.join(ROOT, "core", "film.py")): ROOT = os.path.dirname(ROOT)        # tested from work/CAM
RANGE = (150, 560)
def dummies(S): return S.load(os.path.join(ROOT, "work", "CAM", "standins.py")).build(S)
# ------------------------------------------------------------------ materials
def nodes(m): m.use_nodes = True; nt = m.node_tree; return nt, next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def add(nt, t, **k):
    n = nt.nodes.new(t)
    for a, b in k.items(): setattr(n, a, b)
    return n
def mat_mud():
    m = bpy.data.materials.get("CAM_mud") or bpy.data.materials.new("CAM_mud")
    if m.get("done"): return m
    nt, b = nodes(m); L = nt.links.new; tc = add(nt, "ShaderNodeTexCoord"); n1 = add(nt, "ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.1; n1.inputs["Detail"].default_value = 9; n1.inputs["Roughness"].default_value = .66
    n2 = add(nt, "ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 26; n2.inputs["Detail"].default_value = 5; L(tc.outputs["Object"], n1.inputs["Vector"]); L(tc.outputs["Object"], n2.inputs["Vector"])
    oi = add(nt, "ShaderNodeObjectInfo"); ge = add(nt, "ShaderNodeNewGeometry"); r = add(nt, "ShaderNodeValToRGB"); L(n1.outputs["Fac"], r.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = .36, (.018, .012, .008, 1); e[1].position, e[1].color = .70, (.075, .052, .036, 1)
    ad = add(nt, "ShaderNodeMath", operation='MULTIPLY_ADD'); L(oi.outputs["Random"], ad.inputs[0]); ad.inputs[1].default_value = .34; ad.inputs[2].default_value = .40; sm = add(nt, "ShaderNodeMapRange"); L(n1.outputs["Fac"], sm.inputs[0]); L(ad.outputs[0], sm.inputs[1]); a2 = add(nt, "ShaderNodeMath", operation='ADD'); L(ad.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = .035; L(a2.outputs[0], sm.inputs[2])
    mx = add(nt, "ShaderNodeMix", data_type='RGBA'); L(sm.outputs[0], mx.inputs["Factor"]); L(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.70, .735, .79, 1); L(mx.outputs[2], b.inputs["Base Color"])
    ro = add(nt, "ShaderNodeMapRange"); L(n2.outputs["Fac"], ro.inputs[0]); ro.inputs[1].default_value = .35; ro.inputs[2].default_value = .65; ro.inputs[3].default_value = .16; ro.inputs[4].default_value = .62; L(ro.outputs[0], b.inputs["Roughness"])
    bu = add(nt, "ShaderNodeBump"); L(n2.outputs["Fac"], bu.inputs["Height"]); bu.inputs["Strength"].default_value = .55; bu.inputs["Distance"].default_value = .05; L(bu.outputs[0], b.inputs["Normal"]); m["done"] = 1; return m
def mat_snow(name="CAM_snow", dirt=0.):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if m.get("done"): return m
    nt, b = nodes(m); L = nt.links.new; b.inputs["Base Color"].default_value = (.77 - dirt * .3, .80 - dirt * .34, .85 - dirt * .42, 1); b.inputs["Roughness"].default_value = .62; b.inputs["Subsurface Weight"].default_value = .55; b.inputs["Subsurface Radius"].default_value = (.6, .8, 1.); b.inputs["Subsurface Scale"].default_value = .006
    tc = add(nt, "ShaderNodeTexCoord"); n = add(nt, "ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 34; n.inputs["Detail"].default_value = 4; L(tc.outputs["Object"], n.inputs["Vector"]); bu = add(nt, "ShaderNodeBump"); bu.inputs["Strength"].default_value = .6; bu.inputs["Distance"].default_value = .05; L(n.outputs["Fac"], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"]); m["done"] = 1; return m
def mat_grain():
    m = bpy.data.materials.get("CAM_grain") or bpy.data.materials.new("CAM_grain")
    if m.get("done"): return m
    nt, b = nodes(m); b.inputs["Base Color"].default_value = (.80, .85, .92, 1); b.inputs["Roughness"].default_value = .22; b.inputs["Transmission Weight"].default_value = .55; b.inputs["IOR"].default_value = 1.31; m["done"] = 1; return m
def mat_water():
    m = bpy.data.materials.get("CAM_slush") or bpy.data.materials.new("CAM_slush")
    if m.get("done"): return m
    nt, b = nodes(m); b.inputs["Base Color"].default_value = (.10, .080, .062, 1); b.inputs["Roughness"].default_value = .06; b.inputs["Transmission Weight"].default_value = .45; b.inputs["IOR"].default_value = 1.33; m["done"] = 1; return m
# ------------------------------------------------------------------ pieces (unit size: longest half axis about 1)
def lump(name, seed, sub, mat, sharp=.5, rough=.34, flat=None, coll=None):
    import bmesh
    r = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.); off = Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50))); ax = flat or (1, r.uniform(.62, .9), r.uniform(.42, .75))
    pl = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.52, .86)) for _ in range(9)]
    for v in bm.verts:
        d = v.co.normalized(); q = 1.
        for n, h in pl:
            c = d.dot(n)
            if c > .01: q = min(q, (h / c) * sharp + (1 - sharp) * min(1.25, h / c + .3))
        f = noise.fractal(d * 1.6 + off, 1., 2.1, 6) * rough + noise.fractal(d * 5.5 + off, .9, 2.2, 5) * rough * .36; q *= 1 + f; v.co = Vector((d.x * ax[0], d.y * ax[1], d.z * ax[2])) * q
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(mat); o = bpy.data.objects.new(name, me); coll.objects.link(o); return o
def pieces():
    """hidden source collections: CAM_CLODS (mud), CAM_CLUMPS (snow), CAM_GRAINS (ice grains), CAM_DROPS (slush drops)"""
    r = {}
    def C(n):
        c = bpy.data.collections.get(n)
        if c: r[n] = c; return None
        c = bpy.data.collections.new(n); r[n] = c; return c
    c = C("CAM_CLODS")
    if c: [lump(f"CAM_clod{i}", 11 + i, 5 if i < 5 else 4, mat_mud(), .75 if i % 2 else .45, .36, coll=c) for i in range(9)]
    c = C("CAM_CLUMPS")
    if c: [lump(f"CAM_clump{i}", 41 + i, 4, mat_snow() if i % 3 else mat_snow("CAM_snow_dirty", .8), .35, .42, coll=c) for i in range(7)]
    c = C("CAM_CRUMBS_M")
    if c: [lump(f"CAM_crumbm{i}", 111 + i, 1 + (i > 3), mat_mud(), .5, .34, coll=c) for i in range(7)]
    c = C("CAM_CRUMBS_S")
    if c: [lump(f"CAM_crumbs{i}", 131 + i, 1 + (i > 3), mat_snow(), .4, .38, coll=c) for i in range(7)]
    c = C("CAM_GRAINS")
    if c: [lump(f"CAM_grain{i}", 71 + i, 1, mat_grain(), .8, .3, (1, .5 + .1 * i, .18 + .1 * i), coll=c) for i in range(5)]
    c = C("CAM_DROPS")
    if c: [lump(f"CAM_drop{i}", 91 + i, 2, mat_water(), 0., .10 + .05 * i, (1, .7 - .1 * i, .7 - .12 * i), coll=c) for i in range(4)]
    return r
# ------------------------------------------------------------------ flying things: one point cloud per kind, moved by geometry nodes on the world clock
def group(S, src, tag):
    g = bpy.data.node_groups.new("CAM_fly_" + tag, 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes; L = g.links.new; i, o = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); ck = S.clock(g, "tw")
    def at(n, t): a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = t; a.inputs["Name"].default_value = n; return next(s for s in a.outputs if s.enabled and s.name == "Attribute")
    def mt(op, a, b=None, c=None):
        m = N.new("ShaderNodeMath"); m.operation = op
        for k, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): m.inputs[k].default_value = x
            else: L(x, m.inputs[k])
        return m.outputs[0]
    def vm(op, a, b=None, s=None):
        m = N.new("ShaderNodeVectorMath"); m.operation = op
        for k, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, tuple): m.inputs[k].default_value = x
            else: L(x, m.inputs[k])
        if s is not None: (L(s, m.inputs["Scale"]) if not isinstance(s, (int, float)) else setattr(m.inputs["Scale"], "default_value", s))
        return m.outputs[0]
    t = mt('SUBTRACT', ck.outputs[0], at("t0", 'FLOAT')); k = at("drag", 'FLOAT'); e = mt('DIVIDE', mt('SUBTRACT', 1., mt('EXPONENT', mt('MULTIPLY', mt('MULTIPLY', k, t), -1.))), k)
    fall = N.new("ShaderNodeCombineXYZ"); fall.inputs[1].default_value = 0; L(mt('DIVIDE', -9.81, k), fall.inputs[2]); term = vm('ADD', fall.outputs[0], at("wind", 'FLOAT_VECTOR'))
    p = vm('ADD', at("p0", 'FLOAT_VECTOR'), vm('ADD', vm('SCALE', vm('SUBTRACT', at("v0", 'FLOAT_VECTOR'), term), s=e), vm('SCALE', term, s=t)))
    sp = N.new("GeometryNodeSetPosition"); L(i.outputs[0], sp.inputs["Geometry"]); L(p, sp.inputs["Position"])
    z = N.new("ShaderNodeSeparateXYZ"); L(p, z.inputs[0]); bad = N.new("FunctionNodeBooleanMath"); bad.operation = 'OR'
    c1 = N.new("FunctionNodeCompare"); c1.data_type = 'FLOAT'; c1.operation = 'LESS_THAN'; L(t, c1.inputs[0]); c1.inputs[1].default_value = 0.; c2 = N.new("FunctionNodeCompare"); c2.data_type = 'FLOAT'; c2.operation = 'LESS_THAN'; L(z.outputs[2], c2.inputs[0]); L(at("floor", 'FLOAT'), c2.inputs[1]); L(c1.outputs[0], bad.inputs[0]); L(c2.outputs[0], bad.inputs[1])
    de = N.new("GeometryNodeDeleteGeometry"); de.domain = 'POINT'; L(sp.outputs[0], de.inputs[0]); L(bad.outputs[0], de.inputs["Selection"])
    m2p = N.new("GeometryNodeMeshToPoints"); L(de.outputs[0], m2p.inputs[0]); ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = src; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    if tag.endswith("_grain"):       # finest powder: a plain point cloud (no instances, costs nothing)
        sx = N.new("ShaderNodeSeparateXYZ"); L(at("size", 'FLOAT_VECTOR'), sx.inputs[0]); ra = N.new("GeometryNodeSetPointRadius"); L(m2p.outputs[0], ra.inputs[0]); L(mt('MULTIPLY', sx.outputs[0], .42), ra.inputs["Radius"]); sm = N.new("GeometryNodeSetMaterial"); L(ra.outputs[0], sm.inputs[0]); sm.inputs["Material"].default_value = mat_snow(); L(sm.outputs[0], o.inputs[0]); return g
    ip = N.new("GeometryNodeInstanceOnPoints"); L(m2p.outputs[0], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value = True; L(at("pick", 'INT'), ip.inputs["Instance Index"])
    er = N.new("FunctionNodeEulerToRotation"); L(vm('ADD', at("r0", 'FLOAT_VECTOR'), vm('SCALE', at("spin", 'FLOAT_VECTOR'), s=t)), er.inputs[0]); L(er.outputs[0], ip.inputs["Rotation"]); L(at("size", 'FLOAT_VECTOR'), ip.inputs["Scale"]); 
    if tag.endswith(("_crumbm", "_crumbs", "_drop")): rz = N.new("GeometryNodeRealizeInstances"); L(ip.outputs[0], rz.inputs[0]); L(rz.outputs[0], o.inputs[0]); return g
    L(ip.outputs[0], o.inputs[0]); return g
class Fly:
    """collects particles; finish() makes one object per kind"""
    KIND = dict(crumbm=("CAM_CRUMBS_M", .4), crumbs=("CAM_CRUMBS_S", 1.6), clod=("CAM_CLODS", .25), clump=("CAM_CLUMPS", 1.2), grain=("CAM_GRAINS", 7.), drop=("CAM_DROPS", .35), puff=("ARMY_breathcard", 5.))
    def __init__(F, seed): F.r = np.random.default_rng(seed); F.d = {k: [] for k in F.KIND}
    def put(F, kind, p, v, t0, size, drag=None, floor=-.02, wind=(-.35, 1.5, 0), spin=9., stretch=0., r0=None):
        n = len(p); r = F.r; k = np.full(n, F.KIND[kind][1] if drag is None else drag, float) * r.uniform(.75, 1.3, n); s = np.asarray(size, float).reshape(-1, 1) * np.ones((n, 3)) * r.uniform(.8, 1.2, (n, 3)); s[:, 0] *= 1 + stretch
        F.d[kind].append(dict(p0=p, v0=v, t0=np.broadcast_to(np.asarray(t0, float), (n,)), size=s, drag=k, floor=np.full(n, floor), wind=np.array(wind)[None] * np.clip(k / 7., 0, 1)[:, None] * r.uniform(.3, 1., (n, 1)), r0=r.uniform(0, 6.283, (n, 3)) if r0 is None else r0, rnd=r.uniform(0, 1, n), spin=r.normal(0, spin, (n, 3)), pick=r.integers(0, 60, n)))
    def burst(F, o, d, t0, speed=4., cone=28., n=26, size=(.008, .045), snow=.45, powder=900, drops=60, spread=.10, grain=1.):
        """one impact: o = place on the ground, d = main direction, t0 = world second of the impact (path.tw), speed m/s, cone = half angle deg, size = half lengths m, snow = share of snow clumps"""
        r = F.r; o = np.array(o, float); d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross(d, [.31, .87, .39]); a /= np.linalg.norm(a); b = np.cross(d, a)
        def cone_(m, c, lo=.25, hi=1.): th = np.radians(c) * np.sqrt(r.uniform(0, 1, m)); ph = r.uniform(0, 6.283, m); q = d * np.cos(th)[:, None] + (a * np.cos(ph)[:, None] + b * np.sin(ph)[:, None]) * np.sin(th)[:, None]; return q * (speed * r.uniform(lo, hi, m))[:, None]
        def at_(m, s): q = o + r.normal(0, s, (m, 3)) * [1, 1, .15]; return q
        s = size[0] * (size[1] / size[0]) ** r.beta(1.1, 2.6, n); v = cone_(n, cone); p = at_(n, spread); sn = r.uniform(0, 1, n) < snow
        for kind, q in (("clod", ~sn), ("clump", sn)):
            if q.any(): F.put(kind, p[q], v[q], t0, s[q])
        # crumbs that broke off each lump and trail behind it
        m = 9; i = np.repeat(np.arange(n), m); c = s[i] * r.uniform(.06, .30, n * m); vc = v[i] * r.uniform(.72, 1.04, (n * m, 1)) + r.normal(0, .16, (n * m, 3)); pc = p[i] + r.normal(0, .012, (n * m, 3)); q = sn[i]
        F.put("crumbm", pc[~q], vc[~q], t0, c[~q]); F.put("crumbs", pc[q], vc[q], t0, c[q])
        if powder: F.put("grain", at_(powder, spread * 1.3), cone_(powder, cone * 1.35, .10, 1.25), t0, r.lognormal(math.log(.0013), .55, powder) * grain, drag=r.uniform(3., 9., powder))
        if drops: F.put("drop", at_(drops, spread), cone_(drops, cone * .9, .5, 1.3), t0, r.lognormal(math.log(.0022), .55, drops), stretch=.8)
    def puffs(F, p, v, t0, size, lift=0.):
        """soft torn clouds (ARMY's breath cards, they face the lens): breath, and the finest powder that hangs round an impact"""
        n = len(p); F.put("puff", np.asarray(p, float), np.asarray(v, float), t0, size, drag=5., floor=-9., wind=(-.1, .5, 9.81 / 5. + lift), spin=.25, r0=np.stack([F.r.uniform(-.6, .6, n), F.r.uniform(-.25, .25, n), F.r.uniform(-.45, .45, n)], 1))
    def clean(F, S, D, frames, lens=.20, arrow=.05):
        """drop whatever would touch the lens or the arrow (decided once for the whole film, not per section)"""
        import path as PT, cam as CM
        bad = np.zeros(len(D["t0"]), bool); sz = D["size"].max(1)
        for f in frames:
            t = PT.tw(f) - D["t0"]; k = D["drag"]; e = (1 - np.exp(-k * np.maximum(t, 0))) / k; vt = D["wind"].copy(); vt[:, 2] -= 9.81 / k; p = D["p0"] + (D["v0"] - vt) * e[:, None] + vt * np.maximum(t, 0)[:, None]
            c = np.array(CM.at(f)["loc"]); bad |= (t > 0) & (np.linalg.norm(p - c, axis=1) < lens + sz * 4); q = np.array(PT.tip(f)); u = np.clip(q[0] - p[:, 0], 0, .95); bad |= (t > 0) & (np.linalg.norm(p - (q - u[:, None] * [1, 0, 0]), axis=1) < arrow + sz)
        return {k: v[~bad] for k, v in D.items()}
    def finish(F, S, coll, tag, a, b, frames=range(300, 450, 3)):
        src = pieces(); out = []
        hero = os.path.join(ROOT, "publish", "CLODS_HERO.blend")          # WORLD's real torn clods and clumps replace my lumps as soon as they are published
        if os.path.exists(hero):
            for k, n in (("CAM_CLODS", "CLH_mud"), ("CAM_CLUMPS", "CLH_snow"), ("CAM_CRUMBS_M", "CLH_crumbm"), ("CAM_CRUMBS_S", "CLH_crumbs")):
                try:
                    q = S.asset("publish/CLODS_HERO.blend", n)
                    if not q or not len(q.objects): continue
                    if n == "CLH_snow":          # snow, slush and thin plates of broken crust tumble together
                        mix = bpy.data.collections.new("CAM_HERO_CLUMPS_" + tag)
                        for w in ("CLH_snow", "CLH_slush", "CLH_crust"):
                            h = S.asset("publish/CLODS_HERO.blend", w); [mix.objects.link(o) for o in (h.objects if h else [])]
                        q = mix
                    src[k] = q
                except Exception as e: S.warn(f"B4 hero clods {n}: {e!r}")
        if F.d["puff"]:
            try: src["ARMY_breathcard"] = S.load(os.path.join(ROOT, "beats", "B3.py")).card(S)
            except Exception as e: S.warn(f"B4 puffs: {e!r}"); F.d["puff"] = []
        for kind, L in F.d.items():
            if not L: continue
            D = F.clean(S, {k: np.concatenate([x[k] for x in L]) for k in L[0]}, frames, *((.45, -9.) if kind == "puff" else (.75,) if kind == "grain" else (.45,) if kind.startswith("crumb") else ())); n = len(D["t0"]); me = bpy.data.meshes.new(f"CAM_FLY_{tag}_{kind}"); me.vertices.add(n); me.vertices.foreach_set("co", D["p0"].astype('f').ravel())
            for k, v in D.items():
                t = 'INT' if k == "pick" else 'FLOAT' if v.ndim == 1 else 'FLOAT_VECTOR'; at = me.attributes.new(k, t, 'POINT'); at.data.foreach_set("vector" if t == 'FLOAT_VECTOR' else "value", v.astype('i' if t == 'INT' else 'f').ravel())
            o = bpy.data.objects.new(me.name, me); coll.objects.link(o); o.modifiers.new("FLY", 'NODES').node_group = group(S, src[F.KIND[kind][0]], f"{tag}_{kind}"); o.cycles.use_motion_blur = False; S.show([o], a, b); out.append(o); print("B4 FLY", tag, kind, n)
        return out
# ------------------------------------------------------------------ where men and blades are (POSE's own solver, pure function of the world clock)
def man(name, tau):
    """(world matrix of the man, solved bones, weapon) tau = world seconds after the arrow passes the swords"""
    import fighters as FG, battle as BT, samurai as SM
    m = FG.men()[name]; p = BT.P[m["pose"]]; M = m["M"].copy(); M.translation.z += FG.ground(*M.translation.xy) + .02; import path as PT; q = BT.moved(p, FG.own(name, PT.tw(385) + tau) if hasattr(FG, "own") else .11 * math.tanh(tau / .11)); return M @ SM.place_matrix(p), SM.solve(q), p.get("weapon")
def arc(F, S, name, T, t0=-.12, t1=.03, n=2600, k=16, drag=11.):
    """ice dust and frost that a fast blade leaves hanging behind it: a thin torn veil along the path of the stroke"""
    r = F.r; A, B = [], []; ts = np.linspace(t0, t1, k)
    for t in ts:
        W, D, w = man(name, t); X = W @ D["sword"]; lo, hi = {"naginata": (1.15, 1.66), "yari": (1.9, 2.15)}.get(w, (.22, .70)); A.append(X @ Vector((0, 0, lo))); B.append(X @ Vector((0, 0, hi)))
    A, B = np.array(A), np.array(B); dt = ts[1] - ts[0]; VA, VB = np.gradient(A, dt, axis=0), np.gradient(B, dt, axis=0); u = r.uniform(0, k - 1.001, n); i = u.astype(int); f = (u - i)[:, None]; h = r.beta(1.6, 1.0, n)[:, None]
    L = lambda Q: Q[i] * (1 - f) + Q[i + 1] * f
    p = L(A) * (1 - h) + L(B) * h + r.normal(0, .006, (n, 3)); v = (L(VA) * (1 - h) + L(VB) * h) * r.uniform(.05, .32, (n, 1)) + r.normal(0, .35, (n, 3)); t = T + t0 + u * dt
    F.put("grain", p, v, t, r.lognormal(math.log(.0008), .5, n), drag=r.uniform(.7, 1.3, n) * drag); m = n // 60; F.put("crumbs", p[:m], v[:m] * 1.6, t[:m], r.lognormal(math.log(.0028), .4, m))
def shake(F, S, name, T, t0, bone="head", at=(0, -.03, 1.80), d=(0, 0, 1), speed=1.8, n=10, powder=1500, size=(.004, .018), spread=.09):
    """settled snow jumping off a helmet or shoulder when the blow lands"""
    W, D, _ = man(name, t0); o = W @ D[bone] @ Vector(at); F.burst(o, d, T + t0, speed, 75, n, size, 1., powder, 0, spread)
def powder(S, c, name, loc, turn=0., size=1., dens=13., torn=False):
    """a baked explosion of powder snow (work/CAM/powder.py): streamers torn off flying lumps, a real volume the fire can shine through. It keeps growing a little on the world clock"""
    import path as PT
    fn = os.path.join(ROOT, "cache", "CAM", "powder.vdb")
    if not os.path.exists(fn): S.warn("cache/CAM/powder.vdb missing, run work/CAM/powder.py"); return
    v = bpy.data.volumes.new("CAM_" + name); v.filepath = fn; mn = "CAM_powder_torn" if torn else "CAM_powder"; m = bpy.data.materials.get(mn)
    if m is None:
        m = bpy.data.materials.new(mn); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; o = nt.nodes.new("ShaderNodeOutputMaterial"); p = nt.nodes.new("ShaderNodeVolumePrincipled"); L(p.outputs[0], o.inputs["Volume"])
        p.inputs["Color"].default_value = (.965, .975, .99, 1); p.inputs["Density"].default_value = dens; p.inputs["Density Attribute"].default_value = "density"; p.inputs["Anisotropy"].default_value = .35
        p.inputs["Emission Color"].default_value = (.72, .84, 1., 1); a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = "density"; e = nt.nodes.new("ShaderNodeMath"); e.operation = 'MULTIPLY'; e.inputs[1].default_value = 1.0; L(a.outputs["Fac"], e.inputs[0]); L(e.outputs[0], p.inputs["Emission Strength"])        # what several bounces inside the cloud would add (the film renders one)
        if torn:        # a small kick of snow: thin wisps with holes, warm on the side of the fires (world +x), never a closed grey patch
            N = lambda t, **k: [x := nt.nodes.new("ShaderNode" + t), [setattr(x, a_, b_) for a_, b_ in k.items()]][0]
            tc = N("TexCoord"); nz = N("TexNoise"); L(tc.outputs["Object"], nz.inputs["Vector"]); [setattr(nz.inputs[k], "default_value", q) for k, q in (("Scale", 3.2), ("Detail", 6.), ("Roughness", .62), ("Distortion", 1.1))]
            mr = N("MapRange", interpolation_type='SMOOTHSTEP'); L(nz.outputs[0], mr.inputs["Value"]); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .47, .68
            d1 = N("Math", operation='MULTIPLY'); d1.inputs[1].default_value = dens; L(mr.outputs[0], d1.inputs[0]); L(d1.outputs[0], p.inputs["Density"])
            w = math.radians(turn); dt = N("VectorMath", operation='DOT_PRODUCT'); dt.inputs[1].default_value = (math.cos(w), -math.sin(w), 0); L(tc.outputs["Object"], dt.inputs[0]); g = N("MapRange", interpolation_type='SMOOTHSTEP'); L(dt.outputs["Value"], g.inputs["Value"]); g.inputs["From Min"].default_value, g.inputs["From Max"].default_value = -.5, .8
            mx = N("Mix", data_type='RGBA'); L(g.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.78, .84, .96, 1); mx.inputs[7].default_value = (1., .66, .40, 1); L(mx.outputs[2], p.inputs["Emission Color"])
            e2 = N("Math", operation='MULTIPLY'); L(e.outputs[0], e2.inputs[0]); L(mr.outputs[0], e2.inputs[1]); L(e2.outputs[0], p.inputs["Emission Strength"]); e.inputs[1].default_value = .45
    v.materials.append(m); o = bpy.data.objects.new("CAM_" + name, v); c.objects.link(o); o.location = (loc[0], loc[1], float(S.ground_z(loc[0], loc[1])) + .01); o.rotation_euler = (0, 0, math.radians(turn)); o.cycles.use_motion_blur = False; T = PT.tw(385)
    for f in range(236, 521, 12):
        q = size * (1 + .9 * min(.12, max(-.12, PT.tw(f) - T + .02))); o.scale = (q, q, q); o.keyframe_insert("scale", frame=f)
    S.show([o], 236, 520); return o
def lamp(S, c, name, loc, at, w, h, watt, color, spread=140):
    """a fire (or a piece of sky) just outside the picture; fixed in the world for the whole film, never seen itself"""
    import look as LK
    l = bpy.data.lights.new("CAM_" + name, 'AREA'); l.shape = 'ELLIPSE'; l.size, l.size_y = w, h; l.energy = watt; l.color = color; l.spread = math.radians(spread); LK.soft(l)
    z = float(S.ground_z(loc[0], loc[1])); o = bpy.data.objects.new("CAM_" + name, l); c.objects.link(o); o.location = (loc[0], loc[1], z + loc[2]); o.rotation_euler = (Vector((at[0], at[1], z + at[2])) - o.location).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
def lamps(S, c):
    q = float(os.environ.get("B4_LAMP", 1)); W = (1., .44, .15); K = (.56, .74, 1.)
    L = [lamp(S, c, "FIRE_R", (35.3, -3.9, 2.5), (32.2, -1.7, 1.0), 1.0, 1.7, 230 * q, W), lamp(S, c, "FIRE_L", (34.8, 4.8, 3.0), (31.0, 1.1, 1.1), 1.0, 1.7, 230 * q, W),
         lamp(S, c, "SKY_1", (26.5, 0, 6.2), (32.2, 0, .8), 5., 3., 170 * q, K, 160), lamp(S, c, "SKY_2", (33.2, 0, 6.2), (39., 0, .8), 5., 3., 130 * q, K, 160)]
    # the arrow has its own two lamps (LOOK), and a cloud of breath right beside a fire lamp would burn out
    for nm, pre in (("CAM_NOT_SKY", ("ARROW",)), ("CAM_NOT_FIRE", ("ARROW", "ARMY_breath", "B3_breath"))):
        x = bpy.data.collections.new(nm); [x.objects.link(o) for o in bpy.data.objects if o.name.startswith(pre) and o.type in ('MESH', 'CURVE', 'CURVES', 'POINTCLOUD')]
        for q in x.collection_objects: q.light_linking.link_state = 'EXCLUDE'
        if len(x.objects):
            for o in (L[:2] if nm.endswith("FIRE") else L[2:]): o.light_linking.receiver_collection = x
        print("B4 lamps skip", nm, [o.name for o in x.objects][:8])
    S.show(L, 236, 520)
# ------------------------------------------------------------------ the beat
def bodies():
    """what the sparks of the crossed swords bounce off: helmets, chests, fists of the two men where they really stand"""
    out = []
    for n in ("cross1", "cross2"):
        try: W, D, _ = man(n, 0.); out += [(np.array(W @ D["head"] @ Vector((0, -.03, 1.68))), .135), (np.array(W @ D["chest"] @ Vector((0, -.02, 1.32))), .19), (np.array((W @ D["sword"]).translation), .085)]
        except Exception as e: print("B4 bodies", n, repr(e))
    print("B4 bodies", [[round(float(v), 2) for v in c] + [r] for c, r in out]); return out or [(np.array((38, .65, 1.45)), .16), (np.array((38, -.65, 1.45)), .16)]
def clash_light(S, c):
    """the blades bite a second time while we fly up to them: for a few frames both masks are lit by it"""
    if not S.needs(366, 402): return
    l = bpy.data.lights.new("CAM_CLASH", 'POINT'); l.shadow_soft_size = .03; l.color = (1., .66, .33); o = bpy.data.objects.new("CAM_CLASH", l); c.objects.link(o); o.location = (37.96, 0, 1.50); o.visible_camera = False
    P = float(os.environ.get("B4_CLASH", 34)); S.key(l, "energy", {366: 0, 376: .12 * P, 378: .3 * P, 380: 1.25 * P, 382: P, 384: .9 * P, 386: .62 * P, 389: .34 * P, 394: .14 * P, 402: 0}); S.show([o], 366, 402)
def clash_arrow(S, c):
    """the arrow flies through the clash a hand's width from those lamps: they would burn it white. It gets the same flash from one lamp further to the side instead"""
    A = [o for o in bpy.data.objects if o.name.startswith("ARROW") and o.type in ('MESH', 'CURVE', 'CURVES', 'POINTCLOUD')]
    if not A: return
    x = bpy.data.collections.new("CAM_NOT_CLASH"); y = bpy.data.collections.new("CAM_ONLY_ARROW"); [(x.objects.link(o), y.objects.link(o)) for o in A]
    for q in x.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and (o.name == "CAM_CLASH" or o.name.startswith("SPARKS_") and not o.name.endswith("_K")): o.light_linking.receiver_collection = x
    if not S.needs(366, 402): return
    l = bpy.data.lights.new("CAM_CLASH_A", 'POINT'); l.shadow_soft_size = .05; l.color = (1., .66, .33); o = bpy.data.objects.new("CAM_CLASH_A", l); c.objects.link(o); o.location = (38.02, .40, 1.62); o.visible_camera = False; o.light_linking.receiver_collection = y
    S.key(l, "energy", {366: 0, 376: 2, 378: 4, 380: 14, 382: 9, 384: 6, 386: 4.5, 389: 3, 394: 1.5, 402: 0}); S.show([o], 366, 402)
def scr(c, P):
    """points -> pixels of the 1920 px picture for a camera state (loc, quat, lens)"""
    w, x, y, z = c.quat; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]); q = (P - np.array(tuple(c.loc))) @ R
    return q[:, :2] / np.maximum(-q[:, 2:], .02) * c.lens / 36 * 1920
def sparks(S, coll, tag, origin, normal, f_hit, a, b, count, power, seed, lights=6, speed=1.):
    import sparks as SP
    if not hasattr(SP, "_cam_fil"):
        SP._cam_fil = SP.filaments
        def fil(Q, T, exposure, *k, **w):
            F = SP._cam_fil(Q, T, exposure, *k, **w)
            if F is not None: u = np.random.default_rng(4).lognormal(-.28, .60, 200000)[F["k"] % 200000]; h = F["P"][:, -1:]; F["P"] = h + (F["P"] - h) * np.clip(u, .20, 2.2)[:, None, None]
            return F
        SP.filaments = fil
    t0 = S.tw(f_hit); fr = [f for f in range(max(a, S.f0 - 1), min(b, S.f1 + 1) + 1)]
    if not fr: return
    SP.build(coll, lambda f: S.tw(f) - t0, fr, origin=origin, normal=normal, up=(0, 0, 1), seed=seed, count=count, power=power, exposure=.0022, cam=lambda f: tuple(S.cam_at(f).loc), px=36 / 24 / 1920, colliders=bodies() if tag in ("_X", "_Y") else [], lights=lights, tag=tag, speed=speed, peak={"_X": 2146.96, "_Y": 1247.31, "_K": 1281.59}.get(tag))        # work/CAM/peak.py: the same lamp light in every section of the film
    # what would pass right in front of the lens becomes fog and blocky discs: thin it out by distance (lens position is a pure function of the frame)
    for nm, at, lo, hi in (("SPARKS_Filaments", "rad", .40, .60) if tag in ("_X", "_Y") else ("SPARKS_Filaments", "rad", .60, 1.1), ("SPARKS_Chips", "size", .60, .90)):
        o = bpy.data.objects.get(nm + tag)
        if not o or at not in o.data.attributes: continue
        me = o.data; n = len(me.vertices); X = np.empty(n * 3, 'f'); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); fa = np.empty(n, 'f'); me.attributes["frame"].data.foreach_get("value", fa); ra = np.empty(n, 'f'); me.attributes[at].data.foreach_get("value", ra); L = np.zeros((n, 3), 'f')
        for f in fr: L[fa == f] = tuple(S.cam_at(f).loc)
        d = np.linalg.norm(X - L, axis=1); ra *= np.clip((d - lo) / (hi - lo), 0, 1); me.attributes[at].data.foreach_set("value", ra)
    # out of focus filaments: a hair of light hit by one lens sample in thirty turns into dotted dashes. Give each its own blur width and dim it by the same factor: same light, clean soft streaks
    for nm in ("SPARKS_Filaments", "SPARKS_Core", "SPARKS_Chips"):
        o = bpy.data.objects.get(nm + tag); at = "size" if nm.endswith("Chips") else "rad"
        if not o or at not in o.data.attributes: continue
        me = o.data; n = len(me.vertices); X = np.empty(n * 3, 'f'); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); fa = np.empty(n, 'f'); me.attributes["frame"].data.foreach_get("value", fa); ra = np.empty(n, 'f'); me.attributes[at].data.foreach_get("value", ra); bl = np.zeros(n, 'f')
        for f in fr:
            k = fa == f
            if k.any(): q = S.cam_at(f); d = np.linalg.norm(X[k] - np.array(tuple(q.loc)), axis=1); bl[k] = q.lens * 1e-3 / q.fstop * np.abs(d - q.focus) / q.focus * .5
        if at == "size": ra *= np.clip(2.6 - bl / np.maximum(ra, 1e-6) * .5, 0, 1); me.attributes[at].data.foreach_set("value", ra); continue
        # a streak seen by a lens: hot blunt-less head, tail that thins out and dies; blurred = wider AND see-through (never a dark stick in front of the sky)
        C = np.empty(n * 4, 'f'); me.attributes["glow"].data.foreach_get("color", C); C = C.reshape(-1, 4); q9 = nm.endswith("Filaments") and n % 9 == 0
        if q9:            # the flying lens smears a short near streak sideways into a strip of paper: fade those, keep the ones that point along the flight
            m9 = n // 9; Xf = X.reshape(m9, 9, 3); ff = fa.reshape(m9, 9)[:, 4]; sw = np.zeros(m9)
            for f in fr:
                k = np.nonzero(ff == f)[0]
                if len(k):
                    h = S.cam_at(f).shutter * .5; a0, a1 = (scr(S.cam_at(f + e), Xf[k][:, [0, 8]].reshape(-1, 3)).reshape(-1, 2, 2) for e in (-h, h)); mv = (a1 - a0).mean(1); d = (a0[:, 1] - a0[:, 0] + a1[:, 1] - a1[:, 0]) / 2; dl = np.linalg.norm(d, axis=1) + 1e-6
                    sw[k] = np.abs(mv[:, 0] * d[:, 1] - mv[:, 1] * d[:, 0]) / dl
            ra = (ra.reshape(m9, 9) * np.clip(1.3 - sw / 6., 0, 1)[:, None]).ravel(); ra = (ra.reshape(m9, 9) * np.array([.10, .16, .30, .48, .66, .82, .96, .80, .22])).ravel(); C[:, :3] *= np.tile([.05, .09, .20, .40, .62, .82, 1.05, 1.25, 1.25], m9)[:, None]
        new = np.where(ra > 0, np.sqrt(ra ** 2 + (.40 * bl * np.where(ra > 0, 1, 0)) ** 2), 0)
        if q9: new = np.where(ra > 0, np.maximum(ra, (new.reshape(m9, 9) * np.array([.22, .34, .55, .74, .88, .96, 1., .82, .30])).ravel()), 0)
        lum = C[:, :3] @ np.array([.2126, .7152, .0722]); C[:, 3] = np.clip(ra / np.maximum(new, 1e-9), .02, 1) * np.clip(lum / .9, 0, 1)
        me.attributes["rad"].data.foreach_set("value", new.astype('f')); me.attributes["glow"].data.foreach_set("color", C.astype('f').ravel())
def mat_bead():
    m = bpy.data.materials.get("CAM_bead") or bpy.data.materials.new("CAM_bead")
    if m.get("done"): return m
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; a = add(nt, "ShaderNodeAttribute"); a.attribute_name = "u"; r = add(nt, "ShaderNodeValToRGB"); L(a.outputs["Fac"], r.inputs[0]); e = r.color_ramp.elements
    for k, (p, c) in enumerate(((0., (1., .74, .40, 1)), (.10, (1., .50, .16, 1)), (.45, (1., .20, .030, 1)), (1., (.65, .045, .004, 1)))):
        q = e[k] if k < 2 else e.new(p); q.position = p; q.color = c
    st = add(nt, "ShaderNodeMapRange", interpolation_type='SMOOTHSTEP'); L(a.outputs["Fac"], st.inputs[0]); st.inputs[1].default_value = 0; st.inputs[2].default_value = .75; st.inputs[3].default_value = 46; st.inputs[4].default_value = 1.6
    em = add(nt, "ShaderNodeEmission"); L(r.outputs[0], em.inputs[0]); L(st.outputs[0], em.inputs[1]); tr = add(nt, "ShaderNodeBsdfTransparent"); mx = add(nt, "ShaderNodeMixShader"); fa = add(nt, "ShaderNodeMapRange", interpolation_type='SMOOTHSTEP'); L(a.outputs["Fac"], fa.inputs[0]); fa.inputs[1].default_value = .55; fa.inputs[2].default_value = 1.; L(fa.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2])
    o = add(nt, "ShaderNodeOutputMaterial"); L(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; m["done"] = 1; return m
def bead_group(S):
    g = bpy.data.node_groups.new("CAM_beads", 'GeometryNodeTree'); g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, L = g.nodes, g.links.new; i, o = N.new("NodeGroupInput"), N.new("NodeGroupOutput"); ck = S.clock(g, "tw")
    def at(n, t='FLOAT'): a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = t; a.inputs["Name"].default_value = n; return next(s for s in a.outputs if s.enabled and s.name == "Attribute")
    def mt(op, a, b=None):
        m = N.new("ShaderNodeMath"); m.operation = op
        for k, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): m.inputs[k].default_value = x
            else: L(x, m.inputs[k])
        return m.outputs[0]
    def sc(a, f): m = N.new("ShaderNodeVectorMath"); m.operation = 'SCALE'; L(a, m.inputs[0]); L(f, m.inputs["Scale"]); return m.outputs[0]
    def pl(a, b): m = N.new("ShaderNodeVectorMath"); m.operation = 'ADD'; L(a, m.inputs[0]); L(b, m.inputs[1]); return m.outputs[0]
    age = mt('SUBTRACT', ck.outputs[0], at("t0")); t = mt('MAXIMUM', mt('SUBTRACT', age, mt('MULTIPLY', at("u"), at("len"))), 0.); k = at("drag"); e = mt('DIVIDE', mt('SUBTRACT', 1., mt('EXPONENT', mt('MULTIPLY', mt('MULTIPLY', k, t), -1.))), k)
    p = pl(at("p0", 'FLOAT_VECTOR'), pl(sc(at("v0", 'FLOAT_VECTOR'), e), sc(at("acc", 'FLOAT_VECTOR'), mt('MULTIPLY', mt('MULTIPLY', t, t), .5)))); sp = N.new("GeometryNodeSetPosition"); L(i.outputs[0], sp.inputs["Geometry"]); L(p, sp.inputs["Position"])
    c = N.new("GeometryNodeMeshToCurve"); L(sp.outputs[0], c.inputs[0]); pr = N.new("GeometryNodeCurvePrimitiveCircle"); pr.inputs["Resolution"].default_value = 10; pr.inputs["Radius"].default_value = 1.; cm = N.new("GeometryNodeCurveToMesh"); L(c.outputs[0], cm.inputs["Curve"]); L(pr.outputs[0], cm.inputs["Profile Curve"]); cm.inputs["Fill Caps"].default_value = True
    if "Scale" in cm.inputs: L(at("rad"), cm.inputs["Scale"])
    else: ra = N.new("GeometryNodeSetCurveRadius"); L(c.outputs[0], ra.inputs[0]); L(at("rad"), ra.inputs["Radius"]); L(ra.outputs[0], cm.inputs["Curve"])
    sm = N.new("GeometryNodeSetMaterial"); L(cm.outputs[0], sm.inputs[0]); sm.inputs["Material"].default_value = mat_bead(); ss = N.new("GeometryNodeSetShadeSmooth"); L(sm.outputs[0], ss.inputs[0]); L(ss.outputs[0], o.inputs[0]); return g
def beads(S, coll):
    """(film frame when it passes, offset from the lens there: ahead, left, up), radius of the head"""
    import cam as CM, path as PT
    O = np.array((38., 0., 1.43)); r = np.random.default_rng(88); K = 30; A = {k: [] for k in ("p0", "v0", "acc", "t0", "u", "len", "drag", "rad")}; E = []
    for f, of, rad, late in ((379, (.52, -.20, .07), .0009, .000), (384, (.42, .17, .05), .0011, .002), (388, (.46, -.12, .13), .0008, .001), (391, (.40, .10, -.09), .0010, .004), (394, (.40, -.15, .02), .0011, .003), (399, (.46, .12, .10), .0009, .005), (404, (.44, -.10, .15), .0010, .006)):
        t0 = PT.tw(334) + late; T = PT.tw(f) - t0; G = np.array(CM.at(f)["loc"]) + of; k = r.uniform(18, 30); e = (1 - math.exp(-k * T)) / k; L0 = np.array(CM.at(f)["loc"]); vc = np.array(CM.at(f + 1)["loc"]) - np.array(CM.at(f - 1)["loc"]); vc /= np.linalg.norm(vc); O1 = L0 + vc * float((O - L0) @ vc); d = G - O1; side = np.array(of) * [0, 1, 1]; side /= np.linalg.norm(side) * (1 if r.random() < .6 else -1);        # in the plane of the flight: the moving lens smears it along itself, it stays a thread
        ac = side * r.uniform(150, 420); v = (d - ac * T * T / 2) / e; b = len(A["t0"]); u = np.linspace(0, 1, K) ** 1.35
        for q in range(K):
            A["p0"].append(O1); A["v0"].append(v); A["acc"].append(ac); A["t0"].append(t0); A["u"].append(u[q]); A["len"].append(r.uniform(.0030, .0048)); A["drag"].append(k); A["rad"].append(rad * .27 * (min(1., .15 + q * .17) if q < 6 else (1 - u[q]) ** 1.2 * .95 + .03))
        A["len"][b:] = [A["len"][b]] * K; E += [(b + q, b + q + 1) for q in range(K - 1)]
    me = bpy.data.meshes.new("CAM_BEADS"); me.from_pydata([tuple(p) for p in A["p0"]], E, [])
    for k, v in A.items(): v = np.array(v, 'f'); vec = v.ndim == 2; a = me.attributes.new(k, 'FLOAT_VECTOR' if vec else 'FLOAT', 'POINT'); a.data.foreach_set("vector" if vec else "value", v.ravel())
    o = bpy.data.objects.new("CAM_BEADS", me); coll.objects.link(o); o.modifiers.new("BEADS", 'NODES').node_group = bead_group(S); S.show([o], 336, 425); return o
def build(S):
    if S.opt.get("rough"): dummies(S)
    if S.opt.get("nob4"): return
    c = bpy.data.collections.new("B4"); S.scene.collection.children.link(c); tw = S.tw; T = tw(385); g = S.ground_z
    if S.needs(300, 470):
        sparks(S, c, "_X", (38., 0., 1.43), (.2, 1., .1), 334, 334, 452, 1500, .8, 71)
        beads(S, c); clash_light(S, c)
        if S.needs(370, 430): sparks(S, c, "_Y", (38., 0., 1.435), (.2, 1., .1), 367, 371, 430, 800, 1.0, 77, 4, 1.15)       # second bite: a new star opens at f379
        sparks(S, c, "_K", (34.75, 1.75, 1.52), (1., .3, .5), 312, 312, 420, 700, .35, 72, 3)
        clash_arrow(S, c)
    if S.needs(236, 520):
        lamps(S, c)
        try: powder(S, c, "POWDER_R", (32.55, -1.62), 0, 1.22); powder(S, c, "POWDER_L", (30.2, 2.75), 150, .62); powder(S, c, "POWDER_X", (38.7, -1.15), -75, .42, 5., True)
        except Exception as e: S.warn(f"B4 powder: {e!r}")
        if os.path.exists(os.path.join(ROOT, "core", "eruption.py")):       # WORLD: solid wet sheets and ropes of snow in the same explosion
            try: import eruption; eruption.build(S, c, (32.55, -1.62), (-.62, -.18, .76), T - .150)
            except Exception as e: S.warn(f"B4 eruption: {e!r}")
    if S.needs(190, 480):
        F = Fly(404); G = lambda x, y: (x, y, g(x, y) + .01)
        # (place, direction, world seconds before the swords, speed, cone, lumps, half sizes, snow share, powder, drops, spread)
        B = [((33.25, -1.10), (-.35, .10, 1.), .120, 4.4, 40, 40, (.008, .042), .5, 3000, 100, .12),       # the kicking man's standing foot
             ((29.1, 3.0), (-.75, .25, .9), .130, 4.9, 32, 54, (.008, .050), .45, 3500, 110, .12),         # rear foot of the spear thrust
             ((27.5, -1.75), (.25, -.35, .9), .120, 4.6, 40, 50, (.008, .046), .5, 3500, 120, .12),        # stamping front foot of the great cut
             ((37.9, .45), (-.35, -.45, .95), .120, 4.7, 30, 54, (.008, .044), .4, 3500, 170, .11),        # braced feet of the crossed pair, sliding in slush: hangs under the swords, lit by the sparks
             ((38.1, -.50), (-.25, .45, .95), .105, 4.9, 30, 54, (.008, .044), .4, 3500, 170, .11),
             ((45.1, 2.45), (.65, .10, .95), .150, 5.2, 28, 70, (.010, .060), .4, 4500, 160, .14),         # the charging man's rear foot throws a rooster tail
             ((41.0, -1.5), (-.1, .4, 1.), .160, 4.7, 36, 50, (.008, .046), .45, 3000, 110, .12),
             ((35.7, -.95), (-.20, .02, 1.), .250, 6.6, 17, 90, (.009, .058), .45, 6000, 260, .10),        # one hard hit in the ground beside the path, just before the swords: clods hang at eye level against the fire
             ((40.6, 1.05), (-.10, -.10, 1.), .220, 6.2, 18, 60, (.009, .050), .45, 4500, 200, .10),
             # thrown high: black against the burning fortress, edges lit from behind
             ((33.6, 1.15), (-.10, .05, 1.), .330, 7.6, 15, 110, (.010, .062), .45, 6000, 240, .12),
             ((36.7, -1.20), (.05, .06, 1.), .350, 7.9, 15, 130, (.010, .066), .45, 7000, 260, .12),
             ((39.7, -.95), (-.08, .05, 1.), .310, 7.4, 16, 120, (.010, .062), .45, 6000, 240, .12),
             ((42.4, .95), (-.12, -.04, 1.), .340, 7.7, 15, 120, (.010, .064), .45, 6000, 240, .12)]
        for p, d, dt, sp, cone, n, sz, sn, pw, dr, spr in B:
            F.burst(G(*p), d, T - dt, sp, cone, n, sz, sn, pw, dr, spr); m = 7; u = np.array(d, float) / np.linalg.norm(d); h = F.r.uniform(.05, .62, m)[:, None]
            F.puffs(np.array(G(*p)) + u * h + F.r.normal(0, .10, (m, 3)) * [1, 1, .3], u * F.r.uniform(.4, 1.6, (m, 1)), T - .03, F.r.uniform(.10, .24, m) * (1 + .6 * h[:, 0]))
        # the kicked man is thrown back towards us in an explosion of snow: heavy clumps, a dense spray of coarse grains, torn clouds that the fire shines through
        O = np.array(G(32.55, -1.60)); u = np.array((-.62, -.18, .76)); r = F.r
        F.burst(O, u, T - .150, 7.2, 40, 210, (.010, .085), .88, 16000, 160, .24, grain=2.6); F.burst(O + [.1, .1, 0], (-.15, .10, 1.), T - .175, 6.4, 26, 110, (.010, .060), .82, 8000, 90, .20, grain=2.2)
        F.burst(O + [-.15, -.05, .05], (-.80, -.10, .60), T - .120, 5.2, 55, 260, (.006, .030), .97, 14000, 0, .30, grain=3.0)          # the dense white heart of it
        m = 80; h = r.uniform(.02, 1.35, m)[:, None]; F.puffs(O + u * h + r.normal(0, 1, (m, 3)) * [.17, .24, .13] * (.45 + h), u * r.uniform(.5, 2.2, (m, 1)), T - .035, r.uniform(.10, .30, m) * (1 + .35 * h[:, 0]))
        for nm in ("cut1", "guard1", "thrust1", "parry1", "kick1", "smash1", "kneel1", "cross1", "cross2", "grap2", "charge1", "cut2", "run1"):       # breath, steaming out of the masks, lit from behind by the fire
            try: W, D, _ = man(nm, 0.); M = W @ D["head"]; o = np.array(M @ Vector((0, -.17, 1.60))); fw = np.array((M.to_3x3() @ Vector((0, -1, 0))).normalized())
            except Exception as e: S.warn(f"B4 breath {nm}: {e!r}"); continue
            h = np.array([.05, .16, .30, .44]); F.puffs(o + fw * h[:, None] + F.r.normal(0, .02, (4, 3)) + np.array([0, 0, .05]) * h[:, None], fw * [[2.2], [1.6], [1.], [.6]], T - .03, [.055, .085, .12, .15])
        try:
            for nm, a, b in (("cut1", -.12, .04), ("cut2", -.12, .04), ("smash1", -.12, .04), ("parry1", -.10, .04), ("kick1", -.08, .03), ("thrust1", -.09, .03)): arc(F, S, nm, T, a, b)
            shake(F, S, "guard1", T, -.050); shake(F, S, "kneel1", T, -.060, d=(-.2, .3, 1)); shake(F, S, "thrown1", T, -.120, d=(-.5, .5, .8), speed=3.0, n=22, powder=2600); [shake(F, S, n, T, t, bone=b, at=q, d=(-.3, y, 1), n=m, powder=w) for n, y in (("cross1", .2), ("cross2", -.2)) for t, b, q, m, w in ((-.0177, "head", (0, -.03, 1.80), 10, 1500), (-.0058, "head", (0, -.03, 1.80), 5, 900))]; shake(F, S, "grap2", T, -.05); shake(F, S, "charge1", T, -.06, d=(1, 0, .5))
        except Exception as e: S.warn(f"B4 arcs: {e!r}")
        F.finish(S, c, "B4", 190, 520)
