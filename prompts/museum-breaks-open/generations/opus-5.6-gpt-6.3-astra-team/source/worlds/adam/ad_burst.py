"""ADAM: the touch. Pure pigment: powder plumes (skin of a baked density, light stored on it), liquid paint, millions of grains, gold; one flash of light."""
from ad_core import *
BURST_OFF = 1456

def burst_keys(delay=0., k=1., f1=BURST_OFF): return [(f, burst(max(F_TOUCH, f-delay))*k) for f in range(F_TOUCH, f1+1)]

def powder_mat(name="powder", free=False):
    """pigment powder: matt, shadows stay full of colour, grains to the smallest scale"""
    m, nt = mat(name); c = out(node(nt, "ShaderNodeObjectInfo"), "Color"); P = geom(nt, 0); ob = out(node(nt, "ShaderNodeTexCoord"), 3); at = lambda a: attr(nt, a); r = vm(nt, "LENGTH", ob, o=1)
    n0 = noise(nt, ob, 7., 3., .55); q = vm(nt, "SCALE", ob, 1.); n1 = noise(nt, q, 34., 6., .66); n2 = noise(nt, vm(nt, "ADD", q, tuple(SUN*.012)), 34., 6., .66); g1 = noise(nt, P, 1.1, 5., .70); g2 = noise(nt, vm(nt, "ADD", P, tuple(SUN*.45)), 1.1, 5., .70)
    rel = 1+(n1-n2).step(-.13, .13, -.34, .34, "LINEAR")+(g1-g2).step(-.16, .16, -.30, .30, "LINEAR"); cdn = out(node(nt, "ShaderNodeCameraData"), 2).step(18., 120., 1., 0.); s1 = noise(nt, P, 7.5, 3., .75); s2 = noise(nt, vm(nt, "ADD", P, tuple(SUN*.07)), 7.5, 3., .75); rel = rel+(s1-s2).step(-.16, .16, -.55, .55, "LINEAR")*cdn; ao = at("l_ao").step(0, 1, .34, 1.06)
    s = rel*ao*(at("l_sun")*1.05+(at("l_ms")**1.5)*.62)+at("l_sky")*ao*.26+.05
    deep = vm(nt, "MULTIPLY", c, vm(nt, "ADD", vm(nt, "SCALE", c, .80), (.16, .16, .16))); hot = mixc(nt, .05, c, (1., .97, .92)); base = mixc(nt, s.step(.18, 1.15), deep, hot); base = mixc(nt, n0.step(.35, .70)*.30, base, vm(nt, "SCALE", base, .62))
    # light from the heart: it shines out of the clefts and dies away as time slows down
    heart = keyed(nt, "heart", [(F_TOUCH, 7.), (1391, 4.6), (1397, 2.2), (1406, 1.0), (1424, .55), (1440, .22), (1460, 0.)]); gl = ((r*-3.4).exp())*heart*(1.25-ao*.55)
    dark = keyed(nt, "night", [(1454, 1.), (1470, .46)])
    c2 = vm(nt, "ADD", vm(nt, "SCALE", base, (s*.80+gl*.55)*dark), vm(nt, "SCALE", (1., .80, .50), (gl*gl)*.045))
    # while we are inside: dark gaps between the walls, and the sun comes through their thin edges from behind
    ins = keyed(nt, "inside", [(1410, 0.), (1420, 1.), (1434, 1.), (1441, 0.)]); lw_ = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); rim = (lw_+(n1-.5)*.35).step(.18, 1.02); c2 = vm(nt, "ADD", vm(nt, "SCALE", c2, 1-ins*(1-ao.step(.45, 1.02, .10, 1.))), vm(nt, "SCALE", vm(nt, "ADD", vm(nt, "SCALE", c, 1.25), (.05, .035, .02)), rim*rim*ins*.42))
    f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); cd = out(node(nt, "ShaderNodeCameraData"), 2); al = (f+(g1-.5)*1.5+(n1-.5)*.7).step(.98, .74); CUT = keyed(nt, "cut", [(f, cut(f)*1.02) for f in range(1428, 1457, 2)], "LINEAR"); ero = keyed(nt, "ero", [(1430, 0.), (1440, .34), (1444, .50), (1447, .70)]); al = al*cd.step(4., 22.)*((r-CUT)+(n1-.5)*.25).step(-.02, .03)*((n1*.6+n0*.4)-ero).step(-.02, .03)
    if not free: nc = keyed(nt, "nearpow", [(1429, 0.), (1432, 1.), (1436, 1.), (1440, 0.)]); al = al*(1-nc*(1-((cd-95.)+(n1-.5)*70.+(n0-.5)*50.).step(0., 9.)))
    if not free: tear = (at("l_ed")*17.+(n1-.5)*1.1+(n0-.5)*.8+(g1-.5)*.35).step(.34, .42); al = al*(1-ins*(1-tear))
    if free: c2 = vm(nt, "ADD", c2, vm(nt, "MULTIPLY", c, vm(nt, "SCALE", (1.15, .74, .40), (xyz(nt, geom(nt, 1))[2]*-1+.25).max(0.)*keyed(nt, "under", [(1455, 0.), (1470, .85)]))))
    if free: al = (f+(g1-.5)*1.5+(n1-.5)*.9).step(.98, .62)*cd.step(6., 40.)*((n1*.6+n0*.4)-(1-r).step(.2, .9)*.42).step(-.02, .10)
    e = node(nt, "ShaderNodeEmission", {0: c2, 1: 1.}); finish(nt, mixs(nt, al, node(nt, "ShaderNodeBsdfTransparent"), e)); return m

def paint_mat():
    m, nt = mat("liquid"); c = out(node(nt, "ShaderNodeObjectInfo"), "Color"); ob = out(node(nt, "ShaderNodeTexCoord"), 3); n = noise(nt, ob, 5., 3., .5); d = keyed(nt, "night", [(1452, 1.), (1470, .3)])
    cc = mixc(nt, n.step(.4, .7)*.14, c, vm(nt, "MULTIPLY", c, c)); b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": cc, "Roughness": .10, "IOR": 1.5, "Coat Weight": 1., "Coat Roughness": .02, "Emission Color": cc, "Emission Strength": d*.22, "Normal": bump(nt, noise(nt, ob, 60., 2.), .12, .01)})
    CUT = keyed(nt, "cut", [(f, cut(f)*1.02) for f in range(1428, 1457, 2)], "LINEAR"); r = vm(nt, "LENGTH", ob, o=1); near = ((out(node(nt, "ShaderNodeCameraData"), 2)-keyed(nt, "nearcut", [(1420, 8.), (1426, 85.), (1437, 85.), (1445, 10.)]))+(noise(nt, ob, 9., 3.)-.5)*30).step(0., 6.)*((r-CUT)+(noise(nt, ob, 6., 2.)-.5)*.22).step(0., .02); finish(nt, mixs(nt, near, node(nt, "ShaderNodeBsdfTransparent"), b)); return m

def lane(u, h):
    """the lens flies through the upper front of the burst: there blue and turquoise stand on the left, magenta and red on the right, no yellow and no orange that would mix to brown"""
    if u[1] > .62 or u[2] < .22 or abs(u[0]) > .68: return h
    if u[0] < -.02: return 5 if h in (5, 3) else 0
    return 1 if h in (1, 7) else 6
def plumes(name="burst_d", f1=1447):                                             # after that they are only invisible layers, too many of them for the ray: black rags
    d = np.load(os.path.join(DATA, name+"_skin.npz")); P, T, pl, pc = d["P"], d["T"], d["pl"], d["pc"]; m = powder_mat(); g = np.random.default_rng(2); o_ = np.argsort(pl, kind="stable"); T, pl = T[o_], pl[o_]; ids, st = np.unique(pl, return_index=True); st = np.append(st, len(pl)); n = 0; mp = np.full(len(P), -1, np.int64)
    L = {a: d[a] for a in ("l_sun", "l_ms", "l_sky", "l_ao", "l_ed")}; F = np.arange(F_TOUCH, f1+1)
    for q, i in enumerate(ids):
        t = T[st[q]:st[q+1]]; u = np.unique(t)
        if len(u) < 60: continue
        mp[u] = np.arange(len(u)); me = mesh_np("pl%03d" % i, P[u], mp[t], [m], attrs={a: v[u] for a, v in L.items()}); o = obj("pl%03d" % i, me, "burst", tuple(G)); h = lane(d["U"][i], pc[i]); c = np.array(PIG[h] if h != 2 else lin("FFAE00")); c = np.clip(c*g.uniform(.82, 1.15)+g.normal(0, .012, 3), .004, 1); o.color = (*c, 1); n += len(u)
        dl = g.uniform(0, .9); a = g.normal(0, .05); w = g.normal(0, .05, 3); o.visible_shadow = False
        ks = [burst(max(F_TOUCH, f-dl*max(0, 1-(f-F_TOUCH)/14)))*(1+a*min(1, (f-F_TOUCH)/10)) for f in F]; fast_keys(o, "scale", F, [ks, ks, [k_*flat(f) for k_, f in zip(ks, F)]]); fast_keys(o, "rotation_euler", F, [[w[k]*max(0, f-1396)/60 for f in F] for k in range(3)]); show(o, F_TOUCH, f1)
    print("PLUMES", n, "points", flush=True)

def fast_keys(o, path, F, vals):
    """keys on all axes at once, linear"""
    ad = o.animation_data or o.animation_data_create()
    if not ad.action: o.keyframe_insert(path, frame=int(F[0]))
    for k, v in enumerate(vals):
        fc = next((c for c in fcurves(o) if c.data_path == path and c.array_index == k), None)
        if fc is None: o.keyframe_insert(path, frame=int(F[0])); fc = next(c for c in fcurves(o) if c.data_path == path and c.array_index == k)
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(F)); co = np.empty(2*len(F), np.float32); co[0::2] = F; co[1::2] = v; fc.keyframe_points.foreach_set("co", co)
        for p in fc.keyframe_points: p.interpolation = "LINEAR"
        fc.update()

def liquid(f1=BURST_OFF):
    m = paint_mat(); g = np.random.default_rng(6); F = np.arange(F_TOUCH, f1+1); n = 0
    for c in range(8):
        d = np.load(next(p for p in (os.path.join(DATA, "liq%s_%d.npz" % (q, c)) for q in "db") if os.path.exists(p))); P, T = d["P"], d["T"]; k = g.uniform(1.04, 1.16); w = g.normal(0, .06, 3); n += len(P); q = P[T].mean(1); u = q/np.maximum(np.linalg.norm(q, axis=1), 1e-6)[:, None]; tg = np.full(len(T), c)
        if c in (2, 3, 7): z_ = (u[:, 1] < (.62 if c == 2 else .93)) & (u[:, 2] > .22) & (np.abs(u[:, 0]) < .68); q_ = q[z_]; me_ = .11*np.sin(q_[:, 2]*13+1.3+2*np.sin(q_[:, 1]*9))+.06*np.sin(q_[:, 2]*31+q_[:, 1]*17)+.03*np.sin(q_[:, 1]*63+q_[:, 2]*49); tg[z_] = np.where(q_[:, 0] < -.02+me_*np.minimum(1, np.linalg.norm(q_, axis=1)*2.5), 0 if c != 3 else 5, 6 if c != 7 else 1)
        for h in np.unique(tg):
            t = T[tg == h]; ix, iv = np.unique(t, return_inverse=True); o = obj("liq%d_%d" % (c, h), mesh_np("liq%d_%d" % (c, h), P[ix], iv.reshape(-1, 3), [m]), "burst", tuple(G)); o.color = (*PIG[h], 1)
            kk = [burst(f)*k*(1-.25*math.exp(-(f-F_TOUCH)/5.)) for f in F]; fast_keys(o, "scale", F, [kk, kk, [k_*flat(f) for k_, f in zip(kk, F)]]); fast_keys(o, "rotation_euler", F, [[w[j]*max(0, f-1396)/60 for f in F] for j in range(3)]); show(o, F_TOUCH, f1)
    print("LIQUID", n, "points", flush=True)

def dust(n=1500000, f1=BURST_OFF):
    """grains: thrown out along the rays, ahead of the plumes; they drift while time stands still"""
    d = np.load(os.path.join(DATA, "burst_b_skin.npz")); g = np.random.default_rng(12); P, T, pl, pc = d["P"], d["T"], d["pl"], d["pc"]; i = g.integers(0, len(T), n); p = P[T[i, 0]]; r = np.linalg.norm(p, axis=1); k = r > .30; p, i, r = p[k], i[k], r[k]; n = len(p); u = p/r[:, None]; e = g.exponential(.085, n)*(.4+r); s = r+e
    p = u*s[:, None]+ndnoise(u*6, g)*.05*(e/.1)[:, None].clip(0, 1.5)+g.normal(0, .006, (n, 3)); pp, bb = np.array([cam(f)[0]-G for f in np.arange(1413, 1480, 1.)]), np.array([burst(f) for f in np.arange(1413, 1480, 1.)])
    ok = np.ones(n, bool)
    for a, b in zip(pp, bb): ok &= np.linalg.norm(p-a/b, axis=1)*b > 9
    p, i, r, e = p[ok], i[ok], r[ok], e[ok]; n = len(p); c = np.array(PIG)[pc[pl[i]]]*g.uniform(.6, 1.35, (n, 1)); gold = g.random(n) < .06; c[gold] = (1., .62, .16); rad = .030+.075*g.random(n)**3+(g.random(n) < .002)*g.uniform(.05, .16, n)
    me = points_np("dust", p, {"cr": c, "rad": rad, "ph": g.random(n), "sp": g.normal(1, .05, n)+e*.5}); m, nt = mat("dust"); cc = attr(nt, "cr", 1); N_ = vm(nt, "DOT_PRODUCT", geom(nt, 1), tuple(SUN), o=1); dk = keyed(nt, "night", [(1452, 1.), (1470, .25)]); finish(nt, node(nt, "ShaderNodeEmission", {0: cc, 1: N_.step(-.5, 1., .35, 1.45)*dk}))
    gr, gi, go = geo_tree("dust"); R = keyed(gr, "R", burst_keys()[::1], "LINEAR"); t = frame_value(gr); ph, sp, rd = gattr(gr, "ph"), gattr(gr, "sp"), gattr(gr, "rad"); P0 = E(gr, node(gr, "GeometryNodeInputPosition").outputs[0]); dr = (t-1396.).max(0.)
    drift = vm(gr, "SCALE", vm(gr, "SUBTRACT", out(node(gr, "ShaderNodeTexNoise", {"Vector": vm(gr, "ADD", vm(gr, "SCALE", P0, 3.), vec(gr, 0., 0., dr*.006)), "Scale": 1., "Detail": 2.}), 1), (.5, .5, .5)), dr*.35)
    CT = keyed(gr, "cut", [(f, cut(f)) for f in range(1428, 1457, 2)], "LINEAR"); FL = keyed(gr, "flat", [(f, flat(f)) for f in range(1430, 1457, 2)], "LINEAR"); rl = vm(gr, "LENGTH", P0, o=1).max(.01); P1 = vm(gr, "MULTIPLY", vm(gr, "SCALE", P0, rl.max(CT+ph*.25*CT)/rl), vec(gr, 1., 1., FL))
    q = vm(gr, "ADD", vm(gr, "ADD", vm(gr, "SCALE", P1, R*(1+(sp-1)*(1-(((t-F_TOUCH)*-.16).exp())))), drift), vec(gr, 0., 0., dr*dr*-.0045))
    # a grain stays a grain: never more than about 2 pixels in radius, however near it passes the lens
    CF = range(F_TOUCH, f1+1); cm = vec(gr, *[keyed(gr, "cam"+"xyz"[k], [(f, float(cam(f)[0][k]-G[k])) for f in CF], "LINEAR") for k in range(3)]); dl = vm(gr, "LENGTH", vm(gr, "SUBTRACT", q, cm), o=1)
    mp = node(gr, "GeometryNodeMeshToPoints", {"Mesh": gi.outputs[0], "Position": q, "Radius": (rd*(R/110.).min(1.)).min(dl*.0019)}); sm = node(gr, "GeometryNodeSetMaterial", {"Geometry": mp.outputs[0]}); sm.inputs["Material"].default_value = m; gr.links.new(sm.outputs[0], go.inputs[0])
    o = obj("dust", me, "burst", tuple(G)); o.modifiers.new("d", "NODES").node_group = gr; o.visible_shadow = False; show(o, F_TOUCH, f1); print("DUST", n, flush=True)

def ndnoise(u, g):
    """smooth random vector field on directions"""
    s = 0
    for k in range(5): A = g.normal(size=(3, 3))*(1+k*.7); s = s+np.sin(u@A+g.uniform(0, 6, 3))/(1+k*.6)
    return s

def flash():
    l = bpy.data.lights.new("AD_flash", "POINT"); l.shadow_soft_size = 4.; o = obj("flash", l, "burst", tuple(G)); key(l, "energy", [(F_TOUCH-1, 0.), (F_TOUCH, 1.6e3), (1390, 4e3), (1392, 1.2e4), (1395, 1.4e4), (1404, 7e3), (1417, 3.2e3), (1427, 6e2), (1438, 0.)], "LINEAR"); l.color = (1., .86, .66); soft_light(l, 14.); return o      # falls off with the distance only (not squared): the paint next to it stays paint instead of white-hot metal

def shreds(nf=6500, nd=4200):
    """torn flakes of dried paint and drops stretched along their flight"""
    from ad_life import bits, bit_mat
    d = np.load(os.path.join(DATA, "burst_b_skin.npz")); g = np.random.default_rng(14); P, T, pl, pc = d["P"], d["T"], d["pl"], d["pc"]; pp, bb = np.array([cam(f)[0]-G for f in np.arange(1390, 1455, 1.)]), np.array([burst(f) for f in np.arange(1390, 1455, 1.)])
    def pick(n, e0):
        i = g.integers(0, len(T), n*2); p = P[T[i, 0]]; r = np.linalg.norm(p, axis=1); u = p/r[:, None]+g.normal(0, .05, (n*2, 3)); p = u*(r+g.exponential(e0, n*2))[:, None]; ok = r > .34
        for a, b in zip(pp, bb): ok &= np.linalg.norm(p-a/b, axis=1)*b > 13
        k = np.nonzero(ok)[0][:n]; return p[k], np.array(PIG)[pc[pl[i[k]]]]*g.uniform(.7, 1.25, (len(k), 1)), u[k]
    m = bit_mat("shred", state_=False); p, c, u = pick(nf, .13); n = len(p); bits("shreds", p, .30+1.25*g.random(n)**2.6, c, g.normal(size=(n, 3)), m, np.full(n, float(F_TOUCH)), np.zeros((n, 3)), g.normal(0, .09, n), "burst", "burst", True, 15, (F_TOUCH, BURST_OFF))
    m2, nt = mat("drop"); cc = attr(nt, "cr", 1); finish(nt, node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": cc, "Roughness": .08, "Coat Weight": 1., "Coat Roughness": .02, "Emission Color": cc, "Emission Strength": .22})); p, c, u = pick(nd, .20); n = len(p); bits("drops", p, .16+.75*g.random(n)**3, c, u, m2, np.full(n, float(F_TOUCH)), np.zeros((n, 3)), np.zeros(n), "burst", "burst", None, 16, (F_TOUCH, BURST_OFF))
def build():
    import traceback
    for f in (plumes, liquid, dust, shreds, flash):
        try: f()
        except Exception: traceback.print_exc(); print("PART FAILED burst", f.__name__, flush=True)

def falling(n=48):
    """plumes of powder that fall with the lens from the apex to the roof: head down, tail up; the lens slowly overtakes them"""
    d = np.load(os.path.join(DATA, "burst_d_skin.npz")); P, T, pl, pc, U_, L_ = d["P"], d["T"], d["pl"], d["pc"], d["U"], d["L"]; m = powder_mat("powder_fall", True); g = np.random.default_rng(17); cnt = np.bincount(pl, minlength=len(pc)); ids = [i for i in np.argsort(-cnt) if L_[i] > .6][:14]; zc = {f: cam(f)[0][2] for f in range(1448, 1502)}; F = np.arange(1448, 1502); M_ = []
    for i in ids:
        t = T[pl == i]; u, inv = np.unique(t, return_inverse=True); M_.append((i, mesh_np("fp%03d" % i, P[u]-U_[i]*.5, inv.reshape(-1, 3), [m], attrs={a: d[a][u] for a in ("l_sun", "l_ms", "l_sky", "l_ao")})))
    for q in range(n):
        i, me = M_[q % len(M_)]; c = np.array(PIG[(q*3+1) % 8]); o = obj("fall%02d" % q, me, "night"); o.color = (*c, 1); a = q*2.4+g.uniform(-.3, .3); r = g.uniform(62, 210); s_ = g.uniform(70, 150)*(.6+r/300); D = g.uniform(40, 420);
        if q >= 26: r = g.uniform(40, 100); s_ = g.uniform(26, 62); D = 130+(q-26)/22*270+g.uniform(-15, 15)          # small ones close by: until the last second we overtake colours
        o.scale = (s_, s_, s_*1.25); o.visible_shadow = False
        o.rotation_euler = (Vector(tuple(U_[i])).rotation_difference(Vector((g.normal(0, .12), g.normal(0, .12), -1))).to_matrix()).to_euler(); fast_keys(o, "location", F, [[PANE[0]+r*math.cos(a)]*len(F), [PANE[1]+r*math.sin(a)]*len(F), [zc[1448]-D+(zc[f]-zc[1448])*.80 for f in F]]); show(o, 1449, 1501)
    print("FALLING", n, flush=True)
