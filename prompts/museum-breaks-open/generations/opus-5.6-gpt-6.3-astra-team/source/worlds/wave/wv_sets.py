# executed inside build_dev.py: the five sets, camera, light. The moving geometry comes from data/*.npz (python wv_geo.py)
import wv_mount as WM, wv_boat, wv_spray as SP
from wv_cam import CAMK, E_C, E_DIR, E_W, MNT
from wv_mount import fuji_h, MH, MR
WHALE = bool(os.environ.get("WV_WHALE"))        # the whale's shadow in the wall of the barrel: taken out by the director (18:08)
CE, DS = 357, 358        # last frame of the still sea, first frame of the wave over the mountain: we cut on the skin of the big drop
TEST = bool(os.environ.get("WV_TEST")); NS = lambda k: int(k*(.3 if LO else 1))
# ================================================================ camera
cam = obj("WV_cam", bpy.data.cameras.new("WV_cam"), C0); S.camera = cam; cam.data.lens = 24; cam.data.sensor_width = 36; cam.data.clip_start = .05; cam.data.clip_end = 90000
pose = gate.path(CAMK); gate.bake_camera(cam, pose, FP0-4, F1+4)
# ================================================================ sky, sun
def sun(name, az, el, power, col=(1., .90, .76), ang=1.6, a=FP0-3, b=F1+5):
    """az: degrees to the right of +Y, where the sun stands"""
    l = bpy.data.lights.new(name, "SUN"); l.energy = power; l.color = col; l.angle = math.radians(ang); o = obj(name, l, C0); d = Vector((math.sin(math.radians(az))*math.cos(math.radians(el)), math.cos(math.radians(az))*math.cos(math.radians(el)), math.sin(math.radians(el))))
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); show(o, a, b); return d
sun("WV_sunA", 104., 36., 11., (1., .955, .89), a=FP0-3, b=275); sun("WV_sunArim", 34., 19., 5., (1., .86, .66), a=FP0-3, b=275)      # key from the right, low sun behind the wave for the thin lip
sun("WV_sunB", -62., 38., 9., a=262, b=331); sun("WV_sunC", -48., 30., 8., a=314, b=CE); sun("WV_sunD", 128., 36., 10., (1., .95, .88), a=DS); M.world(None)
for nm, kf in (("WV_sunA", ((FP0-3, 11.), (263, 11.), (275, 0.))), ("WV_sunArim", ((FP0-3, 5.), (263, 5.), (275, 0.))), ("WV_sunB", ((262, 0.), (272, 9.), (314, 9.), (330, 0.))), ("WV_sunC", ((314, 0.), (330, 8.), (359, 8.)))): key(bpy.data.objects[nm].data, "energy", *zip(*kf))
sun("WV_sunBmouth", 5., 5.5, 5., (1., .80, .58), 5., a=264, b=331); key(bpy.data.objects["WV_sunBmouth"].data, "energy", [264, 278, 314, 330], [0., 3.6, 3.6, 0.]); sun("WV_sunCfill", 158., 27., 3.2, (.86, .93, 1.), 6., a=306, b=CE); key(bpy.data.objects["WV_sunCfill"].data, "energy", [306, 324, 359], [0., 3.2, 3.2])
# ================================================================ materials
FFADE = [(FP0, 1.), (232, 1.), (250, .0), (F1, 0.)]; wat = M.water("WV_water", rip=1., flow=1.2, stripes=0., bands=True); watface = M.water("WV_waterface", rip=1., flow=9., covkeys=FFADE, spec=.22, bands=True); wat2 = M.water("WV_waterface2", flow=9., spec=.25, bands=True); farw = M.water("WV_waterfar", flow=0., stripes=0.); clawm = M.claw(); sheetm = M.torn(dense=.05, fo=-.05); spraym = M.spray(); snowm_ = M.spray("WV_snow", clear=False); wood = simple("WV_wood", (.42, .27, .13), .6); straw = simple("WV_straw", (.50, .40, .24), .9)
def add_mesh(name, V, F, mats_, a=None, b=None, **at_):
    me = mesh(name, V, F, mats_); [attr(me, k, v) for k, v in at_.items()]; o = obj(name, me, C0)
    if a is not None: show(o, a, b)
    return o
qn = int
# ================================================================ Mount Fuji
def fuji_mat(name="WV_fuji", lam=16000., rockc=((.008, .024, .066, 1), (.030, .075, .160, 1))):
    m, n = mat(name); P_ = M.at(n, "loc", "Vector"); z = M.xyz(n, P_)[2]; th = M.at(n, "polar", "Vector"); n1 = M.noise(n, n.v("MULTIPLY", th, (9., 1.6, 1.)), 1., 6., .65); n2 = M.noise(n, n.v("MULTIPLY", th, (40., 9., 1.)), 1., 5., .65)
    s = n.mr(n.m("ADD", z, n.m("ADD", n.m("MULTIPLY", n.m("SUBTRACT", n1, .5), 1.5), n.m("MULTIPLY", n.m("SUBTRACT", n2, .5), .5))), .33, .43); rock = n.mix(n2, *rockc); snow = n.mix(n2, (.62, .67, .74, 1), (.93, .94, .94, 1))
    nb = M.bump(n, n.m("ADD", n1, n.m("MULTIPLY", n2, .6)), .8, 25.); b = n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(s, rock, snow), Roughness=.85, Normal=nb); mout(n, M.fog(n, b, lam)); return m
FM = fuji_mat(); FML = fuji_mat("WV_fujilens", 4e6, ((.012, .052, .17, 1), (.045, .13, .33, 1)))
def fuji(name, c, H, R, nr=160, nt=512, a=None, b=None, m=None):
    r = np.linspace(0, 1, qn(nr))**1.35*R; th = np.linspace(0, 2*np.pi, qn(nt)+1); RR, TH = np.meshgrid(r, th, indexing="ij"); x, y = RR*np.cos(TH), RR*np.sin(TH); z = fuji_h(x, y, H, R)-H*.02
    V = np.stack([x, y, z], -1).reshape(-1, 3); o = add_mesh(name, V, grid_faces(len(r), len(th)), [m or FM], a, b, loc=np.stack([x/R, y/R, z/H], -1).reshape(-1, 3), polar=np.stack([TH/np.pi*np.cos(0), RR/R*2, np.sin(TH)], -1).reshape(-1, 3)); o.location = c; return o
FJ = fuji("WV_fujiA", (-50, 4200, -8), 480, 830, a=FP0-3, b=CE)
# ================================================================ SET A: the great wave
geom("WV_W1", "W1", [watface], C0, FP0-3, 265, 117, 6); geom("WV_W2", "W2", [wat2], C0, FP0-3, 265, 117, 6); say("breakers")
def hidden(o): o.hide_render = o.hide_viewport = True; return o        # only carries drops
CL1 = hidden(geom("WV_claws1", "claws1", [clawm], C0)); geom("WV_claws1_sheet", "claws1_sheet", [sheetm], C0, FP0-3, 257, 117, 9); CL2 = hidden(geom("WV_claws2", "claws2", [clawm], C0)); geom("WV_claws2_sheet", "claws2_sheet", [sheetm], C0, FP0-3, 265, 117, 9)
TEAR = [(184, -.5), (232, -.5), (244, 1.35), (256, 1.6)]; fingm = M.water("WV_finger", tear=TEAR, flow=11., deep=(.002, .024, .085), mid=(.008, .10, .22), thin=(.02, .25, .44), fk=.34, stripes=.6, spec=.38, bands=True, ftrans=.40, rip=1.1); webm = M.torn("WV_web", dense=.10, flow=9., sc=1.5, edge=0., tip=.75, body=.45, sy=1.8, fo=.05, fade=[(FP0, .5), (200, .5), (214, 0.), (231, 0.), (241, 1.)]); HD = geom("WV_hand", "hand", [clawm], C0, 181, 236, 180, 3); geom("WV_hand2", "hand2", [clawm], C0, 237, 239, 180, 3); HS = geom("WV_handbody", "handbody", [fingm], C0, 181, 255, 180, 3); geom("WV_handweb", "handweb", [webm], C0, 196, 250, 180, 3)
geom("WV_seaA", "seaA", [wat], C0, FP0-3, 265, 117, 10); say("claws, sea")
rr = np.concatenate([[0], np.geomspace(300, 60000, 60)]); tt = np.linspace(0, 2*np.pi, 97); RR_, TT_ = np.meshgrid(rr, tt, indexing="ij"); fx, fy = RR_*np.cos(TT_), RR_*np.sin(TT_)+300; add_mesh("WV_seafar", np.stack([fx, fy, 0*fx-3.], -1).reshape(-1, 3), grid_faces(61, 97), [farw], FP0-3, CE, fc=np.stack([fx, fy, 0*fx], -1).reshape(-1, 3), foam=np.full(fx.size, .07), thin=np.zeros(fx.size))
# ================================================================ boats
BM = wv_boat.boat("WV_boat"); bd = D("boats"); bf = bd["f"]; one = 0*bf
def pose_boat(o, frames, loc, yaw, pitch, roll):
    key(o, "location", frames, loc); o.rotation_mode = "XYZ"; key(o, "rotation_euler", frames, np.radians(np.stack([roll, pitch, yaw], -1)))
b1 = obj("WV_boat1", BM, C0); b1.scale = (.92,)*3; pose_boat(b1, bf, np.stack([one-1.8, one+23.5, bd["b1"]-.55], -1), 167+one, -7+2*np.sin(bf*.05), 5+3*np.sin(bf*.043)); show(b1, FP0-3, 215)
b2 = obj("WV_boat2", BM, C0); b2.scale = (1.05,)*3; pose_boat(b2, bf, np.stack([one+3, one+63, bd["b2"]-.4], -1), 176+one, 8+2*np.sin(bf*.045+1), 5+3*np.sin(bf*.05)); show(b2, FP0-3, 265)
# ================================================================ birds
import wv_bird
birdm, n_ = mat("WV_bird"); bc0 = M.at(n_, "c"); po_ = n_("ShaderNodeTexCoord", out=None).outputs["Object"]; fe_ = n_("ShaderNodeTexVoronoi", out=None, Scale=1.); n_.put(fe_.inputs["Vector"], n_.v("MULTIPLY", po_, (26., 60., 60.))); fd_ = fe_.outputs["Distance"]; bn_ = M.bump(n_, fd_, .35, .012)
und_ = n_.mr(M.xyz(n_, M.geo(n_, "Normal"))[2], -.5, .6); bc_ = n_.mix(n_.mr(bc0, 0., 1.), n_.mix(und_, (.50, .55, .62, 1), (.78, .79, .79, 1)), (.07, .085, .11, 1)); bc_ = n_.mix(n_.m("MULTIPLY", fd_, .28), bc_, (.40, .45, .52, 1)); bc_ = n_.mix(n_.m("GREATER_THAN", bc0, 1.5), bc_, (.80, .33, .045, 1)); bc_ = n_.mix(n_.m("GREATER_THAN", bc0, 2.5), bc_, (.004, .004, .005, 1))
bs_ = n_("ShaderNodeMixShader", .42, n_("ShaderNodeBsdfDiffuse", bc_, .8, bn_), n_("ShaderNodeBsdfTranslucent", bc_)); mout(n_, M.fog(n_, n_("ShaderNodeMixShader", n_.mr(bc0, 1.4, 2., .03, .12), bs_, n_("ShaderNodeBsdfGlossy", (1, 1, 1, 1), .25))))
NP = 16; BC = bpy.data.collections.new("WV_birds")
for i in range(NP): v_, f_, c_ = wv_bird.bird(i/NP); me = mesh("WV_bird%02d" % i, v_*1.05, f_, [birdm]); attr(me, "c", c_); BC.objects.link(bpy.data.objects.new("WV_bird%02d" % i, me))
def bird_obj():
    d = D("flock"); K = d["K"]; me = bpy.data.meshes.new("WV_flock"); me.vertices.add(K.shape[1]); me.vertices.foreach_set("co", K[0].ravel()); store_keys(me, K); [attr(me, k, d[k]) for k in ("ts", "ph", "sz")]; o = obj("WV_flock", me, C0); play(o, 222, 2, len(K))
    t, n, g = gn("WV_flock"); fr = n.m("MINIMUM", n("GeometryNodeInputSceneTime", out=None).outputs["Frame"], 322.); pos = n("GeometryNodeInputPosition")
    # velocity: where the point is now minus where it was (stored with a second play of the keys one frame earlier would double the cost; use the difference of neighbouring keys)
    i0 = n("ShaderNodeClamp", n.m("FLOOR", n.m("DIVIDE", n.m("SUBTRACT", fr, 222.), 2.)), 0., float(len(K)-2))
    vel = n.v("SUBTRACT", keyattr(n, n.m("ADD", i0, 1.)), keyattr(n, i0)); al = n("FunctionNodeAlignRotationToVector", out=None, axis="X", pivot_axis="AUTO"); n.put(al.inputs["Vector"], vel); al2 = n("FunctionNodeAlignRotationToVector", out=None, axis="Z", pivot_axis="X"); t.links.new(al.outputs[0], al2.inputs["Rotation"]); n.put(al2.inputs["Vector"], (.0, 0., 1.))
    ci = n("GeometryNodeCollectionInfo", out=None, transform_space="ORIGINAL"); ci.inputs["Collection"].default_value = BC; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    idx = n.m("FLOORED_MODULO", n.m("ADD", fr, nattr(n, "ph", False)), float(NP)); sz = n.m("MULTIPLY", n.mr(n.m("SUBTRACT", fr, nattr(n, "ts", False)), -1., 5.), nattr(n, "sz", False))
    ip = n("GeometryNodeInstanceOnPoints", out=None); t.links.new(g, ip.inputs["Points"]); t.links.new(ci.outputs[0], ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value = True; t.links.new(n("FunctionNodeFloatToInt", idx, rounding_mode="FLOOR"), ip.inputs["Instance Index"]); t.links.new(al2.outputs[0], ip.inputs["Rotation"]); n.put(ip.inputs["Scale"], sz); gnout(n, ip.outputs[0]); addgn(o, t); show(o, 224, CE); return o
bird_obj(); say("birds")
# ================================================================ spray
def fuzz(name, src, o, a, b, fade=None): d = D(src); k = NS(len(d["r"])); f = SP.bound(name, o, d["vi"][:k], d["off"][:k], d["r"][:k], spraym, C0, fade); show(f, a, b); return f
fuzz("WV_fuzz1", "fuzz1", CL1, FP0-3, 257, [(FP0-3, 1.), (233, 1.), (250, 0.)]); fuzz("WV_fuzzH", "fuzzH", HD, 184, 255, [(184, .3), (200, 1.), (235, 1.), (240, .30), (243, 0.)]); fuzz("WV_fuzzS", "fuzzS", HS, 184, 255, [(184, .3), (200, 1.), (235, 1.), (240, .30), (243, 0.)]); fuzz("WV_fuzz2", "fuzz2", CL2, FP0-3, 257); fuzz("WV_fuzzL", "fuzzL", bpy.data.objects["WV_W1"], 178, 250, [(178, 0.), (200, 1.), (238, 1.), (250, 0.)])
def flying(name, src, a, b, m_=None, **k): d = D(src); m = NS(len(d["r"])); f = SP.fly(name, d["p"][:m], d["v0"][:m], d["t0"][:m], d["life"][:m], d["r"][:m], m_ or spraym, C0, **k); show(f, a, b); return f
flying("WV_fall", "fall", FP0-3, 256, vt=(-2., 0., -17.), k=.8, drift=(3., 0, 0)); flying("WV_plume", "plume", FP0-3, 265, vt=(-16., 2., -4.5), k=1.3, drift=(3., 0, 0)); say("spray")
# ================================================================ SET B: inside the wave
glass, n_ = mat("WV_drop"); mout(n_, n_("ShaderNodeBsdfGlass", (.95, .99, 1., 1), 0., 1.33))
bead, n_ = mat("WV_bead"); lw_ = n_("ShaderNodeLayerWeight", out=None, Blend=.5).outputs["Facing"]; mout(n_, n_("ShaderNodeMixShader", n_.m("ADD", .05, n_.m("MULTIPLY", n_.m("POWER", lw_, 2.5), .75)), n_("ShaderNodeBsdfGlass", (.95, .99, 1., 1), 0., 1.33), n_("ShaderNodeBsdfGlossy", (1, 1, 1, 1), .0)))
BARK = dict(flow=26., deep=(.002, .024, .078), thin=(.012, .215, .335), stripes=1., lam=5200., fk=.62, ftrans=.70, ftint=(.70, .87, .95), spec=.5, rip=1., bands=True, whale=([(256, 172), (264, 190), (272, 217), (280, 250), (290, 296), (302, 356), (312, 400)], 124., 44.) if WHALE else None); barm = M.water("WV_waterbar", **BARK); bart = M.water("WV_waterbartorn", tear=[(243, -.6), (282, -.6), (290, .02), (301, .42), (312, .62), (330, .75)], **BARK); BR = geom("WV_barrel", "barrel", [barm], C0, 243, 283, 240, 6); BR2 = BR.copy(); BR2.name = "WV_barreltorn"; BR2.animation_data_clear(); C0.objects.link(BR2); BR2.material_slots[0].link = "OBJECT"; BR2.material_slots[0].material = bart; show(BR2, 284, CE)
CLB = hidden(geom("WV_clawsB", "clawsB", [clawm], C0)); geom("WV_clawsB_sheet", "clawsB_sheet", [sheetm], C0, 243, 267); geom("WV_clawsB_sheet2", "clawsB_sheet2", [sheetm], C0, 268, 288); fuzz("WV_fuzzB", "fuzzB", CLB, 243, 267); fuzz("WV_fuzzB2", "fuzzB2", CLB, 268, 306, [(268, 1.), (284, 1.), (303, 0.)]); curt = M.passage(); flying("WV_lipfall", "lipfall", 279, 322, vt=(0., 0., -44.), k=.5, loop=False); BU = SP.still("WV_bub", D("bub")["p"], D("bub")["r"], M.bubble(), C0); BU.visible_shadow = False; show(BU, 259, 271); fuzz("WV_fuzzC", "fuzzC", bpy.data.objects["WV_barrel"], 243, 267); geom("WV_curtainobj", "curtain", [curt], C0, 243, 290, 240, 4)
d = D("boat3"); f_ = d["f"]; nb3 = d["n"]; b3 = obj("WV_boat3", BM, C0); k3 = f_ <= 322; f_, nb3, p3 = f_[k3], nb3[k3], d["p"][k3]; pose_boat(b3, f_, p3+nb3*.9, 90+4*np.sin(f_*.12), -5+4*np.sin(f_*.15), np.degrees(np.arctan2(nb3[:, 0], nb3[:, 2]))); show(b3, 266, CE)
seab = M.water("WV_waterB", flow=0., deep=(.0035, .040, .110), mid=(.012, .12, .22), stripes=0., lam=5000., rip=1.); geom("WV_seaC", "seaC", [seab], C0, 266, CE); say("barrel")
# ================================================================ SET C: the sea stands still
iv, if_ = ico(5)
RISE = [(302, 1.), (308, .66), (315, .30), (322, 0.), (360, 0.)]
def drop(name, c, r, seed, a=302, b=CE):
    v = iv*(1+(.012 if seed == 1 else .030)*vnoise(iv*.9+seed, seed)[:, None])*np.array([1, 1, 1.04]); o = add_mesh(name, v*r, if_, [glass], a, b); o.visible_shadow = False; of = np.array([3*np.sin(seed*2.3), -8., -(c[2]+r+3)]); key(o, "location", [k for k, _ in RISE], np.array([np.asarray(c)+of*v_ for _, v_ in RISE])); return o
HERO = np.array([1.6, 418.5, 27.2]); drop("WV_drop_hero", HERO, 7.5, 1); Rg = np.random.default_rng(23); pts = []
while len(pts) < 46:
    y = Rg.uniform(400, 560); r = float(np.exp(Rg.normal(.75, .75))); c = np.array([Rg.normal(0, 14+.22*(y-385)), y, Rg.uniform(8, 60+.2*(y-385))]); L_ = np.array([np.interp(c[1], [384, 404, 418], [2, 1, 0]), c[1], np.interp(c[1], [384, 404, 418], [22, 25, 28])])
    if y < 440 and np.linalg.norm((c-L_)[[0, 2]]) < r+2.2 or np.linalg.norm(c-HERO) < 7.5+r+1 or any(np.linalg.norm(c-p) < r+q+.6 for p, q in pts) or r > 8 or (c[1] > 414 and (c-HERO)[1] > .75*np.linalg.norm((c-HERO)[[0, 2]])-r*1.5): continue
    pts.append((c, r)); drop("WV_drop%02d" % len(pts), c, r, len(pts)+2)
FB = fuji("WV_fujiLens", (-60, 4200, -8), 1500, 2000, 240, 768, a=302, b=CE, m=FML); FB.visible_camera = False; FB.visible_glossy = False; FB.visible_diffuse = False; FB.visible_shadow = False; FJ.visible_transmission = False
bpy.data.objects["WV_seaC"].visible_transmission = False; bpy.data.objects["WV_seafar"].visible_transmission = False; lsea = M.water("WV_lenssea", flow=0., deep=(.004, .055, .15), mid=(.015, .13, .27), stripes=0., lam=4e6, rip=1.6); x_ = np.linspace(-1, 1, 80); X_, Y_ = np.meshgrid(np.sinh(x_*5)/np.sinh(5)*30000, np.sinh(x_*5)/np.sinh(5)*30000+440, indexing="ij"); o = add_mesh("WV_lensseaobj", np.stack([X_, Y_, 0*X_-1.2], -1).reshape(-1, 3), grid_faces(80, 80), [lsea], 302, CE, fc=np.stack([X_, Y_, 0*X_], -1).reshape(-1, 3), foam=np.full(X_.size, .10), thin=np.zeros(X_.size)); o.visible_camera = o.visible_glossy = o.visible_diffuse = o.visible_shadow = False
from wv_cam import still_pose
def twin(o, i): p_, a_, k_ = still_pose(i); o.location = p_; o.rotation_euler = (0, 0, a_); o.scale = k_; return o
for nm, m_ in (("still0", watface), ("stillclaw0", clawm), ("stillclaw0_sheet", sheetm)):      # stillclaw0 only carries drops
    o = twin(hidden(geom("WV_L"+nm, nm, [m_], C0)) if nm == "stillclaw0" else geom("WV_L"+nm, nm, [m_], C0, 293, CE), 0); o2 = o.copy(); o2.name = "WV_R"+nm; C0.objects.link(o2); twin(o2, 1)
    if nm == "stillclaw0": CLS = (o, o2)
for i, o_ in enumerate(CLS): twin(fuzz("WV_stillfuzz%d" % i, "stillfuzz0", o_, 304, CE), i)
o = SP.still("WV_dropsC", D("dropsC")["p"], D("dropsC")["r"], bead, C0, D("dropsC")["off"], RISE); o.visible_shadow = False; o.visible_transmission = False; show(o, 302, CE); flying("WV_spitB", "spitB", 250, 330, vt=(0., 3., -15.), k=.7)
b4 = obj("WV_boat4", BM, C0); fr4 = [k for k, _ in RISE]; key(b4, "location", fr4, np.array([[-17-6*v_, 470-10*v_, 38-48*v_] for _, v_ in RISE])); b4.rotation_mode = "XYZ"; key(b4, "rotation_euler", fr4, np.array([[.5-.9*v_, .55-.7*v_, 2.3-.8*v_] for _, v_ in RISE])); b4.scale = (1.1,)*3; show(b4, 302, CE); say("still")
# ================================================================ SET D: the wave falls on the mountain and becomes it
wm, n = mat("WV_wavemount"); st = n("ShaderNodeValue"); n.last.name = "WV_stone"; key(wm.node_tree, 'nodes["WV_stone"].outputs[0].default_value', [350, 364, 376, 430], [-.4, -.4, 1.6, 1.6]); loc = M.at(n, "loc", "Vector"); z01 = M.xyz(n, loc)[2]; fc = M.at(n, "fc", "Vector"); lace, bub, stk = M.foam_tex(n, fc, 6.); n1 = M.noise(n, n.v("MULTIPLY", loc, (9., 9., 2.2)), 1., 6., .65); n2 = M.noise(n, n.v("MULTIPLY", loc, (34., 34., 8.)), 1., 5., .65)
nb = M.bump(n, n.m("ADD", n1, n.m("MULTIPLY", n2, .6)), .8, 22.); snowm = n.mr(n.m("ADD", z01, n.m("ADD", n.m("MULTIPLY", n.m("SUBTRACT", n1, .5), .9), n.m("MULTIPLY", n.m("SUBTRACT", n2, .5), .35))), .33, .44); fu = n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(snowm, n.mix(n2, (.008, .026, .075, 1), (.030, .080, .180, 1)), n.mix(n2, (.62, .67, .74, 1), (.93, .94, .94, 1))), Roughness=.85, Normal=nb)
cv_ = M.band_cover(n, M.at(n, "foam"), fc, 9.); stk = n.mix(n.mr(M.at(n, "ba"), .12, .5), n.m("ADD", .30, n.m("MULTIPLY", n1, .5)), stk); cg = n.m("SUBTRACT", 1.02, cv_); fm = n.mr(lace, n.m("SUBTRACT", cg, .05), n.m("ADD", cg, .10)); wb = n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(n.mr(stk, .5, .8), (.003, .02, .06, 1), (.01, .08, .15, 1)), Roughness=.12, IOR=1.333, Normal=M.bump(n, stk, .7, 8.)); ws = n("ShaderNodeMixShader", fm, wb, n("ShaderNodeMixShader", .25, n("ShaderNodeBsdfDiffuse", n.mix(n2, (.60, .68, .75, 1), (.95, .96, .96, 1)), .9, M.bump(n, n.m("ADD", n.m("MULTIPLY", bub, .25), n.m("ADD", n1, n2)), .9, 30.)), n("ShaderNodeBsdfTranslucent", (.9, .93, .94, 1)))); fr_ = n.mr(n.m("ADD", n.m("SUBTRACT", st, n.m("SUBTRACT", 1., z01)), n.m("MULTIPLY", n.m("SUBTRACT", n1, .5), .5)), -.05, .10)
fd_ = n("ShaderNodeValue"); n.last.name = "WV_gone"; key(wm.node_tree, 'nodes["WV_gone"].outputs[0].default_value', [350, 380], [-10., 20.]); left = n.mr(n.m("SUBTRACT", n.m("ADD", M.at(n, "td"), n.m("MULTIPLY", n.m("SUBTRACT", n2, .5), 1.6)), fd_), -.12, .12)      # the wave is gone where its frame has come
sm_ = M.fog(n, n("ShaderNodeMixShader", fr_, ws, fu), 9000.); mout(n, M.lean(n, n("ShaderNodeMixShader", left, n("ShaderNodeBsdfTransparent", (1, 1, 1, 1)), sm_), hole=n.mix(left, (1, 1, 1, 1), (0, 0, 0, 1))))
wmo = geom("WV_wavemount", "mount", [wm], C0, DS, 368, 354, 2); wmo.location = MNT; cd = geom("WV_clawsD", "clawsD", [clawm], C0, DS, 366); cds = geom("WV_clawsD_sheet", "clawsD_sheet", [sheetm], C0, DS, 366); cd.location = cds.location = MNT; fuzz("WV_fuzzD", "fuzzD", cd, DS, 366).location = MNT
wm2 = wm.copy(); wm2.name = "WV_mountain"; wm2.node_tree.animation_data_clear(); wm2.node_tree.nodes["WV_gone"].outputs[0].default_value = -99.; wm2.node_tree.nodes["WV_stone"].outputs[0].default_value = 1.6; MF = geom("WV_mountainF", "mountF", [wm2], C0, DS, F1); MF.location = MNT; gr_ = np.arange(DS, 375); q_ = np.clip((gr_-363.5)/10., 0, 1); q_ = q_*q_*(3-2*q_); key(MF, "scale", gr_, np.stack([.76+.24*q_, .76+.24*q_, .595+.405*q_], -1))      # the mountain grows inside the cloud
flying("WV_powderD", "powderD", 361, 412, m_=snowm_, vt=(60., 0., -95.), k=1.6, loop=False).location = MNT; flying("WV_burstD", "burstD", 359, 392, m_=snowm_, vt=(0., 0., -40.), k=1.3, loop=False, dup=3, dj=(12., 60.)).location = MNT; say("mountain")
# ================================================================ SET E: the whirlpool (and the sea of D round it)
def pool_mat(name_, more=None):
    pm, n = mat(name_); t_ = M.T(n); pl = M.xyz(n, M.at(n, "pol", "Vector"))     # pol = (theta/2pi, ln r, r)
    om = n.v("ADD", M.at(n, "pol", "Vector"), (0, 0, 0)); turn = n.m("MULTIPLY", n.m("SUBTRACT", t_, 13.), n.m("ADD", .07, n.m("DIVIDE", 4.6, n.m("ADD", pl[2], 12.)))); th_ = n.m("ADD", pl[0], turn)       # clockwise seen from above
    wn0 = M.noise(n, n("ShaderNodeCombineXYZ", n.m("MULTIPLY", n.m("COSINE", n.m("MULTIPLY", th_, 6.28318)), 1.6), n.m("MULTIPLY", n.m("SINE", n.m("MULTIPLY", th_, 6.28318)), 1.6), n.m("MULTIPLY", pl[1], 1.4)), 1.3, 4., .6)
    saw = lambda k, l, o, nz: n.m("ABSOLUTE", n.m("SUBTRACT", n.m("MULTIPLY", n.m("FRACT", n.m("ADD", n.m("ADD", n.m("MULTIPLY", th_, float(k)), n.m("MULTIPLY", pl[1], l)), n.m("ADD", o, n.m("MULTIPLY", wn0, nz)))), 2.), 1.))
    arm = saw(7, 2.9, 0., 1.5); arm2 = saw(28, 11.6, .2, 5.); fp = n("ShaderNodeCombineXYZ", n.m("ADD", n.m("MULTIPLY", th_, 192.), n.m("MULTIPLY", pl[1], 80.)), n.m("MULTIPLY", pl[1], 46.), 0.); lace, bub, stk = M.foam_tex(n, fp, .95); fn_ = n("ShaderNodeValue"); n.last.name = "WV_fine"; key(pm.node_tree, 'nodes["WV_fine"].outputs[0].default_value', [360, 379, 390, 430], [1., 1., .25, .25])
    sk_ = n("ShaderNodeValue"); n.last.name = "WV_shore"; key(pm.node_tree, 'nodes["WV_shore"].outputs[0].default_value', [364, 374, 430], [0., 1., 1.]); op_ = n("ShaderNodeValue"); n.last.name = "WV_open"; key(pm.node_tree, 'nodes["WV_open"].outputs[0].default_value', [355, 362, 380, 430], [10., 10., 760., 900.]); cv_ = n.m("ADD", n.m("ADD", .20, n.m("MULTIPLY", n.m("MULTIPLY", n.m("SUBTRACT", n.m("MAXIMUM", n.mr(arm, .30, 1., 0., .70), n.m("MULTIPLY", n.mr(arm2, .58, 1., 0., .52), fn_)), .22), n.mr(n.m("DIVIDE", pl[2], op_), 1., .45)), n.mr(pl[2], 460., 130., .0, .80))), n.mr(pl[2], 34., 16., .05, .30)); cv_ = n.m("ADD", cv_, n.m("MULTIPLY", n.m("MULTIPLY", M.at(n, "shore"), sk_), .24)); cg = n.m("SUBTRACT", 1.02, cv_); fm = n.mr(lace, n.m("SUBTRACT", cg, .06), n.m("ADD", cg, .15)); fm = n.m("MULTIPLY", fm, n.m("ADD", n._net, n.m("MULTIPLY", n.m("SUBTRACT", 1., n._net), n.mr(n.m("SUBTRACT", lace, cg), .05, .50)))); milk = n.mr(lace, n.m("SUBTRACT", cg, .26), n.m("ADD", cg, .02)); wn = M.bump(n, n.m("ADD", n.m("MULTIPLY", stk, 2.5), n.m("MULTIPLY", tex(n, image(M.TX+r"\ripple2.png"), n.sc(fp, 1/22.)), .75)), 1., 1.2)
    wb = n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(n.m("MULTIPLY", milk, .75), n.mix(n.mr(arm, .2, .9), (.0025, .016, .05, 1), (.008, .07, .14, 1)), (.045, .27, .36, 1)), Roughness=n.m("ADD", .07, n.m("MULTIPLY", milk, .25)), IOR=1.333, Normal=wn); sf_ = M.fog(n, n("ShaderNodeMixShader", fm, wb, M.foam_bsdf(n, bub, lace, nrm_=wn, bd=1.2)), 9000.); mout(n, more(n, sf_, th_, pl) if more else sf_)
    return pm
pm = pool_mat("WV_pool")
pv = D("pool")["K"][-1]; sd_ = np.hypot(pv[:, 0]+E_C[0]-MNT[0], pv[:, 1]+E_C[1]-MNT[1]); po = geom("WV_pool", "pool", [pm], C0, DS, F1, 356, 4, shore=np.exp(-np.abs((sd_-905)/np.where(sd_ > 905, 60., 200.))**1.5)); po.location = (E_C[0], E_C[1], 0); d = D("swirl"); sw = SP.swirl("WV_swirl", d, NS(110000), snowm_, C0); sw.location = (E_C[0], E_C[1], 0); show(sw, 366, F1); say("pool")
eye = add_mesh("WV_eye", np.array([[-90, -90, 0], [90, -90, 0], [90, 90, 0], [-90, 90, 0.]]), np.array([[0, 1, 2, 3]]), [simple("WV_dark", (.002, .008, .022), .3)], 391, F1); eye.location = (E_C[0], E_C[1], -104)
# the throat, 358..390 only: the pool's own pattern runs on into it, rings of foam go round and down and sink into the dark
def throat(n, src_, th_, pl):
    dk = M.at(n, "dk"); wn1 = M.noise(n, n("ShaderNodeCombineXYZ", n.m("COSINE", n.m("MULTIPLY", th_, 6.28318)), n.m("SINE", n.m("MULTIPLY", th_, 6.28318)), n.m("MULTIPLY", pl[1], 1.2)), 1.5, 4., .6)
    rg = n.m("ABSOLUTE", n.m("SUBTRACT", n.m("MULTIPLY", n.m("FRACT", n.m("ADD", n.m("ADD", n.m("MULTIPLY", pl[1], 2.6), th_), n.m("ADD", n.m("MULTIPLY", M.T(n), .55), n.m("MULTIPLY", wn1, 1.3)))), 2.), 1.)); fp2 = n("ShaderNodeCombineXYZ", n.m("MULTIPLY", th_, 48.), n.m("MULTIPLY", pl[1], 17.), 0.); lace2, bub2, _ = M.foam_tex(n, fp2, .75); cg2 = n.m("SUBTRACT", .98, n.m("MULTIPLY", n.mr(rg, .45, .95), .62)); fr2 = n.m("MULTIPLY", n.mr(lace2, n.m("SUBTRACT", cg2, .05), n.m("ADD", cg2, .10)), n.mr(dk, .2, 2.5))
    wall = n("ShaderNodeAddShader", n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(n.mr(lace2, .30, .62), (.003, .028, .055, 1), (.012, .13, .19, 1)), Roughness=.12, IOR=1.333, Normal=M.bump(n, lace2, .8, .8)), n("ShaderNodeEmission", n.mix(n.mr(lace2, .30, .62), (.002, .020, .032, 1), (.008, .085, .115, 1)), n.mr(dk, 40., 3., 0., .75)))      # light that comes through the water of the rim
    sh_ = n("ShaderNodeMixShader", n.mr(dk, .1, 5.), src_, wall); sh_ = n("ShaderNodeMixShader", fr2, sh_, M.foam_bsdf(n, bub2, lace2, bd=.8)); sh_ = n("ShaderNodeMixShader", n.mr(n.m("ADD", dk, n.m("MULTIPLY", wn1, 9.)), 9., 52.), sh_, n("ShaderNodeEmission", (.0006, .0040, .0068, 1), 1.))
    vo_ = n("ShaderNodeTexVoronoi", out=None, Scale=1.); n.put(vo_.inputs["Vector"], n("ShaderNodeCombineXYZ", n.m("MULTIPLY", th_, 9.), n.m("MULTIPLY", pl[1], 7.), n.m("MULTIPLY", M.T(n), .9))); pick = M.xyz(n, vo_.outputs["Color"])[0]; gl_ = n.m("MULTIPLY", n.m("MULTIPLY", n.mr(vo_.outputs["Distance"], .20, .04), n.mr(pick, .62, .80)), n.m("MULTIPLY", n.mr(dk, 14., 22.), n.mr(dk, 62., 44.)))
    return n("ShaderNodeAddShader", sh_, n("ShaderNodeEmission", (.55, .86, .95, 1), n.m("MULTIPLY", gl_, .38)))
wem = pool_mat("WV_well", throat); we_ = geom("WV_well", "well", [wem], C0, DS, 390, 356, 4); we_.location = (E_C[0], E_C[1], 0); say("well")
root, win, rim = gate.add_gate(421, tuple(E_C), E_W, normal=(-np.array(E_DIR)), up=(0, 1, 0), cam=cam); gate.key_approach(cam, 421, tuple(E_C), E_W, E_DIR, (0, 1, 0), blend=10)
for o in [rim]+list(rim.children_recursive): show(o, 386, F1)
gate.add_paint(cam, 151, 1.); say("gate")

# ================================================================ drops of the hall's curtain of water, still falling round the lens
def lens_drops(a=138, b=168, fall=5.5, n=170):
    R = np.random.default_rng(5); v0, f0_ = ico(3); path_ = np.array([gate.cam_at(cam, f)[0] for f in range(a, b+1)]); V, Fc = [], []; tries = 0
    while len(V) < n and tries < 9000:
        tries += 1; i = R.integers(6, len(path_)-3); r = float(np.clip(np.exp(R.normal(-3.0, .55)), .015, .16)); c = path_[i]+np.array([R.normal(0, 1.3), R.uniform(.4, 5.5), R.normal(0, 1.5)]); q = c[None]+np.array([0, 0, -1.])*((np.arange(a, b+1)-a-i)/30.*fall)[:, None]
        if np.linalg.norm(q-path_, axis=1).min() < .28+r*2: continue
        w = v0*(1+.10*vnoise(v0*1.3+tries, 3)[:, None])*np.array([.92, .92, R.uniform(1., 1.35)]); V.append(w*r+c+np.array([0, 0, 1.])*(i/30.*fall)); Fc.append(f0_+(len(V)-1)*len(v0))
    o = add_mesh("WV_lensdrops", np.concatenate(V), np.concatenate(Fc), [glass], a, b); key(o, "location", [a, b], np.array([[0, 0, 0.], [0, 0, -(b-a)/30.*fall]])); o.visible_shadow = False; say("lens drops", len(V))
lens_drops(b=162)

import wv_lib; wv_lib._dc.clear()
