"""world storm: plates 1471-1500, frames 1501-1800.  One clock S(f) (seconds of storm): 0 = the tidy hall. Forward, frozen, backward."""
import sys, os, time, math
if sys.platform == "win32": import ctypes; _k = ctypes.windll.kernel32; _k.SetPriorityClass(_k.GetCurrentProcess(), 0x4000)
ST = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(ST), "hall")]; T0 = time.time()
import bpy, bmesh; from hall_kit import *; import hall_kit, hall_water, hall_fx as fx, standins as si, hall_flood as fl, look
from mathutils import Quaternion, Euler
hall_kit.P  # datablocks keep HL_ for the building, ST_ for the storm
PUB = os.environ.get("PUB") == "1"; OUTF = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv and len(sys.argv) > sys.argv.index("--")+1 else ST+"/storm_dev.blend"
bpy.context.preferences.filepaths.save_version = 0; wipe(); s = bpy.context.scene; hall_water.FOAMUP = [(1686, 0.), (1690, .85), (1704, .70), (1712, .25), (1720, .05), (1722, .35), (1723, .90), (1730, .90)]; hall_water.RISE = [(1714, 0.), (1716, 1.), (1721, .85), (1727, 0.)]; NEAR = (lambda f: float(np.interp(f, (1688, 1694, 1697, 1707, 1712, 1716), (-9., 3., 6.5, 6.5, 3., -9.))), 1686, 1718); NEAR2 = (lambda f: 13. if 1701 <= f <= 1704 else -99., 1698, 1708); hall_water.SKIN = [(1478, 0.), (1492, .85), (1507, .85), (1516, .40), (1546, .34), (1590, .30), (1604, .10), (1684, .10), (1692, .90), (1712, .80), (1730, .45), (1738, 0.)]; (bpy.ops.wm.save_as_mainfile(filepath=OUTF, compress=True) if PUB else None); H = build_hall(furniture=True); print("BUILT hall %.0fs" % (time.time()-T0), flush=True)
sc = col("ST_storm"); AX = 8.8                                                   # height of the axis; it runs along y
sm = lambda x, a=0., b=1.: (lambda t: t*t*(3-2*t))(min(1., max(0., (x-a)/(b-a))))
FZ, RW, HM = 1650, 1686, 1734; LATE = .20; S0, S1 = 7.0-LATE, 12.4-LATE; SL = (12.4-.13-7.0)/141                                # freeze, rewind, all home; storm seconds at 1501 and at the freeze
def S(f):
    if f <= FZ-8: return S0+(S1-.13-S0)*(f-1501)/(FZ-8-1501)
    if f <= FZ: u = (f-FZ+8)/8.; return S1-.13*(1-u)**2
    if f <= RW: return S1
    if f >= HM: return 0.
    u = (f-RW)/(HM-RW); return S1*(1-(u*u*(3-2*u))**1.0)
FR = [f for f in range(1470, 1741)]
# ---------------------------------------------------------------- camera
cam = camera("ST_cam"); X = 1801
K = [  # frame, location, yaw (0 = +y, 90 = +x, 180 = -y), pitch, roll, lens
 (1471, (0, -31.5, 34.3), 0, -90, 0, 24), (1486, (0, -31.5, 27.8), 0, -90, 0, 24), (1501, (0, -31.5, 21.0), 0, -90, 0, 24), (1508, (0, -33.1, 13.9), 0, -44, 0, 23), (1514, (.05, -34.5, 10.2), 0, -18, -2, 21), (1521, (.1, -35.0, 8.2), 0, 4, -4, 20), (1528, (.2, -34.8, 7.6), -1, 10, -6, 19), (1541, (.1, -34.4, 7.4), -2, 14, -4, 19), (1552, (-.8, -42.0, 8.4), -20, 22, -9, 19),
 (1566, (.6, -40.6, 8.6), -40, 26, 9, 19), (1584, (.6, -35., 9.2), -22, 22, 20, 18), (1600, (.2, -30.2, 11.4), 0, 15, 14, 16), (1611, (.1, -22., 21.5), 0, 9, 11, 14), (1621, (0, -2., 32.), 0, 4, 6, 13), (1637, (11., 73.4, 49.), -5, -3, -4, 13), (1649, (0, 138., 39.5), 0, 1, -12, 13), (1655, (0, 146., 39.5), 0, 0, -13, 13),
 (1666, (-.4, 66., 37.5), 0, -1, -16, 14), (1675, (-1., -16., 28.), 3, -5, -13, 16), (1681, (-1., -33., 12.5), 6, -6, -4, 19), (1686, (0., -36.4, 4.2), 2, -2, 0, 22), (1712, (0, -38.6, 3.7), 0, 6, 0, 22), (1734, (.4, -39.4, 3.9), 8, 7, 0, 22), (1750, (.2, -43.5, 4.8), 104, 2, 0, 23), (1764, (0., -50.2, 5.3), 176, 0, 0, 24), (1771, (0, -54.67, 5.35), 180, 0, 0, 24)]
def quat(yaw, pitch, roll): y, p = math.radians(yaw), math.radians(pitch); return Quaternion((0, 0, 1), -y) @ Quaternion((1, 0, 0), math.pi/2+p) @ Quaternion((0, 0, 1), math.radians(roll))
_k6 = gate.path([(f, l, (y, p, r), ln, 0) for f, l, y, p, r, ln in K])
def raw(f):
    """the same smooth curve for place, angles and lens"""
    KK = [(k[0], [*k[1], k[2], k[3], k[4], k[5]]) for k in K]; n = len(KK); f = float(min(max(f, KK[0][0]), KK[-1][0])); i = max(k for k in range(n) if KK[k][0] <= f); i = min(i, n-2)
    def sl(i):
        a, b, c = KK[max(0, i-1)], KK[i], KK[min(n-1, i+1)]
        if i in (0, n-1): return [(q-p)/(c[0]-a[0]) for p, q in zip(a[1], c[1])]
        h0, h1 = b[0]-a[0], c[0]-b[0]; return [(lambda p, q: 0. if p*q <= 0 else math.copysign(min(abs((p*h1+q*h0)/(h0+h1)), 3*abs(p), 3*abs(q)), p))((m-x)/h0, (z-m)/h1) for x, m, z in zip(a[1], b[1], c[1])]      # never shoots past a key
    h = KK[i+1][0]-KK[i][0]; u = (f-KK[i][0])/h; A, B = sl(i), sl(i+1); v = [(2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*a+(3*u*u-2*u**3)*q+(u**3-u*u)*h*b for p, q, a, b in zip(KK[i][1], KK[i+1][1], A, B)]; return Vector(v[:3]), quat(v[3], v[4], v[5]), v[6]
# ---------------------------------------------------------------- orbits
def orbit(home, hq, t0, R, th0, om, y, yd=0., wob=.35, seed=0, face=False, s0=1., s1=1., dur=1.7):
    """S -> (loc, quat, scale): at home until t0, then out of its place and round the axis"""
    r = np.random.default_rng(seed); ax = Vector(r.normal(0, 1, 3)).normalized(); w = r.uniform(.5, 1.4)*r.choice((-1, 1)); ph = r.uniform(0, 6); home = Vector(home)
    def fn(t):
        d = max(0., t-t0); k = sm(d, 0, dur); a = th0+om*d+.12*math.sin(d*1.3+ph); rr = R+wob*math.sin(d*1.1+ph); p = Vector((rr*math.cos(a), y+yd*d+.6*math.sin(d*.7+ph), AX+rr*math.sin(a)*.86)); l = home.lerp(p, k)+Vector((-math.copysign(1.2, home.x or 1)*math.sin(math.pi*k), 0, 0))
        if face: e = Vector((-math.cos(a), -.55, -math.sin(a))); q = e.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), .5*math.sin(d+ph))
        else: q = Quaternion(ax, w*d) @ hq
        return l, hq.slerp(q, k) if face else q, s0+(s1-s0)*k
    return fn
CP = [(f, raw(f)[0]) for f in range(1501, 1735, 3)]
def near(fn, size): return min((fn(S(f))[0]-p).length for f, p in CP)-size
def clear(make, size, tries=32, want=2.0):
    """make(k) -> orbit; tries other phases until nothing of it comes near the lens"""
    B = None
    for k in range(tries):
        fn = make(k); d = near(fn, size)
        if B is None or d > B[0]: B = (d, fn)
        if d > want: break
    return B[1]
def animate(o, fn, extra=None): fx.key_path(o, lambda f: fn(S(f)), FR[0], FR[-1])
def animate_fly(o, fn):
    """like animate, but 1590-1603 it is thrown outward out of the hall, and hangs in its place again when the camera comes back (1672)"""
    def g(f):
        l, q, s_ = fn(S(f)); k = sm(f, 1588, 1603) if f < 1664 else 0.; d = Vector((l.x, 0, l.z-AX)); d = d.normalized() if d.length > .1 else Vector((1, 0, 0)); return l+d*(46.*k*k+4.6*(1-sm(f, 1537, 1552))), q, s_*(1-.5*(1-sm(f, 1537, 1552)))
    fx.key_path(o, g, FR[0], FR[-1]); [fx.key_vis(q_, [(FR[0], 1603), (1668, 1800)]) for q_ in [o, *o.children_recursive] if q_.type != "EMPTY" and not q_.hide_render]
rnd = np.random.default_rng(8)
def rock(fn, i):
    """no two of them hang alike: each picture swings and tilts on its own as long as it flies"""
    r = np.random.default_rng(900+i); a, b, c_ = r.uniform(.35, .85, 3)*r.choice((-1, 1), 3); w = r.uniform(.5, 1.3, 3); ph = r.uniform(0, 6, 3)
    def g(t): l, q, s_ = fn(t); k = sm(t, 2.6, 4.2); return l, q @ Euler((k*a*math.sin(w[0]*t+ph[0]), k*b*math.sin(w[1]*t+ph[1]), k*c_*math.sin(w[2]*t+ph[2]))).to_quaternion(), s_
    return g
# all pictures leave the walls and fly like a flock
bpy.context.view_layer.update(); FL_ = 2.15
for i, (r, key, sd, k, w, h) in enumerate(H["pics"]):
    M = r.matrix_world.copy(); r.parent = None; r.matrix_world = M; big = w > 3; y = -4-56*((i*.618) % 1.); R0_ = 6.9 if big else rnd.uniform(4.6, 7.8); om = rnd.uniform(.95, 1.20)
    mk = lambda q, M=M, i=i, y=y, R0_=R0_, om=om, big=big: orbit(M.to_translation(), M.to_quaternion(), .5+2.6*((i*.382) % 1), min(8.2, R0_+.12*q), 2*math.pi*((i*.618) % 1)+y*.09+q*.7, om, y, .25, .25, i, face=True, s1=1.12 if big and i % 2 == 0 else .001); animate_fly(r, rock(clear(mk, max(w, h)*(1.12 if big else 1.)*.6), i))
# heroes out of the pictures (stand-ins)
HERO = []
def hero(name, me, src, t0, R, th, om, y, size, spin=True, n=1, rad=1.):
    hm = HOME[src]; o = me("ST_"+name) if callable(me) else obj("ST_"+name, me, sc); nr = len(HERO)+50; fn = clear(lambda q: orbit(hm[0], hm[1], t0, min(7.6, R+.15*q), th+q*.6, om, y, 0, .3, nr, s0=.001, s1=size, dur=1.9), rad*size, want=2.2); animate_fly(o, fn); HERO.append(o); return o
HOME = {}
for r, key, sd, k, w, h in H["pics"]:
    if key not in HOME and w > 3: l, q, _ = r.location.copy(), r.rotation_quaternion.copy(), 0; hg = H["side"][(sd, k)]; HOME[key] = (Vector((sd*(HW-.2), bay_y(k), 5.3)), Euler((math.pi/2, 0, math.radians(90 if sd < 0 else -90))).to_quaternion())
PCS = os.environ.get("PIECES", "1") == "1"
if PCS:
    import pieces as pc; cnt = [0]; TN = ["pale", "rose", "white", "yellow", "red"]
    def num(): cnt[0] += 1; return cnt[0]
    star = lambda n: pc.star(n, sc, ("star_l", "star_m", "star_m")[num() % 3]); lily = lambda n: pc.lily(n, sc, num(), 1, None, TN[num() % 5]); pad = lambda n: pc.pad(n, sc, num()); boat = lambda n: pc.boat(n, sc, 12.); house = lambda n: pc.house(n, sc, num()); church = lambda n: pc.church(n, sc)
else: star, lily, pad, boat, house, church = si.star(), si.lily(), si.pad(), si.boat(), si.house(), si.church()
for i in range(6): hero("star%d" % i, star, "starry", 1.0+.25*i, 6.6, 1.05*i+.3, 1.05, -6-6.8*i, [1.5, 1.1, 1.3, .8, 1.0, .7][i])
for i in range(5): hero("lily%d" % i, lily, "lilies", 1.3+.2*i, 5.6, 1.25*i+1.2, .9, -10-7.5*i, [1.5, 1.2, 1.7, 1.1, 1.4][i])
for i in range(5): hero("pad%d" % i, pad, "lilies", 1.2+.2*i, 7.0, 1.3*i, 1., -9-8*i, 1.3)
def past(o, KP, size, ax, w, ph=0.):
    """goes past the lens: keys (frame, place in the picture: right, up, -depth), own spin"""
    ax = Vector(ax).normalized(); f0, f1 = KP[0][0], KP[-1][0]; G = gate.path([(f, p, (0, 0, 0), 24, 0) for f, p in KP])
    def fn(f): l, q, _ = raw(f); return l+q @ G(f)[0], Quaternion(ax, ph+w*(f-f0)/30.), size
    fx.key_path(o, fn, f0, f1); [fx.key_vis(q_, [(f0, f1)]) for q_ in [o, *o.children_recursive] if q_.type != "EMPTY" and not q_.hide_render]; return o
cm_, cnt_ = mat("starcore"); lw_ = out(node(cnt_, "ShaderNodeLayerWeight", {0: .5}), 1); ce_ = node(cnt_, "ShaderNodeEmission", {0: mix(cnt_, lw_.step(.05, .55), (1., .88, .62), (1., .46, .07)), 1: (1-lw_)*(1-lw_)*13.+1.4}); node(cnt_, "ShaderNodeOutputMaterial", {0: node(cnt_, "ShaderNodeMixShader", {0: lw_.step(.94, .30), 1: node(cnt_, "ShaderNodeBsdfTransparent").outputs[0], 2: ce_.outputs[0]}).outputs[0]}); b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=4, radius=1.); STARC = bpy.data.meshes.new("ST_core"); b_.to_mesh(STARC); b_.free(); STARC.polygons.foreach_set("use_smooth", np.ones(len(STARC.polygons), bool)); STARC.materials.append(cm_)
hm_, hnt = mat("starhalo"); hu, hv, _ = xyz(hnt, out(node(hnt, "ShaderNodeTexCoord"), 2)); hr = ((hu-.5)*(hu-.5)+(hv-.5)*(hv-.5)).sqrt()*2; ad_ = node(hnt, "ShaderNodeAddShader", {0: node(hnt, "ShaderNodeEmission", {0: mix(hnt, hr.step(0, .6), (1., .70, .34), (1., .30, .06)), 1: ((hr*-17.).exp()*.7+(hr*-7.).exp()*.035)*hr.step(1., .5)}).outputs[0], 1: node(hnt, "ShaderNodeBsdfTransparent").outputs[0]}); node(hnt, "ShaderNodeOutputMaterial", {0: ad_.outputs[0]}); STARH = mesh("ST_halo", [(-3.2, 0, -3.2), (3.2, 0, -3.2), (3.2, 0, 3.2), (-3.2, 0, 3.2)], [(0, 1, 2, 3)], hm_, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
for i, (KP, s_, w_) in enumerate((([(1540, (10., -5., -13.)), (1550, (3.4, -2.4, -8.6)), (1561, (-2.8, .4, -7.6)), (1573, (-10., 3.6, -9.))], 2.9, 3.2), ([(1545, (-11., 6.4, -14.)), (1556, (-3.4, 3.2, -10.)), (1567, (2.6, .4, -8.6)), (1579, (10., -3.4, -10.))], 2.6, -2.8), ([(1549, (-4., -10., -13.)), (1560, (-1.2, -4.4, -9.8)), (1571, (2.2, 1.6, -9.)), (1583, (6., 9.5, -12.))], 2.3, 2.4), ([(1538, (1.5, 1.2, -36.)), (1556, (4.6, 3.4, -21.)), (1574, (11., 7., -13.))], 5.4, 1.6))):
    o = past(pc.star("ST_burn%d" % i, sc, "star_l") if PCS else obj("ST_burn%d" % i, si.star(), sc), KP, s_, (.12, 1., .16*(i-1)), w_, i*1.3); l = lamp("ST_burnl%d" % i, "POINT", (0, 0, 0), (0, 0, -1), 0., (1., .60, .22), sc, size=.5); l.parent = o; l.rotation_euler = (0, 0, 0); l.location = (0, -.75, 0); l.visible_camera = False
    co = obj("ST_core%d" % i, STARC, sc); co.parent = o; co.location = (0, -.16, 0); co.scale = (.12, .10, .12); ha = obj("ST_halo%d" % i, STARH, sc); ha.parent = o; ha.location = (0, -.34, 0)
    for q_ in (co, ha): q_.visible_shadow = q_.visible_diffuse = False; fx.key_vis(q_, [(KP[0][0], KP[-1][0])])
    for f, v_ in ((KP[0][0], 0.), (KP[0][0]+6, 3400.), (KP[-1][0]-3, 3400.), (KP[-1][0], 0.)): l.data.energy = v_*(2.2 if i == 3 else 1.); l.data.keyframe_insert("energy", frame=f)
# 1528-1572 the village of the starry night tumbles past, lit windows, three big ones close to the lens; 1556-1594 lilies
for nm_, KP, s_, ax_, w_, ph_ in (("A", [(1542, (8.5, 3.2, -8.5)), (1550, (3.4, 1.4, -6.6)), (1559, (-2.2, .2, -6.0)), (1570, (-9., -2.4, -6.5))], .62, (.4, .3, 1.), 1.1, .4), ("B", [(1548, (-10., -4.8, -11.)), (1557, (-3.6, -3.0, -7.8)), (1567, (1.9, -1.2, -6.4)), (1580, (9.5, 2.2, -7.))], .60, (-.5, .2, 1.), -1.0, 2.6), ("C", [(1553, (3.5, 9.5, -13.)), (1562, (1.2, 3.8, -9.)), (1572, (-1.6, -.2, -6.8)), (1584, (-7.5, -6.5, -5.5))], .60, (.2, -.6, 1.), 1.2, 4.4)): past(house("ST_near"+nm_), KP, s_, ax_, w_, ph_)
for i, (KP, s_) in enumerate((([(1555, (6.5, -4.4, -7.)), (1566, (1.8, -1.6, -4.2)), (1580, (-2.6, .8, -3.6)), (1592, (-6.5, 3.5, -5.))], 1.9), ([(1559, (-6.5, 5.6, -9.)), (1571, (-2.4, 2.4, -6.)), (1584, (2.4, -.9, -5.)), (1598, (6.5, -4.5, -5.))], 2.1), ([(1563, (.5, -7.5, -8.)), (1574, (1.6, -3.0, -5.6)), (1588, (3.2, 1.8, -5.)), (1600, (6., 6., -6.))], 1.6))): past(pc.lily("ST_nearlily%d" % i, sc, i+3, 0, None, ("pale", "rose", "white")[i]) if PCS else lily("ST_nearlily%d" % i), [(f_, tuple(1.45*v_ for v_ in p_)) for f_, p_ in KP], s_*2.3, (.3+i, .4, 1.), .7-.5*i, i*2.)
for me_ in {o_.data for o_ in list(bpy.data.objects) if o_.type == "MESH" and "house" in (o_.name+(o_.parent.name if o_.parent else "")).lower()}:      # the pale stones in the torn earth look like unfinished boxes: brown like the earth
    np_ = len(me_.polygons); mi_ = np.zeros(np_, np.int32); ce_ = np.zeros(np_*3, np.float32); me_.polygons.foreach_get("material_index", mi_); me_.polygons.foreach_get("center", ce_); q_ = (mi_ == 6) & (ce_.reshape(-1, 3)[:, 2] < -.05); mi_[q_] = 4; me_.polygons.foreach_set("material_index", mi_); print("STONES", me_.name, int(q_.sum()), [m_.name for m_ in me_.materials if m_][4:7], flush=True)
for m_ in {s_.material for o_ in list(bpy.data.objects) if o_.name.startswith("ST_village") or "house" in o_.name.lower() for s_ in getattr(o_, "material_slots", []) if s_.material and s_.material.node_tree}:
    for n_ in m_.node_tree.nodes:
        q_ = n_.inputs.get("Emission Strength") or (n_.inputs.get("Strength") if n_.type == "EMISSION" else None)
        if q_: print("HOUSE", m_.name, n_.type, "strength", None if q_.links else round(q_.default_value, 2), "linked" if q_.links else "", flush=True); (put(m_.node_tree, E(m_.node_tree, q_.links[0].from_socket)*4., q_) if q_.links else None)
hero("church", church, "starry", 1.5, 5.4, 2.4, 1.05, -11, .7, rad=6.); hero("boat", boat, "temeraire", .8, 7.0, 4.2, 1.2, -22, 1., rad=4.); hero("boat2", boat, "temeraire", 1.2, 7.0, 1.1, 1.1, -11, 1., rad=4.)
hd = pc.hand("ST_hand", sc, "adam", 1, 10.) if PCS else obj("ST_hand", si.hand(2.6), sc); q0 = Quaternion((0, 0, 1), math.pi) @ Quaternion((1, 0, 0), .5)
def hand_fn(t): k = sm(t, 1.8, 3.2); return Vector((17.5-8.*k, -23, 9.+.3*math.sin(t))), q0, 1.
animate(hd, hand_fn)
# ribbons round the axis: red sky, bridge
def helix(R, y0, y1, turns, ph): return lambda u: (((R*math.cos(ph+turns*2*math.pi*u)), y0+(y1-y0)*u, AX+.86*R*math.sin(ph+turns*2*math.pi*u)), (.25*math.cos(ph+turns*2*math.pi*u), 1., .25*math.sin(ph+turns*2*math.pi*u)))
def spin(o, om, t0=.6, s_in=1.8):
    def fn(t): k = sm(t, t0, t0+s_in); a = -om*max(0, t-t0); q = Quaternion((0, 1, 0), a); c = Vector((0, 0, AX)); sc_ = (.02+.98*k); return c-(q @ (c*sc_))+Vector((0, 0, 0)), q, (sc_, 1., sc_)
    animate(o, fn)
hide = lambda o, sp: fx.key_vis(o, sp)
WS, WH_ = (ST+"/cache/s", ST+"/cache/m") if PUB else (hall_kit.HERE+"/sim/out_storm_b", hall_kit.HERE+"/sim/out_m")
if os.path.exists(WS+"/w_1640.vdb") and os.path.exists(WH_+"/w_100.vdb"):
    if PUB: WS, WH_ = "//cache/s", "//cache/m"
    # water from the liquid simulation: the flood that climbs the walls (own frames), stands still, runs backward, then the flood of the hall runs backward into the picture
    TAU = [(f, hall_water.tau(f)) for f in range(1, 151)]; inv = lambda t: int(round(float(np.interp(t, [q[1] for q in TAU], [q[0] for q in TAU]))))
    def nf(f): return int(round(min(1640, max(1456, 1501+(S(f)-7.0)/SL))))
    SW = next(f for f in range(RW, HM+1) if S(f) < 5.33); EN = next(f for f in range(RW, HM+1) if S(f) < TAU[37][1])-1
    FC = lambda f: inv(S(f)) if f <= 1721 else int(round(float(np.interp(f, (1721, 1722, 1723, 1724, 1728), (80, 70, 62, 58, 54)))))
    def wdepth(g, p): x, y, z = xyz(g, p); a = x*(1/9.85); b = (z-9.2)*(1/9.3); return (1-(a*a*a*a+b*b*b*b).sqrt().sqrt())*9.5
    def wflow(g, p): x, y, z = xyz(g, p); z = z-9.2; an = hall_water.curve_value(g, "run", lambda f: 1.5*S(f), 1470, SW); c_, s_ = an.cos(), an.sin(); return vec(g, x*c_+z*s_, y, z*c_-x*s_)
    wc = col("ST_wet"); wsf = bpy.data.collections.new("ST_wsurf"); wc.children.link(wsf); fl.add_surface("ST_water", wsf, WS, "w_", [(1470, SW-1)], 0, (nf, 1470, SW), depth=wdepth, flow=wflow, chop=(.16, .075), near=NEAR, near2=NEAR2); fl.add_drops("ST_drops", wc, WS, "p_", [(1470, SW-1)], 0, (nf, 1470, SW), box=((-26., -48., -1.), (52., 51., 36.)), fade=(lambda f: 1-sm(f, 1592, 1606)+sm(f, 1688, 1698), 1470, SW))      # no frozen snow in front of the endless halls
    fl.add_surface("ST_flood", wc, WH_, "w_", [(SW, 1728)], 0, (FC, SW, 1729), near=NEAR, near2=NEAR2, flow=lambda g, p: vm(g, "ADD", p, vec(g, 0, hall_water.curve_value(g, "run", lambda f: 8*S(f), SW, 1729), 0))); fl.add_drops("ST_flooddrops", wc, WH_, "p_", [(SW, 1728)], 0, (FC, SW, 1729))
    # 1716-1727 the wave rises out of the flood: its own fall, further than frame 42 of the hall, played backward on its own clock (first a slab in the water, then it lifts and curls)
    KT = ((1713, 1715, 1716, 1717, 1718, 1719, 1720, 1721, 1722, 1723, 1724, 1725, 1726, 1727), (1.99, 1.86, 1.80, 1.74, 1.675, 1.61, 1.54, 1.46, 1.37, 1.27, 1.16, 1.03, .88, S(1727))); TW = lambda f: S(f) if f >= 1727 else float(np.interp(f, *KT))
    hall_water.add_wave(wc, 1, 700_000, 300_000, growf=lambda f: sm(HM+1-f, 0, 7), tauf=TW, fr=(1714, HM+2), spans=(1716, HM))
    for n_ in ("ST_flood", "ST_flooddrops"):                                    # the water on the floor is pulled back to the foot of the wave
        o_ = bpy.data.objects[n_]
        for f in range(1720, 1731): o_.scale = (1., float(np.interp(f, (1722, 1724, 1726, 1728, 1729), (1., .86, .55, .25, .15))), float(np.interp(f, (1723, 1725, 1727, 1729), (1., .85, .40, .02)))); o_.keyframe_insert("scale", frame=f)
        gate.set_interp(o_, "LINEAR")
    # the real impact of the wave backward: every drop flies in and up to the line where the wave leaves the water
    M_ = hall_water.maps(); r_ = np.random.default_rng(57); y_, x_ = np.nonzero(M_["sea"]); h_, w_ = M_["sea"].shape; k_ = r_.integers(0, len(y_), 1_600_000); y_, x_ = y_[k_], x_[k_]; D_ = M_["front"][y_, x_]; WO_, WH2 = hall_water.WO, hall_water.WH; sc_ = D_*hall_water.FL+1; R0_w = hall_water.R0
    px_ = (-WO_/2+(x_+r_.random(len(x_)))*WO_/w_-R0_w[0])*sc_+R0_w[0]; pz_ = (hall_water.Z0+WH2-(y_+.5)*WH2/h_-R0_w[1])*sc_+R0_w[1]; b_ = D_*hall_water.UP; G_2 = hall_water.GRAV/2; T0_ = (b_+np.sqrt(np.maximum(b_*b_+4*G_2*(pz_-.55), 0)))/(2*G_2); ok_ = (T0_ > .74) & (T0_ < 1.95) & (pz_ > 1.)
    hi_, ed_ = np.histogram(T0_[ok_], 40, (.74, 1.95)); wt_ = np.where(ok_, 1/np.maximum(hi_[np.clip(((T0_-.74)/(1.95-.74)*40).astype(int), 0, 39)], 30), 0.); k_ = r_.choice(len(T0_), 340_000, p=wt_/wt_.sum()); D_, px_, pz_, T0_ = D_[k_], px_[k_], pz_[k_], T0_[k_]; n_ = len(k_)
    fx.ballistic("ST_rise", wc, np.stack([px_+D_*.10*T0_, (-np.maximum(pz_-2.5, 0)*hall_water.OM-1)*T0_-D_, np.full(n_, .55)], 1)+r_.normal(0, .10, (n_, 3))*(1, 1, .5), np.stack([r_.normal(0, 2.2, n_), -r_.uniform(-1.5, 5.5, n_), 1.5+7.5*r_.random(n_)**1.8], 1), T0_, .003+.015*r_.random(n_)**4, r_.uniform(.22, .70, n_), hall_water.m_foamdrop(), [(1716, 1728)], shrink=False, clock=(TW, 1713, 1731), vary=True)
    GT = lambda f: 1.15*min(1.25, max(0., (f-1504)/38.))**1.12
    hw = obj("ST_herowave", None, sc, (0, 0, 0)); hw.scale = (1.25,)*3; A_ = hall_water.add_wave(wc, 1, 700_000, 300_000, growf=lambda f: 1., tauf=GT, fr=(1468, 1552), spans=(1471, 1544)); fx.add_film(1498, fast=True)      # 1501-1545: the wave of frame 1 stands in the hall, 18 m high, and breaks over us
    for o_ in A_:
        if o_: o_.parent = hw; o_.animation_data_clear(); fx.key_vis(o_, [(1471, 1544 if o_ == A_[1] else 1543)])
    body = bpy.data.collections.new("ST_body"); body.children.link(wsf); [body.objects.link(o_) for o_ in (A_[0], bpy.data.objects["ST_flood"])]
else:
    # water: a breaking wave that runs round the hall (stand-in for the simulation)
    g, gi, go = hall_water._gn("ST_ring"); n1, n2 = 420, 620
    v = np.stack(list(np.meshgrid(np.linspace(0, 2*np.pi, n1), np.linspace(2, -70, n2), indexing="ij"))+[np.zeros((n1, n2))], -1).reshape(-1, 3); wm = frame._to_mesh("ST_ring", v, frame._grid(n1, n2)[:, ::-1], np.zeros(n1*n2), [hall_water.m_water("sim")]); wc = col("ST_wet"); wsf = bpy.data.collections.new("ST_wsurf"); wc.children.link(wsf); wo = obj("ST_ring", wm, wsf)
    Sv = hall_water.curve_value(g, "S", S, FR[0], FR[-1]); p = out(node(g, "GeometryNodeInputPosition")); a, y, _ = xyz(g, p); ph = a-Sv*1.35-y*.10; c1 = ((ph*2).sin()*.5+.5)**2.2; c2 = ((ph*3+1.3+y*.05).sin()*.5+.5)**3; nz = noise(g, vec(g, (a-Sv*1.25).cos()*4, y*.45, (a-Sv*1.25).sin()*4), .55, 6., .6)-.5; am = Sv.step(1.2, 3.2)
    th = (c1*3.1+c2*1.2+nz*3.2+.35)*am-2.2*(1-am); aa = a+c1*c1*.42; R = 9.6-th; ca, sa = aa.cos(), aa.sin(); k = ((ca*ca*ca*ca+sa*sa*sa*sa)**-.25).min(1.16); pos = vec(g, R*ca*k, y, R*sa*.87*k+AX); st = node(g, "GeometryNodeSetPosition"); g.links.new(gi.outputs[0], st.inputs[0]); put(g, pos, st.inputs["Position"]); sa_ = node(g, "GeometryNodeStoreNamedAttribute", {"Name": "foam"}, data_type="FLOAT", domain="POINT"); g.links.new(st.outputs[0], sa_.inputs[0]); put(g, (c1.step(.55, 1.)*.8+nz.step(.05, .3)*.7).clamp(), [i for i in sa_.inputs if i.name == "Value"][0]); g.links.new(sa_.outputs[0], go.inputs[0]); wo.modifiers.new("ring", "NODES").node_group = g
    hide(wo, [(1470, 1731)])
# 1552-1600 glowing sparks stream past the lens with the lilies
rk = np.random.default_rng(77); n_ = 2600; fb = rk.uniform(1546, 1594, n_); C_ = {f: raw(f) for f in range(1540, 1612)}; dl = np.stack([rk.uniform(-7, 7, n_), rk.uniform(-5.5, 4.5, n_), -rk.uniform(2.5, 15, n_)], 1); p_ = np.array([tuple(C_[min(1611, int(f)+12)][0]+C_[min(1611, int(f)+12)][1] @ Vector(d_)) for f, d_ in zip(fb, dl)]); an = np.arctan2(p_[:, 2]-AX, p_[:, 0]); v_ = np.stack([np.sin(an)*4.2, rk.normal(.8, 1.2, n_), -np.cos(an)*4.2+1.2], 1)+rk.normal(0, .8, (n_, 3))
sm_, snt = mat("spark"); node(snt, "ShaderNodeOutputMaterial", {0: node(snt, "ShaderNodeEmission", {0: (1., .40, .07, 1), 1: 60.}).outputs[0]}); fx.ballistic("ST_sparks", sc, p_-v_*.35, v_, fb, .004+.014*rk.random(n_)**4, rk.uniform(.7, 1.5, n_), sm_, [(1546, 1640)], grav=-.8, drag=.5)
# ---------------------------------------------------------------- the hall opens: walls fold outward
for (sd, k), hg in H["side"].items():
    t0 = 10.10+.07*abs(k-3.2)+(.12 if sd < 0 else 0)
    def fn(t, t0=t0, sd=sd, l=hg.location.copy()): u = max(0, t-t0)/1.25; a = 1.62*min(1, u*u*(3-2*u) if u < 1 else 1); return l, Quaternion((0, 1, 0), sd*a), 1.
    animate(hg, fn)
# the two end walls fall away too: the big picture outward to +y, the loop wall to -y
T_PULL = S(1589)
for nm_, ob_, y_, sg in (("w0", [H["wall0"], H["wave_root"]], .28, -1), ("w1", [H["wall1"]], -L-.12, 1)):
    e = obj("ST_hinge_"+nm_, None, sc, (0, y_, 0))
    for o in ob_: l_ = o.location.copy(); r_ = o.rotation_euler.copy(); o.parent = e; o.location = l_-Vector((0, y_, 0)); o.rotation_euler = r_
    def fw(t, y_=y_, sg=sg):
        if sg < 0: u = max(0, t-T_PULL); return Vector((0, y_+1050.*u**2.1, 60.*u*u)), Quaternion((0, 1, 0), 1.5*u), 1.
        u = max(0, t-10.45)/1.35; a = 1.60*(u*u*(3-2*u) if u < 1 else 1); return Vector((0, y_, 0)), Quaternion((1, 0, 0), sg*a), 1.
    animate(e, fw)
for k, (o, gl) in enumerate(zip(H["sky"], H["glass"])):
    t0 = 10.0+.06*abs(k-3); br = k in (2, 3, 4)
    def fn(t, t0=t0, k=k): u = max(0, t-t0); return Vector((0, -BAY*k, 24*u*u)), Quaternion((1, 0, 0), .5*u*(1 if k > 3 else -1)), 1.
    def fg(t, t0=t0, k=k, br=br): u = max(0, t-(t0 if not br else 2.0)); return Vector((0, -BAY*k, 26*u*u)), Quaternion((1, 0, 0), .7*u), 1.
    animate(o, fn); animate(gl, fg)
    if br: hide(o, [(1503, 1800)]); hide(gl, [(1690, 1800)])                      # we fall through the broken roof
# ---------------------------------------------------------------- museum without end: twelve halls lie round us like the staves of a barrel, ring behind ring; you look into every one, those above hang upside down
def joined(name, items, zmax=None):
    """items (mesh, matrix) -> one mesh with materials and uv; zmax: leaves everything out that lies higher (the vaults)"""
    V, LV, LS, MI, UV, MATS, n = [], [], [], [], [], [], 0; CV = []
    for me, M in items:
        nv, nl, np_ = len(me.vertices), len(me.loops), len(me.polygons); co = np.empty(nv*3, np.float32); me.vertices.foreach_get("co", co); co = (np.c_[co.reshape(-1, 3), np.ones(nv)] @ np.array(M).T)[:, :3]; lv = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", lv); lt = np.empty(np_, np.int32); me.polygons.foreach_get("loop_total", lt); mi = np.zeros(np_, np.int32); me.polygons.foreach_get("material_index", mi); uv = np.zeros(nl*2, np.float32)
        if me.uv_layers: me.uv_layers[0].uv.foreach_get("vector", uv)
        uv = uv.reshape(-1, 2); mp = np.array([MATS.index(m) if m in MATS else (MATS.append(m) or len(MATS)-1) for m in me.materials] or [0]); mi = mp[np.minimum(mi, len(mp)-1)]
        if zmax: ls = np.r_[0, np.cumsum(lt)[:-1]]; ok = np.maximum.reduceat(co[lv, 2], ls) < zmax; k = np.repeat(ok, lt); lv, uv, lt, mi = lv[k], uv[k], lt[ok], mi[ok]
        cv_ = np.zeros(nv, np.float32); at_ = me.attributes.get("cav"); (at_.data.foreach_get("value", cv_) if at_ and len(at_.data) == nv and at_.data_type == "FLOAT" else None); CV.append(cv_); V.append(co); LV.append(lv+n); LS.append(lt); MI.append(mi); UV.append(uv); n += nv
    V, LV, LS, MI, UV = map(np.concatenate, (V, LV, LS, MI, UV)); us = np.unique(LV); re_ = np.zeros(n, np.int32); re_[us] = np.arange(len(us)); V = V[us]; LV = re_[LV]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(len(LV)); me.loops.foreach_set("vertex_index", LV); me.polygons.add(len(LS)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(LS)[:-1]].astype(np.int32)); me.polygons.foreach_set("material_index", MI.astype(np.int32)); me.attributes.new("cav", "FLOAT", "POINT").data.foreach_set("value", np.concatenate(CV)[us]); u = me.uv_layers.new(name="UVMap"); u.uv.foreach_set("vector", UV.astype(np.float32).ravel()); [me.materials.append(m) for m in MATS]; me.update(calc_edges=True); return me
FARM = {}
def far_mat(m, k):
    """copy of a material of the hall that is lit from inside (own colour, strength k) and sinks into blue haze far away"""
    if (m.name, k) in FARM: return FARM[(m.name, k)]
    q_ = m.copy(); q_.name = "ST_far_"+m.name; nt = q_.node_tree; ot = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); bs = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bs and "paint_" in m.name and bs.inputs["Base Color"].links: b = bs.inputs["Base Color"]; put(nt, node(nt, "ShaderNodeHueSaturation", {"Saturation": 1.35, "Color": node(nt, "ShaderNodeGamma", {0: b.links[0].from_socket, 1: 1.18 if k > 2 else 1.25}).outputs[0]}).outputs[0], b)
    if bs and k: b = bs.inputs["Base Color"]; put(nt, vm(nt, "MULTIPLY", b.links[0].from_socket if b.links else tuple(b.default_value)[:3], (1., .84, .62) if "paint_" not in m.name else (1., .95, .86)), bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = k
    if bs and k and not ("paint_" in m.name or "floor" in m.name): x_, y_, z_ = xyz(nt, hall_kit.opos(nt)); pool = (((z_-6.4)*(1/3.4))._m("POWER", 2)*-1).exp()*(((y_+4.5)*(2*math.pi/BAY)).cos()*.42+.58); put(nt, (pool*1.35+.16)*k, bs.inputs["Emission Strength"])      # pools of light under the picture lamps
    sr = ot.inputs[0].links[0].from_socket; dv = E(nt, node(nt, "ShaderNodeCameraData").outputs[2]); es = bs.inputs["Emission Strength"] if bs and k else None; (put(nt, (dv.step(20, 300)*2.1+.20)*(xyz(nt, out(node(nt, "ShaderNodeNewGeometry"), 0))[1]*-1+hall_water.curve_value(nt, "wake", lambda f: float(np.interp(f, (1586, 1590, 1597, 1606, 1692, 1700, 1711), (-90., 30., 330., 950., 950., 330., -90.))), 1580, 1716)).step(0, 60)*(E(nt, es.links[0].from_socket) if es.links else es.default_value), es) if es else None); em = node(nt, "ShaderNodeEmission", {0: (.040, .085, .150, 1), 1: 1.}); mx = node(nt, "ShaderNodeMixShader"); put(nt, 1-((dv-260).max(0)*(-1/420.)).exp(), mx.inputs[0]); nt.links.new(sr, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ot.inputs[0]); FARM[(m.name, k)] = q_; return q_
def lit(me, near=False):
    for i_, m_ in enumerate(list(me.materials)): n_ = m_.name; me.materials[i_] = far_mat(m_, 0 if "farlamp" in n_ else (3.0 if near else 1.05) if "paint_" in n_ else .30 if "floor" in n_ else .10 if "gold" in n_.lower() or "gilt" in n_ else .26)
    return me
def cell(sides, name):
    """one hall, open above: floor, the walls that are asked for, their sixteen paintings in golden frames under burning lamps"""
    fml = bpy.data.materials.get(P+"farlamp") or mat("farlamp")[0]; nt_ = fml.node_tree; nt_.nodes.clear(); node(nt_, "ShaderNodeOutputMaterial", {0: node(nt_, "ShaderNodeEmission", {0: (1., .66, .30, 1), 1: 16.}).outputs[0]}); D = bpy.data.meshes; fl = D.new("t"); fl.from_pydata([(-HW-.8, -L-1., 0), (HW+.8, -L-1., 0), (HW+.8, .2, 0), (-HW-.8, .2, 0)], [], [(0, 1, 2, 3)]); fl.materials.append(m_floor()); I = [(fl, Matrix())]
    for sd in sides: I += [(D[P+("bay_R" if sd > 0 else "bay_L")], Matrix.Translation((0, -BAY*k, 0))) for k in range(8)]
    for r, key, sd, k, w, h in H["pics"]:
        if sd not in sides or w < 3.: continue
        cv = next(o for o in r.children if o.name.startswith(P+"cv_")); hg = H["side"][(sd, k)]; B = Matrix.Translation(Vector((sd*HW, -BAY*k, 0))+r.location) @ r.rotation_euler.to_matrix().to_4x4(); pl = mesh("t3", [(-w*.3, h/2+.55, .5), (w*.3, h/2+.55, .5), (w*.3, h/2+.72, .4), (-w*.3, h/2+.72, .4)], [(0, 1, 2, 3)], fml); I += [(frame.mesh(w, h, 2, "t4", width=.16*min(w, h)), B), (cv.data, B), (pl, B)]
    return lit(joined(name, I, CZ+1.02))
def stave(sd, pics, name):
    """one long wall of the hall, eight big paintings on it (scaled up until they fill their bay), lamps over them.  Stays in the coordinates of the hall, the object is turned so that the wall looks at the axis"""
    fml = bpy.data.materials.get(P+"farlamp") or mat("farlamp")[0]; nt_ = fml.node_tree; nt_.nodes.clear(); node(nt_, "ShaderNodeOutputMaterial", {0: node(nt_, "ShaderNodeEmission", {0: (1., .66, .30, 1), 1: 16.}).outputs[0]}); I = [(bpy.data.meshes[P+("bay_R" if sd > 0 else "bay_L")], Matrix.Translation((0, -BAY*k, 0))) for k in range(8)]
    for k, (r, key, _, _, w, h) in enumerate(pics):
        s_ = min(7.7/w, 8.3/h); w, h = w*s_, h*s_; cv = next(o for o in r.children if o.name.startswith(P+"cv_")); B = Matrix.Translation((sd*(HW-.17), -BAY*(k+.5), 6.55)) @ Euler((math.pi/2, 0, math.radians(90 if sd < 0 else -90))).to_matrix().to_4x4()
        pl = mesh("t3", [(-w*.3, h/2+.75, .5), (w*.3, h/2+.75, .5), (w*.3, h/2+.92, .4), (-w*.3, h/2+.92, .4)], [(0, 1, 2, 3)], fml); I += [(frame.mesh(w, h, 2, "t4", width=.13*min(w, h)), B), (cv.data, B @ Matrix.Scale(s_, 4)), (pl, B)]
    return lit(joined(name, I, CZ+1.02))
def joint(name):
    """narrow strip of the floor between two walls, with a golden rail"""
    y0, y1 = -L-1., .2; gm_ = next(m_ for m_ in frame.mesh(4, 3, 2, "t7").materials if m_); fl_ = mesh("t8", [(-1.05, y0, -.1), (1.05, y0, -.1), (1.05, y1, -.1), (-1.05, y1, -.1)], [(0, 1, 2, 3)], m_floor()); G_ = Geo(); [G_.box((x_-.13, y0, -.1), (x_+.13, y1, .30), 0, .05) for x_ in (-.95, .95)]; return lit(joined(name, [(fl_, Matrix()), (G_.mesh("t9", [gm_]), Matrix())]))
def end_picture(key, name):
    """the end wall of a hall with one huge painting in the golden frame of the wave"""
    im = img(TEX+"p_%s.jpg" % key); A = im.size[0]/im.size[1]; q = WO/WH; du, dv = (1., A/q) if A < q else (q/A, 1.); a, b = WO/2, WH/2; cv = mesh("t5", [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [(0, 1, 2, 3)], m_painting(key, TEX+"p_%s.jpg" % key), uv=[(.5-du/2, .5-dv/2), (.5+du/2, .5-dv/2), (.5+du/2, .5+dv/2), (.5-du/2, .5+dv/2)]); B = Matrix.Translation(WAVE_C) @ Matrix.Rotation(math.pi/2, 4, "X")
    return lit(joined(name, [(H["wall0"].data, Matrix()), (frame.mesh(WO, WH, 1, "t6", width=1.30), B), (cv, B)], CZ+3.2))
BP_ = [q_ for q_ in H["pics"] if q_[4] >= 3. and q_[1] not in ("wanderer", "scream", "adam")]; rs_ = np.random.default_rng(6); CELL = {}
for i in range(4): o_ = rs_.permutation(len(BP_))[:8]; CELL[i] = (stave(1 if i % 2 == 0 else -1, [BP_[q_] for q_ in o_], "ST_stave%d" % i), 1 if i % 2 == 0 else -1)
JOINT = joint("ST_joint"); ENDS = [end_picture(k_, "ST_end_"+k_) for k_ in ("starry", "sunrise", "temeraire", "redfuji", "lilies2", "babel")]
GL = ["star", "red", "win", "moon"]; sw = []
for i, kd in enumerate(GL): h_ = lambda u, i=i: (((2.+5.5*u)*math.cos(12*u+i), -8-54*u, AX+(2.+5.5*u)*math.sin(12*u+i)), (.3, 1., .3)); sw.append(si.ribbon("ST_swirl%d" % i, h_, 2.6-.3*i, si.m_glow(kd), 160, 3))
# the picture the wave came out of is empty sea at night while the storm blows: a pale sheet of paper would pull the eye
for m_ in [q_.material for q_ in H["wave_canvas"].material_slots if q_.material]:
    nt_ = m_.node_tree; dk = hall_water.curve_value(nt_, "night", lambda f: 1+.9*sm(f, 1480, 1500)*(1-sm(f, 1538, 1546))-.95*sm(f, 1540, 1548)+.95*sm(f, 1698, 1716), 1470, 1740)
    for n_ in list(nt_.nodes):
        if n_.type == "BSDF_PRINCIPLED":
            for k_ in ("Base Color", "Emission Color"):
                i_ = n_.inputs[k_]; sr_ = i_.links[0].from_socket if i_.links else tuple(i_.default_value)[:3]; put(nt_, vm(nt_, "MULTIPLY", vm(nt_, "SCALE", sr_, dk), vec(nt_, dk*.4+.6, dk*.15+.85, 1.)), i_)
            print("NIGHT", m_.name, flush=True)
fx.key_vis(H["wave_canvas"], [(1470, 1585), (1709, 1801)])      # when the end wall falls away its frame is an empty window
lc = col("ST_endless"); nc = 0; NR, NS, RB = 12, 18, 41.; VIS = [(1586, 1712)]
TURN = {}
def ring_turn(iy, f, rate=None, d=None):
    """ring against ring, 1.6 degrees and more per frame until the silence at 1655, then it brakes and stands"""
    if iy < 1 and rate is None: return 0.
    r_ = rate or 1.6+.16*iy; d = d or (1 if iy % 2 else -1); return d*math.radians(r_)*sum(sm(g, 1597, 1608)*(1-sm(g, 1652, 1661)) for g in range(1597, int(f)+1))
for iy in range(-1, 12):
    ax_e = obj("ST_ring%d" % iy, None, lc, (0, 0, RB))
    if iy > 0: fx.key_path(ax_e, lambda f, iy=iy: (Vector((0, 0, RB)), Quaternion((0, 1, 0), ring_turn(iy, f)), 1.), 1596, 1662)
    for k in range(NR):                                                         # the end walls: twelve huge paintings in a ring
        if k == 0 and iy <= 0: continue
        ph = 2*math.pi*k/NR; o = obj("ST_c", ENDS[(k*5+iy*2) % len(ENDS)], lc, Vector((-RB*math.sin(ph), 73.4*iy+.05*k, -RB*math.cos(ph)))); o.parent = ax_e; o.rotation_euler = (0, ph, 0); hide(o, VIS); nc += 1
    for k in range(NS):                                                         # eighteen walls of paintings look at the axis
        kk = k if k <= NS//2 else k-NS; ph = 2*math.pi*k/NS; me_, sd = CELL[(k*3+iy) % 4]; at_ = lambda x_, z_, a_: Vector((x_*math.cos(a_)+z_*math.sin(a_), 73.4*iy+.02*k, -x_*math.sin(a_)+z_*math.cos(a_)))
        if not (iy <= 0 and abs(kk) < 2): o = obj("ST_s", me_, lc, at_(-6.35*sd, HW-RB, ph)); o.parent = ax_e; o.rotation_euler = (0, ph+sd*math.pi/2, 0); hide(o, VIS); nc += 1
        pj = ph+math.pi/NS
        if not (iy <= 0 and (kk in (-2, -1, 0, 1))): o = obj("ST_j", JOINT, lc, at_(0, -RB, pj)); o.parent = ax_e; o.rotation_euler = (0, pj, 0); hide(o, VIS); nc += 1
print("CELLS", nc, "faces", {k_: len(m_[0].polygons) for k_, m_ in CELL.items()}, [len(m_.polygons) for m_ in ENDS], "%.0fs" % (time.time()-T0), flush=True)
gm, gnt = mat("endglow"); guv = out(node(gnt, "ShaderNodeTexCoord"), 2); gx, gy, _ = xyz(gnt, guv); gr_ = ((gx-.5)*(gx-.5)+(gy-.5)*(gy-.5)).sqrt(); node(gnt, "ShaderNodeOutputMaterial", {0: node(gnt, "ShaderNodeEmission", {0: mix(gnt, gr_.step(.04, .42), (1., .86, .60), (1., .45, .13)), 1: ((gr_*-9.).exp()*7.-.05).max(0)*gr_.step(.5, .38)}).outputs[0]}); go_ = obj("ST_endglow", mesh("ST_endglow", [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [(0, 1, 2, 3)], gm, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]), lc, (0, 73.4*11+4., RB)); hide(go_, VIS); go_.visible_diffuse = go_.visible_shadow = False
DM = fx.drop_meshes(5, 5)
for q_ in DM:      # nearly round: a dented one looks like metal
    c_ = np.empty(len(q_.vertices)*3, np.float32); q_.vertices.foreach_get("co", c_); c_ = c_.reshape(-1, 3); n_ = np.linalg.norm(c_, axis=1, keepdims=True); q_.vertices.foreach_set("co", (c_*.22+c_/np.maximum(n_, 1e-6)*np.median(n_)*.78).astype(np.float32).ravel()); q_.update()
rb_ = np.random.default_rng(31); PTH = np.array([(*raw(f)[0], f) for f in np.arange(1612, 1676, .5)])
for i in range(14):      # few, large, clear: the barrel upside down in every one; we race past them
    for tr_ in range(40):
        y_ = rb_.uniform(10, 205); R_ = rb_.uniform(.35, .95)*(1. if i % 4 else 1.5); a_ = rb_.uniform(0, 2*math.pi); d_ = R_+rb_.uniform(1.3, 9.5); zc = float(np.interp(y_, PTH[:80, 1], PTH[:80, 2])); p_ = Vector((d_*math.cos(a_), y_, zc+d_*math.sin(a_)))
        if np.min(np.linalg.norm(PTH[:, :3]-np.array(p_), axis=1)) > R_*1.5+1.0: break
    o = obj("ST_big%d" % i, DM[i % 5], sc); w_ = rb_.uniform(-1.5, 1.5); axq = Vector(rb_.normal(0, 1, 3)).normalized(); fx.key_path(o, lambda f, p_=p_, w_=w_, axq=axq, R_=R_: (p_+Vector((.5*math.sin(w_*S(f)), -1.2*S(f), .4*math.cos(w_*S(f)))), Quaternion(axq, w_*S(f)), R_), 1604, 1680, 2); hide(o, [(1606, 1678)])
NP_ = []; NB_ = [next(q_ for q_ in BP_ if q_[1] == k_) for k_ in ("starry", "lilies", "cafe", "redfuji")]
for q_ in range(4):
    r_, _k, _, _, w_, h_ = NB_[q_]; s_ = 6.4/max(w_, h_); cv_ = next(o_ for o_ in r_.children if o_.name.startswith(P+"cv_")); NP_.append(lit(joined("ST_np%d" % q_, [(frame.mesh(w_*s_, h_*s_, 2, "t4", width=.13*min(w_, h_)*s_), Matrix()), (cv_.data, Matrix.Scale(s_, 4))]), True))
for j_, (y_, R0_, n_, dir_) in enumerate(((44., 10.5, 8, 1), (86., 9.8, 7, -1))):
    ce = obj("ST_near%d" % j_, None, lc); cx_, cz_ = float(np.interp(y_, PTH[:80, 1], PTH[:80, 0])), float(np.interp(y_, PTH[:80, 1], PTH[:80, 2])); f0_ = float(np.interp(y_, PTH[:80, 1], PTH[:80, 3])); print("NEAR RING", j_, "passes the lens at frame %.1f" % f0_, flush=True)
    fx.key_path(ce, lambda f, c_=Vector((cx_, y_, cz_)), d_=dir_, j_=j_: (c_, Quaternion((0, 1, 0), ring_turn(0, f, 2.3, d_)+j_), 1.), 1606, 1662)
    for k in range(n_): a_ = 2*math.pi*k/n_; o = obj("ST_npi", NP_[(k+j_) % 4], lc); o.parent = ce; o.matrix_local = Matrix.Rotation(a_, 4, "Y") @ Matrix.Translation((0, .5*(k % 2), -R0_)) @ Matrix.Rotation(math.radians(38), 4, "X") @ Matrix.Rotation(.12*math.sin(k*2.3), 4, "Z"); hide(o, [(1608, 1690)])
farl = bpy.data.collections.new("ST_farl"); farl.children.link(lc)
for i in range(4):
    l = lamp("ST_axis%d" % i, "POINT", (0, 73.4*i+(20 if i == 0 else 36), RB), (0, 0, 0), 0., (1., .80, .54), sc, size=5.); l.visible_camera = l.visible_transmission = False; l.light_linking.receiver_collection = farl
    for f, v_ in ((1588+3*i, 0.), (1594+3*i, (15000., 17000., 34000., 60000.)[i]), (1680, (15000., 17000., 34000., 60000.)[i]), (1698, 0.)): l.data.energy = v_; l.data.keyframe_insert("energy", frame=f)
# ---------------------------------------------------------------- the drop, the ring
dr = obj("ST_drop", fx.drop_meshes(1)[0], sc)
# one drop hangs in front of the lens while everything stands still (the storm upside down in it), then it falls
DK = [(1648, (.62, .95, -3.4)), (1656, (.30, .42, -1.7)), (1664, (.03, .06, -.92)), (1674, (.0, .02, -.86)), (1678, (.0, -.10, -.95)), (1684, (.02, -1.6, -1.9)), (1688, (.03, -3.6, -3.0))]
def drop_at(f):
    F = [k[0] for k in DK]; f = min(max(f, F[0]), F[-1]); k = min(len(DK)-2, max(q for q in range(len(DK)) if F[q] <= f)); u = (f-F[k])/(F[k+1]-F[k]); u = u*u*(3-2*u) if f < 1674 else u*u if k == 3 else u; l, q, _ = raw(f); p = l+q @ Vector(DK[k][1]).lerp(Vector(DK[k+1][1]), u); return Vector((p.x, p.y, max(p.z, -.3)))
fx.key_path(dr, lambda f: (drop_at(f), Quaternion((0, 0, 1), f*.01), .235*min(1, max(.001, (f-1647)/6.))), 1647, 1688); hide(dr, [(1648, 1688)])
# ---------------------------------------------------------------- light
q = H["lights"]; c = col(P+"lights")
glow = lamp("ST_glow", "AREA", (0, -.4, 7.4), (0, -20, 8.5), 9000, (1., .80, .52), sc, size=12., size_y=8., spread=140); glow.visible_camera = glow.visible_glossy = glow.visible_transmission = False
back = lamp("ST_back", "AREA", (0, -66., 12.), (0, -20, 9.), 5200, (.50, .70, 1.), sc, size=14., size_y=10., spread=140); back.visible_camera = back.visible_glossy = back.visible_transmission = False
for l in (glow, back):
    for f, v_ in ((1690, 1.), (1734, 0.)): e_ = 9000 if l is glow else 5200; l.data.energy = e_*v_; l.data.keyframe_insert("energy", frame=f)
# a big soft warm lamp that travels with the lens, for the village and the lilies that come close; the water does not see it
fo = lamp("ST_follow", "AREA", (0, 0, 0), (0, 0, -1), 0., (1., .80, .56), sc, size=3.2, size_y=2.2, spread=140); fo.visible_camera = fo.visible_glossy = fo.visible_transmission = False; nw2 = bpy.data.collections.new("ST_notwater2"); nw2.children.link(wc); nw2.collection_children[0].light_linking.link_state = "EXCLUDE"; fo.light_linking.receiver_collection = nw2
def follow(f): l_, q_, _ = raw(f); p_ = l_+q_ @ Vector((-3.6, 3.4, .6)); return p_, (l_+q_ @ Vector((.6, -.6, -7.))-p_).to_track_quat("-Z", "Y"), 1.
fx.key_path(fo, follow, 1520, 1606)
for f, v_ in ((1522, 0.), (1531, 420.), (1556, 420.), (1568, 160.), (1592, 160.), (1604, 0.)): fo.data.energy = v_; fo.data.keyframe_insert("energy", frame=f)
for nm_, lo_, ai_, e_, cl_, z_ in (("key", (-6.5, -41., 16.5), (0., -13., 10.), 46000., (1., .84, .64), .5), ("rim", (4.5, -1.6, 18.3), (-.5, -16., 11.), 24000., (.72, .88, 1.), 1.5), ("rim2", (-7.5, -2.5, 17.), (1., -16., 11.), 14000., (1., .80, .52), 1.2)):
    l = lamp("ST_hw"+nm_, "SPOT", lo_, ai_, 0., cl_, sc, size=z_, spot=75, blend=.8); l.light_linking.receiver_collection = wc; l.visible_camera = False
    for f, v_ in ((1476, 0.), (1496, 1.), (1540, 1.), (1552, 0.)): l.data.energy = e_*v_; l.data.keyframe_insert("energy", frame=f)
for nm_, lo_, ai_, e_, cl_, sx_, sy_, K_ in (("behind", (0., -1.0, 9.8), (0., -22., 9.), 6500., (.62, .95, 1.), 17., 12., ((1476, 0.), (1498, 1.), (1536, 1.4), (1544, 1.6), (1554, 0.))), ("sea", (0., -31., .22), (0., -31., 9.), 9000., (.50, .94, 1.), 17., 52., ((1480, 0.), (1494, 1.), (1508, 1.), (1520, .30), (1590, .30), (1602, 0.)))):      # light behind the giant; the sea glows from below as we fall towards it
    l = lamp("ST_"+nm_, "AREA", lo_, ai_, 0., cl_, sc, size=sx_, size_y=sy_, spread=150); l.light_linking.receiver_collection = body; l.light_linking.blocker_collection = bpy.data.collections.new("ST_nob_"+nm_); l.visible_camera = l.visible_glossy = l.visible_transmission = False
    for f, v_ in K_: l.data.energy = e_*v_; l.data.keyframe_insert("energy", frame=f)
# 1568-1604 the red sky behind the lilies: their petals glow like sails
rs = lamp("ST_redsky", "AREA", (0, 0, 0), (0, 0, -1), 0., (1., .22, .06), sc, size=16., size_y=11., spread=160); rs.visible_camera = rs.visible_glossy = rs.visible_transmission = False; rs.light_linking.receiver_collection = nw2
def behind(f): l_, q_, _ = raw(f); p_ = l_+q_ @ Vector((2.5, 2.5, -19.)); return p_, (l_-p_).to_track_quat("-Z", "Y"), 1.
fx.key_path(rs, behind, 1564, 1608)
for f, v_ in ((1564, 0.), (1577, 5200.), (1583, 5200.), (1590, 0.)): rs.data.energy = v_; rs.data.keyframe_insert("energy", frame=f)
# 1704-1736: the lamps of frame 1 on the flood and the wave that run back into their picture
for nm_, kd_, lo_, ai_, e_, cl_, kw_, sh_ in (("key", "SPOT", (3.5, -31, 17.2), (-1., -7, 7.5), 20000., (1., .83, .62), dict(size=.35, spot=52, blend=.8), True), ("rim", "AREA", (6.5, -1.6, 17.6), (-1, -9, 11), 9000., (.62, .80, 1.), dict(size=3., size_y=1.2, spread=120), True), ("glow", "AREA", (.6, -.30, 7.6), (.6, -10, 8.2), 2100., (1., .86, .66), dict(size=12.4, size_y=7.6, spread=150), True), ("thru", "AREA", (0., -.6, 7.), (0, -14, 7.5), 1000., (.45, .92, 1.), dict(size=13., size_y=8.5, spread=150), False)):
    l = lamp("ST_back"+nm_, kd_, lo_, ai_, 0., cl_, sc, **kw_); l.light_linking.receiver_collection = wc; l.visible_camera = l.visible_transmission = False; l.visible_glossy = nm_ in ("key", "rim")
    if not sh_: l.light_linking.receiver_collection = body; l.light_linking.blocker_collection = bpy.data.collections.new("ST_nob")
    for f, v_ in ((1686, 0.), (1696, 1.6), (1722, 1.7), (1731, 1.), (1736, 0.)): l.data.energy = e_*v_; l.data.keyframe_insert("energy", frame=f)
for i, (cl, e, R, th, y) in enumerate((((1., .80, .50), 1250, 4.5, .4, -14), ((.45, .72, 1.), 1700, 5., 2.6, -28), ((1., .78, .48), 900, 4.5, 4.4, -44))):
    l = lamp("ST_l%d" % i, "POINT", (0, y, AX), (0, y, 0), e, cl, sc, size=.6); l.visible_camera = False
    fx.key_path(l, lambda f, R=R, th=th, y=y: (Vector((R*math.cos(th+1.1*S(f)), y, AX+R*math.sin(th+1.1*S(f)))), Quaternion(), 1.), FR[0], FR[-1], 2)
    for f, v_ in ((1470, 1.), (1690, 1.), (1724, 0.), (1800, 0.)): l.data.energy = e*v_; l.data.keyframe_insert("energy", frame=f)
# moon and roof light through the walls of water: only the water sees it, nothing blocks it, so the barrel glows from behind like glass
none = bpy.data.collections.new("ST_nothing")
for i, (loc, aim, e, cl, sx_, sy_) in enumerate((((0, -28, 25.), (0, -28, 8), 2000, (.50, .82, 1.), 12, 46), ((-15.5, -28, 9.), (0, -28, 9), 7000, (.35, .85, 1.), 12, 46), ((15.5, -28, 9.), (0, -28, 9), 7000, (.55, .90, .95), 12, 46))):
    l = lamp("ST_thru%d" % i, "AREA", loc, aim, e, cl, sc, size=sx_, size_y=sy_, spread=130); l.light_linking.receiver_collection = body; l.light_linking.blocker_collection = none; l.visible_camera = l.visible_glossy = False; l.visible_transmission = i == 0      # the one above the glass is seen through the water: ribs of the roof against light
    for f, v_ in ((1470, 1.), (1640, 1.), (1652, .25 if i == 0 else 1.), (1690, .25 if i == 0 else 1.), (1722, .15), (1740, 0.)): l.data.energy = e*v_; l.data.keyframe_insert("energy", frame=f)
# the roof lamp hangs in the middle of the water under the glass: water does not see it
nw = bpy.data.collections.new("ST_notwater"); nw.children.link(wc); nw.collection_children[0].light_linking.link_state = "EXCLUDE"; H["lights"]["sky"].light_linking.receiver_collection = nw
# when the hall lies open: light for the water that hangs in the air, and for the halls behind the halls
l = lamp("ST_open", "AREA", (4, -30, 40.), (0, -26, 4), 0, (.62, .86, 1.), sc, size=46, size_y=60, spread=150); l.light_linking.receiver_collection = wc; l.visible_camera = l.visible_glossy = l.visible_transmission = False
for f, v_ in ((1588, 0.), (1608, 16000.), (1690, 16000.), (1714, 0.)): l.data.energy = v_; l.data.keyframe_insert("energy", frame=f)
farlit = bpy.data.collections.new("ST_farlit"); farlit.children.link(lc); farlit.children.link(wsf)
for i, (d_, e, cl) in enumerate((((.35, .45, -.8), 6., (1., .82, .58)), ((-.75, .35, .70), 5., (1., .80, .54)), ((.85, .3, .55), 4., (1., .84, .62)))): l = lamp("ST_far%d" % i, "SUN", (0, 0, 60), Vector((0, 0, 60))+Vector(d_), e, cl, sc, size=.02); l.light_linking.receiver_collection = farlit; l.light_linking.blocker_collection = none; l.data.energy = 0.; l.data.keyframe_insert("energy", frame=1590); l.data.energy = e; l.data.keyframe_insert("energy", frame=1604); l.data.keyframe_insert("energy", frame=1690); l.data.energy = 0.; l.data.keyframe_insert("energy", frame=1714)
day = lamp("ST_day", "SUN", (0, 0, 60), Vector((0, 0, 60))+Vector((.45, .5, -.8)), 0., (1., .86, .66), sc, size=.01)
for f, v_ in ((1592, 0.), (1612, 11.), (1690, 11.), (1716, 0.)): day.data.energy = v_; day.data.keyframe_insert("energy", frame=f)
def cam_pose(f):
    if f <= 1766: return raw(f)
    a = (*gate.approach(f, X, LOOP_C, LOOP_W, (0, -1, 0), (0, 0, 1)), 24.); return a if f >= 1776 else gate.mix(raw(f), a, (f-1766)/10.)
gate.bake_camera(cam, cam_pose, 1470, 1801)
root, win, rim = gate.add_gate(1801, LOOP_C, LOOP_W, normal=(0, 1, 0), up=(0, 0, 1), open=1700, flat=(1771, 1792), paint=(1768, 1789), cam=cam)
look.apply(s, "storm"); f = OUTF
s.frame_set(1560); print("STORM built %.0fs" % (time.time()-T0), flush=True)
if f != "nosave": bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("SAVED", f, "%.0fs" % (time.time()-T0), flush=True)
