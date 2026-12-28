"""ADAM: clouds = skins of baked densities (data/sk/*.npz, tools/skins.sh) with the scattered light stored on them. They cost as much as a wall and have no noise."""
from ad_core import *
_ME = {}
SUNLIT, SHADE = (1.36, .75, .32), (.040, .080, .190)                             # gold on the sunny side, cool blue in the shade; the valleys hold warm mist
MIST = (.030, .072, .185)
def skin(shape, m):
    k = (shape, m.name)
    if k not in _ME:
        d = np.load(os.path.join(DATA, "sk2", shape+".npz")); me = mesh_np("sk_"+shape+m.name[3:], d["P"], d["T"], [m], attrs={a: d[a] for a in ("l_sun", "l_ms", "l_sky", "l_ao")})
        if shape.startswith("sea"): me.normals_split_custom_set_from_vertices(d["N"])
        _ME[k] = me; print("SKIN", shape, len(d["P"]), flush=True)
    return _ME[k]
def node_puff(nt, v):
    """0 on top of a puff .. 1 in the cleft between two"""
    n = node(nt, "ShaderNodeTexVoronoi", {"Vector": v, "Scale": .052, "Detail": 2.5, "Roughness": .55, "Lacunarity": 2.2, "Smoothness": .35}, feature="SMOOTH_F1"); return out(n, 0)
HOLE = [(1391, 0.), (1400, 110.), (1424, 150.), (1436, 150.), (1442, 160.), (APEX, 200.), (1453, 265.), (1460, 390.), (1472, 640.), (1500, 900.)]
def hole_r(nt): return keyed(nt, "hole", HOLE)
def lit(nt, soft, sea, rk=.17):
    """colour of a cloud before STATE, and its fine noise"""
    at = lambda a: attr(nt, a); P = geom(nt, 0); c = vm(nt, "DOT_PRODUCT", geom(nt, 4), tuple(-SUN), o=1); hg = lambda k: ((c*(-2*k)+1+k*k).max(.02)**-1.5)*(1-k*k); ph = (hg(.60)*.4+hg(-.15)*.6).min(2.6)
    ob = out(node(nt, "ShaderNodeTexCoord"), 3); q = vm(nt, "SCALE", P, .030) if sea else vm(nt, "SCALE", ob, 60.); n1 = noise(nt, q, 1., 5., .62); n2 = noise(nt, vm(nt, "ADD", q, tuple(SUN*.5)), 1., 5., .62); rel = 1+(n1-n2).step(-.13, .13, -.17, .17, "LINEAR")
    if sea:                                                                        # cauliflower: every head carries smaller heads
        wq = vm(nt, "ADD", P, vm(nt, "SCALE", noise(nt, P, .05, 3., .6, True), 16.)); pf = lambda v: node_puff(nt, v); h1, h2 = pf(wq), pf(vm(nt, "ADD", wq, tuple(SUN*3.2))); far_ = out(node(nt, "ShaderNodeCameraData"), 2).step(500., 1500., 1., .35); rel = rel+((h1-h2)*far_).step(-.24, .24, -.19, .19, "LINEAR")-(h1.step(.55, .95)*.09*far_)
    if soft:                                                                       # the same for the single clouds, in their own size
        wq = vm(nt, "ADD", vm(nt, "SCALE", ob, 420.), vm(nt, "SCALE", noise(nt, ob, 20., 3., .6, True), 18.)); h1, h2 = node_puff(nt, wq), node_puff(nt, vm(nt, "ADD", wq, tuple(SUN*3.4))); rel = rel+(h1-h2).step(-.22, .22, -rk, rk, "LINEAR")-h1.step(.55, .95)*.08
    pit = at("l_ao").step(0, 1, .50, 1.08)*(n1*.24+.88); s = rel*pit*(at("l_sun")*ph*.42+(at("l_ms")**1.6)*.95)
    s = (s*vm(nt, "DOT_PRODUCT", geom(nt, 1), tuple(SUN), o=1).step(-.45, .85, .52, 1.16)).max(0.)**1.35*1.02; col_ = vm(nt, "ADD", vm(nt, "SCALE", mixc(nt, s.step(.50, 1.10), SUNLIT, (1.30, 1.06, .80)), s*.92), vm(nt, "SCALE", SHADE, at("l_sky")*pit*.95+.12)); hz_ = xyz(nt, ob)[2]
    if sea:
        big = noise(nt, P, .0032, 3., .5); gl_ = noise(nt, P, .0021, 3., .55).step(.47, .64); shd = vm(nt, "ADD", vm(nt, "SCALE", (.034, .070, .175), (at("l_sky")*pit*.85+.15)*(.75+rel*.25)), vm(nt, "SCALE", (.150, .150, .155), s*.55)); col_ = mixc(nt, gl_, shd, col_); lie = noise(nt, vm(nt, "ADD", P, (900., 300., 0.)), .0052, 5., .60).step(.36, .66); wisp = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", P, (.010, .021, .03)), vm(nt, "SCALE", noise(nt, P, .006, 3., .5, True), 2.6)), 1., 5., .62)
        up = hz_+(n1-.5)*.030+(wisp-.5)*.055; mist = vm(nt, "SCALE", MIST, big.step(.32, .68, .60, 1.05)+gl_*.75+(wisp-.5)*.30); col_ = mixc(nt, (up-lie*.052).step(.012, .150, .98, 0.), col_, mist)      # mist lies in the valleys
    return col_, n1, P, ob
def cloud_mat(name, soft=False, sea=False, hole=False, pig=None, near=(18., 130.), warm=0., floor=False, hz_k=1., far=False, fluff=False, rk=.17):
    m, nt = mat(name); c, n1, P, ob = lit(nt, soft, sea or floor, rk); x, y, z = xyz(nt, P); cd = out(node(nt, "ShaderNodeCameraData"), 2)
    if floor:                                                                      # the mist the heads stand in
        gl_ = noise(nt, P, .0021, 3., .55).step(.44, .66); wv = noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", P, (.006, .012, 0.)), vm(nt, "SCALE", noise(nt, P, .004, 3., .5, True), 2.)), 1., 5., .55); big = noise(nt, P, .0032, 3., .5); gm_ = noise(nt, P, .0021, 3., .55).step(.47, .64); c = vm(nt, "SCALE", MIST, (big.step(.32, .68, .60, 1.05)+gm_*.75)*(.90+wv*.20))
    if warm: c = vm(nt, "ADD", vm(nt, "SCALE", c, 1-warm*.4), vm(nt, "SCALE", (.78, .48, .25), warm))
    if pig is not None: c = mixc(nt, pig, c, vm(nt, "MULTIPLY", c, vm(nt, "SCALE", attr_obj(nt), 1.25)))
    c0 = c; c, sat, fr = state(nt, c); S_ = storm(nt); dim = sat*.30+.70
    if pig is not None: c = c0; dim = 1.
    else:                                                                          # behind the ring the clouds glow in its colours for a while
        th = E(nt, node(nt, "ShaderNodeMath", {0: y*-1, 1: x}, operation="ARCTAN2").outputs[0])/(2*math.pi)+.5; hu = ramp(nt, (th+(n1-.5)*.10)._m("FRACT"), (.0, PIG[0]), (.14, PIG[3]), (.25, PIG[2]), (.37, PIG[7]), (.50, PIG[1]), (.64, PIG[6]), (.77, PIG[4]), (.90, PIG[5]), (1., PIG[0])); lu = vm(nt, "DOT_PRODUCT", c, (.3, .5, .2), o=1); c = mixc(nt, wide(nt, P)*.86, c, vm(nt, "SCALE", hu, lu*2.3+.05))
    lc = vm(nt, "DOT_PRODUCT", c, (.3, .5, .2), o=1); haze = (1-((cd-700).max(0.)*-.00024).exp())*.82*hz_k; hz = state(nt, (1.02, .60, .29), P)[0]; c = mixc(nt, haze, c, hz)       # far clouds melt into the light of the horizon
    if pig is None:                                                                # the thunderstorm: blue-black, lit from inside by lightning, from above by the spark, for a moment by the touch
        d_ = vm(nt, "LENGTH", vm(nt, "SUBTRACT", P, tuple(G)), o=1); cl_ = (1.25-attr(nt, "l_ao").step(0, 1)*.6)*(.55+n1*.9) if not floor else .7
        sc_ = vm(nt, "ADD", vm(nt, "SCALE", (.34, .58, 1.), lc*.22+.005), vm(nt, "SCALE", (.50, .70, 1.12), sheet(nt, vm(nt, "SCALE", P, .2) if far else P, 280. if far else 230.)*(lc*.9+.22)*cl_*1.25)); sc_ = vm(nt, "ADD", sc_, vm(nt, "SCALE", spark_col(nt), (d_*(-1/190.)).exp()*keyed(nt, "spark", SPARK, "LINEAR")*lc*lc*1.7)); sc_ = mixc(nt, haze*.9, sc_, mixc(nt, cd.step(2200., 9000.)*keyed(nt, "slitglow", [(1300, .9), (1320, .55), (1345, .06)], "LINEAR"), (.045, .070, .135), (.80, .40, .15)))
        sc_ = vm(nt, "ADD", sc_, vm(nt, "SCALE", (1., .96, .90), (d_*(-1/420.)).exp()*keyed(nt, "touch", [(1388, 0.), (1389, 1.4), (1392, 1.6), (1402, .8), (1426, .25), (1440, .1)], "LINEAR")*lc)); c = mixc(nt, S_, c, sc_)
        # what the ring has painted is not the old day but the reward: gold on every cloud, deep blue between them
        fl_ = keyed(nt, "flood", [(1427, 0.), (1431, 1.), (1484, 1.), (1500, .8)], "LINEAR")*state.paint*(1-wide(nt, P)*.7); gd = ramp(nt, (lc*1.25+(n1-.5)*.10).clamp(), (.0, (.004, .018, .110)), (.16, (.020, .085, .34)), (.32, (.16, .25, .50)), (.46, (.74, .46, .27)), (.66, (1., .64, .26)), (1., (1., .90, .62))); c = mixc(nt, fl_*.88, c, vm(nt, "SCALE", gd, lc*.55+.72))
    al = None
    if hole: R_ = (x*x+y*y).sqrt()*(.82+noise(nt, P, .012, 4.)*.36); al = (R_-hole_r(nt)).step(-6, 34)
    if sea: f0 = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); a = (f0+(n1-.5)*.80).step(.98, .36)*(1-geom(nt, 6)); c = mixc(nt, f0.step(.35, .95)*.30, c, vm(nt, "SCALE", c, 1.35)); a = a*(z-(SEA-46.)+(n1-.5)*16.).step(-2., 22.); al = a if al is None else al*a      # the heads melt into the mist they stand in (a cut left blue holes with hard edges)
    if soft:
        f = out(node(nt, "ShaderNodeLayerWeight", {"Blend": .5}), 1); a = (f.step(.92, .12)*noise(nt, vm(nt, "ADD", vm(nt, "MULTIPLY", ob, (5., 9., 14.)), vm(nt, "SCALE", noise(nt, ob, 6., 3., .5, True), 1.6)), 1., 5., .62).step(.44, .70)*.52 if fluff else (f+(n1-.5)*(.25 if far else .9)).step(.985 if far else .97, .84 if far else .50))*(1-geom(nt, 6)); foot = xyz(nt, ob)[2]; a = a*(foot+(n1-.5)*.10).step(.015, .16); al = a
    nf = (cd+(n1-.5)*near[1]*1.5).step(near[0], near[1]*.75)*cd.step(near[0]*.5, near[0]*1.5) if soft else cd.step(near[0], near[1]); al = nf if al is None else al*nf
    e = node(nt, "ShaderNodeEmission", {0: c, 1: dim}); lp = node(nt, "ShaderNodeLightPath"); finish(nt, mixs(nt, al, node(nt, "ShaderNodeBsdfTransparent"), e)); return m
def attr_obj(nt): return out(node(nt, "ShaderNodeObjectInfo"), "Color")
def put_cloud(name, shape, m, loc, size, mirror=False, sz=1., c="sky"):
    o = obj(name, skin(shape, m), c, loc); o.scale = (-size if mirror else size, size, size*sz); o.visible_shadow = o.visible_glossy = False; return o
def clouds():
    hard, near_, soft = cloud_mat("c_sea", sea=True), cloud_mat("c_hole", sea=True, hole=True), cloud_mat("c_soft", soft=True); g = random.Random(4); n = 0; t = 620.
    ex = lambda x, y: abs(x) < 380 and abs(y-80) < 380
    for i in range(-4, 5):
        for j in range(-5, 7):
            x, y = i*t+90, j*t+40
            if y < -2300: continue
            put_cloud("sea", "sea_c", near_ if math.hypot(x, y) < 1500 else hard, (x, y, SEA-t*.105), t); n += 1
    fl_ = cloud_mat("c_floor", hole=True, floor=True, near=(2., 20.)); e = np.sign(np.linspace(-1, 1, 41))*np.abs(np.linspace(-1, 1, 41))**2*16000; X, Y_ = np.meshgrid(e, e, indexing="ij"); i_ = np.arange(41*41).reshape(41, 41); o = obj("mist", mesh_np("mist", np.stack([X.ravel(), Y_.ravel(), np.full(X.size, SEA-46.)], 1), np.stack([i_[:-1, :-1], i_[1:, :-1], i_[1:, 1:], i_[:-1, 1:]], -1).reshape(-1, 4), [fl_]), "sky"); o.visible_shadow = o.visible_glossy = False
    T = 2480.
    for i in range(-5, 6):
        for j in range(-2, 7):
            x, y = i*T+90, j*T+40+310
            if abs(i) <= 1 and y < 3300 and y > -1500: continue
            d = math.hypot(x, y); put_cloud("far", "sea4", hard, (x, y, SEA-T*.105-20-(d/14000)**2*900), T); n += 1
    # towers and heads: the hands rise out of them
    # mountains of cloud on the horizon, left and right; the middle stays free, there the painting has nothing but sky. In the storm they flash from inside
    mount = cloud_mat("c_mount", soft=True, hz_k=.62, far=True); g3 = random.Random(12)
    for q, (az, D_, s) in enumerate([(-24.5, 8200, 1900), (-29, 7600, 2900), (-35, 8400, 3900), (-42, 7400, 3300), (-50, 8000, 4300), (-60, 7000, 3500), (24.5, 8600, 2000), (28.5, 7800, 3000), (34, 8600, 4200), (41, 7300, 3400), (48, 8100, 4400), (57, 7000, 3600), (68, 7600, 4200), (-72, 7400, 4000), (31, 6100, 1500), (-32, 6000, 1500), (-46, 5900, 1800), (45, 5800, 1700)]):
        a_ = math.radians(90-az); put_cloud("mount", ("bank", "tower_b", "bank", "tower_a")[q % 4], mount, (D_*math.cos(a_), D_*math.sin(a_), SEA-360-s*.17), s, g3.random() < .5, g3.uniform(.72, .95)); n += 1
    for q, (x, y, s, k) in enumerate([(7600, 1200, 2300, 2), (-6400, 600, 2200, 1)]): put_cloud("tower", ("tower_a", "tower_b")[k-1], soft, (x, y, SEA-46-s*.085), s, q % 3 == 0, .8); n += 1
    # God's arm comes out of a cloud: a bank that wraps the forearm behind the wrist
    arm = cloud_mat("c_arm", soft=True, near=(12., 60.), warm=.25)
    for q, (x, y, z, s, f_) in enumerate([(352, -46, 58, 210, 1.), (330, 10, 66, 190, 1.), (452, -10, 50, 330, 1.), (400, 70, -10, 260, .9), (520, -90, 0, 300, .9), (600, 40, 80, 420, .9), (380, -90, -40, 200, .7), (-470, -20, -84, 330, .9), (-560, 40, -120, 420, .8), (-400, -80, -120, 200, .6)]):
        show(put_cloud("armc", ("bank", "tower_b")[q % 2] if q else "tower_b", arm, (x, y, z-s*.28), s, q % 2 == 1, f_), 1165, 1424); n += 1
    # while we race, a bank rolls down over God's forearm to the wrist, so that the hand grows out of the cloud (at the match it still lies back)
    for q, (x, y, z, s, sz) in enumerate([(272, -52, 36, 350, 1.2), (218, -16, 56, 220, 1.25), (316, -100, 66, 370, 1.2), (330, -30, 116, 400, 1.2), (400, -60, 160, 480, 1.2), (246, -86, 14, 230, 1.15)]):
        o = put_cloud("roll", "bank", arm, (x, y, z-.15*s*sz), s, q % 2 == 1, sz); show(o, 1165, 1424); z_ = z-.15*s*sz; o.location = (x+120, y, z_-14)
        key(o, "location", [(1229, (x+120, y, z_-14)), (1260, (x, y, z_)), (1330, (x+14, y, z_+4)), (1424, (x+40, y, z_+8))]); n += 1
    for q in range(24):
        a = g.uniform(0, 6.283); r = g.uniform(620, 2700); x, y = r*math.cos(a), r*math.sin(a)
        if r < 1150 or (abs(x) < 170 and y < 300): continue                          # near the hands the sea has its own heads; these looked like crusts on it
        s = g.uniform(130, 330); put_cloud("head", ("bank", "bank", "bank", "tower_b")[q % 4], soft, (x, y, SEA-s*g.uniform(.16, .28)), s*(1.7 if q % 2 == 0 else 1.), g.random() < .5, .62); n += 1
    # veils that hide the hands until the lens breaks through at 1203-1212
    veil = cloud_mat("c_veil", soft=True, warm=.10, rk=.34)
    for q, (x, y, z, s) in enumerate([(-90, -1980, -210, 330), (150, -1800, -230, 360), (0, -1560, -230, 400), (-150, -1330, -220, 420), (520, -1240, -230, 430), (40, -1130, -300, 360)]):
        put_cloud("veil", ("bank", "tower_b", "bank")[q % 3], veil, (x, y, z), s, q % 2 == 0); n += 1
    # cloud rags race past below while we look at the match: nothing in this world stands still
    scud = cloud_mat("c_scud", soft=True, near=(40., 160.), warm=.35, fluff=True); g2 = random.Random(77)
    for q in range(0):                                                             # out: flattened they looked like torn marble in the picture everybody knows
        y = g2.uniform(-420, 520); z = g2.uniform(-250, -140)-max(0, y)*.05; s = g2.uniform(150, 280); v = -g2.uniform(9, 17); x0 = -620+1240*((q*.618) % 1); f0, f1 = 1190, 1272
        o = put_cloud("scud", ("bank", "bank", "tower_b")[q % 3], scud, (0, y, z-s*.1), s, q % 2 == 0, g2.uniform(.45, .65)); show(o, f0, f1); xm = x0+v*(1222-f0)*-1; key(o, "location", [(f0, (xm, y, z-s*.1)), (f1, (xm+v*(f1-f0), y-40, z-s*.1))], "LINEAR"); n += 1
    # wisps between the fingers and round the wrists
    fine = cloud_mat("c_wisp", soft=True, near=(5., 40.), fluff=True)
    for q, (x, y, z, s) in enumerate([] and [(-290, 80, -96, 300), (330, 90, -100, 330), (-120, 110, -120, 210), (150, 105, -124, 220), (-250, -120, -122, 190), (290, -130, -126, 200)]):
        show(put_cloud("wisp", ("bank", "tower_b")[q % 2], fine, (x, y, z-30), s*1.15, q % 2 == 0, .55), 1165, 1424); n += 1
    print("CLOUDS", n, "objects", flush=True)

def well():
    """the hole in the clouds has walls: heads of cloud go down round it, warm from the light of the roof below"""
    m = cloud_mat("c_well", soft=True, near=(10., 60.), warm=.38); g = random.Random(35); H = lambda f: float(np.interp(f, *zip(*HOLE))); F = list(range(1430, 1485, 2))
    for lv, (dz, n, s0) in enumerate(((60, 13, 150), (150, 12, 170), (270, 11, 200))):
        for i in range(n):
            a = 2*math.pi*(i+g.uniform(-.3, .3)+lv*.5)/n; o = put_cloud("well", ("bank", "tower_b", "tower_a")[(i+lv) % 3], m, (0, 0, 0), 1., g.random() < .5, c="ring"); o.rotation_euler = (g.uniform(-.4, .4), g.uniform(-.4, .4), g.uniform(0, 6.28)); k = g.uniform(1.02, 1.16); sz = s0*g.uniform(.75, 1.2)
            for f in F: r = max(150., H(f))*(k+.40*dz/1210)+sz*.20; s = sz*(1+(max(150., H(f))-150)/600); q = 1 if o.scale[0] > 0 else -1; o.scale = (q*s, s, s*.9); o.location = (r*math.cos(a), 12+r*math.sin(a), SEA-46-dz-s*.2); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
            set_interp(o, "LINEAR", "location"); set_interp(o, "LINEAR", "scale"); show(o, 1430, 1483)
ARM_ENDS = [("adam", (-424, -31, -51), -1), ("god", (425, -42, 59), 1)]
def arm_ends():
    """from above both forearms would end in a round stump: there a bank of cloud lies over the end"""
    m = cloud_mat("c_ends", soft=True, near=(10., 60.), warm=.10); g = random.Random(21); n = 0
    for who, (x, y, z), sg in ARM_ENDS:
        for q in range(7):
            s = g.uniform(120, 215); o = put_cloud("ends", ("bank", "tower_b", "bank")[q % 3], m, (x+sg*(q*26-34)+g.uniform(-12, 12), y+g.uniform(-46, 46), z+g.uniform(8, 44)-s*.12), s, g.random() < .5, .72, c="ring"); o.rotation_euler = (0, 0, g.uniform(0, 6.28)); show(o, 1437, 1500); n += 1
    print("ARM ENDS", n, flush=True)
def ring_front():
    """the shock ring: a rolling wall of cloud in pure pigment that runs out over the sea and leaves the colours behind"""
    m = cloud_mat("c_ring", soft=True, pig=1.); g = random.Random(9); n = 110
    K = RING; Rr = lambda f: float(np.interp(f, *zip(*K)))
    for i in range(n):
        a = 2*math.pi*(i+g.uniform(-.3, .3))/n; k = g.uniform(.96, 1.04); s0 = g.uniform(.85, 1.3); o = put_cloud("ring%02d" % i, ("bank", "tower_b", "tower_a")[i % 3], m, (0, 0, 0), 1., g.random() < .5, c="ring"); o.rotation_euler = (g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(0, 6.28)); c = [PIG[k_] for k_ in (1, 7, 2, 3, 0, 5, 4, 6)][int((a/(2*math.pi)*8+.5+g.uniform(-.3, .3)) % 8)]; o.color = (*c, 1)
        for f in range(1424, F_RING1+1, 2):
            r = Rr(f)*k; s = (34+r*.19)*s0; o.location = (r*math.cos(a), r*math.sin(a), SEA-s*.10); q = 1 if o.scale[0] > 0 else -1; o.scale = (q*s, s, s*.85); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        for p in ("location", "scale"): set_interp(o, "LINEAR", p)
        show(o, 1426, F_RING1)
