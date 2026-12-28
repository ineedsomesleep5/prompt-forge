"""SCREAM (world 3, frames 691-930, plates 661-690). Builds the whole scene and saves scream.blend (copy of build_dev.py made by publish.sh).
blender -b --factory-startup --python build_dev.py -- [--out file] [--no-save]"""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'shared')]
if sys.platform == "win32":
    import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
import bpy, numpy as np, math
if __name__ == "__main__" and "ramgate" not in sys.modules:
    import ramgate; ramgate.enter(heavy=False)
T0 = time.time()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
import sc_path as P, sc_mat as M
from sc_bl import *
def ld(n):
    with np.load(os.path.join(HERE, 'cache_np', n+'.npz')) as z: return {k: z[k] for k in z.files}          # read and close, so that a new version can be written meanwhile
S = bpy.context.scene; A, B, X = 661, 930, P.X
SWAP = 858                                                              # the lens looks up into the coil: the fjord goes, the face landscape comes
# ---------------------------------------------------------------- camera
cd = bpy.data.cameras.new("SC_cam"); cam = bpy.data.objects.new("SC_cam", cd); S.collection.objects.link(cam); S.camera = cam; cd.sensor_width = 36; cd.sensor_fit = "AUTO"; cd.clip_start = .02; cd.clip_end = 20000
C = P.camera(); gate.bake_camera(cam, lambda f: (Vector(C[f][0]), Quaternion(C[f][1]), C[f][2]), P.F0, P.F1)
# ---------------------------------------------------------------- light
M.world(1.)
def sun(name, az, el, e, c, ang, a, b):
    l = bpy.data.lights.new(name, "SUN"); l.energy = e; l.color = c; l.angle = math.radians(ang); o = bpy.data.objects.new(name, l); col().objects.link(o); d = Vector(P.look(math.radians(az), math.radians(el))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); vis(o, a, b); return o
su = sun("SC_sun", -84, 15, 5.0, (1., .60, .30), 1.6, A, B)                 # one sun: it walks round to the front while the lens looks up into the coil, no jump at SWAP
for f, az_, el_, e_, c_ in ((A, -84, 15, 7.6, (1., .60, .30)), (843, -84, 15, 7.6, (1., .60, .30)), (861, -62, 24, 9.5, (1., .74, .46))): su.rotation_quaternion = Vector(P.look(math.radians(az_), math.radians(el_))).to_track_quat("Z", "Y"); su.data.energy = e_; su.data.color = c_; su.keyframe_insert("rotation_quaternion", frame=f); su.data.keyframe_insert("energy", frame=f); su.data.keyframe_insert("color", frame=f)
def area(name, loc, tgt, size, e, c, a, b):
    l = bpy.data.lights.new(name, "AREA"); l.shape = "DISK"; l.size = size; l.energy = e; l.color = c; o = bpy.data.objects.new(name, l); col().objects.link(o); o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(loc)-Vector(tgt)).to_track_quat("Z", "Y"); o.visible_camera = o.visible_glossy = o.visible_transmission = False; vis(o, a, b); return o
hd = tuple(P.HEAD); hb_ = P.basis(P.look(P.YAW, -P.PITCH), P.UPW); at_ = lambda r, u, t: tuple(np.array(P.HEAD)+hb_.T@np.array([r, u, t], float))      # places seen from the match camera: right, up, towards the lens
area("SC_face_key", at_(-1.0, 2.5, 2.5), hd, 1.3, 68., (1., .88, .66), A, 830); area("SC_face_rim", at_(2.5, .9, -1.3), hd, 1.0, 340., (1., .35, .075), A, 830); area("SC_face_fill", at_(-3., .2, 1.1), hd, 2.4, 40., (.44, .60, 1.), A, 830)       # orange sky from the right, blue-grey from the left
# ---------------------------------------------------------------- the bridge
tab = table_object(); br = bridge_mesh("SC_bridge", mat=M.wood()); modifier(br, bridge_group(), Table=tab)
# ---------------------------------------------------------------- the figure
hB = P.basis(P.look(P.YAW, -P.PITCH), P.UPW); mw = Matrix([[*hB[:, i], P.HEAD[i]] for i in range(3)]+[[0, 0, 0, 1]])
skin, coat = M.skin(), M.cloth(); z = ld('fig_head'); fh = mesh("SC_fig_head", z['v'], z['f'], skin, attrs={"loc": z['v'], "eye": z['eye'], "er": z['er'], "mouth": z['mouth'], "cav": z['cav'], "hand": z['hand']}); fh.matrix_world = mw
fw = P.unit(np.array([-hB[2][0]*-1, -hB[2][1]*-1, 0])); cB = np.stack([hB[0], np.array([0, 0, 1.]), P.unit(np.cross(hB[0], np.array([0, 0, 1.])))]); z = ld('fig_coat'); fc = mesh("SC_fig_coat", z['v'], z['f'], coat, attrs={"loc": z['v']}); fc.matrix_world = Matrix([[*cB[:, i], P.HEAD[i]] for i in range(3)]+[[0, 0, 0, 1]])
def mouth_key(o):
    """shape key: the jaw drops and the mouth becomes a black oval"""
    v = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)/PXM; y0 = 1225-1310; dx, dy, zz = v[:, 0]+6, v[:, 1]-y0, v[:, 2]; r = np.sqrt((dx/24)**2+(dy/42)**2); k = np.exp(-np.maximum(0, r-1)*1.1)*np.clip((zz-20)/50, 0, 1)*(np.abs(dx) < 90); n = v.copy()
    n[:, 0] += dx/24*np.minimum(1, 1/np.maximum(r, .01))*13*k; n[:, 1] += (dy/42*np.minimum(1, 1/np.maximum(r, .01))*34-10)*k; low = np.clip((y0-30-v[:, 1])/60, 0, 1)*np.clip((v[:, 1]+260)/60, 0, 1)*(np.abs(v[:, 0]) < 72)*np.clip((zz+20)/60, 0, 1); n[:, 1] -= 16*low
    o.shape_key_add(name="Basis"); s = o.shape_key_add(name="open"); s.data.foreach_set("co", (n*PXM).astype(np.float32).ravel()); return s
PXM = P.FD*1.2/1630; sk = mouth_key(fh)
for f, v in ((A, 0), (P.OPEN-5, 0), (P.OPEN+1, .72), (P.OPEN+7, 1.), (P.POUR, .9), (P.TEAR, .8)): sk.value = v; sk.keyframe_insert("value", frame=f)
for o in (fh, fc): vis(o, A, 838)
lc = bpy.data.collections.new("SC_no_sun")                                       # the figure is lit by its own three lamps, the low sun would bleach its left side
for o in (fh, fc): lc.objects.link(o)
su.light_linking.receiver_collection = lc
for k_ in lc.collection_objects: k_.light_linking.link_state = "EXCLUDE"
for k, (x_, s_, dy) in enumerate(((8.2, .22, .06), (9.6, -.35, -.10))):          # the two friends walk on, from 745 on faster: only black silhouettes
    z = ld('dark_%d' % k); o = mesh("SC_dark_%d" % (k+1), z['v'], z['f'], coat, attrs={"loc": z['v']*.55}); vis(o, A, P.OPEN+34)
    for f in range(A, P.OPEN+36, 3): q_ = (f-715)*.018+max(0, f-P.OPEN)*.05; o.location = Vector(P.deck(np.array(x_+q_), np.array(s_)))+Vector((0, 0, abs(math.sin(f*.19+k*1.3))*.025)); o.rotation_euler = (0, .035*math.sin(f*.19+k*1.3), dy); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
# ---------------------------------------------------------------- fjord, hills
def polar(name, c, r0, r1, nr, na, m, z=0., ell=1.):
    a = np.linspace(0, 2*np.pi, na, endpoint=False); r = r0*(r1/r0)**np.linspace(0, 1, nr); R_, A_ = np.meshgrid(r, a, indexing='ij'); el = 1+(ell-1)*np.exp(-(R_/r0-1)/3); V = np.stack([c[0]+np.cos(A_)*R_, c[1]+np.sin(A_)*R_*el, np.full(R_.shape, z)], -1).reshape(-1, 3); i, j = np.mgrid[0:nr-1, 0:na]; q = i*na+j; w = i*na+(j+1) % na
    return mesh(name, V, np.stack([q, q+na, w+na, w], -1).reshape(-1, 4), m)
rg = rings_group(); wa = polar("SC_fjord", (P.HEAD[0], P.HEAD[1]), 1., 9000, 700, 512, M.water(swirl=(150., -30.), lift=1.3)); modifier(wa, rg, Center=(P.HEAD[0], P.HEAD[1], 0), Start=float(P.OPEN+2), Wavelength=15., Period=7.5, Height=2.3, Sharp=2.3, End=float(P.TEAR+6), Falloff=.0035)
z = ld('hills'); hl = mesh("SC_hills", z['v'], z['f'], M.slope(), attrs={"d": z['d'], "near": z['near']})
TC = tree_collection(("spruce_tall", "spruce_slim", "spruce_edge", "fir_tall", "pine_tall")); tr = scatter("SC_hilltrees", np.load(os.path.join(HERE, 'cache_np', 'trees.npy')), TC); FT = np.load(os.path.join(HERE, 'cache_np', 'face_trees.npy')); ft = scatter("SC_facetrees", FT, TC); vis(ft, SWAP+1, B)
hullm, sailm = M.grey("hull", (.02, .014, .012), .5), M.grey("sail", (.16, .10, .07), .8); ships = []
for i, (px, py, yaw) in enumerate(((556, 806, 75), (652, 806, 62))):
    d = P.ray(px, py); q = P.EYEPOS+d*(-P.EYEPOS[2]/d[2]); o = ship_mesh("SC_ship_%d" % i, hullm, sailm, 15.); o.location = q; o.rotation_euler = (0, 0, math.radians(yaw)); ships.append(o)
    for f in range(A, SWAP, 4): k = float(P.ease((f-P.OPEN-20)/20)); o.location = Vector(q)+Vector((0, 0, k*1.6*math.sin(f*.8+i))); o.rotation_euler = (k*.22*math.sin(f*.55+i), k*.18*math.sin(f*.8+1.3+i), math.radians(yaw)); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
for o in (wa, hl, tr, *ships): vis(o, A, SWAP)
# ---------------------------------------------------------------- the sky comes down
sheet = M.sheet()
for i, (f0, f1) in enumerate(((776, 806), (782, 816), (790, 827))):                    # whole bands of sky, edge to edge
    z = ld('pour_%d' % i); at = {"P": z['v'], "n": z['n'], "s": z['s'], "u": z['u']}; tb = mesh("SC_pourtab_%d" % i, z['v'], np.zeros((0, 4), np.int32), attrs={"P": z['v'], "n": z['n'], "q": z['q']}); tb.hide_render = True
    o = mesh("SC_pour_%d" % i, z['v'], z['f'], sheet, attrs=at); m = modifier(o, pour_group(int(z['ns'])), Table=tb, Thickness=(38., 42., 30.)[i], Drips=(.14, .17, .22)[i], Flow=(.5, .7, .8)[i], Seed=float(i*3+1)); key_input(o, m, "Front", [(f0, .02), (f0+(f1-f0)*.28, .07), (f0+(f1-f0)*.6, .27), (f1, .72), (f1+24, .93)], "BEZIER"); key_input(o, m, "Tail", [(832+i*2, 0.), (842+i*2, .22), (855+i, 1.)], "BEZIER"); vis(o, f0, SWAP)
stm = M.steam(); az_ = np.linspace(math.radians(-72), math.radians(100), 260); hs = np.linspace(0, 1, 9)
for i, (k, zt) in enumerate(((1.10, 46), (1.05, 34), (1.0, 26), (.955, 15))):   # steam where the red meets the water, four curtains deep
    V = np.stack([np.sin(az_)[:, None]*(1+.05*hs[None]), np.cos(az_)[:, None]*(1+.05*hs[None]), np.repeat(hs[None]*zt, 260, 0)], -1).reshape(-1, 3); o = mesh("SC_steam_%d" % i, V, quads(260, 9), stm, attrs={"a": np.repeat(az_, 9), "h": np.tile(hs, 260), "sd": np.full(260*9, i*2.7)}); o.visible_shadow = False; vis(o, 805, SWAP)
    for f, r in ((805, 900), (816, 720), (827, 640), (851, 440), (858, 420)): o.scale = (r*k, r*k, 1); o.keyframe_insert("scale", frame=f)
# ---------------------------------------------------------------- the scream in the air
rm = M.ringglass(); fd = Vector(P.FFACE); n1, n2 = 192, 25; Aa, Qq = np.meshgrid(np.linspace(0, 2*np.pi, n1, endpoint=False), np.linspace(0, 1, n2), indexing='ij'); rr = .70+.30*Qq; wob = 1+.035*np.sin(Aa*3+1)+.02*np.sin(Aa*7+2); tv = np.stack([np.cos(Aa)*rr*wob, np.sin(Aa)*rr*wob, .42*(1-rr**2)], -1).reshape(-1, 3); tf = np.concatenate([quads(n1, n2), np.array([((n1-1)*n2+j, (n1-1)*n2+j+1, j+1, j) for j in range(n2-1)])])
for k in range(7):
    o = mesh("SC_ring_%d" % k, tv, tf, rm, attrs={"q": Qq.ravel()}); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = fd.to_track_quat("Z", "Y"); t0 = P.OPEN+1+k*5.5; o.visible_shadow = False; o.pass_index = int(t0)
    for t in range(0, 31, 2): r = .022+.010*t**1.95; o.scale = (r, r, r); o.location = Vector(P.MOUTH)+fd*(-.03+.0085*t**1.85); o.keyframe_insert("scale", frame=t0+t); o.keyframe_insert("location", frame=t0+t)
    set_interp(o, "LINEAR"); vis(o, int(t0), int(t0)+30)
# ---------------------------------------------------------------- the face
og = open_group(); sand = M.land(); z = ld('face'); fa = mesh("SC_face", z['v'], z['f'], sand, attrs={"open": z['open'], "flow": z['flow'], "land": z['land'], "hole": z['hole'], "mouth": z['mouth']})
z = ld('throat'); th = mesh("SC_throat", z['v'], z['f'], M.fallwater(), attrs={"open": z['open'], "t": z['t'], "ang": z['a'], "rock": z['rock'], "len": z['len']})
OPENK = [(SWAP, 0), (P.SCREAM2-4, 0), (P.SCREAM2+2, .45), (P.SCREAM2+9, 1.), (X, 1.12)]
for o in (fa, th): m = modifier(o, og); key_input(o, m, "Open", OPENK, "BEZIER"); key_input(o, m, "Shake", [(P.SCREAM2-4, 0), (P.SCREAM2+2, .5), (P.SCREAM2+16, .12), (X, 0)])
fs = polar("SC_facesea", P.MC, 30., 14000, 420, 512, M.water("facesea", 2.2, (.0035, .012, .028), shore=True, swirl=(float(P.MC[0]), float(P.MC[1]))), P.ZF, 1.55); modifier(fs, rg, Center=(P.MC[0], P.MC[1], 0), Start=float(P.SCREAM2), Wavelength=26., Period=5., Height=4., End=960., Falloff=.002)
z = ld('lakes'); lk = mesh("SC_lakes", z['v'], z['f'], M.lake(bool(os.environ.get('SC_TEST'))), attrs={"open": z['open'], "eu": z['eu']}); add_attr(ft, "open", FT[:, 6:9])
for o in (lk, ft): m = modifier(o, og); key_input(o, m, "Open", OPENK, "BEZIER"); o.modifiers.move(len(o.modifiers)-1, 0)
for o in (fa, th, fs, lk): vis(o, SWAP+1, B)
# two small ships with white wakes, a few lamps of a fishing village on the coast
wk = M.wake()
for i, (X0, Y0, X1, Y1) in enumerate(((-.075, 1.15, .02, 1.115), (.40, .335, .345, .365))):
    a_, b_ = Vector(P.face_ground(X0, Y0)), Vector(P.face_ground(X1, Y1)); a_.z = b_.z = P.ZF; d = b_-a_; yaw = math.atan2(d.y, d.x); o = ship_mesh("SC_faceship_%d" % i, hullm, sailm, 13.); o.rotation_euler = (0, 0, yaw); vis(o, SWAP+1, B)
    for f, k in ((SWAP, 0.), (X, 1.)): o.location = a_+d*k; o.keyframe_insert("location", frame=f)
    set_interp(o, "LINEAR"); n = 60; t = np.linspace(0, 1, n)[:, None]; w = np.linspace(-1, 1, 9)[None]; V = np.stack([(3-t*58)*np.ones_like(w), w*(.8+t*5.5), np.full((n, 9), .75)], -1).reshape(-1, 3); q = mesh("SC_wake_%d" % i, V, quads(n, 9), wk, attrs={"t": np.repeat(t.ravel(), 9), "w": np.tile(w.ravel(), n)}); q.parent = o; q.visible_shadow = False; vis(q, SWAP+1, B)
rg_ = np.random.default_rng(3); fz = ld('face'); hv = fz['v'][:, 2]-P.ZF; ck = (hv > 1.4) & (hv < 3.2) & (fz['hole'] > .02) & (fz['mouth'] > .05); cand = np.concatenate([fz['v'][ck], fz['open'][ck]], 1); L_ = []
for X0, Y0 in ((-.25, .47), (.245, .60), (.17, .98), (-.15, 1.02)):
    c0 = P.face_ground(X0, Y0); d2 = np.hypot(cand[:, 0]-c0[0], cand[:, 1]-c0[1]); near = cand[np.argsort(d2)[:900]]; L_.append(near[rg_.choice(len(near), 11, replace=False)])
L_ = np.concatenate(L_); Lo = np.repeat(L_[:, 3:], 6, 0); L_ = L_[:, :3]+(0, 0, 1.6); oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])*.34; of = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); o = mesh("SC_lamps", (L_[:, None]+oc[None]).reshape(-1, 3), (of[None]+np.arange(len(L_))[:, None, None]*6).reshape(-1, 3), M.grey("lamp", (1., .50, .14), .5, 6.), attrs={"open": Lo}); m = modifier(o, og); key_input(o, m, "Open", OPENK, "BEZIER"); vis(o, SWAP+1, B)
# (no boards round the lens in the silence: only the face, the sea and the boat)
# ---------------------------------------------------------------- burning cloud bands round the face
z = ld('clouds'); cm = M.cloud(); D = z['dens']; up = np.sqrt(np.clip(D, 0, 1.6))
for k in range(4):                                                         # four shells, each one higher and smaller
    F = z['f']; F = F[(D[F] > -.30+.62*k/3).any(1)]; V = z['v'].copy(); V[:, 2] += (k-1)*4.2*up; o = mesh("SC_clouds_%d" % k, V, F, cm, attrs={"dens": D, "m": z['m'], "cy": z['cy'], "lev": np.full(len(V), k/3, np.float32)}); vis(o, SWAP+1, B)
# the left arm of the land goes on outside the picture: only its shadow, so that the light on the sea has no straight edge in the corner at 893
t_ = np.linspace(0, 1, 60); xb, yb = -66+t_*5+1.2*np.sin(t_*17), 159-t_*48; hb = 8.6+1.3*np.sin(t_*23+1)+.8*np.sin(t_*51); V = np.concatenate([np.stack([xb, yb, 0*t_+P.ZF-1], 1), np.stack([xb-1.5, yb, hb+P.ZF], 1)]); i_ = np.arange(59); sb = mesh("SC_armshadow", V, np.stack([i_, i_+1, i_+61, i_+60], 1), M.grey("armshadow", (.1, .1, .08), .9)); sb.visible_camera = sb.visible_glossy = sb.visible_diffuse = sb.visible_transmission = False; vis(sb, SWAP+1, 902)
# gulls over the peninsula: they give the scale
rb = np.random.default_rng(77); BV, BF, BA = [], [], {"c": [], "dir": [], "w": [], "ph": []}; prof_ = np.array([(0, .30, 0), (0, -.34, 0), (.42, .16, .45), (.42, -.10, .45), (.98, -.10, 1.), (.90, -.22, 1.)]); bq = np.array([(0, 1, 3, 2), (2, 3, 5, 4)])
for X0, Y0, hgt, hd, n in ((-.10, .30, 30, 70, 14), (.20, .62, 22, 110, 12), (-.33, .78, 26, 20, 10), (.02, 1.02, 18, 80, 12), (.36, .36, 34, 250, 8)):
    c0 = np.asarray(P.face_ground(X0, Y0))+(0, 0, hgt)
    for k in range(n):
        yaw = math.radians(hd)+rb.normal()*.25; s_ = rb.uniform(.9, 1.35); R2 = np.array([[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]]); c = c0+rb.normal(size=3)*(10, 10, 3.5)
        for sg in (1, -1): v = prof_[:, :2]*(sg, 1)*s_; q = np.concatenate([v@R2.T, np.zeros((6, 1))], 1)+c; BF.append(bq+len(BV)*6); BV.append(q); BA["w"].append(prof_[:, 2]*sg); BA["c"].append(np.tile(c, (6, 1))); BA["dir"].append(np.tile([-math.sin(yaw), math.cos(yaw), 0], (6, 1))); BA["ph"].append(np.full(6, k*.137+X0))
gl_ = mesh("SC_gulls", np.concatenate(BV), np.concatenate(BF), M.grey("gull", (.80, .78, .74), .7, .25), smooth=False, attrs={k: np.concatenate(v) for k, v in BA.items()}); modifier(gl_, bird_group(), Center=(P.MC[0], P.MC[1], P.ZF)); vis(gl_, SWAP+1, 902)
# ---------------------------------------------------------------- glowing ash in the air
rg3 = np.random.default_rng(31); n = 7000; c_ = np.concatenate([rg3.uniform((-45, 5, 3), (45, 130, 120), (n-1600, 3)), rg3.uniform((-14, 128, 84), (20, 178, 128), (1600, 3))]); r_ = rg3.random(n); sz = .007+.016*rg3.random(n)**3; sz[-1600:] *= .55; oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, .35), (0, 0, -.35)])
v_ = c_[:, None]+np.einsum('nij,kj->nki', np.linalg.qr(rg3.normal(size=(n, 3, 3)))[0], oc)*sz[:, None, None]; eb = mesh("SC_embers", v_.reshape(-1, 3), (of[None]+np.arange(n)[:, None, None]*6).reshape(-1, 3), M.ember(), smooth=False, attrs={"c": np.repeat(c_, 6, 0), "rnd": np.repeat(r_, 6)}); eb.visible_shadow = False; modifier(eb, ember_group(), Target=(P.MC[0], P.MC[1], P.ZF-20)); vis(eb, 792, 902)
# ---------------------------------------------------------------- the golden frame deep in the throat
root, win, rim = gate.add_gate(X, tuple(P.GATE), P.GS, (0, 0, 1), (0, 1, 0), "frame", cam=cam, open=SWAP+1, flat=(894, 908), paint=(895, 909))          # deep in the mouth hangs a painting of water lilies; it turns into the real garden while we fall
for o in [o for o in bpy.data.objects if o.name.startswith("GATE_rim")]: vis(o, SWAP+1, B)
gate.add_paint(cam, 691, 1.)
for nm, dz, e, c in (("a", 24., 12000., (.38, 1., .62)), ("b", 62., 9000., (.30, .85, .80)), ("c", 100., 5000., (.50, .80, 1.))):      # green light of the garden on the gold and the wet walls
    l = bpy.data.lights.new("SC_throat_"+nm, "POINT"); l.energy = e; l.color = c; l.shadow_soft_size = 4.; o = bpy.data.objects.new("SC_throat_"+nm, l); col().objects.link(o); o.location = Vector(P.GATE)+Vector({"a": (15, -20, dz), "b": (-17, 12, dz), "c": (6, 18, dz)}[nm]); vis(o, SWAP+1, B)
l = bpy.data.lights.new("SC_chin", "POINT"); l.color = (.55, 1., .82); l.shadow_soft_size = 7.; o = bpy.data.objects.new("SC_chin", l); col().objects.link(o); o.location = Vector((P.MC[0], P.MC[1]-26, P.ZF+30)); o.visible_glossy = False; vis(o, SWAP+1, 902)      # glow of the throat on lips and chin when it screams
for f, e in ((SWAP, 6e3), (P.SCREAM2-4, 9e3), (P.SCREAM2+3, 4.5e4), (902, 6e4)): l.energy = e; l.keyframe_insert("energy", frame=f)
fl_ = polar("SC_throatfloor", (P.GATE[0], P.GATE[1]), 8., 75., 24, 96, M.pool(P.GATE, 36., 42.), float(P.GATE[2])-5.5); vis(fl_, SWAP+1, B)
out_f = os.path.join(HERE, "scream.blend"); a = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if "--out" in a: out_f = a[a.index("--out")+1]
if "--no-save" not in a and ("--out" in a or os.path.basename(out_f) == "scream.blend"):        # dev runs save nothing (disk)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=out_f, compress=True); print("SAVED", out_f, "%.0f MB" % (os.path.getsize(out_f)/2**20))
print("BUILD %.0fs, objects %d, faces %d" % (time.time()-T0, len(bpy.data.objects), sum(len(m.polygons) for m in bpy.data.meshes)), flush=True)
