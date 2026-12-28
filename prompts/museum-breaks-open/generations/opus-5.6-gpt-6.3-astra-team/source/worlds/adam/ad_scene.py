"""ADAM: the scene, part by part"""
from ad_core import *

# ------------------------------------------------------------------ camera
def camera():
    s = bpy.context.scene; c = bpy.data.cameras.new("AD_cam"); o = bpy.data.objects.new("AD_cam", c); col("cam").objects.link(o); s.camera = o; c.sensor_width = 36; c.clip_start = .25; c.clip_end = 60000
    def pose(f):
        if f >= 1471: p, q = gate.approach(f, X_OUT, PANE, PANE_W, (0, 0, -1), (0, 1, 0)); return p, q, 24.
        p, d, u, l = cam(f); return Vector(p), gate.look_quat(Vector(d), Vector(u)), l
    gate.bake_camera(o, pose, 1165, X_OUT+2); return o

# ------------------------------------------------------------------ light and sky
def light():
    s = bpy.context.scene; w = bpy.data.worlds.new("AD_world"); s.world = w
    if w.node_tree is None: w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); D = out(node(nt, "ShaderNodeTexCoord"), 0); x, y, z = xyz(nt, D)
    # the sky IS the fresco: pale plaster, brushed level in cream and grey, a blue ground that shines through, and the long cracks of the real ceiling; the biggest one runs up from the gap
    c = ramp(nt, (z*.5+.5).clamp(), (.0, (.004, .005, .012)), (.38, (.006, .008, .018)), (.455, (.70, .40, .18)), (.50, (1.18, .66, .29)), (.53, (1.04, .65, .36)), (.57, (.80, .58, .42)), (.625, (.47, .46, .48)), (.69, (.25, .34, .47)), (.78, (.11, .20, .36)), (.88, (.05, .11, .24)), (1., (.02, .05, .14)))
    sd = vm(nt, "DOT_PRODUCT", D, tuple(SUN), o=1); c = mixc(nt, (sd.max(0.)**4.)*.60, c, (1.45, .86, .42))
    wv = noise(nt, D, 2.2, 3., .5, True); b1 = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", D, (3.2, 3.2, 62.)), vm(nt, "SCALE", wv, 2.4)), 1., 5., .62); b2 = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", D, (9., 9., 210.)), vm(nt, "SCALE", wv, 5.)), 1., 3., .6); pat = noise(nt, D, 2.6, 4., .55); pat2 = noise(nt, vm(nt, "ADD", D, (4., 2., 9.)), 1.3, 3., .5); up_ = z.step(-.03, .05)
    c = vm(nt, "SCALE", c, 1+((b1-.5)*.62+(b2-.5)*.34)*up_); c = mixc(nt, pat.step(.42, .66)*.24*up_, c, (.92, .68, .44)); c = mixc(nt, pat2.step(.46, .66)*z.step(.10, .50)*.50, c, (.13, .23, .38)); c = mixc(nt, pat.step(.52, .36)*.20*up_, c, (.40, .28, .32))
    vq = vm(nt, "ADD", vm(nt, "MULTIPLY", D, (1., 1., .62)), vm(nt, "ADD", vm(nt, "SCALE", noise(nt, D, 7., 5., .62, True), .085), vm(nt, "SCALE", noise(nt, D, 1.4, 2., .5, True), .5))); ea = out(voro(nt, vq, 2.3, "DISTANCE_TO_EDGE"), 0); ea2 = out(voro(nt, vm(nt, "ADD", vq, (.0009, 0., -.0013)), 2.3, "DISTANCE_TO_EDGE"), 0); some = noise(nt, D, 1.9, 2.).step(.54, .64)
    # the crack above the fingertips, read from the scan (x, z at the distance of the hands)
    L_ = [(6, 20), (-24, 58), (-46, 94), (-34, 128), (-16, 166), (10, 218), (44, 261), (61, 295), (96, 372), (88, 430), (150, 540), (236, 690)]; T_ = [(-16, 166), (22, 190), (40, 205), (62, 246)]; sc_ = lambda q: ((q[0]-10)/680., (q[1]+15)/680.); yy = y.max(.05); dx, dz = x/yy, z/yy; j1 = noise(nt, D, 24., 4., .6)-.5; j2 = noise(nt, vm(nt, "ADD", D, (3., 3., 3.)), 24., 4., .6)-.5; dx, dz = dx+j1*.022, dz+j2*.022
    def seg(a, b, dx, dz): ax, az = sc_(a); bx, bz = sc_(b); ux, uz = bx-ax, bz-az; h = (((dx-ax)*ux+(dz-az)*uz)*(1/(ux*ux+uz*uz))).clamp(); return ((dx-ax-h*ux)**2.+(dz-az-h*uz)**2.).sqrt()
    def poly(dx, dz):
        d = None
        for Q in (L_, T_):
            for a_, b_ in zip(Q[:-1], Q[1:]): e = seg(a_, b_, dx, dz); d = e if d is None else d.min(e)
        return d
    dc = poly(dx, dz); dcl = poly(dx+.0010, dz-.0013); front_ = y.step(.1, .3)
    k1 = (ea.step(.0010, .0034, 1., 0.)*some*z.step(.05, .22)).max(dc.step(.0004, .0017, 1., 0.)*front_); k2 = (ea2.step(.0010, .0040, 1., 0.)*some*z.step(.05, .22)).max(dcl.step(.0004, .0021, 1., 0.)*front_)
    c = mixc(nt, k2*.16, c, (1.0, .90, .72)); c = vm(nt, "SCALE", c, 1-k1*.62)
    cc, sat, fr = state(nt, c, vm(nt, "SCALE", D, 4200.)); dim = sat*.42+.58                                      # without colour the day is a dark one
    # the thunderstorm that comes up: a ceiling of slate with one last golden slit over the horizon (only the lens sees it; as a light the sky is keyed on its own)
    day = vm(nt, "MULTIPLY", cc, mixc(nt, keyed(nt, "neutral", [(1388, 0.), (1389, 1.)], "LINEAR"), (.44, .62, 1.02), (1., 1., 1.))); st_ = vm(nt, "SCALE", (.0105, .0165, .034), .18+(b1*1.25)**2.+pat.step(.34, .66)*2.1*(.35+b1*.9)); slit = (z.max(0.)*-34.).exp()*z.step(-.06, .0)*keyed(nt, "slit", [(1300, .95), (1320, .70), (1345, .10)], "LINEAR")*(.55+b1*.9)
    st_ = mixc(nt, slit.clamp(), st_, (1.10, .52, .17)); st_ = vm(nt, "ADD", st_, vm(nt, "SCALE", (.20, .29, .46), sheet(nt, vm(nt, "SCALE", D, 1900.), 700.)*z.step(-.02, .30, 1., .25)*(b1*.8+pat*.8))); cc = mixc(nt, storm(nt), cc, vm(nt, "SCALE", st_, 1/.58))
    cam_ = out(node(nt, "ShaderNodeLightPath"), 0); amb = keyed(nt, "amb", [(1290, .80), (1318, .36), (1340, .085), (1387, .06), (1388, .06), (1389, 1.)], "LINEAR"); cc = mixc(nt, cam_, vm(nt, "SCALE", day, amb), cc)
    bg = node(nt, "ShaderNodeBackground", {0: cc, 1: dim}); o = node(nt, "ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], o.inputs[0]); w.cycles.sampling_method = "AUTOMATIC"
    l = bpy.data.lights.new("AD_sun", "SUN"); l.energy = SUN_E; l.color = SUN_C; l.angle = math.radians(1.0); o = obj("sun", l, "light"); o.rotation_euler = (-SUN).to_track_quat("-Z", "Y").to_euler()
    key(l, "energy", [(1165, GOLD_E), (1294, GOLD_E), (1318, GOLD_E*.45), (1340, .34), (1387, .12), (1388, .12), (F_TOUCH, SUN_E*.90), (F_RING0, SUN_E*.90), (1450, SUN_E)], "LINEAR"); key(l, "color", [(1165, GOLD_C), (F_TOUCH, SUN_C)], "CONSTANT")
    key(o, "rotation_euler", [(1165, (-SUN_LOW).to_track_quat("-Z", "Y").to_euler()), (F_TOUCH, (-SUN).to_track_quat("-Z", "Y").to_euler())], "CONSTANT")
    h = bpy.data.lights.new("AD_sheet", "SUN"); h.color = (.52, .70, 1.); h.angle = .5; ho = obj("sheet", h, "light"); key(ho, "rotation_euler", [(f-2, (Vector(G)-Vector((a, b, SEA))).to_track_quat("-Z", "Y").to_euler()) for f, a, b in SHEET], "CONSTANT")   # the flash in the clouds draws a cold edge on the hands
    K = {}
    for f, a, b in SHEET:
        for d, v in SHEET_ENV: K[f+d] = max(K.get(f+d, 0.), v*2.4)
    key(h, "energy", [(1165, 0.)]+sorted(K.items())+[(1392, 0.)], "LINEAR")
    t_ = bpy.data.lights.new("AD_top", "AREA"); t_.shape = "DISK"; t_.size = 160; t_.color = (1., .88, .74); tk = obj("top", t_, "light", (-190, -150, 420)); tk.rotation_euler = Vector((190, 170, -420)).to_track_quat("-Z", "Y").to_euler(); key(t_, "energy", [(1437, 0.), (1444, 2.0e6), (1452, 2.8e6), (1466, 2.8e6), (1472, 0.)])
    # a soft light of its own for the two finger tips, from above right in front: the nails must shine
    a = bpy.data.lights.new("AD_key", "AREA"); a.shape = "DISK"; a.size = 46; a.color = (.60, .77, 1.); k_ = obj("key", a, "light", tuple(Vector(G)+Vector((52, -62, 74)))); k_.rotation_euler = Vector((-52, 62, -74)).to_track_quat("-Z", "Y").to_euler(); key(a, "energy", [(1262, 0.), (1292, 6.0e4), (1322, 5.4e4), (1344, 3.6e4), (1384, 3.0e4), (1388, 1.8e4), (1391, 0.)]); return o

def sun_links(H):
    """the low sun would throw the shadow of Adam's hand on God's finger tip, it looks like a dirty nail: God gets the same sun, without that shadow"""
    o = bpy.data.objects["AD_sun"]; fam = lambda w: [H[w]]+list(H[w].children)
    def lk(name, obs, st):
        c = bpy.data.collections.new("AD_"+name); [c.objects.link(q) for q in obs]
        for q in c.collection_objects: q.light_linking.link_state = st
        return c
    b = o.copy(); b.name = "AD_sun_god"; col("light").objects.link(b); o.light_linking.receiver_collection = lk("lk_notgod", fam("god"), "EXCLUDE"); b.light_linking.receiver_collection = lk("lk_god", fam("god"), "INCLUDE"); b.light_linking.blocker_collection = lk("lk_noadam", fam("adam"), "EXCLUDE")

# ------------------------------------------------------------------ hands
def hand_grey(nt_mat="hand0"):
    m, nt = mat(nt_mat); c, sat, fr = state(nt, attr(nt, "col", 0)); b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": c, "Roughness": .85}); finish(nt, b); return m
def hands(lv="prev"):
    R = {}
    m = hand_grey()
    for who in ("adam", "god"):
        z = np.load(os.path.join(DATA, "hand_%s.npz" % who)); me = mesh_np(who, z["co"], z["q"], [m], attrs={"col": z["col"], "rest": z["rest"]}); o = obj(who, me, "hands"); R[who] = o
        for f in range(1165, X_OUT+1): o.location = move(f)[0 if who == "adam" else 1]; o.keyframe_insert("location", frame=f)
        set_interp(o, "LINEAR", "location")
    return R

# ------------------------------------------------------------------ grey-box stand-ins
def sea_grey():
    n = 420; e = np.sign(np.linspace(-1, 1, n))*np.abs(np.linspace(-1, 1, n))**2.2*16000; X, Y_ = np.meshgrid(e, e, indexing="ij"); r = np.random.default_rng(3); Z = np.zeros_like(X)
    for k in range(60): a = r.uniform(0, 6.28); L = 2*3.14159/(r.uniform(90, 900)); Z += np.abs(np.sin((X*np.cos(a)+Y_*np.sin(a))*L+r.uniform(0, 6)))*r.uniform(2, 9)*(300*L)**-.6
    Z = (Z-Z.mean())*1.3; i = np.arange(n*n).reshape(n, n); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    m, nt = mat("sea0"); P = geom(nt, 0); x, y, z = xyz(nt, P); c, sat, fr = state(nt, (.80, .77, .72)); R = (x*x+y*y).sqrt()
    H = keyed(nt, "hole", [(1392, 0.), (1405, 120.), (1430, 170.), (1447, 330.), (1465, 480.), (1500, 700.)])
    sh = mixs(nt, (R*(.85+noise(nt, P, .01, 4.)*.3)-H).step(-12, 25), node(nt, "ShaderNodeBsdfTransparent"), node(nt, "ShaderNodeBsdfDiffuse", {0: mixc(nt, fr, c, hue(nt, P))})); finish(nt, sh)
    return obj("sea0", mesh_np("sea0", np.stack([X.ravel(), Y_.ravel(), Z.ravel()+SEA-40], 1), F, [m]), "sea")
def hue(nt, P):
    x, y, z = xyz(nt, P); a = (node(nt, "ShaderNodeMath", {0: y, 1: x}, operation="ARCTAN2")); t = E(nt, a.outputs[0])/(2*math.pi)+.5; n = len(PIG); r = ramp(nt, t, *[((i+.0)/n, PIG[i]) for i in range(n)]); return r
def burst_grey():
    g = np.random.default_rng(5); par = obj("burst0", None, "burst", tuple(G))
    for i in range(90):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); o = bpy.context.object; o.name = "AD_b%d" % i; [c.objects.unlink(o) for c in o.users_collection]; col("burst").objects.link(o); d = g.normal(size=3); d /= np.linalg.norm(d); r = g.uniform(.35, 1); s = g.uniform(.12, .28); o.parent = par; o.location = d*r; o.scale = (s, s, s); m = bpy.data.materials.get("AD_pig%d" % (i % 8))
        if not m: m, nt = mat("pig%d" % (i % 8)); finish(nt, node(nt, "ShaderNodeBsdfDiffuse", {0: (*PIG[i % 8], 1)}))
        o.data.materials.append(m); show(o, F_TOUCH, 1470)
    for f in range(F_TOUCH, 1471): par.scale = [burst(f)]*3; par.keyframe_insert("scale", frame=f)
def exit_gate(cam_):
    root, win, rim = gate.add_gate(X_OUT, tuple(PANE), PANE_W, normal=(0, 0, 1), up=(0, 1, 0), rim="frame", open=1429, cam=cam_, lod=0)
    # open from the first moment on: the first picture of the next world stands still until 1471, then it lives (it was a black hole in the lit roof)
    return root
def roof_grey():
    U = PANE_W/5.; W, L = 13*U/2, 72*U/2; c = Vector(PANE); m, nt = mat("roof_glow"); finish(nt, node(nt, "ShaderNodeEmission", {0: (1., .55, .22, 1), 1: 1.3})); mi, nt = mat("iron"); finish(nt, node(nt, "ShaderNodeBsdfDiffuse", {0: (.02, .02, .025, 1)}))
    V, F, V2, F2 = [], [], [], []; n = 14
    prof = [(W*math.sin(a), -W*.55*(1-math.cos(a))) for a in np.linspace(-1.35, 1.35, n+1)]
    def box(V, F, a, b, w, h):
        k = len(V); a, b = Vector(a), Vector(b); d = (b-a).normalized(); s = d.cross(Vector((0, 0, 1))); s = (s if s.length > .01 else Vector((1, 0, 0))).normalized()*w; u = s.cross(d).normalized()*h
        for p in (a, b):
            for q in (s+u, -s+u, -s-u, s-u): V.append(tuple(p+q))
        F += [(k, k+1, k+5, k+4), (k+1, k+2, k+6, k+5), (k+2, k+3, k+7, k+6), (k+3, k, k+4, k+7), (k, k+3, k+2, k+1), (k+4, k+5, k+6, k+7)]
    pw, ph = PANE_W/2*1.18, PANE_W*.625*1.18
    ys = np.linspace(-L, L, 25)
    for i in range(n):
        for j in range(24):
            q = [(prof[i][0], ys[j], prof[i][1]), (prof[i+1][0], ys[j], prof[i+1][1]), (prof[i+1][0], ys[j+1], prof[i+1][1]), (prof[i][0], ys[j+1], prof[i][1])]
            if max(abs(prof[i][0]), abs(prof[i+1][0])) < pw*1.05 and abs((ys[j]+ys[j+1])/2) < ph*.8: continue
            k = len(V); V += q; F.append((k, k+1, k+2, k+3))
    for i in range(n+1): box(V2, F2, (prof[i][0], -L, prof[i][1]), (prof[i][0], L, prof[i][1]), 2.4, 3) if abs(prof[i][0]) > pw else None
    for j in range(25):
        for i in range(n):
            if abs(ys[j]) < ph and abs(prof[i][0]+prof[i+1][0])/2 < pw: continue
            box(V2, F2, (prof[i][0], ys[j], prof[i][1]), (prof[i+1][0], ys[j], prof[i+1][1]), 4, 6)
    r = obj("roof", mesh_np("roof", V, np.array(F), [m], False), "exit", c+Vector((0, 0, -20))); i_ = obj("ribs", mesh_np("ribs", V2, np.array(F2), [mi], False), "exit", c+Vector((0, 0, -20)))
    for o in (r, i_): show(o, 1392, 1560)
