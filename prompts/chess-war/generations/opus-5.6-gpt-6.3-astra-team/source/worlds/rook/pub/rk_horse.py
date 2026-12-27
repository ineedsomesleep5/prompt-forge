"""The obsidian horse: rises out of the sand, rears, bursts."""
from rk_lib import *
from rk_time import _spline
import knight, bmesh, os
HERE = os.path.dirname(os.path.abspath(__file__)); IMP = np.array([0., .135, .30])      # point of impact in the piece's frame (it looks along +Y = towards the fort after the half turn)
def conch(b, lay, g, L=.0085):
    """broken obsidian: every cut face becomes a shell shaped fracture with ripples, the rims get fine chips"""
    from mathutils.kdtree import KDTree
    for _ in range(6):
        ed = [e for e in b.edges if e.calc_length() > L and any(f.material_index == 2 for f in e.link_faces)]
        if not ed or len(b.verts) > 9000: break
        bmesh.ops.subdivide_edges(b, edges=ed, cuts=1, use_grid_fill=True); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3])
    grp = {}
    for f in b.faces:
        if f.material_index == 2: grp.setdefault(f[lay], []).append(f)
    mv = {}
    for k, fs in grp.items():
        vs = {v for f in fs for v in f.verts}; rim = [v for v in vs if any(f.material_index != 2 or f[lay] != k for f in v.link_faces)]
        if len(rim) < 3 or len(vs) < 8: continue
        kd = KDTree(len(rim)); [kd.insert(v.co, i) for i, v in enumerate(rim)]; kd.balance(); nn = fs[0].normal.copy(); P = np.array([v.co for v in vs]); sz = float(np.ptp(P, 0).max()); d = np.array([kd.find(v.co)[2] for v in vs]); q = P[np.argmin(((P-IMP)**2).sum(1)+g.normal(0, .001, len(P)))]; r = np.linalg.norm(P-q, axis=1); sg = g.uniform(.5, 1.)*(1 if g.random() < .72 else -.7)
        w = 1-np.exp(-d/(.16*sz+1e-6)); dep = -sg*w*sz*.17*(1+.6*fnoise(P, 14., 2, int(g.integers(99))))+w*np.sin(r**.8*230.+4*fnoise(P, 22., 2, 5))*.00085*np.clip(r/(.4*sz+1e-6), .2, 1.4)+w*fnoise(P, 70., 3, 8)*.0009
        for v, x in zip(vs, dep): mv.setdefault(v, []).append(nn*float(x))
    ce = Vector(np.array([v.co for v in b.verts]).mean(0)); rimv = [v for v in b.verts if any(f.material_index == 2 for f in v.link_faces) and len({(f.material_index == 2, f[lay]) for f in v.link_faces}) > 1]
    if rimv:
        P = np.array([v.co for v in rimv]); c = np.clip(np.abs(fnoise(P, 52., 2, 44))*2.6-.30, 0, 1)+np.abs(fnoise(P, 170., 2, 45))*.38
        for v, x in zip(rimv, c): mv.setdefault(v, []).append((ce-v.co).normalized()*float(x)*.0125)
    for v, L_ in mv.items(): v.co += sum(L_, L_[0]*0)
    for f in b.faces:
        if f.material_index == 2: f.smooth = True
def close(b, lay, p):
    """a piece of skin whose cut stayed open (the horse is made of overlapping parts) becomes a solid flake: its rim runs to the seed of its cell, deep inside the body"""
    bd = [e for e in b.edges if len(e.link_faces) == 1]
    if not bd: return
    fs = [f for f in b.faces if f.material_index != 2] or b.faces[:]; ar = sum(f.calc_area() for f in fs)+1e-12; c0 = sum((f.calc_center_median()*f.calc_area() for f in fs), Vector())/ar; n0 = sum((f.normal*f.calc_area() for f in fs), Vector()); n0 = n0.normalized() if n0.length > 1e-9 else Vector((0, 0, 1)); P = np.array([v.co for v in b.verts]); sz = float(np.ptp(P, 0).max()); q = Vector(p); dp = (c0-q).dot(n0)
    if dp < .30*sz: q = q-n0*(.30*sz-dp)
    a = b.verts.new(q)
    for e in bd:
        l = e.link_loops[0]; v0, v1 = l.vert, l.link_loop_next.vert
        try: f = b.faces.new((v1, v0, a))
        except ValueError: continue
        f.normal_update(); k = int(np.argmax(np.abs(np.array(f.normal)))); f.material_index = 2; f.smooth = False; f[lay] = 1000+2*k+(f.normal[k] > 0)
def shards(n=190, seed=4):
    """real Voronoi pieces of the knight, cut once and kept in a small file"""
    fn = os.path.join(HERE, "work", "shards_%d.npz" % n)
    if os.path.exists(fn): return np.load(fn, allow_pickle=True)["S"]
    me = knight.mesh("b", 1); g = np.random.default_rng(seed); src = bmesh.new(); src.from_mesh(me); co = np.array([v.co for v in src.verts]); lo, hi = co.min(0), co.max(0); pts = []
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector as Ve
    bv = BVHTree.FromBMesh(src)
    def inside(p): h = bv.find_nearest(Ve(p)); return h[0] is not None and (Ve(p)-h[0]).dot(h[1]) < .004
    while len(pts) < n:
        p = IMP+g.normal(0, .11, 3) if g.random() < .5 else g.uniform(lo, hi)
        if inside(p): pts.append(p)
    pts = np.array(pts); out_ = []; lay = src.faces.layers.int.new("cut")
    for i, p in enumerate(pts):
        d = np.linalg.norm(pts-p, axis=1); o = np.argsort(d)[1:26]; b = src.copy(); lay = b.faces.layers.int["cut"]
        for k in o:
            q = (pts[k]+p)/2; nn = pts[k]-p; r = bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], plane_co=q, plane_no=nn, clear_outer=True)
            ed = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if ed:
                f = bmesh.ops.holes_fill(b, edges=ed, sides=0)["faces"]
                for x in f: x.material_index = 2; x.smooth = False; x[lay] = int(k)+1
            if not b.faces: break
        if len(b.faces) < 4: b.free(); continue
        close(b, lay, p); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4 or f.material_index == 2]); conch(b, lay, g); b.verts.index_update(); V = np.array([v.co for v in b.verts]); c = (V.min(0)+V.max(0))/2
        out_.append(dict(V=V-c, c=c, F=np.array([[*(v.index for v in f.verts), *([-1]*(4-len(f.verts)))] for f in b.faces]), m=np.array([f.material_index for f in b.faces]), s=np.array([f.smooth for f in b.faces]))); b.free()
    print("SHARDS", len(out_), flush=True); a = np.empty(len(out_), object); a[:] = out_; np.savez_compressed(fn, S=a); return a
def splinter(name, seed, mats):
    """thin razor chip with curved faces"""
    g = np.random.default_rng(seed); n = g.integers(5, 8); an = np.sort(g.uniform(0, 2*pi, n)); P = np.stack([np.cos(an)*g.uniform(.5, 1, n), np.sin(an)*g.uniform(.3, .8, n)], 1); t = g.uniform(.06, .16); V = [(*p, 0) for p in P]+[(*(p*.72+g.normal(0, .06, 2)), t) for p in P]+[(*(P.mean(0)*.4), -t*.55)]
    F3 = [(2*n, (i+1) % n, i) for i in range(n)]; F4 = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]; F3 += [(n, n+i, n+i+1) for i in range(1, n-1)]; return army.mesh(name, np.array(V), [np.array(F4), np.array(F3)], mats, [0]*n+[0]*n+[1]*(n-2), smooth=False)
TK = [(HIT, 0), (HIT+2, 4.5), (HIT+5, 9.5), (HIT+10, 13.5), (HIT+22, 18), (HIT+45, 26), (SNAP-4, 34), (SNAP+12, 74), (SNAP+30, 130)]
HZ = [(752, -.90), (761, -.45), (770, .10), (779, .19), (791, .11), (799, .0), (811, .0)]
F_t = F
def YH(f): return min(0., F(f)+66.)                             # it backs off in front of the driving wall, always just out of reach, then stands
RK_ = [(752, .34), (763, .20), (773, -.08), (784, -.14), (790, -.06), (797, .26), (803, .37), (807, .28), (811, .07)]; _sr, _sz = _spline(RK_), _spline(HZ)
def HT(f):
    """pose of the horse in the frame of its root: tilt, y, z"""
    f = min(HIT, max(750, f)); r = _sr(f)[0]; return r, (-YH(f)/S-.19+.19*math.cos(r) if r > 0 else -YH(f)/S+.19-.19*math.cos(r)), _sz(f)[0]+.19*math.sin(abs(r))-.02
def horse(cam, col_):
    hr = obj("RK_horse_root", None, col_); hr.rotation_euler.z = pi; hr.scale = (S,)*3; o = knight.build("b", 0, "RK_horse"); [c.objects.unlink(o) for c in list(o.users_collection)]; col_.objects.link(o); o.parent = hr
    # bursts out of the sand, looms over the battlements, rears back, comes down on the enemy. Turns about the back edge of its foot, as heavy things do
    for f in range(750, HIT+1): r, ly, lz = HT(f); o.location = (0, ly, lz); o.rotation_euler = (r, 0, 0); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    set_interp(o, "LINEAR")
    for f, v in ((760, .070), (793, .075), (811, .10)): army.set_glow(o, v, f); army.set_crack(o, .10+3.2*v, f)
    tone_mesh(o, 1., .42, "h")                                                       # blacker, polished: weaker mirror of the bright sand
    visible(o, 750, HIT-1); return hr, o
def burst(cam, col_):
    SH = shards(); K = hidden("RK_SHARDS"); mats = [toned(army.stone("b", 1, "rest"), 1., .5, "s", .12), army.inlay("b", 1), m_ember_inside(), toned(knight.head_material("b", 1, "rest"), 1., .5, "s", .12), knight.pupil()]; P, D = [], {k: [] for k in ("mid", "vel", "ax", "om", "tl", "scl")}; g = np.random.default_rng(12); n = 0
    def fly(c, w0, size):
        """c in world units"""
        im = np.array([0., -IMP[1], IMP[2]])*S; d = c-im; r = np.linalg.norm(d)+4; v = d/r*(1.9+58./(r+14))*g.uniform(.75, 1.2)+np.array([0, 1.5, .85])*g.uniform(.6, 1.3)+g.normal(0, .35, 3)*w0; G = .028; zf = size*.35
        t = (v[2]+math.sqrt(max(0, v[2]**2+2*G*max(0, c[2]-zf))))/G; ld = (c+v*t)[:2]; q_ = np.hypot(*ld)
        if q_ < 50: v = v.copy(); v[:2] = (ld/(q_+1e-3)*g.uniform(50, 78)-c[:2])/max(t, 6.)                                  # nothing lands where the castle comes back
        P.append(c); D["vel"].append(v); D["tl"].append(t); a = g.normal(size=3); D["ax"].append(a/np.linalg.norm(a)); D["om"].append(g.uniform(.01, .055)*w0*(1 if size > 8 else 2.2))
    for i, s in enumerate(SH):
        me = army.mesh("RK_sh%03d" % i, s["V"], [s["F"][s["F"][:, 3] >= 0], s["F"][s["F"][:, 3] < 0][:, :3]], mats, np.concatenate([s["m"][s["F"][:, 3] >= 0], s["m"][s["F"][:, 3] < 0]]), sharp=38); attr(me, "army_rest", s["V"]+s["c"], "FLOAT_VECTOR")
        ob = bpy.data.objects.new("RKS_%04d" % n, me); ob["army_fine"] = 1.; K.objects.link(ob); c = s["c"]*S*np.array([-1, -1, 1])+np.array([0, 0, -.03*S]); size = np.ptp(s["V"], 0).max()*S; fly(c, 1., size)
        if size < 17 and g.random() < .20:                                   # some of them come straight at the lens and pass it
            q = AT(HIT+8)[:3]; T_ = g.uniform(8, 16); D["vel"][-1] = (np.array(q)+np.array([0, *(np.array([math.cos(i*2.4), math.sin(i*2.4)])*g.uniform(16, 44))])-c+np.array([0, 0, .014*T_*T_]))/T_; D["tl"][-1] = 90.; D["om"][-1] *= 2
        D["mid"].append(n); D["scl"].append(S); D.setdefault("rsz", []).append(size); n += 1
    m0 = n; om, im_ = army.obsidian(1), bpy.data.materials['RK_ember_inside']
    for q in range(14): ob = bpy.data.objects.new("RKS_%04d" % n, splinter("RK_spl%d" % q, q, [om, im_])); K.objects.link(ob); n += 1
    for q in range(2600):
        s = SH[g.integers(len(SH))]; p = s["V"][g.integers(len(s["V"]))]+s["c"]; c = p*S*np.array([-1, -1, 1])+np.array([0, 0, -.03*S]); z = .22+2.6*g.random()**4; fly(c, 2.4, z); k_ = int(g.integers(m0)); D["mid"].append(k_ if q % 5 else m0+g.integers(14)); D["scl"].append(z/np.ptp(SH[k_]["V"], 0).max() if q % 5 else z*.7)
    import rk_fort; mc = [rk_fort.m_plain("RK_chipw", (.52, .50, .47), .38)]*2; m1 = n
    for q in range(10): ob = bpy.data.objects.new("RKS_%04d" % n, splinter("RK_chip%d" % q, 50+q, mc)); K.objects.link(ob); n += 1
    m2 = n; import pawn; po = pawn.build("w", 1, "RK_tmp_garrison"); tone_mesh(po, .40, .7, "garrison"); ob = bpy.data.objects.new("RKS_%04d" % n, po.data); ob["army_fine"] = 1.; K.objects.link(ob); bpy.data.objects.remove(po); n += 1
    for q in range(1500):
        a = g.normal(0, .55); zz = g.uniform(14, 78); r = 17 if zz > 30 else 24; c = np.array([math.sin(a)*r, YHIT+math.cos(a)*r, zz]); drop = q % 12 == 0; z = g.uniform(4.5, 9.) if drop else (.16+.8*g.random()**5); fly(c, 1.6, z); D["vel"][-1] = np.array([math.sin(a)*g.uniform(.8, 3.2)+g.normal(0, .5), -g.uniform(-.6, 1.6)+g.normal(0, .4), g.uniform(-.2, 2.2)]); v = D["vel"][-1]; D["tl"][-1] = (v[2]+math.sqrt(max(0, v[2]**2+.056*max(0, zz))))/.028; D["mid"].append(m2 if drop else (m1+g.integers(10))); D["scl"].append(z)
    P = np.array(P); D["rsz"] = D["rsz"]+[4.6]*(len(P)-len(D["rsz"])); DD = {k: np.array(v) for k, v in D.items()}; DD["mid"] = DD["mid"].astype(int); DD["big"] = (np.arange(len(P)) < len(SH)).astype(float); me = points("RK_burst", P, **DD); o = obj("RK_burst", me, col_)
    g, gi, go = gtree("RK_burst_move"); T = keyed(g, "T", TK); T = T.min(att(g, "tl")); P0 = out(node(g, "GeometryNodeInputPosition")); p = vm(g, "ADD", P0, vm(g, "ADD", vm(g, "SCALE", att(g, "vel", "FLOAT_VECTOR"), T), vec(g, 0., 0., T*T*-.014)))
    cl = cam_local(g, cam); dv = vm(g, "SUBTRACT", p, cl); dl = vm(g, "LENGTH", dv, o=1).max(.01); clear = att(g, "rsz")*2.3+4.; push = (clear-dl).max(0); push = push*push/(push+3); p = vm(g, "ADD", p, vm(g, "SCALE", dv, push/dl))
    # a free line of sight from the lens to the tower
    tg = vec(g, *(keyed(g, "sight%d" % i, [(q, (axis_point(q, 46) if q > HIT else Vector((0, F_t(q), 50)))[i]) for q in range(HIT-1, HIT+36)], "LINEAR") for i in range(3))); dr = vm(g, "NORMALIZE", vm(g, "SUBTRACT", tg, cl)); dv = vm(g, "SUBTRACT", p, cl); al = vm(g, "DOT_PRODUCT", dv, dr, o=1); pe = vm(g, "SUBTRACT", dv, vm(g, "SCALE", dr, al)); rp = vm(g, "LENGTH", pe, o=1).max(.05); L_ = vm(g, "LENGTH", vm(g, "SUBTRACT", tg, cl), o=1)
    want = (al*.40+att(g, "big")*7)*al.gt(0)*(L_-al-14).gt(0)*keyed(g, "gap", [(HIT+1, 0), (HIT+4, 1), (HIT+25, 1), (HIT+32, 0)]); p = vm(g, "ADD", p, vm(g, "SCALE", pe, (want-rp).max(0)/rp))
    r0 = node(g, "FunctionNodeEulerToRotation", {0: vec(g, 0., 0., att(g, "big")*pi)}); r1 = node(g, "FunctionNodeAxisAngleToRotation"); put(g, att(g, "ax", "FLOAT_VECTOR"), r1.inputs[0]); put(g, T*att(g, "om"), r1.inputs[1]); rr = node(g, "FunctionNodeRotateRotation", rotation_space="GLOBAL"); g.links.new(r0.outputs[0], rr.inputs[0]); g.links.new(r1.outputs[0], rr.inputs[1])
    glow = keyed(g, "glow", [(HIT, .16), (HIT+12, .06), (SNAP, .0), (X, .0)]); geo = store(g, gi.outputs[0], "army_glow", glow); sp = node(g, "GeometryNodeSetPosition"); put(g, geo, sp.inputs[0]); put(g, p, sp.inputs["Position"]); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": K, "Separate Children": True, "Reset Children": True})
    ip = node(g, "GeometryNodeInstanceOnPoints", {"Pick Instance": True}); g.links.new(sp.outputs[0], ip.inputs["Points"]); g.links.new(ci.outputs[0], ip.inputs["Instance"]); put(g, att(g, "mid", "INT"), ip.inputs["Instance Index"]); g.links.new(rr.outputs[0], ip.inputs["Rotation"]); put(g, att(g, "scl")*(att(g, "big").max((T/7.).min(1)*keyed(g, "gone", [(SNAP-10, 1), (SNAP+3, 0)]))), ip.inputs["Scale"]); g.links.new(ip.outputs[0], go.inputs[0]); o.modifiers.new("b", "NODES").node_group = g; visible(o, HIT, X); print("BURST shards", len(SH), "all", len(P), flush=True); return o

def _src(n, g_, lo, hi, back=True):
    """places where sand leaves the horse: mane, neck, cheeks, shoulders"""
    me = knight.mesh("b", 1); V = np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); N = np.zeros(len(V)*3); me.vertices.foreach_get("normal", N); N = N.reshape(-1, 3)
    w = ((N[:, 2] > lo) & (N[:, 2] < hi) & (V[:, 2] > .16) & (V[:, 2] < .69)).astype(float)*np.clip((V[:, 2]-.1)/.3, .3, 1); eye = (V[:, 1] > .035) & (V[:, 2] > .50); w *= np.where(eye, .05, 1)*np.where(V[:, 1] > -.015, .45, 1.); w /= w.sum(); I = g_.choice(len(V), n, p=w); return V[I], N[I]
def _pose_np(p, t):
    L = np.array([HT(k) for k in np.arange(750, 830, .25)]); q = L[np.clip(((t-750)*4).astype(int), 0, len(L)-1)]; c, s_ = np.cos(q[:, 0]), np.sin(q[:, 0]); return np.stack([-p[:, 0], -(p[:, 1]*c-p[:, 2]*s_+q[:, 1]), p[:, 1]*s_+p[:, 2]*c+q[:, 2]], 1)*S
GF = .125
def pour(cam, col_, fil=1700, per=1900):
    """the desert runs off its mane and shoulders while it rises: powder around the sheets"""
    g_ = np.random.default_rng(63); p, N = _src(fil, g_, -.2, .75); a, b = g_.uniform(754, 768, fil), g_.uniform(8, 26, fil); FI = np.repeat(np.arange(fil), per); n = fil*per; t0 = a[FI]+b[FI]*g_.random(n)**1.4; nn = N[FI]*np.array([-1, -1, 1]); tg = np.stack([-nn[:, 1], nn[:, 0], 0*nn[:, 0]], 1); B = _pose_np(p[FI], t0)+nn*.5+tg*(g_.normal(0, 1.1, n))[:, None]+g_.normal(0, .15, (n, 3)); v = nn*np.array([1, 1, 0])*g_.uniform(.02, .16, n)[:, None]+g_.normal(0, .030, (n, 3))*g_.random((n, 1))**2; v[:, 1] += 1.35
    me2 = points("RK_pour", B, vel=v, t0=t0, rr=.010+.050*g_.random(n)**4, ks=.00017+.00062*g_.random(n)**5, gc=g_.random(n)); o = obj("RK_pour", me2, col_); g, gi, go = gtree("RK_pour_move"); f = frame(g); age = f-att(g, "t0"); q = vm(g, "ADD", out(node(g, "GeometryNodeInputPosition")), vm(g, "ADD", vm(g, "SCALE", att(g, "vel", "FLOAT_VECTOR"), age), vec(g, 0., 0., age*age*-GF)))
    sl = node(g, "GeometryNodeSeparateGeometry"); g.links.new(gi.outputs[0], sl.inputs[0]); put(g, age.gt(0)*xyz(g, q)[2].gt(0), sl.inputs[1]); mp = node(g, "GeometryNodeMeshToPoints"); g.links.new(sl.outputs[0], mp.inputs["Mesh"]); put(g, q, mp.inputs["Position"]); put(g, att(g, "rr").min(vm(g, "LENGTH", vm(g, "SUBTRACT", q, cam_local(g, cam)), o=1)*att(g, "ks")), mp.inputs["Radius"]); sm = node(g, "GeometryNodeSetMaterial", {"Material": bpy.data.materials["RK_grain"]}); g.links.new(mp.outputs[0], sm.inputs[0]); g.links.new(sm.outputs[0], go.inputs[0]); me2.materials.append(bpy.data.materials["RK_grain"]); o.modifiers.new("s", "NODES").node_group = g; visible(o, 755, 812); return o
def sheets(cam, col_, nr=230, cols_=9, rows=52, TM=36.):
    """sheets of sand that slide off like water. Every row of a sheet is as old as the sand in it, so the streaks stretch as real falling sand does and the sheets tear into veils"""
    g_ = np.random.default_rng(91); p, N = _src(nr, g_, -.15, .45); nn = N*np.array([-1, -1, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None]+1e-6; tg = np.stack([-nn[:, 1], nn[:, 0], 0*nn[:, 0]], 1); W = g_.uniform(1.6, 5.5, nr); n = cols_*rows; R = np.repeat(np.arange(nr), n); uu = np.tile(np.repeat(np.linspace(-1, 1, cols_), rows), nr); tau = np.tile(np.tile(np.linspace(0, 1, rows)**1.1*TM, cols_), nr)
    q = np.arange(nr*n).reshape(nr, cols_, rows); F_ = np.stack([q[:, :-1, :-1], q[:, 1:, :-1], q[:, 1:, 1:], q[:, :-1, 1:]], -1).reshape(-1, 4); m, nt = mat("RK_sheet"); u, tu, sd, a_, b_, w_ = (geoat(nt, k) for k in ("su", "tau", "seed", "ta", "tb", "sw")); f = keyed(nt, "f", [(700, 700), (900, 900)], "LINEAR"); te = f-tu; k = tu/TM; x = u*w_+sd*97.
    n1 = nz(nt, vec(nt, x*.55, te*.085, sd*31.), 1., 2., .55); n2 = nz(nt, vec(nt, x*3.2, te*.16, sd*17.), 1., 3., .70); n3 = nz(nt, vec(nt, x*9., te*1.3, sd*5.), 1., 1., .8); th = k*.24+.33; al = (n1*.50+n2*.36+n3*.14).step(th, th+.20)*(1-u.abs()._m("POWER", 2.5)).max(0)*te.step(0., 1.)
    al = al*((te-a_)/3.).max(0).min(1)*((b_-te)/9.).max(0).min(1)*(1-k)**.55*(k*14.).min(1)*xyz(nt, out(node(nt, "ShaderNodeNewGeometry"), "Position"))[2].step(-1., 2.)*.92
    c = mixc(nt, n2.step(.32, .68), (.44, .245, .105), (.86, .57, .30)); c = mixc(nt, n3.step(.45, .75)*.5, c, (.97, .72, .43)); d = node(nt, "ShaderNodeBsdfDiffuse", {0: c}); t = node(nt, "ShaderNodeBsdfTranslucent", {0: c}); mx = node(nt, "ShaderNodeMixShader", {0: .42}); nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); tr = node(nt, "ShaderNodeBsdfTransparent"); m2 = node(nt, "ShaderNodeMixShader"); put(nt, al, m2.inputs[0]); nt.links.new(tr.outputs[0], m2.inputs[1]); nt.links.new(mx.outputs[0], m2.inputs[2]); o_ = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(m2.outputs[0], o_.inputs[0])
    me = army.mesh("RK_sheets", p[R], [F_], [m], sharp=None); ta = g_.uniform(752, 764, nr); tb = ta+g_.uniform(14, 34, nr)
    for k_, v_ in (("su", uu), ("tau", tau), ("seed", g_.random(nr)[R]), ("ta", ta[R]), ("tb", tb[R]), ("sw", W[R]), ("vo", g_.uniform(.02, .15, nr)[R])): attr(me, k_, v_)
    attr(me, "sn", nn[R], "FLOAT_VECTOR"); attr(me, "st", tg[R], "FLOAT_VECTOR"); o = obj("RK_sheets", me, col_); T_ = np.arange(745, 815, .125); lut = obj("RK_sheet_lut", points("RK_sheet_lut", np.array([HT(k_) for k_ in T_])), col_); lut.hide_render = True
    g, gi, go = gtree("RK_sheets_move"); f = frame(g); tu = att(g, "tau"); oi = node(g, "GeometryNodeObjectInfo", {"Object": lut}); si = node(g, "GeometryNodeSampleIndex", data_type="FLOAT_VECTOR", domain="POINT", clamp=True); g.links.new(oi.outputs["Geometry"], si.inputs["Geometry"]); put(g, out(node(g, "GeometryNodeInputPosition")), [s_ for s_ in si.inputs if s_.name == "Value" and s_.enabled][0]); put(g, ((f-tu-745)*8)._m("ROUND"), si.inputs["Index"]); r_, ly, lz = xyz(g, E(g, [s_ for s_ in si.outputs if s_.enabled][0]))
    rn_, lyn, lzn = (keyed(g, "now%d" % i, [(q_, HT(q_)[i]) for q_ in range(750, 813)], "LINEAR") for i in range(3)); inh = keyed(g, "inherit", [(786, .88), (797, .12)]); r_, ly, lz = r_+(rn_-r_)*inh, ly+(lyn-ly)*inh, lz.min(lzn+.012)          # falling sand keeps the speed of the horse
    px, py, pz = xyz(g, out(node(g, "GeometryNodeInputPosition"))); cr, sr_ = r_.cos(), r_.sin(); base = vec(g, px*-S, (py*cr-pz*sr_+ly)*-S, (py*sr_+pz*cr+lz)*S); wd = att(g, "su")*att(g, "sw")*(tu*.012+1); sway = ((tu*.19+att(g, "seed")*40-f*.17).sin()*tu*.018)
    P = vm(g, "ADD", vm(g, "ADD", base, vm(g, "SCALE", att(g, "st", "FLOAT_VECTOR"), wd+sway)), vm(g, "ADD", vm(g, "SCALE", att(g, "sn", "FLOAT_VECTOR"), att(g, "vo")*tu+.55+sway*.6), vec(g, 0., 0., tu*tu*-GF))); sp = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], sp.inputs[0]); put(g, P, sp.inputs["Position"]); dg = node(g, "GeometryNodeDeleteGeometry", domain="POINT"); g.links.new(sp.outputs[0], dg.inputs[0]); te = f-tu; put(g, (te.gt(att(g, "ta"))*(att(g, "tb")-te).gt(0)*xyz(g, P)[2].gt(-3)*-1+1).gt(.5), dg.inputs[1]); g.links.new(dg.outputs[0], go.inputs[0]); o.modifiers.new("s", "NODES").node_group = g; visible(o, 755, 812); return o
