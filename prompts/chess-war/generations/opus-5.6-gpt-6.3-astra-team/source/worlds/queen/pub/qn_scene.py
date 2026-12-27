"""World queen: everything that stands, rises and bursts. All motion comes from the frame number."""
from qn_kit import *
from qn_beats import *
import queen, rook, bishop, knight, pawn, king
PIECE = dict(q=queen, r=rook, b=bishop, n=knight, p=pawn, k=king)
def piece(k, side, lod, name, c="misc"):
    o = PIECE[k].build(side, lod, "QN_"+name)
    for cc in list(o.users_collection): cc.objects.unlink(o)
    col(c).objects.link(o); o.scale = (S,)*3; return o
_POSE = camera()
DIRS = [(90-45*k) for k in range(8)]                                  # azimuth of the roads, clockwise from +Y (seen from above)
def road_pos(k, i):                                                   # square i (1, 2, ...) on road k
    a = math.radians(DIRS[k]); L = SQ*(math.sqrt(2) if k % 2 else 1)*i; return Vector((L*math.cos(a), L*math.sin(a), 0))
GIANT_AT = [3, 2, 3, 2, 3, 2, 3, 2]; GIANTS = "rnbnrbqn"               # what stands on the roads
ORDER8 = [0, 1, 2, 3, 4, 5, 6, 7]                                     # first burst at the top of the picture, then like the hand of a clock

# ------------------------------------------------------------------ the queen
def hero():
    o = queen.build("w", 0, "QN_queen"); [c.objects.unlink(o) for c in list(o.users_collection)]; col("hero").objects.link(o); o.scale = (S,)*3; o.rotation_euler.z = 0
    base = np.empty(len(o.data.vertices)*3, np.float32); o.shape_key_add(name="Basis")
    for k in (.25, .5, .75, 1.):
        V, F, M = queen.mesh_data(0, k); sk = o.shape_key_add(name="open%d" % (k*100)); sk.data.foreach_set("co", V.ravel())
    ks = o.data.shape_keys.key_blocks; T = lambda x: OPEN+(HIT-OPEN-3)*x                                                       # crown: one shape hands over to the next
    for i, n in enumerate(("open25", "open50", "open75", "open100")):
        for f, v in ((T(i*.25), 0), (T(i*.25+.25), 1), (T(i*.25+.5), 0 if i < 3 else 1)): ks[n].value = v; ks[n].keyframe_insert("value", frame=f)
    set_interp(o.data.shape_keys, "LINEAR")
    for f, g, c in ((1150, .10, 0), (ROADS-6, .10, 0), (ROADS, 1.1, .0), (ROADS+14, .5, 0), (BURST[-1], .5, 0), (ANSWER+10, .0, 0), (OPEN, .02, 0), (OPEN+8, .5, .45), (HIT-4, 1.5, 1.), (HIT, 4., 1.)): army.set_glow(o, g, f); army.set_crack(o, c, f)
    show(o, 1100, HIT); return o
SPREAD = (ANSWER+5, ANSWER+30); R_FOOT = 27.
def gown(m):
    W = {}
    for n, a, b in (("gown", 1100, ROADS+2), ("gown2", ROADS+3, ANSWER)):
        d = np.load(os.path.join(GEO, n+".npz")); q, t = quads_tris(d["Q"]); me = army.mesh("QN_"+n, d["V"], [q, t], [m], sharp=None); me.attributes.new("flow", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", d["flow"].ravel()); o = obj(n, me, "hero"); show(o, a, b); W[n] = me
    o = obj("gown_wide", W["gown"], "hero"); show(o, SPREAD[1], HIT); o = obj("gown_flow", W["gown"], "hero"); show(o, ANSWER+1, SPREAD[1]-1); G, gi, go = geo_tree("QN_gown_flow"); x, y, z = xyz(G, out(node(G, "GeometryNodeInputPosition"))); r = (x*x+y*y).sqrt(); k = keyed(G, "spread", [(ANSWER, .22), (ANSWER+5, .24), (SPREAD[1], 1.)]); r2 = r.min(R_FOOT)+(r-R_FOOT).max(0)*k; st = node(G, "GeometryNodeSetPosition"); G.links.new(gi.outputs[0], st.inputs[0]); put(G, vec(G, x*r2/r, y*r2/r, z), st.inputs["Position"]); G.links.new(st.outputs[0], go.inputs[0]); o.modifiers.new("flow", "NODES").node_group = G
    g = np.random.default_rng(2); N = 3600; r = 40+170*g.random(N)**.8; a = g.uniform(0, TAU, N); P = np.stack([r*np.cos(a), r*np.sin(a), g.uniform(-2, 3, N)], 1); v = np.stack([np.cos(a)*g.uniform(0, 5, N), np.sin(a)*g.uniform(0, 5, N), g.gamma(2.2, 2.1, N)], 1); t0 = ROADS+r/75+g.uniform(0, 1.5, N); keep = np.ones(N, bool)
    for f in range(ROADS, ROADS+44): t = np.maximum(0, f-t0)[:, None]; keep &= np.linalg.norm(P+v*(1-np.exp(-.04*t))/.04+np.array([0, 0, -.085])*t*t-np.array(_POSE(f)[0]), axis=1) > 26
    o = points("splash", P[keep], g.lognormal(-.55, .8, N)[keep].clip(.15, 4), m, "hero", dict(vel=v[keep], t0=t0[keep]))
    def b(G, pos, rad): t = (frame_value(G)-attr(G, "t0")).max(0); k = (1-(t*-.04).exp())/.04; return vm(G, "ADD", pos, vm(G, "ADD", vm(G, "SCALE", attr(G, "vel", "FLOAT_VECTOR"), k), vec(G, 0., 0., t*t*-.085))), rad*t.step(0, 2)
    points_mod(o, b); show(o, ROADS, ROADS+42)

# ------------------------------------------------------------------ eight roads of light
def tile_mesh(m1, m2):
    s, h, b = SQ*.475, 2.2, 1.1; V, F, M = [], [], []
    for zz, k in ((-h, 1), (h-b*.6, 1), (h, 1-b/s), (h, 1-3.2/s), (h-.5, 1-3.8/s)): V += [(x*s*k, y*s*k, zz) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for r in range(4):
        for j in range(4): F.append((r*4+j, r*4+(j+1) % 4, r*4+4+(j+1) % 4, r*4+4+j)); M.append(1)
    F.append((16, 17, 18, 19)); M.append(0); return mesh_np("tile", np.array(V), F, [m1, m2], M, False)
def front(nt): return keyed(nt, "front", [(ROADS-1, 0), (ROADS, 20), (ROADS+7, 520), (ROADS+22, 2400)], "LINEAR")
def roads():
    m, nt = mat("road"); L = out(node(nt, "ShaderNodeObjectInfo"), 0); r = vm(nt, "LENGTH", L, o=1); fr = front(nt); on = (fr-r).step(0, 25); fresh = ((fr-r).max(0)*-.010).exp()
    lvl = keyed(nt, "level", [(ROADS, 1.), (BURST[-1]+4, 1.), (ANSWER+12, .0), (HIT, 0.)]); P = out(node(nt, "ShaderNodeTexCoord"), 3); n = noise(nt, vm(nt, "ADD", P, L), .05, 5., .6, frame_like(nt)); x, y, z = xyz(nt, P); e = x.abs().max(y.abs())/(SQ*.475); edge = e.step(.55, 1.)
    alt = node(nt, "ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="alt"); al = out(alt, 2)
    now = keyed(nt, "now", [(1200, 1200), (1400, 1400)], "LINEAR"); tb = out(node(nt, "ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="tb"), 2); u = (r-(now-tb)*44-178)/34; pulse = (u*u*-1).exp()
    Q0 = vm(nt, "ADD", P, L); v1 = node(nt, "ShaderNodeTexVoronoi", {"Scale": .16}); put(nt, vm(nt, "ADD", Q0, vm(nt, "SCALE", noise(nt, Q0, .11, 2., .5, color=True), 5.)), v1.inputs["Vector"]); dent = out(v1, 0); dent = (dent*dent*1.5).min(1.); sx, sy, sz = xyz(nt, Q0); sc1 = noise(nt, vec(nt, sx*.05+sy*.012, sy*2.6-sx*.6, 0.), 1., 3., .7).step(.60, .72); sc2 = noise(nt, vec(nt, sx*1.9+sy*.9, sy*.04, 3.), 1., 3., .7).step(.62, .74); pat = noise(nt, Q0, .035, 6., .65)
    seam = e.step(.885, .985); hgt = dent*1.-(sc1+sc2)*.05+noise(nt, Q0, .7, 3., .6)*.10; st = on*lvl*(seam*(1.7+n*1.1)+(.13+dent*.20)*(.5+n*.7))*(1-al*.45)*(1+fresh*.35)+pulse*(.12+seam*2.6)+on*lvl*(r-190).step(0, 260)*.34
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": mixc(nt, al, mixc(nt, pat.step(.3, .7), (.55, .27, .065), (.95, .60, .22)), (.05, .035, .02)), "Metallic": 1.-al*.9, "Roughness": pat*.20+(sc1+sc2)*.10+.10, "Normal": bump(nt, hgt, .36, 1.5), "Emission Color": mixc(nt, (seam*.8+fresh*.3).clamp(), (1., .43, .05), (1., .66, .20)), "Emission Strength": st})
    finish(nt, b); g = army.gold(1); dk, nd = mat("darkglass"); Q_ = vm(nd, "ADD", out(node(nd, "ShaderNodeTexCoord"), 3), out(node(nd, "ShaderNodeObjectInfo"), 0)); w_ = noise(nd, Q_, .045, 7., .62); ve = (noise(nd, vm(nd, "ADD", Q_, vm(nd, "SCALE", noise(nd, Q_, .03, 3., .5, color=True), 30.)), .022, 5., .6)-.5).abs().step(.016, .002); finish(nd, node(nd, "ShaderNodeBsdfPrincipled", {"Base Color": mixc(nd, ve, mixc(nd, w_.step(.3, .75), (.004, .005, .010), (.020, .024, .036)), (.85, .52, .16)), "Metallic": ve, "Roughness": w_*.16+.03, "Specular IOR Level": .5})); me = tile_mesh(m, g); md = tile_mesh(dk, dk); O = []
    T = [(road_pos(k, i), me, float(i % 2) if k % 2 == 0 else 0., 1+BURST[ORDER8.index(k)]) for k in range(8) for i in range(1, 22 if k % 2 else 31)]
    T += [(Vector((i*SQ, j*SQ, 0)), md, 0., 0) for i in range(-4, 5) for j in range(-4, 5) if i and j and abs(i) != abs(j)]
    for q_, (p, me_, al_, lit) in enumerate(T):
        o = obj("sq_%03d" % q_, me_, "roads", p); d = p.length; t = ROADS+d/75+(0 if lit else 3); o["alt"] = al_; o["tb"] = float(lit-1); z0 = -2.45
        for f, z in ((t-2, z0-45), (t+1.5, z0+5), (t+4, z0-1.), (t+7, z0), (ANSWER+2+d*.012, z0), (ANSWER+20+d*.012, z0-60)): o.location.z = z; o.keyframe_insert("location", index=2, frame=f)
        show(o, max(1100, int(t-2)), int(ANSWER+22+d*.012)); O.append(o)
    o = obj("road_centre", me, "roads", (0, 0, -2.45)); o["alt"] = 0.; o["tb"] = 0.; show(o, ROADS-2, HIT)
    for i in range(16):                                                                              # the light the roads throw into the clouds
        k = i//2; p = road_pos(k, (1.6 if k % 2 == 0 else 1.2)+(i % 2)*(3.4 if k % 2 == 0 else 2.5)); l = lamp("road_%d" % i, p+Vector((0, 0, 34)), 0, (1., .60, .22), 12); t = ROADS+p.length/75; key(l.data, "energy", [(t-1, 0), (t+1, 1.0e5), (t+10, 3.5e4), (BURST[-1]+4, 3.5e4), (ANSWER+12, 0)], "LINEAR"); show(l, t-1, ANSWER+12)
    return O
def frame_like(nt): return keyed(nt, "slow", [(1200, 0.), (1400, 5.)], "LINEAR")
def fracture(me, n, seed, col_mats, cells=None):
    """cut a closed mesh into n convex cells (real pieces of the real piece). Returns [(mesh, centre)]"""
    import bmesh
    rnd = random.Random(seed); src = bmesh.new(); src.from_mesh(me); bmesh.ops.remove_doubles(src, verts=src.verts, dist=1e-5); bb = [v.co.copy() for v in src.verts]; z1 = max(v.z for v in bb); P = [Vector(c) for c in cells or []]
    tmp = bpy.data.meshes.new("QN_tmp"); src.to_mesh(tmp); src.free()
    while len(P) < n: v = rnd.choice(bb); k = rnd.random()**.6; P.append(Vector((v.x*k, v.y*k, min(z1, max(0, v.z+rnd.uniform(-.06, .06))))))
    out_ = []
    for i, p in enumerate(P):
        b = bmesh.new(); b.from_mesh(tmp); near = sorted((q for q in P if q is not p), key=lambda q: (q-p).length_squared)[:18]
        for q in near:
            d = q-p
            if d.length < 1e-6: continue
            r = bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], plane_co=(p+q)/2, plane_no=d, clear_outer=True)
            e = [x for x in r["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if e:
                f = bmesh.ops.triangle_fill(b, use_beauty=True, use_dissolve=False, edges=e)["geom"]
                for x in f:
                    if isinstance(x, bmesh.types.BMFace): x.material_index = 2; x.smooth = False
            if not b.faces: break
        if len(b.faces) > 3:
            c = sum((v.co for v in b.verts), Vector())/len(b.verts); bmesh.ops.triangulate(b, faces=b.faces[:]); m = bpy.data.meshes.new("QN_sh"); b.to_mesh(m); m.attributes.new("army_rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [x for v in m.vertices for x in v.co])
            for v in m.vertices: v.co -= c
            for x in col_mats: m.materials.append(x)
            out_.append((m, c))
        b.free()
    bpy.data.meshes.remove(tmp); return out_
FR = {}
def broken(kind, side, n=46):
    if (kind, side) not in FR:
        o = PIECE[kind].build(side, 2 if kind in "nk" else 1, "tmpf"); FR[kind, side] = fracture(o.data, n, 3, [glass_out() if side == "b" else army.stone(side, 1, "rest"), army.inlay(side, 1), ember_in() if side == "b" else army.inside(side, 1, "rest")]); bpy.data.objects.remove(o)
    return FR[kind, side]
def fly(o, c0, rot0, t0, v, w, drag, grav, a, b, step=3, sc=S):
    """rigid flight with air drag, keyed; v units per frame"""
    ax = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); o.rotation_mode = "QUATERNION"; f = a
    while f <= b:
        t = max(0, f-t0); k = (1-math.exp(-drag*t))/drag; o.location = c0+v*k+Vector((0, 0, -grav*t*t)); o.rotation_quaternion = Quaternion(ax, w*k)@rot0; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f); f += 1 if t < 5 else step
    set_interp(o, "LINEAR")
def glass_out():
    """the polished outside of the giants on their flying pieces: like army.obsidian, but it must hold a hand's breadth from the lens: clear mirror, hairline scratches, fine flow lines, deeper ember"""
    if "QN_glass_out" in bpy.data.materials: return bpy.data.materials["QN_glass_out"]
    m = army.stone("b", 0, "rest").copy(); m.name = "QN_glass_out"; m.cycles.emission_sampling = "NONE"; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); P = out(node(nt, "ShaderNodeAttribute", attribute_name="army_rest"), 1); x, y, z = xyz(nt, P)
    fl = noise(nt, vec(nt, x*9., y*9., z*150.+noise(nt, P, 6., 3.)*20.), 1., 5., .6); s1 = noise(nt, vec(nt, x*22.+y*9., y*640.-x*210., z*34.), 1., 2., .5).step(.67, .72); s2 = noise(nt, vec(nt, x*700.+z*260., y*20., z*560.-x*180.), 1., 2., .5).step(.68, .73); pit_ = noise(nt, P, 260., 5., .7)
    def rewire(sock, fn): l = b.inputs[sock].links; v = E(nt, l[0].from_socket) if l else b.inputs[sock].default_value; put(nt, fn(v), b.inputs[sock])
    rewire("Roughness", lambda v: v*.45+pit_.step(.5, .75)*.05+(s1+s2)*.12); b.inputs["Coat Roughness"].default_value = .03; rewire("Emission Strength", lambda v: v*.42)
    nb = node(nt, "ShaderNodeBump", {"Height": fl*.55+pit_*.30-(s1+s2)*.5, "Strength": .30, "Distance": .004}); old = b.inputs["Normal"].links[0].from_socket; nt.links.new(old, nb.inputs["Normal"]); nt.links.new(nb.outputs[0], b.inputs["Normal"]); return m
def ember_in():
    """broken face of obsidian: black glass, thin veins still hot, cooling while it flies"""
    if "QN_ember_in" in bpy.data.materials: return bpy.data.materials["QN_ember_in"]
    m, nt = mat("ember_in"); P = out(node(nt, "ShaderNodeAttribute", attribute_name="army_rest"), 1); gl = out(node(nt, "ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="army_glow"), 2)
    w = vm(nt, "ADD", vm(nt, "ADD", P, vm(nt, "SCALE", noise(nt, P, 7., 3., .6, color=True), .13)), vm(nt, "SCALE", noise(nt, P, 46., 7., .62, color=True), .022))
    def edge(sc): v = node(nt, "ShaderNodeTexVoronoi", {"Scale": sc}, feature="DISTANCE_TO_EDGE"); put(nt, w, v.inputs["Vector"]); return out(v, 0)
    n = noise(nt, P, 5.5, 5., .62); d1, d2, d3 = edge(10.5), edge(31.), edge(88.); fine = noise(nt, P, 74., 8., .66)
    w1 = n.step(.36, .70, .006, .050)*(fine*.9+.55); body = d1.step(w1, w1*.86); core = (1-d1/w1).clamp()                                # sharp banks, the width changes along the vein
    skin_ = 1-fine.step(.535, .565)*(1-core.step(.55, .9))*.93; w2 = n.step(.44, .66, .001, .020)*(fine+.5); hair = d2.step(w2, w2*.7)*.75; w3 = n.step(.54, .70, .0, .030); web = d3.step(w3, w3*.6)*n.step(.52, .60)*.65      # black flakes float on the melt; hairlines and a fine web around the hot spots
    heat_ = (body*skin_*(core*.55+.45)).max(hair).max(web); halo = ((d1*-26).exp())*n.step(.4, .7)*.10; h = (heat_+halo).clamp()
    vb = node(nt, "ShaderNodeTexVoronoi", {"Scale": 5.2}); put(nt, vm(nt, "ADD", P, vm(nt, "SCALE", noise(nt, P, 3., 2., .5, color=True), .16)), vb.inputs["Vector"]); r = out(vb, 0); rip = (r*88+n*9).sin()*r.step(.10, .5)*.055+(r*310+n*22).sin()*.007       # conchoidal ripples run around every point of impact
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": (.010, .008, .010, 1), "Roughness": fine.step(.45, .7)*.10+.06, "Normal": bump(nt, r*1.1+rip+fine*.018-heat_*.10, .62, .02), "Emission Color": ramp(nt, h, (0., (.05, .0015, .0001)), (.45, (.80, .060, .002)), (1., (1., .27, .014))), "Emission Strength": h*h*(gl*.95+.22)}); finish(nt, b); return m
_LENS = {}
def lens(f):
    if f not in _LENS: _LENS[f] = Vector(_POSE(f)[0])
    return _LENS[f]
def passes(c0, v, drag, grav, t0, rad, n=42, gap=7.):
    """does a flying piece stay clear of the lens?"""
    for t in range(0, n+1):
        k = (1-math.exp(-drag*t))/drag
        if (c0+v*k+Vector((0, 0, -grav*t*t))-lens(t0+t)).length < rad+gap: return False
    return True
def giants():
    random.seed(8); lamps = []
    for q, k in enumerate(ORDER8):
        t = BURST[q]; kind = GIANTS[k]; p = road_pos(k, GIANT_AT[k]); G = 1.5; face = Matrix.Rotation(math.atan2(-p.y, -p.x)-math.pi/2, 4, "Z").to_quaternion(); d = p.normalized(); o = piece(kind, "b", 1, "giant_%d" % k, "giants"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = face; o.scale = (S*G,)*3
        t1 = ROADS+p.length/75; o.location = p
        for f, z in ((t1-3, -175), (t1+5, 9), (t1+8, -1), (t1+11, 0), (t-4, 0)): o.location.z = z; o.keyframe_insert("location", index=2, frame=int(f))
        for f, g in ((t-9, 0), (t-1, 1.6)): army.set_glow(o, g, f); army.set_crack(o, min(1, g), f)
        show(o, max(1100, int(t1-3)), t-1)
        for me, c in broken(kind, "b"):
            c0 = p+face@(c*S*G); r = c*S*G; rad = max(v.co.length for v in me.vertices)*S*G; good = False
            for _ in range(40):
                v_ = d*random.uniform(1.2, 7.5)+Vector((random.gauss(0, 2.4), random.gauss(0, 2.4), random.uniform(.2, 5.5)))+(face@Vector((r.x, r.y, 0)))*.10
                if passes(c0, v_, .045, .012, t-1, rad): good = True; break
            if not good: continue
            s = obj("shard", me, "giants"); s.scale = (S*G,)*3; fly(s, c0, face, t-1, v_, random.uniform(.03, .22), .045, .012, t-1, t+42); show(s, t, t+42)
            if q >= 6:                                                              # the last ones burn out in the quiet picture, they do not vanish from one frame to the next
                for f, z in ((t+28, 1.), (t+42, .02)): s.scale = (S*G*z,)*3; s.keyframe_insert("scale", frame=f)
            for f, g in ((t, 1.), (t+8, .8), (t+40, .12)): army.set_glow(s, g, f)
        l = lamp("flash_%d" % k, p+Vector((0, 0, 60)), 0, (1., .36, .08), 10); key(l.data, "energy", [(t-6, 0), (t-1, 4e5), (t, 3.2e6), (t+3, 9e5), (t+12, 1.2e5), (t+28, 0)], "LINEAR"); show(l, t-6, t+28); lamps.append(l)
    # sparks: one point cloud for all eight
    g = np.random.default_rng(5); N = 2600; P, V, T0, R = [], [], [], []
    for q, k in enumerate(ORDER8):
        p = np.array(road_pos(k, GIANT_AT[k])); d = p/np.linalg.norm(p); u = g.normal(0, 1, (N, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); P.append(p+np.array([0, 0, 45])+u*np.array([14, 14, 34])*g.random((N, 1))); V.append(u*g.lognormal(1.3, .6, (N, 1))+d*g.uniform(0, 8, (N, 1))+np.array([0, 0, 1.5])); T0.append(np.full(N, BURST[q], float)); R.append(g.lognormal(-.9, .55, N))
    m, nt = mat("spark"); a = node(nt, "ShaderNodeAttribute", attribute_name="heat"); finish(nt, node(nt, "ShaderNodeEmission", {0: ramp(nt, out(a, 2), (0., (1., .10, .006)), (.5, (1., .22, .02)), (1., (1., .66, .24))), 1: out(a, 2)*11+1.4}))
    P, V, T0, R = np.concatenate(P), np.concatenate(V), np.concatenate(T0), np.concatenate(R); ok = np.ones(len(P), bool)
    for f in range(BURST[0], BURST[-1]+46): t = np.maximum(0, f-T0)[:, None]; ok &= (np.linalg.norm(P+V*(1-np.exp(-.05*t))/.05+np.array([0, 0, -.012])*t*t-np.array(lens(f)), axis=1) > 66) | (t[:, 0] > 44)
    o = points("sparks", P[ok], R[ok]*.42, m, "giants", dict(vel=V[ok], t0=T0[ok]))
    def b(g_, pos, rad):
        t = (frame_value(g_)-attr(g_, "t0")).max(0); k = (1-(t*-.05).exp())/.05; life = t.step(0, 1)*(1-t.step(12, 44)); s = node(g_, "GeometryNodeStoreNamedAttribute", {"Name": "heat"}, data_type="FLOAT", domain="POINT"); return vm(g_, "ADD", pos, vm(g_, "ADD", vm(g_, "SCALE", attr(g_, "vel", "FLOAT_VECTOR"), k), vec(g_, 0., 0., t*t*-.012))), rad*life
    g_ = points_mod(o, b); heat(g_, lambda G: 1-(frame_value(G)-attr(G, "t0")).step(0, 34)); show(o, BURST[0], BURST[-1]+46)
def heat(g, fn, name="heat"):
    """store a per point value on the finished points"""
    m = next(n for n in g.nodes if n.bl_idname == "GeometryNodeSetMaterial"); l = m.inputs["Geometry"].links[0]; src = l.from_socket; g.links.remove(l); s = node(g, "GeometryNodeStoreNamedAttribute", data_type="FLOAT", domain="POINT"); s.inputs["Name"].default_value = name; put(g, fn(g), s.inputs["Value"]); g.links.new(src, s.inputs[0]); g.links.new(s.outputs[0], m.inputs["Geometry"])

# ------------------------------------------------------------------ the answer: a thousand black pieces
WAVE = [(GALAXY-3, -900), (GALAXY-1, 60), (GALAXY, 95), (GALAXY+2, 170), (GALAXY+14, 500), (GALAXY+28, 1300), (GALAXY+34, 1800)]
def gild(m0):
    """copy of a black material that turns to gold behind the wave"""
    m = m0.copy(); m.name = "QN_gild_"+m0.name; nt = m.node_tree; o = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); src = o.inputs[0].links[0].from_socket; P = geom(nt, 0); x, y, z = xyz(nt, P); r = (x*x+y*y).sqrt(); w = keyed(nt, "wave", WAVE, "LINEAR"); n = noise(nt, P, .05, 4., .6); k = (w-r+(n-.5)*90-z*.35)
    g = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": (1., .66, .24, 1), "Metallic": 1., "Roughness": .16, "Emission Color": (1., .56, .12, 1), "Emission Strength": k.step(0, 8)*(1-k.step(6, 34))*.85}); mx = node(nt, "ShaderNodeMixShader", {0: k.step(0, 3)}); nt.links.new(src, mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
def army_ring():
    g = np.random.default_rng(12); C = bpy.data.collections.new("QN_army_src"); kinds = "pppprnbqkbnr"; src = {}
    names = []
    for i, (k, l) in enumerate([(k, l) for l in (1, 2) for k in "pnbrqk"]):
        o = PIECE[k].build("b", l, "QN_src_%02d_%s%d" % (i, k, l)); SRC[k, l] = o; [c.objects.unlink(o) for c in list(o.users_collection)]; C.objects.link(o); o.data = o.data.copy(); ms = [gild(m) if "QN_gild" not in m.name else m for m in o.data.materials]
        for a, m in enumerate(ms): o.data.materials[a] = m
        src[k, l] = i
    CP = [np.array(lens(f)[:2]) for f in [*range(ANSWER, 1352), *range(HIT, GALAXY)] if lens(f).z < 178]; P, I, Z, T, SC, RR = [], [], [], [], [], []; R = 232.; ring = 0
    while len(P) < 1000:
        n = int(TAU*R/(50+R*.018)); off = g.random()
        for j in range(n):
            a = (j+off+g.normal(0, .05))/n*TAU; r = R+g.normal(0, 4); q_ = np.array([r*math.cos(a), r*math.sin(a)]); near = min(np.hypot(*(q_-c)) for c in CP)
            if near < 62: continue
            k = kinds[(j*5+ring*3) % 12]; P.append((r*math.cos(a), r*math.sin(a), 0)); I.append(src[k, 1 if R < 420 else 2]); Z.append(a+math.pi/2+g.normal(0, .05)); T.append(ANSWER-2+min(12, (R-232)*.022)+g.uniform(0, 4.)+4); SC.append(S*g.uniform(.97, 1.05)); RR.append(ring); PLUME.append((P[-1][0]*.93, P[-1][1]*.93, T[-1])) if ring < 2 else None
        R += 52+ring*4.5; ring += 1
    plumes(); me = bpy.data.meshes.new("QN_army"); me.vertices.add(len(P)); me.vertices.foreach_set("co", np.array(P, np.float32).ravel())
    for k, v in (("idx", np.array(I)), ("rz", np.array(Z)), ("t0", np.array(T)), ("sc", np.array(SC)), ("rnd", g.random(len(P)))): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
    o = obj("army", me, "army"); t, gi, go = geo_tree("QN_army"); f = frame_value(t); a = f-attr(t, "t0"); up = a.step(0, 9, kind="SMOOTHERSTEP"); reb = (a-9).max(0); z = up*130-126+up*((reb*.9).sin()*((reb*-.28).exp())*5)
    hop = f-RISEN-attr(t, "rnd")*1.5; h = hop.step(0, 7, kind="LINEAR"); lift = (h*math.pi).sin()*16; pos = out(node(t, "GeometryNodeInputPosition")); ln = vm(t, "LENGTH", pos, o=1); inward = vm(t, "SCALE", pos, 1-h.step(0, 1)*20/ln)
    bang = f-HIT-ln*.02; push = bang.step(0, 14)*(1-(ln-230)/900).max(0); lean = push*.42; pos2 = vm(t, "ADD", inward, vec(t, 0., 0., z+lift-push*6)); pos2 = vm(t, "ADD", pos2, vm(t, "SCALE", vm(t, "NORMALIZE", pos), push*26)); g0 = (f-GALAXY).max(0); turn = g0*g0/(g0+8)*-2.86/ln; px, py, pz = xyz(t, pos2); pos2 = vec(t, px*turn.cos()-py*turn.sin(), px*turn.sin()+py*turn.cos(), pz)
    ci = node(t, "GeometryNodeCollectionInfo", transform_space="ORIGINAL"); ci.inputs["Collection"].default_value = C; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    s = node(t, "GeometryNodeInstanceOnPoints"); mp = node(t, "GeometryNodeMeshToPoints"); t.links.new(gi.outputs[0], mp.inputs["Mesh"]); put(t, pos2, mp.inputs["Position"]); t.links.new(mp.outputs[0], s.inputs["Points"]); t.links.new(ci.outputs[0], s.inputs["Instance"]); s.inputs["Pick Instance"].default_value = True
    ii = node(t, "FunctionNodeFloatToInt"); put(t, attr(t, "idx"), ii.inputs[0]); t.links.new(ii.outputs[0], s.inputs["Instance Index"]); rz = node(t, "ShaderNodeCombineXYZ", {0: lean*-1, 2: attr(t, "rz")+turn}); er = node(t, "FunctionNodeEulerToRotation"); t.links.new(rz.outputs[0], er.inputs[0]); t.links.new(er.outputs[0], s.inputs["Rotation"]); sc = attr(t, "sc"); put(t, vec(t, sc, sc, sc), s.inputs["Scale"])
    gl = node(t, "GeometryNodeStoreNamedAttribute", {"Name": "army_glow"}, data_type="FLOAT", domain="INSTANCE"); put(t, keyed(t, "glow", [(ANSWER, .0), (RISEN+5, .15), (OPEN+10, .30), (HIT, .3), (HIT+8, .05), (HIT+30, .05), (GALAXY-2, .75), (GALAXY+16, .4)]), gl.inputs["Value"]); t.links.new(s.outputs[0], gl.inputs[0]); t.links.new(gl.outputs[0], go.inputs[0]); o.modifiers.new("army", "NODES").node_group = t; show(o, ANSWER-3, 1501); print("ARMY", len(P), "pieces, outer radius", round(R)); return o

def plumes():
    """cloud torn upwards by every piece of the two inner rings: soft bodies of the same cloud, swell, then sink back"""
    g = np.random.default_rng(31); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1); s = bpy.context.object; me = s.data; me.name = "QN_plume"; bpy.data.objects.remove(s); V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
    for sc, a, sd in ((1.5, .42, 3), (3.4, .24, 5), (7.5, .12, 7), (15., .06, 9)): n = queen.noise(V*sc+sd, sd); V = V*(1+a*(1-np.abs(n)*2.2))[:, None]
    me.vertices.foreach_set("co", V.ravel()); me.shade_smooth(); me.materials.append(cloud_mat("vol")); E_ = PLUME
    for i, (x, y, t0) in enumerate(E_):
        o = obj("plume", me, "army", (x, y, -30)); o.rotation_euler = tuple(g.uniform(0, TAU, 3)); r = g.uniform(17, 27)
        for f, z, k in ((t0-1, -32, .3), (t0+6, 4, 1.), (t0+12, 12, 1.15), (t0+24, -4, .95), (t0+40, -26, .6)): o.location.z = z; o.scale = (r*k, r*k, r*k*.72); o.keyframe_insert("location", index=2, frame=int(f)); o.keyframe_insert("scale", frame=int(f))
        show(o, int(t0-1), int(t0+40))
PLUME = []; SRC = {}
# ------------------------------------------------------------------ the black horse
def horse():
    """Nxb8: leaps out of the ring in front of the moon and comes down on her crown, foot first, like a hand sets a piece"""
    G = 1.34; o = piece("n", "b", 0, "horse", "horse"); o.scale = (S*G,)*3; o.rotation_mode = "XYZ"
    K = [(LEAP-6, (-250, 96, -110), 26, -58), (LEAP+1, (-172, 74, 58), 24, -64), (LEAP+7, (-112, 50, 126), 10, -72), (LEAP+13, (-60, 28, 142), -8, -78), (LEAP+18, (-20, 9, 121), -16, -80), (HIT, (-3, 2, 93), -10, -82), (HIT+5, (-22, 16, 112), 6, -80), (HIT+16, (-46, 34, 132), 20, -72), (GALAXY-2, (-62, 49, 140), 26, -62), (GALAXY+7, (-58, 46, 146), 16, -86), (GALAXY+16, (-50.5, 40.2, 96), -6, -120), (GALAXY+22, (-48.7, 38.7, 6), 0, -128.5), (GALAXY+24, (-48.7, 38.7, 0), 0, -128.5), (GALAXY+27, (-48.7, 38.7, 3), 0, -128.5), (GALAXY+30, (-48.7, 38.7, 0), 0, -128.5)]
    for f, l, p, y in K: o.location = l; o.rotation_euler = (math.radians(p), 0, math.radians(y)); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    for f, g in ((LEAP, .25), (HIT, .7), (HIT+6, .2), (GALAXY-4, .6)): army.set_glow(o, g, f)
    for f, q in ((1200, S*G), (GALAXY+7, S*G), (GALAXY+20, S*.98)): o.scale = (q,)*3; o.keyframe_insert("scale", frame=f)
    set_interp(o, "BEZIER", "location"); o.data = o.data.copy()
    for a, m in enumerate(list(o.data.materials)): o.data.materials[a] = gild(m)
    show(o, LEAP-6, 1501); return o
def marble_bits():
    """her crown, collar and stem fly apart in the middle of the gold: pieces of the real queen"""
    random.seed(17)
    for i, (me, c) in enumerate(broken("q", "w", 64)):
        o = obj("bit", me, "gold"); p0 = c*S; up = p0.z/100; ax = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); d = Vector((p0.x, p0.y, 0)); d = (d.normalized() if d.length > .5 else Vector((random.gauss(0, 1), random.gauss(0, 1), 0)).normalized())*random.uniform(34, 105)+Vector((random.gauss(0, 14), random.gauss(0, 14), random.uniform(10, 60)+75*up)); w = random.uniform(1.2, 4.5); o.rotation_mode = "QUATERNION"; o.scale = (S*random.choice([1., 1., 1.25]),)*3
        clear = all((p0+d*(1-math.exp(-t/2.8))*(1+.0022*t)-Vector(CAMP(HIT+t)[0])).length > 26 for t in range(2, GALAXY+8-HIT))
        if not clear: bpy.data.objects.remove(o); continue
        for f in range(HIT-1, GALAXY+9):
            t = max(0, f-HIT+1); b = 1-math.exp(-t/2.8); o.location = p0+d*b*(1+.0022*t); o.rotation_quaternion = Quaternion(ax, w*b+w*.012*t); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
        set_interp(o, "LINEAR"); show(o, HIT, GALAXY+8); army.set_glow(o, .35); army.set_crack(o, .5)
def CAMP(f): return _POSE(f)

# ------------------------------------------------------------------ the explosion
def grow(o, n):
    for f in range(HIT-1, GALAXY+13): s, a = size_at(n, f); o.scale = (s,)*3; o.rotation_euler.z = a; o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", index=2, frame=f)
    set_interp(o, "LINEAR")
def twist(n, me, o):
    """for ten frames only: the crown turns, sinks flat and tears into drops: the arms of the galaxy"""
    o2 = obj(n+"_twist", me, "gold"); g, gi, go = geo_tree("QN_twist_"+n); f = frame_value(g); k = (f-GALAXY+1).step(0, 13); s, a = size_at(n, GALAXY-1); p = vm(g, "SCALE", out(node(g, "GeometryNodeInputPosition")), s); x, y, z = xyz(g, p); r = (x*x+y*y).sqrt(); an = k*(r+30)**-.5*-16+a; c, q = an.cos(), an.sin(); w = 1+k*.55
    nz = node(g, "ShaderNodeTexNoise", {"Scale": .075, "Detail": 2.}); put(g, out(node(g, "GeometryNodeInputPosition")), nz.inputs["Vector"]); d = node(g, "GeometryNodeDeleteGeometry", domain="FACE"); put(g, (k*1.15-out(nz)*1.35+.12).gt(0), d.inputs["Selection"]); g.links.new(gi.outputs[0], d.inputs[0])
    st = node(g, "GeometryNodeSetPosition"); g.links.new(d.outputs[0], st.inputs[0]); put(g, vec(g, (x*c-y*q)*w, (x*q+y*c)*w, z*(1-k*.86)+k*10), st.inputs["Position"]); g.links.new(st.outputs[0], go.inputs[0]); o2.modifiers.new("twist", "NODES").node_group = g; show(o2, GALAXY, GALAXY+9)
def explosion():
    marble_bits(); m = liquid("liquid_big", glow=lambda nt: core_glow(nt, [(HIT-1, 3.), (HIT+3, 2.), (HIT+12, 1.), (HIT+30, .6), (GALAXY-6, .22), (GALAXY+12, .1), (1500, .1)])); B, R = [], []
    for n in SPIN:
        me, b, r = gold_mesh(n, m); o = obj(n, me, "gold"); grow(o, n); show(o, HIT, GALAXY-1); B.append(b); R.append(r); twist(n, me, o)
    e, nt = mat("core"); fl = keyed(nt, "flash", [(HIT-1, 16), (HIT+2, 24), (HIT+10, 6), (GALAXY-16, 1.4), (GALAXY-6, .7), (GALAXY+6, 0)], "LINEAR"); n = noise(nt, out(node(nt, "ShaderNodeTexCoord"), 3), 2.2, 5., .6); fc = 1-out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); e_ = node(nt, "ShaderNodeEmission", {0: mixc(nt, (fc*.8+n*.5-.25).clamp(), (1., .52, .09), (1., .84, .44)), 1: fl.min(4.)*(.35+n)*fc*fc}); mx_ = node(nt, "ShaderNodeMixShader", {0: (fc*1.5+(n-.5)*1.4).step(.15, 1.05)}); nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], mx_.inputs[1]); nt.links.new(e_.outputs[0], mx_.inputs[2]); finish(nt, mx_); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); c = bpy.context.object; c.data.shade_smooth(); c.data.materials.append(e); c.name = "QN_core"; [x.objects.unlink(c) for x in list(c.users_collection)]; col("gold").objects.link(c); c.location = (0, 0, 34)
    for f, s in ((HIT-1, 5), (HIT+2, 40), (HIT+5, 34), (HIT+10, 22), (GALAXY, 17), (GALAXY+10, .1)): c.scale = (s,)*3; c.keyframe_insert("scale", frame=f)
    c.visible_camera = False; show(c, HIT-1, GALAXY+14); l = lamp("core", (0, 0, 52), 0, (1., .76, .42), 20); key(l.data, "energy", [(HIT-2, 0), (HIT, 6e6), (HIT+4, 2.4e6), (HIT+14, 1.1e6), (GALAXY-12, 4e5), (GALAXY, 1.8e5), (GALAXY+20, 1.4e5), (1482, 0)], "LINEAR")
    l0 = lamp("glow", (0, 0, 120), 0, (1., .66, .32), 10); key(l0.data, "energy", [(1150, 1e4), (ROADS-1, 1e4), (ROADS+1, 7e4), (ROADS+12, 7e4), (BURST[-1], 7e4), (ANSWER+10, 0), (OPEN, 0), (HIT-3, 3e5), (HIT, 1.2e6), (HIT+1, 0)], "LINEAR"); show(l0, 1100, HIT)
    l1 = lamp("front", (-30, -78, 30), 0, (1., .74, .42), 9); key(l1.data, "energy", [(1150, 4.5e5), (ROADS-4, 4.5e5), (ROADS+2, 9e4), (ROADS+14, 1.1e5), (BURST[-1], 1.1e5), (ANSWER+12, 3.5e4), (OPEN, 3.5e4), (HIT-2, 3e5), (HIT, 0)], "LINEAR"); show(l1, 1100, HIT)
    # drops: torn off, almost standing in the air
    g = np.random.default_rng(3); N = 2600; u = g.normal(0, 1, (N, 3)); u[:, 2] = np.abs(u[:, 2])*.75; u /= np.linalg.norm(u, axis=1, keepdims=True); r = 70+330*g.random(N)**.6; P = np.concatenate([u*r[:, None]+np.array([0, 0, 40])]+[np.asarray(b) for b in B]); rad = np.concatenate([g.lognormal(-1.15, 1.05, N).clip(.08, 6)]+[np.asarray(x) for x in R]); k = cam_free(P, rad); P, rad = P[k], rad[k]
    o = points("drops", P, rad, liquid("liquid_drops", glow=lambda nt: core_glow(nt, [(HIT, .6), (GALAXY, .25)])), "gold")
    def b(g_, pos, ra): t = (frame_value(g_)-HIT).max(0); s = (1-(t*(-1/2.6)).exp())*(1+t*.0022); return vm(g_, "SCALE", pos, s), ra*(1-(frame_value(g_)-GALAXY).step(0, 10))
    points_mod(o, b); show(o, HIT, GALAXY+10)

def cam_free(P, rad, extra=2.5):
    """no drop may touch the lens on its way"""
    pose = camera(); ok = np.ones(len(P), bool)
    for f in range(HIT, GALAXY+12): t = f-HIT; s = (1-math.exp(-t/2.6))*(1+t*.0022); c = np.array(pose(f)[0]); ok &= np.linalg.norm(P*s-c, axis=1) > rad+extra+rad*2.2
    return ok
# ------------------------------------------------------------------ the galaxy and the rain
def galaxy(N=120000):
    g = np.random.default_rng(21); n1 = int(N*.80); arm = g.integers(0, 4, N); big = arm < 2; r = 44+520*g.beta(1.15, 2.3, N); th0 = arm*math.pi/2+np.where(big, 0, .3); pitch = 2.55; sp = np.where(np.arange(N) < n1, np.where(big, .20, .13)*(1+40/r), 3.); a = th0+pitch*np.log(r/44)+g.normal(0, 1, N)*sp; z = g.normal(0, 1, N)*(3.5+16*np.exp(-((r-44)/60)**2)+r*.012)+16; rad = (g.lognormal(-1.05, .6, N)).clip(.12, 3.); hot = np.exp(-(r-44)/110)*.9+(g.random(N) < .05)*g.random(N)*1.2
    src = g.normal(0, 1, (N, 3)); src[:, 2] = np.abs(src[:, 2])*.8; src /= np.linalg.norm(src, axis=1, keepdims=True); src *= (40+240*g.random(N)**.8)[:, None]; src[:, 2] += 40
    m, nt = mat("galaxy"); h = out(node(nt, "ShaderNodeAttribute", attribute_name="hot"), 2); fc = 1-out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); df = node(nt, "ShaderNodeBsdfDiffuse", {"Color": (1., .56, .15, 1)}); em = node(nt, "ShaderNodeEmission", {0: ramp(nt, h, (0., (1., .46, .06)), (.5, (1., .64, .18)), (1., (1., .86, .52))), 1: (h*h*keyed(nt, "glow", [(GALAXY, .35), (GALAXY+9, 1.2)])+.24)*(.45+fc*fc*fc*1.5)}); ad = node(nt, "ShaderNodeAddShader"); nt.links.new(df.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1])
    Pw, Nn, I_ = geom(nt, 0), geom(nt, 1), geom(nt, 4); rf = vm(nt, "SUBTRACT", vm(nt, "SCALE", Nn, vm(nt, "DOT_PRODUCT", Nn, I_, o=1)*2), I_); toc = vm(nt, "NORMALIZE", vm(nt, "SUBTRACT", (0, 0, 60), Pw)); rx, ry, rz = xyz(nt, rf); glow_ = vm(nt, "DOT_PRODUCT", rf, toc, o=1).step(.55, .97); moon_ = vm(nt, "DOT_PRODUCT", rf, tuple(MOON), o=1).step(.93, .975)
    hor = ((rz*rz)*-60.).exp()*(noise(nt, vm(nt, "SCALE", rf, 5.), 1., 2.).step(.45, .60)); rim = (1-fc)*(1-fc)*(1-fc); bead = vm(nt, "ADD", vm(nt, "SCALE", vec(nt, .20, .092, .016), rz.step(-.6, .9)*.8+.25), vm(nt, "ADD", vm(nt, "SCALE", vec(nt, 1., .60, .17), glow_*glow_*(1.1+h)+hor*.55+rim*.40), vm(nt, "SCALE", vec(nt, 1., .92, .74), moon_*2.6)))      # a grain large enough to be seen as a drop is a mirror ball: dark sky, the horizon as a thin line, one hot spot, the moon
    px = (out(node(nt, "ShaderNodePointInfo"), 1)/out(node(nt, "ShaderNodeCameraData"), 2)).step(.0011, .0032); mx = node(nt, "ShaderNodeMixShader", {0: px}); be = node(nt, "ShaderNodeEmission", {0: bead, 1: 1.}); nt.links.new(ad.outputs[0], mx.inputs[1]); nt.links.new(be.outputs[0], mx.inputs[2]); finish(nt, mx)
    o = points("galaxy", src, rad, m, "galaxy", dict(gr=r, ga=a, gz=z, hot=hot, dl=g.random(N)))
    def bld(G, pos, ra):
        f = frame_value(G); t = f-GALAXY; k = (t-attr(G, "dl")*4).step(-2, 8); r_ = attr(G, "gr"); w = (r_+30)**-.72*2.2; an = attr(G, "ga")+w*(t-22)*-1; tgt = vec(G, r_*an.cos(), r_*an.sin(), attr(G, "gz")); swirl = 1-k; x, y, z = xyz(G, pos); q = (swirl*2.6); xr, yr = x*q.cos()-y*q.sin(), x*q.sin()+y*q.cos(); fall = (f-RAIN).max(0)
        p = vm(G, "ADD", vm(G, "SCALE", vec(G, xr, yr, z), 1-k), vm(G, "SCALE", tgt, k)); return vm(G, "ADD", p, vec(G, 0., 0., fall*fall*-.012)), ra*t.step(0, 5)*(1-(f-attr(G, "dl")*9).step(1452, 1462)*(1-(r_/300).step(.75, 1.1))*(attr(G, "dl")*50).sin().abs().step(.22, .30))*keyed(G, "near", [(1440, 1.)]+[(f_, max(.10, min(1., _POSE(f_)[0].z/260))) for f_ in range(1462, 1502, 3)], "LINEAR")
    points_mod(o, bld); show(o, GALAXY, 1501)
    # rain: drops that fall beside us, a little slower than the lens
    N = 1500; ph = g.uniform(0, TAU, N); rr = 9+130*g.random(N)**.7; z0 = g.uniform(-40, 420, N); o = points("rain", np.stack([rr*np.cos(ph), rr*np.sin(ph), z0], 1), g.lognormal(-.75, .75, N).clip(.12, 2.6)*(rr/30).clip(.3, 1.6), bpy.data.materials["QN_liquid_big"], "galaxy")
    def rn(G, pos, ra): f = frame_value(G); t = (f-RAIN).max(0); gone = 1-(f-1495).step(0, 3); return vm(G, "ADD", pos, vec(G, 0., 0., t*-5.2-t*t*.035)), ra*(f-RAIN+4).step(0, 8)*gone
    points_mod(o, rn); show(o, RAIN-4, 1499)
def court():
    """the gold settles: a board of dark glass closes around the square of light, and the gilded pieces of the eight roads take their squares"""
    up = Vector(UP).normalized(); R = Matrix.Rotation(math.atan2(up.y, up.x)-math.pi/2, 3, "Z"); A = math.atan2(up.y, up.x)-math.pi/2; ga = army.gold(1); dk, nd = mat("court_dark"); finish(nd, node(nd, "ShaderNodeBsdfPrincipled", {"Base Color": (.004, .007, .018, 1), "Roughness": .12})); W = "rbnqrbnq"
    def tl(m): me = tile_mesh(m, ga); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", v); me.vertices.foreach_set("co", v/S); return me
    ml, md = tl(army.marble(1)), tl(dk)
    for i in range(-4, 5):
        for j in range(-4, 5):
            c = max(abs(i), abs(j))
            if c == 0: continue
            a = (math.atan2(i, j)/TAU) % 1.; t = GALAXY+9+c*3.2+a*7; p = R@Vector((i*SQ, j*SQ, -2.45)); o = obj("court_sq", ml if (i+j) % 2 == 0 else md, "court", p); o.scale = (S,)*3; o.rotation_euler.z = A
            for f, z in ((t-1, -60), (t+4, 3), (t+7, -3.4), (t+10, -2.45)): o.location.z = z; o.keyframe_insert("location", index=2, frame=f)
            show(o, int(t-1), 1501); kind = None
            if c == 1: kind = W[int(round(a*8)) % 8]
            elif c == 2 and (abs(i), abs(j)) in ((1, 2), (2, 1)): kind = "p"
            elif c == 3 and abs(i) == abs(j): kind = "r"
            elif c == 3 and (i+j) % 2 and abs(i) != abs(j): kind = "p" if min(abs(i), abs(j)) else "n"
            if (i, j) == (1, 0): kind = None                                       # here the black horse comes down, gold now
            if kind:
                o = obj("court_"+kind, SRC[kind, 1].data, "court", (p.x, p.y, 0)); o.scale = (S*.94,)*3; o.rotation_euler.z = math.atan2(-p.y, -p.x)-math.pi/2; t += 4
                for f, z in ((t-1, -150), (t+6, 7), (t+9, -1.5), (t+12, 0)): o.location.z = z; o.keyframe_insert("location", index=2, frame=f)
                show(o, int(t-1), 1501)
def mountains():
    """peaks of a sunken land in the sea of clouds: eroded rock and snow, moon on the ridges, haze between them"""
    d = np.load(os.path.join(GEO, "mountains.npz")); m, nt = mat("mountain"); P, N = geom(nt, 0), geom(nt, 1); x, y, z = xyz(nt, P); L = (x*x+y*y).sqrt(); n = noise(nt, P, .011, 6., .62); n2 = noise(nt, P, .055, 6., .66); nz = xyz(nt, N)[2]; snow = (nz+(n-.5)*.55+(z-120)*.0004).step(.60, .72); bn = bump(nt, n2, .8, 9.)
    face = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5, "Normal": bn}), 1); lit = vm(nt, "DOT_PRODUCT", bn, tuple(MOON), o=1).step(-.25, .55); rim = face*face*face*lit*.55
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": mixc(nt, snow, mixc(nt, n2, (.012, .015, .024), (.065, .070, .085)), (.66, .72, .84)), "Roughness": .75, "Normal": bn, "Emission Color": (.50, .68, 1., 1), "Emission Strength": rim})
    fog = (1-((L-700)*-.00034).exp()).clamp()*(.35+.65*((z.max(-90)+90)*-.006).exp()); e = node(nt, "ShaderNodeEmission", {0: (.030, .062, .155, 1), 1: 1.}); mx = node(nt, "ShaderNodeMixShader", {0: fog}); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); finish(nt, mx)
    o = obj("mountains", army.mesh("QN_mountains", d["V"], [d["Q"]], [m], sharp=None), "sky"); show(o, 1100, GALAXY+14); return o
def drift():
    """gold drops and moon dust that hang in the still air, the lens flies through them"""
    g = np.random.default_rng(41); F = np.arange(1168, 1254); C = np.array([list(lens(int(f))) for f in F])
    for nm, N, lo, hi, r0, sg, gap, m in (("drift_gold", 420, 12, 95, -.95, .55, 5., bpy.data.materials["QN_liquid_drops"]), ("drift_dust", 5200, 7, 130, -2.75, .35, 3.5, None)):
        if m is None: m, nt = mat("dust"); finish(nt, node(nt, "ShaderNodeEmission", {0: (.74, .85, 1., 1), 1: 1.5}))
        q = g.integers(0, len(F), N); u = g.normal(size=(N, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; P = C[q]+u*(lo+(hi-lo)*g.random(N)**.7)[:, None]; R = g.lognormal(r0, sg, N); v = np.stack([g.normal(0, .035, N), g.normal(0, .035, N), g.uniform(.03, .16, N)], 1); ok = P[:, 2] > 5
        for i, f in enumerate(F): ok &= np.linalg.norm(P+v*(f-1168)-C[i], axis=1) > gap+R*5
        o = points(nm, P[ok], R[ok], m, "hero", dict(vel=v[ok], ph=g.uniform(0, TAU, ok.sum()))); points_mod(o, lambda G, pos, ra: (vm(G, "ADD", pos, vm(G, "SCALE", attr(G, "vel", "FLOAT_VECTOR"), frame_value(G)-1168)), ra*(1-(frame_value(G)-1246).step(0, 6)))); show(o, 1100, 1252)
def birds():
    """a small flock round her crown: they show how tall she is, and fly up when the roads burst out"""
    C = bpy.data.collections.new("QN_bird_src"); m, nt = mat("bird"); finish(nt, node(nt, "ShaderNodeBsdfDiffuse", {"Color": (.80, .82, .86, 1)}))
    for k in range(8):
        a = k/8*TAU; V, F = [], []; w1, w2 = .75*math.sin(a), .75*math.sin(a)+.55*math.sin(a-1.1)
        for sd in (-1, 1):
            n0 = len(V); y1, z1 = .50*math.cos(w1), .50*math.sin(w1); y2, z2 = y1+.55*math.cos(w2), z1+.55*math.sin(w2)
            for x0, x1, y, z in ((.13, -.15, .03, 0), (.20, -.13, y1, z1), (-.02, -.16, y2, z2)): V += [(x0, sd*y, z+.012), (x1, sd*y, z)]
            F += [(n0, n0+1, n0+3, n0+2), (n0+2, n0+3, n0+5, n0+4)]
        n0 = len(V); V += [(.34, 0, .02), (.05, .055, 0), (.05, 0, .06), (.05, -.055, 0), (.05, 0, -.05), (-.42, .07, .0), (-.42, -.07, .0)]; F += [(n0, n0+1, n0+2, n0+2), (n0, n0+2, n0+3, n0+3), (n0, n0+3, n0+4, n0+4), (n0, n0+4, n0+1, n0+1), (n0+1, n0+5, n0+6, n0+3)]
        me = bpy.data.meshes.new("QN_bird%d" % k); me.from_pydata(V, [], [tuple(dict.fromkeys(f)) for f in F]); me.materials.append(m); C.objects.link(bpy.data.objects.new("QN_bird_%d" % k, me))
    g = np.random.default_rng(6); N = 34; me = bpy.data.meshes.new("QN_birds"); me.vertices.add(N)
    for k, v in (("r", g.uniform(26, 62, N)), ("a0", g.normal(-1.2, .9, N)), ("h", g.uniform(66, 112, N)), ("w", g.uniform(.030, .046, N)), ("ph", g.uniform(0, 8, N)), ("sz", g.uniform(1.5, 2.1, N))): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", v.astype(np.float32))
    o = obj("birds", me, "hero"); t, gi, go = geo_tree("QN_birds"); f = frame_value(t); q = f-1200; up = (f-1246).max(0); a = attr(t, "a0")+q*attr(t, "w"); r = attr(t, "r")+up*up*.10+(q*.07+attr(t, "ph")).sin()*3; h = attr(t, "h")+(q*.05+attr(t, "ph")*2).sin()*4+up*3.2; pos = vec(t, r*a.cos(), r*a.sin(), h)
    ci = node(t, "GeometryNodeCollectionInfo", transform_space="ORIGINAL"); ci.inputs["Collection"].default_value = C; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True; s_ = node(t, "GeometryNodeInstanceOnPoints"); mp = node(t, "GeometryNodeMeshToPoints"); t.links.new(gi.outputs[0], mp.inputs["Mesh"]); put(t, pos, mp.inputs["Position"]); t.links.new(mp.outputs[0], s_.inputs["Points"]); t.links.new(ci.outputs[0], s_.inputs["Instance"]); s_.inputs["Pick Instance"].default_value = True
    ii = node(t, "FunctionNodeFloatToInt", rounding_mode="FLOOR"); put(t, (q*.62+attr(t, "ph")+800)._m("FLOORED_MODULO", 8), ii.inputs[0]); t.links.new(ii.outputs[0], s_.inputs["Instance Index"]); rz = node(t, "ShaderNodeCombineXYZ", {0: -.45, 1: 0., 2: a+math.pi/2}); er = node(t, "FunctionNodeEulerToRotation"); t.links.new(rz.outputs[0], er.inputs[0]); t.links.new(er.outputs[0], s_.inputs["Rotation"]); z = attr(t, "sz"); put(t, vec(t, z, z, z), s_.inputs["Scale"]); t.links.new(s_.outputs[0], go.inputs[0]); o.modifiers.new("fly", "NODES").node_group = t; show(o, 1100, 1272); return o
def gate_out():
    up = Vector(UP).normalized(); root, win, rim = gate.add_gate(X2, (0, 0, GATE_Z), SQ, (0, 0, 1), tuple(up), "gold"); A = math.atan2(up.y, up.x)-math.pi/2; R = Matrix.Rotation(A, 3, "Z"); rnd = random.Random(5); h = SQ*.5/S
    # her square: marble with gold veins, light wells up in the cracks, then it bursts towards us and the window is open
    V = [(x*h, y*h, z) for z in (.004, .032) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; me = mesh_np("lid", V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], (), smooth=False); C = [(rnd.uniform(-h, h)*(.35+.65*rnd.random()), rnd.uniform(-h, h)*(.35+.65*rnd.random()), .018) for _ in range(34)]
    for i, (q, c) in enumerate(fracture(me, 34, 5, [army.marble(0, "rest"), army.gold(1), army.inside("w", 1, "rest")], C)):
        o = obj("lid", q, "gate"); o.scale = (S,)*3; p = R@(c*S)+Vector((0, 0, GATE_Z)); d = Vector((p.x, p.y, 0)); d = d.normalized() if d.length > 1 else Vector((1, 0, 0)); v = d*rnd.uniform(5.5, 10.)+Vector((0, 0, rnd.uniform(2., 9.))); q0 = Matrix.Rotation(A, 4, "Z").to_quaternion(); random.seed(i+90); fly(o, p, q0, 1471, v, rnd.uniform(.06, .3), .03, .004, 1470, 1500, 1); o.location = p; o.keyframe_insert("location", frame=GALAXY); show(o, GALAXY, 1497)
        for f, g, k in ((GALAXY, .1, 0.), (GALAXY+10, .5, .35), (1468, 1.6, 1.), (1471, 3., 1.), (1480, .4, 1.)): army.set_glow(o, g, f); army.set_crack(o, k, f)
    l = lamp("under", (0, 0, 26), 0, (1., .74, .40), 7); key(l.data, "energy", [(GALAXY+8, 0), (1462, 2.5e4), (1470, 1.2e5), (1472, 4e5), (1484, 5e4), (1496, 0)], "LINEAR"); show(l, GALAXY+8, 1496)
    for o in (root, win, rim):
        if o and o is not win: show(o, GALAXY, 1501)
