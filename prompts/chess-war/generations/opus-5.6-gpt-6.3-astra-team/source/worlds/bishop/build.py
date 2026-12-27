r"""BISHOP world (4), frames 931-1200, plates 901-930. Builds worlds\bishop\bishop.blend (or --out file). Run through the queue."""
import bpy, os, sys, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PUB = os.path.basename(__file__) == "build.py"; sys.path[:0] = [os.path.join(HERE, "pub") if PUB else HERE, os.path.join(ROOT, "shared"), os.path.join(ROOT, "shared", "pieces")]
import ramgate; ramgate.enter(heavy=False)
from mathutils import Matrix, Vector, Euler, Quaternion
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
import army, gate, look, bishop as PB, rook as PR
from gate import E, put, node, out, vec, vm, keyed, xyz
from bp_geo import *; from bp_time import *; import bp_mat as B
rnd = random.Random(7); COL = sc.collection
def coll(n, hide=False):
    c = bpy.data.collections.new(n); COL.children.link(c); c.hide_render = c.hide_viewport = hide; return c
C_LIB, C_TREE, C_FX = coll("BP_lib"), coll("BP_trees"), coll("BP_fx")
def key(idb, path, keys, interp="BEZIER", idx=-1):
    for f, v in keys: setattr(idb, path, v) if idx < 0 else getattr(idb, path).__setitem__(idx, v); idb.keyframe_insert(path, frame=f, index=idx)
    gate.set_interp(idb, interp, path)
def show(o, a, b=None):
    """visible only in frames a..b"""
    for f, h in ((a-1, True), (a, False))+(((b, False), (b+1, True)) if b else ()): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def empty(n, parent=None): o = bpy.data.objects.new(n, None); COL.objects.link(o); o.parent = parent; return o
def mk(name, data, mats, attrs=None, smooth=True, sharp=34.):
    V, T, M, UV = data[:4]; me = army.mesh(name, V, [T], mats, M, smooth, sharp); n = len(V)
    def put_attr(k, v, ty): me.attributes.new(k, ty, "POINT").data.foreach_set("vector" if ty == "FLOAT_VECTOR" else "value", np.asarray(v, np.float32).ravel())
    put_attr("uvw", UV, "FLOAT_VECTOR"); put_attr("cd", data[4] if len(data) > 4 else np.full(n, 99.), "FLOAT"); put_attr("cr", data[5] if len(data) > 5 else np.full(n, -1.), "FLOAT")
    for k, v in (attrs or {}).items(): put_attr(k, v, "FLOAT_VECTOR" if np.ndim(v) == 2 else "FLOAT")
    return me
def obj(name, me, parent=None, loc=(0, 0, 0), col=None): o = bpy.data.objects.new(name, me); (col or C_TREE).objects.link(o); o.parent = parent; o.location = loc; return o

# ------------------------------------------------------------------ rig
lower, upper_e, broot = empty("BP_lower"), empty("BP_upper"), empty("BP_bishop_root"); blade = empty("BP_blade", broot); blade.location = (0, 0, Z0); blade.rotation_euler = (0, -radians(PHI), 0); B.BLADE = blade
broot.rotation_mode = "XYZ"
for f in range(898, X_OUT+3):
    y, yaw = bishop_pose(f); s = sink(f); broot.location = (0, y, -s); broot.rotation_euler = (0, 0, radians(yaw)); broot.keyframe_insert("location", frame=f); broot.keyframe_insert("rotation_euler", frame=f)
    us, uh = upper(f); d = -U*us+NRM*uh; upper_e.location = (d[0], 0, d[2]-s); upper_e.keyframe_insert("location", frame=f); lower.location = (0, 0, -s); lower.keyframe_insert("location", frame=f)
for o in (broot, upper_e, lower): gate.set_interp(o, "LINEAR")

# ------------------------------------------------------------------ trees
M = dict(shaft=B.shaft_mat(), lead=B.lead_mat(), gold=B.gold_mat(), core=B.core_mat(), cap=B.cap_mat(), leaf=B.leaf_mat(True), leafc=B.leaf_mat(False)); TM = [M["shaft"], M["lead"], M["gold"], M["core"], M["cap"]]
LF = {k: leaf(k) for k in LEAVES if k < 10}; ROWS = range(-8, 9)
for k, (V, T, Mt, UV) in LF.items(): obj("BP_leaf_%d" % k, mk("BP_leaf_%d" % k, (V, T, Mt, UV), [M["leaf"], M["lead"]]), col=C_LIB)
def leaf_col(pal, kind, i): q = B.PAL[pal]; return np.array(q[(0, 1, 2+i % 2, 4)[kind]], float)
KIND = []                                                     # (name, x, y list with palette, mesh data, leaf frames, sliced)
for ci in (-3, -2, -1, 1, 2, 3): KIND.append(("t%d" % ci, ci*2*H, [(ri*2*H+H, B.tree_pal(ci, ri)) for ri in ROWS], tree(-1 if ci == 1 else 1 if ci == -1 else 0) if ci in (-1, 1) else tree(0), leaf_frames(), ci in (-1, 1, 2)))
for sx in (-1, 1): KIND.append(("b%d" % sx, sx*H, [(m*H, (m//2+sx) % 3) for m in range(-14, 15, 2) if m >= -4 and abs(m) >= 4], birch(), birch_frames(), True))
PT = {"lo": [], "hi": [], "x": []}; nf = 0
for name, x, rows, data, FR, sliced in KIND:
    p = P0-np.array([x, 0, 0]); cls = []; par = (lower, upper_e)
    if sliced: parts = [mk("BP_%s_%s" % (name, n), q, TM) if q else None for n, q in zip(("lo", "hi"), slice_mesh(*data, p, NRM, 4, 4))]
    else: parts = [mk("BP_"+name, data, TM), None]
    nf += sum(len(q.polygons) for q in parts if q)
    for kind, R, pos in FR: d = (LF[kind][0]@R.T+pos-p)@NRM; cls.append("lo" if not sliced or d.max() < 0 else "hi" if d.min() > 0 else "x")
    for y, pal in rows:
        for li, (kind, R, pos) in enumerate(FR): r = rnd.random(); PT[cls[li]].append((pos+(x, y, 0), Matrix(R).to_euler("XYZ"), kind, leaf_col(pal, kind, li), r, F_BLOOM-6+.30*math.hypot(x, y+128)+5*r+kind*2.5))
        for q, pa in zip(parts, par):
            if q: o = obj("BP_tree", q, pa, (x, y, 0)); o["bp_col"] = [float(v) for v in B.PAL[pal][5]]
    for pal in range(3) if sliced else ():
        G2 = {"lo": [], "hi": []}
        for li, (kind, R, pos) in enumerate(FR):
            if cls[li] != "x": continue
            V, T, Mt, UV = LF[kind]
            for n, q in zip(("lo", "hi"), slice_mesh(V@R.T+pos, T, Mt, UV, p, NRM, 1, 1)):
                if q: G2[n].append((*q, np.tile(leaf_col(pal, kind, li), (len(q[0]), 1)), np.full(len(q[0]), rnd.random())))
        for n, L in G2.items():
            if not L: continue
            of = np.cumsum([0]+[len(q[0]) for q in L]); D6 = [np.concatenate([q[i]+of[j] if i == 1 else q[i] for j, q in enumerate(L)]) for i in range(8)]; me = mk("BP_cutleaf_%s_%d_%s" % (name, pal, n), D6[:6], [M["leafc"], M["lead"]], {"col": D6[6], "rid": D6[7]})
            for y, pl in rows:
                if pl == pal: o = obj("BP_cutleaf", me, lower if n == "lo" else upper_e, (x, y, 0)); show(o, F_CUT)
far_me = mk("BP_tfar", tree(0, 1), TM); FRF = leaf_frames()
for ci in (-6, -5, -4, 4, 5, 6):
    for ri in ROWS:
        x, y = ci*2*H, ri*2*H+H; pal = B.tree_pal(ci, ri); o = obj("BP_tree", far_me, lower, (x, y, 0)); o["bp_col"] = [float(v) for v in B.PAL[pal][5]]
        for li, (kind, R, pos) in enumerate(FRF): r = rnd.random(); PT["lo"].append((pos+(x, y, 0), Matrix(R).to_euler("XYZ"), kind, leaf_col(pal, kind, li), r, F_BLOOM-6+.30*math.hypot(x, y+128)+5*r+kind*2.5))
def points(name, L):
    me = bpy.data.meshes.new(name); me.vertices.add(len(L)); me.vertices.foreach_set("co", np.array([q[0] for q in L], np.float32).ravel())
    for k, ty, i in (("rot", "FLOAT_VECTOR", 1), ("kind", "INT", 2), ("col", "FLOAT_VECTOR", 3), ("rid", "FLOAT", 4), ("delay", "FLOAT", 5)): me.attributes.new(k, ty, "POINT").data.foreach_set("vector" if ty == "FLOAT_VECTOR" else "value", np.array([tuple(q[i]) if ty == "FLOAT_VECTOR" else q[i] for q in L], np.int32 if ty == "INT" else np.float32).ravel())
    me.update(); return me
def gn(name):
    g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.is_modifier = True
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    return g, g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
def ga(g, n, t="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": n}, data_type=t))
def frame(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")
def leaf_tree():
    g, gi, go = gn("BP_bloom"); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": C_LIB, "Separate Children": True, "Reset Children": True}); t = (frame(g)-ga(g, "delay"))/20
    op = t.step(0, 1); wob = (t*9).sin()*(t*-2.2).exp()*t.gt(0)*.16*op; op2 = op+wob; fd = 1-((frame(g)-(F_HIT+15))/5).clamp()*.94                      # the falling forest dissolves 1157-1161
    io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, gi.outputs[0]), "Instance": E(g, ci.outputs[0]), "Pick Instance": True, "Instance Index": ga(g, "kind", "INT"), "Rotation": ga(g, "rot", "FLOAT_VECTOR"), "Scale": vec(g, (op*.88+.12)*fd, (op*.70+.30)*fd, (op*.8+.2)*fd)})
    ro = node(g, "GeometryNodeRotateInstances", {"Instances": E(g, io.outputs[0]), "Rotation": vec(g, (op2-1)*1.35, 0, 0), "Local Space": True}); g.links.new(ro.outputs[0], go.inputs[0]); return g
BL = leaf_tree()
for n, par in (("lo", lower), ("hi", upper_e), ("x", None)):
    o = obj("BP_leaves_"+n, points("BP_leaves_"+n, PT[n]), par); o.modifiers.new("bloom", "NODES").node_group = BL
    if n == "x": show(o, 800, F_CUT-1)
print("LEAVES", {k: len(v) for k, v in PT.items()}, "tree faces", nf)

# the rose: one huge flower of glass right under the gate, its heart opens like an iris and we drop through it
PZ = gate.path(CAM); rl, rq, _ = PZ(F_ROSE); rose = empty("BP_rose"); rose.location = rl; rose.rotation_mode = "QUATERNION"; rose.rotation_quaternion = rq       # local +Z looks at us
RM = {k: mk("BP_petal_%d" % k, leaf(k, 10, 22), [M["leaf"], M["lead"]]) for k in (10, 11, 12, 13)}
def petal(kind, n, i, off, r, out_, z, col, t0, dur, ang, tw):
    a = (i+off)*2*pi/n; e = Vector((cos(a), sin(a), 0)); y = e if out_ else -e; zz = Vector((0, 0, 1)); x = y.cross(zz); R0 = Matrix((x, y, zz)).transposed(); o = obj("BP_petal", RM[kind], rose, tuple(e*r+zz*z)); o["col"] = [float(c) for c in col]; o["rid"] = rnd.random(); o.rotation_mode = "QUATERNION"
    for f in range(896, F_ROSE+14):
        u = (f-t0)/dur; k = float(ss(u, 0, 1)); k += .07*math.sin(min(max(u-1, 0), 2)*8)*math.exp(-max(u-1, 0)*3)*(u > 1); o.rotation_quaternion = (Matrix.Rotation(tw*k, 3, "Z")@R0@Matrix.Rotation(ang*k, 3, "X")).to_quaternion(); o.keyframe_insert("rotation_quaternion", frame=f)
    gate.set_interp(o, "LINEAR"); show(o, 800, F_ROSE+12)
for i in range(12): petal(10, 12, i, 0, 9.6, False, .25+.05*(i % 2), B.PAL[2][1] if i % 2 else (1., .16, .01), 900.5+i*.70, 15, radians(112), .30)
for i in range(12): petal(11, 12, i, .5, 9.7, True, 0, B.PAL[1][1] if i % 2 else (.10, .06, .95), 915+i*.3, 15, radians(38), 0)
for i in range(12): petal(13, 12, i, 0, 13.4, True, .5, (1., .50, .03), 913+i*.3, 15, radians(46), 0)
for i in range(24): petal(12, 24, i, .5, 18.6, True, -.5, B.PAL[0][1] if i % 2 else (.0, .42, .36), 917+(i % 12)*.3, 15, radians(30), 0)
for r_, w_ in ((9.7, .30), (18.9, .20)): V, F = ring(0, r_, w_, 128, 12); o = obj("BP_rosering", army.mesh("BP_rosering", V, [F], [M["gold"]]), rose); o.data.attributes.new("cd", "FLOAT", "POINT").data.foreach_set("value", np.full(len(V), 99., np.float32)); show(o, 800, F_ROSE+12)

# the slam shakes glass leaves out of the crowns: they rain through the nave in slow motion
FL = []
for i in range(420): x, y, z = rnd.uniform(-30, 30), rnd.uniform(-52, 60), rnd.uniform(14, 78); pal, kd = rnd.randrange(3), rnd.choice((1, 2, 3, 3)); FL.append(((x, y, z), (rnd.uniform(0, 6.3), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)), kd, leaf_col(pal, kd, i), rnd.random(), F_THUD-1+rnd.uniform(0, 4)))
N_RAIN = len(FL); ra_ = random.Random(33)
for i in range(130): kd = ra_.choice((1, 2, 3, 3, 3)); FL.append(((ra_.uniform(-6, 62), ra_.uniform(2, 95), ra_.uniform(9, 36)), (ra_.uniform(0, 6.3), ra_.uniform(0, 6.3), ra_.uniform(0, 6.3)), kd, leaf_col(ra_.randrange(3), kd, i), ra_.random()*.6, F_CUT+1+ra_.uniform(0, 16)))
# (their light: attribute boost)
def rain_tree():
    g, gi, go = gn("BP_rain"); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": C_LIB, "Separate Children": True, "Reset Children": True}); T = (frame(g)-ga(g, "delay")).max(0); r = ga(g, "rid"); rot = ga(g, "rot", "FLOAT_VECTOR"); x, y, z = xyz(g, out(node(g, "GeometryNodeInputPosition")))
    zz = z-(T*.30+T*T*.0065)*(.75+r*.5); sw = vec(g, (T*.11+r*30).sin()*1.2, (T*.09+r*50).cos()*1.2, 0); sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Position": vm(g, "ADD", vec(g, x, y, zz), sw)})
    io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Selection": zz.gt(.4), "Instance": E(g, ci.outputs[0]), "Pick Instance": True, "Instance Index": ga(g, "kind", "INT"), "Rotation": vm(g, "ADD", rot, vm(g, "SCALE", vm(g, "SUBTRACT", rot, (3.1, 3.1, 3.1)), T*.022)), "Scale": (.30+r*.35)*T.step(0, 1.5)}); g.links.new(io.outputs[0], go.inputs[0]); return g
o = obj("BP_rain", points("BP_rain", FL), col=C_FX); o.data.attributes.new("boost", "FLOAT", "POINT").data.foreach_set("value", np.where(np.arange(len(FL)) < N_RAIN, .16, .62).astype(np.float32)); o.modifiers.new("rain", "NODES").node_group = rain_tree(); show(o, F_CUT, F_HIT+30)

NL = []; rq_ = random.Random(5); PC = gate.path(CAM)
for i in range(46):
    f0 = rq_.uniform(1070, 1112); l, q, _ = PC(f0); big_ = i < 18; dd = rq_.uniform(6.5, 13) if big_ else rq_.uniform(3.2, 9); p = Vector(l)+q@Vector((rq_.choice((-1, 1))*dd*rq_.uniform(.22, .56), rq_.uniform(-.55, .75)*dd, -dd)); v = q@Vector((rq_.uniform(-.05, .05), 0, 0))+Vector((0, 0, -rq_.uniform(.10, .22)))
    pal, kd = rq_.randrange(3), rq_.choice((1, 2, 3)); NL.append((tuple(p-v*20), tuple(v), kd, leaf_col(pal, kd, i), rq_.random(), rq_.uniform(.16, .30) if big_ else rq_.uniform(.045, .10)))
def near_tree():
    g, gi, go = gn("BP_near"); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": C_LIB, "Separate Children": True, "Reset Children": True}); T = frame(g)-1070; r = ga(g, "rid"); sw = vec(g, (T*.10+r*30).sin()*.5, (T*.08+r*50).cos()*.4, 0); sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Offset": vm(g, "ADD", vm(g, "SCALE", ga(g, "rot", "FLOAT_VECTOR"), T), sw)})
    io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Instance": E(g, ci.outputs[0]), "Pick Instance": True, "Instance Index": ga(g, "kind", "INT"), "Rotation": vec(g, r*50+T*(.03+r*.05), r*30+T*.04, r*90+T*.03), "Scale": ga(g, "delay")}); g.links.new(io.outputs[0], go.inputs[0]); return g
def boost(o, v): o.data.attributes.new("boost", "FLOAT", "POINT").data.foreach_set("value", np.full(len(o.data.vertices), v, np.float32)); return o
o = boost(obj("BP_nearleaves", points("BP_nearleaves", NL), col=C_FX), .42); o.modifiers.new("near", "NODES").node_group = near_tree(); show(o, F_ROOK2+2, 1118)

# ------------------------------------------------------------------ floor and birds
FM = B.floor_mat(); fl = obj("BP_floor", army.mesh("BP_floor", [(-500, -500, 0), (500, -500, 0), (500, 500, 0), (-500, 500, 0)], [[(0, 1, 2, 3)]], [FM], smooth=False)); show(fl, 800, F_HIT-1)
def wing():
    """half of a square pane, folded along its diagonal (the Y axis). uvw = (rim distance, side, lead)"""
    q = GATE_SIZE*math.sqrt(.5)-.045; a = .19; g = G(); P = lambda i, z: [(0, -q+i*2.4, z), (q-i*1.414, 0, z), (0, q-i*2.4, z)]
    V = np.array(P(0, -.035)+P(.035, 0)+P(a, 0)+P(a+.03, -.03)+P(0, -.13)); r = lambda x, y: [(x+i, x+(i+1) % 3, y+(i+1) % 3, y+i) for i in range(3)]
    ld = np.repeat([1., 1, 1, 0, 1], 3); uv = np.stack([0*ld, 0*ld, ld], 1); g.add(V, r(0, 3)+r(3, 6)+r(6, 9)+r(12, 0), 0, uv); g.add(V, [(9, 10, 11), (12, 14, 13)], 0, np.stack([0*ld, np.ones(15), 0*ld], 1)); return g.out()
BM = B.bird_mat(); WV, WT, WM, WU = wing(); wA = obj("BP_wing_0", mk("BP_wing_0", (WV, WT, WM, WU), [BM], sharp=20.), col=C_FX); wB = obj("BP_wing_1", mk("BP_wing_1", (WV*[-1, 1, 1], WT[:, ::-1], WM, WU*[1, .3, 1]), [BM], sharp=20.), col=C_FX)
for o in (wA, wB): o.hide_render = o.hide_viewport = True
N3 = 36; ii, jj = np.meshgrid(np.arange(-N3, N3+1), np.arange(-N3, N3+1), indexing="ij"); ii, jj = ii.ravel(), jj.ravel(); q = S/3/math.sqrt(2); RX, RY = (ii-jj)*q, (ii+jj)*q; sqa, sqb = np.round(ii/3-1e-9), np.round(jj/3-1e-9); wb = ((sqa+sqb) % 2 == 0).astype(float)
hx, hy = -20., 0.; dist = np.hypot(RX-hx, RY-hy); g0 = np.random.default_rng(5); r1 = g0.random(len(RX)); gc = gate_center(); keep = (np.hypot(RX, RY) < 185) & ~((ii == -7) & (jj == -7))
CX, CY = 0., -31.; dx, dy = RX-CX, RY-CY; d0 = np.hypot(dx, dy); a0 = np.arctan2(dy, dx); uu = np.clip(d0/200, 0, 1); TR = 14.+uu**.85*92; arm = lambda r: np.log(np.maximum(r, 1)/14.)*1.9; k3 = 2*pi/3; da = np.mod(a0-arm(TR)+k3/2, k3)-k3/2; TA = a0-da+g0.normal(0, .15, len(RX)); TR = TR*(1+g0.normal(0, .06, len(RX)))      # three clear arms; everybody flies to the nearest one
SC = np.ones(len(RX)); near = np.nonzero((d0 > 9) & (d0 < 60) & keep)[0]; big = g0.choice(near, 30, replace=False); SC[big] = g0.uniform(2.2, 4.2, 30); TR[big] = np.maximum(TR[big], 17+SC[big]*3.2); r1[big] = .5+.5*r1[big]
BC = np.array([B.PAL[p][k] for p in range(3) for k in (1, 2, 3)]+[(1., .45, .03), (.02, .30, .95), (.02, .62, .60)]); AI = np.mod(np.round((a0-arm(TR))/k3), 3).astype(int); FAM = np.array([[6, 6, 7, 8, 9], [0, 0, 1, 11, 2], [3, 3, 4, 5, 10]]); pick = FAM[AI, g0.integers(0, 5, len(RX))]; bme = bpy.data.meshes.new("BP_birds"); n = int(keep.sum()); bme.vertices.add(n); RP = np.stack([RX, RY, 0*RX], 1)[keep]; bme.vertices.foreach_set("co", RP.astype(np.float32).ravel())
for k, v in (("rest", RP), ("bcol", (BC[pick]*np.where(wb > 0, 1.15, .40)[:, None])[keep]), ("wb", wb[keep]), ("rid", r1[keep]), ("ta", TA[keep]), ("tr", TR[keep]), ("a0", a0[keep]), ("d0", d0[keep]), ("scl", SC[keep]), ("delay", (F_HIT+dist/5.2+r1*4)[keep])): ty = "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT"; bme.attributes.new(k, ty, "POINT").data.foreach_set("vector" if v.ndim == 2 else "value", v.astype(np.float32).ravel())
def bird_tree():
    g, gi, go = gn("BP_flock"); f = frame(g); t0 = f-ga(g, "delay"); rid = ga(g, "rid"); rest = ga(g, "rest", "FLOAT_VECTOR"); rx, ry, rz = xyz(g, rest)
    ta, tr, a_, d_ = ga(g, "ta"), ga(g, "tr"), ga(g, "a0"), ga(g, "d0"); scl = ga(g, "scl"); hd_ = ((rx+20)*(rx+20)+ry*ry).sqrt().step(48, 4)
    def P(t):
        T = t.max(0); k = T.step(1, 19); r2 = d_+(tr-d_)*k; a = a_+(ta-a_)*k+T*T*.00055+T.step(0, 36)*.5
        n3 = out(node(g, "ShaderNodeTexNoise", {"Vector": vm(g, "ADD", vm(g, "SCALE", rest, .035), vec(g, rid*1.5, T*.022, 0)), "Scale": 1., "Detail": 1.}), 1); off = vm(g, "SCALE", vm(g, "SUBTRACT", n3, (.5, .5, .5)), T.min(26)*.32)
        up = T*T*(.019+rid*.020)*(1.25-(tr/92.).min(1.)*.75)*(1+(scl-1)*.15)+T.step(0, 3)*.35+hd_*T.min(26)*(.35+rid*.65)
        fall = rid.step(.451, .45); up = up*(1-fall)-fall*(T*T*(.020+rid*.12)-T.step(0, 4)*1.2); r3 = r2*(1-fall)+(d_*(1+T*.004))*fall; a = a*(1-fall)+(a_+T*T*.0004)*fall
        return vm(g, "ADD", vec(g, a.cos()*r3+CX, a.sin()*r3+CY, up), off)
    p0, p1 = P(t0), P(t0+1.); hd = vm(g, "ADD", vm(g, "MULTIPLY", vm(g, "SUBTRACT", p1, p0), (1., 1., .40)), (0, .02, 0)); a1 = node(g, "FunctionNodeAlignRotationToVector", {"Vector": hd}, axis="Y"); a2 = node(g, "FunctionNodeAlignRotationToVector", {"Rotation": E(g, a1.outputs[0]), "Vector": vec(g, (t0*.13+rid*9).sin()*.5, 0, 1)}, axis="Z", pivot_axis="Y")
    T = t0.max(0); mx = g.nodes.new("ShaderNodeMix"); mx.data_type = "ROTATION"; put(g, T.step(1, 13), mx.inputs[0]); rs = [s for s in mx.inputs if s.type == "ROTATION"]; g.links.new(a2.outputs[0], rs[1]); ro = [s for s in mx.outputs if s.type == "ROTATION"][0]
    sk = node(g, "GeometryNodeStoreNamedAttribute", {"Geometry": E(g, gi.outputs[0]), "Name": "k", "Value": T.step(.3, 4.5)}, data_type="FLOAT", domain="POINT"); sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, sk.outputs[0]), "Position": p0}); j = node(g, "GeometryNodeJoinGeometry")
    fl_ = ((T*(.42+rid*.22)+rid*20).sin()*.80+.22)*T.step(0, 9)+T.step(0, 5)*(1-T.step(5, 12))*.5
    for ob, sg in ((wA, -1.), (wB, 1.)):
        oi = node(g, "GeometryNodeObjectInfo", {"Object": ob, "As Instance": True}); io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Instance": out(oi, "Geometry"), "Rotation": E(g, ro), "Scale": 1+(scl-1)*T.step(2, 20)}); r = node(g, "GeometryNodeRotateInstances", {"Instances": E(g, io.outputs[0]), "Rotation": vec(g, 0, fl_*sg, 0), "Local Space": True}); g.links.new(r.outputs[0], j.inputs[0])
    g.links.new(j.outputs[0], go.inputs[0]); return g
birds = obj("BP_birds", bme, col=C_FX); birds.modifiers.new("flock", "NODES").node_group = bird_tree(); show(birds, F_HIT)

def splinter(seed):
    r = np.random.default_rng(seed); n = 9; P = r.normal(0, 1, (n, 3)); P /= np.linalg.norm(P, axis=1)[:, None]; P *= np.array([1.5, .8, .45])*r.uniform(.7, 1.1, (n, 1)); import bmesh; bm = bmesh.new()
    for q in P: bm.verts.new(q)
    bmesh.ops.convex_hull(bm, input=list(bm.verts)); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update(); V = np.array([v.co for v in bm.verts]); T = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V, T
C_SPL = coll("BP_splinters")
for i in range(6): V, T = splinter(40+i); obj("BP_spl_%d" % i, army.mesh("BP_spl_%d" % i, V, [T], [B.hotshard_mat() if i == 5 else army.obsidian(1)], sharp=20.), col=C_SPL)
BL2 = []; rr = random.Random(3)
for i in range(520): a, e, v = rr.uniform(0, 2*pi), rr.uniform(.18, 1.35), rr.uniform(.6, 3.3); BL2.append(((-19+rr.uniform(-5, 5), rr.uniform(-6, 6), .5), (v*cos(a)*cos(e), v*sin(a)*cos(e), v*sin(e)*1.15), rr.randrange(6), (0, 0, 0), rr.random(), .16+1.9*rr.random()**4))
def burst_tree():
    g, gi, go = gn("BP_burst"); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": C_SPL, "Separate Children": True, "Reset Children": True}); T = (frame(g)-F_HIT+.5).max(0); T2 = T.min(7)+(T-7).max(0)*.42; v = ga(g, "rot", "FLOAT_VECTOR"); r = ga(g, "rid")
    sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Offset": vm(g, "ADD", vm(g, "SCALE", v, T2), vec(g, 0, 0, T2*T2*-.022))}); io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Instance": E(g, ci.outputs[0]), "Pick Instance": True, "Instance Index": ga(g, "kind", "INT"), "Rotation": vm(g, "SCALE", vec(g, r*31+1, r*17+2, r*53), T2*.02+1), "Scale": ga(g, "delay")}); g.links.new(io.outputs[0], go.inputs[0]); return g
o = obj("BP_burst", points("BP_burst", BL2), col=C_FX); o.modifiers.new("burst", "NODES").node_group = burst_tree(); show(o, F_HIT)
C_CHP = coll("BP_chips_lib"); CHM = B.chip_mat(); CH = []; rc_ = random.Random(11)
for i in range(6): V, T = splinter(70+i); obj("BP_chp_%d" % i, army.mesh("BP_chp_%d" % i, V, [T], [CHM], sharp=20.), col=C_CHP)
for name, x, rows, data, FR, sliced in KIND:
    if not sliced: continue
    for y, pal in rows:
        if not -52 < y < 90: continue
        for i in range(52):
            a, r = rc_.uniform(0, 2*pi), RT*math.sqrt(rc_.random()); px = x+r*cos(a); first = i < 34; sp = rc_.uniform(.25, 1.) if first else rc_.uniform(.6, 2.2); v = U*cos(a)*sp+np.array([0, sin(a)*sp, 0])+NRM*rc_.uniform(.05, 1.3 if first else .5)
            CH.append(((px, y+r*sin(a), plane_z(px)), tuple(v), rc_.randrange(6), tuple(np.array(B.PAL[pal][rc_.choice((1, 2, 3, 4, 5))])*1.), rc_.random(), (F_CUT if first else F_THUD)+rc_.uniform(-.4, 1.2)))
def chip_tree():
    g, gi, go = gn("BP_chipburst"); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": C_CHP, "Separate Children": True, "Reset Children": True}); T = frame(g)-ga(g, "delay"); T0 = T.max(0); v = ga(g, "rot", "FLOAT_VECTOR"); r = ga(g, "rid"); e = 1-(T0*-1/4.5).exp()
    sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Offset": vm(g, "ADD", vm(g, "SCALE", v, e*4.6+T0*.075), vec(g, 0, 0, T0*T0*-.0042))}); io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Selection": T.gt(0), "Instance": E(g, ci.outputs[0]), "Pick Instance": True, "Instance Index": ga(g, "kind", "INT"), "Rotation": vm(g, "SCALE", vec(g, r*31+1, r*17+2, r*53), T0*.016+e*.4+1), "Scale": (.05+(r**5.)*.42)*T.step(46, 30)}); g.links.new(io.outputs[0], go.inputs[0]); return g
o = obj("BP_chips", points("BP_chips", CH), col=C_FX); o.modifiers.new("chips", "NODES").node_group = chip_tree(); show(o, F_CUT-1, F_THUD+48); print("CHIPS", len(CH))
for o in list(C_SPL.objects)+list(C_CHP.objects): o.hide_render = o.hide_viewport = False
for o in list(C_SPL.objects)+list(C_CHP.objects)+list(C_LIB.objects): o.location = (0, 0, -4000)

SP = []; rs_ = random.Random(21); rn0 = .0965*KR
for i in range(760):
    th = rs_.uniform(-pi, pi) if i % 3 else rs_.uniform(-2.9, -1.1); e = np.array([cos(th), sin(th), 0]); p = e*rn0*1.01; brk = i < 230; v = e*rs_.uniform(.05, .20)*(2.6 if brk else 1)+np.array([rs_.uniform(-.07, .07), rs_.uniform(-.07, .07), rs_.uniform(.0, .22)*(1.7 if brk else 1)])
    SP.append(((p[0], p[1], plane_z(p[0])), tuple(v), 0, (0, 0, 0), rs_.random(), F_TOP+rs_.uniform(-1, 1.5) if brk else F_TOP+rs_.uniform(0, 30)))
for i in range(110):                                             # embers that sail past the lens while we dive to the seam
    f0 = rs_.uniform(F_TOP+3, 1118); l, q, _ = PC(f0); dd = rs_.uniform(2.6, 9.); tg = Vector(l)+q@Vector((rs_.uniform(-.42, .42)*dd, rs_.uniform(-.5, .5)*dd, -dd)); s0 = Vector((0, 0, 20)); d_ = (Vector(l)-s0).normalized(); v = d_*rs_.uniform(.10, .30)+Vector((rs_.uniform(-.06, .06), rs_.uniform(-.06, .06), rs_.uniform(.02, .14))); p = tg-v*13+Vector((0, 0, .0085*169)); SP.append((tuple(p), tuple(v), 0, (0, 0, 0), rs_.random()*.72, max(F_TOP, f0-13)))
C_SPK = coll("BP_spark_lib"); V, T = splinter(90); so_ = obj("BP_spk", army.mesh("BP_spk", V*[.35, .35, 2.2], [T], [B.emit_mat("BP_spark", (1., .30, .035), [(F_TOP-2, 9.), (F_TOP+60, 9.)])]), col=C_SPK)
def spark_tree():
    g, gi, go = gn("BP_sparks"); oi = node(g, "GeometryNodeObjectInfo", {"Object": so_, "As Instance": True}); T = frame(g)-ga(g, "delay"); T0 = T.max(0); v = ga(g, "rot", "FLOAT_VECTOR"); r = ga(g, "rid"); vel = vm(g, "ADD", v, vec(g, 0, 0, T0*-.017))
    sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Offset": vm(g, "ADD", vm(g, "SCALE", v, T0), vec(g, 0, 0, T0*T0*-.0085))}); al = node(g, "FunctionNodeAlignRotationToVector", {"Vector": vel}, axis="Z")
    io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Selection": T.gt(0), "Instance": out(oi, "Geometry"), "Rotation": E(g, al.outputs[0]), "Scale": (.022+(r**4.)*.075)*T.step(34, 16)}); g.links.new(io.outputs[0], go.inputs[0]); return g
o = obj("BP_sparks", points("BP_sparks", SP), col=C_FX); o.modifiers.new("sparks", "NODES").node_group = spark_tree(); o.visible_shadow = o.visible_diffuse = False; show(o, F_TOP-1, F_TOP+66); so_.location = (0, 0, -4000)

# ------------------------------------------------------------------ the marble bishop and its blade
bi = obj("BP_bishop", PB.mesh("w", 0, "BP_bishop"), broot); bi.scale = (KB,)*3; keysI = [(F_BLADE-3, 0.), (F_BLADE+1, 9.), (F_CUT-1, 9.), (F_CUT, 14.), (F_CUT+6, 2.), (F_ROOK-9, 2.), (F_ROOK-1, 12.), (F_ROOK2+8, 1.), (F_HIT, .4)]
bi.data.materials[2] = B.emit_mat("BP_slit", (1., .97, .90), keysI); army.set_glow(bi, 0., 960); army.set_glow(bi, .35, F_BLADE+4); army.set_glow(bi, .35, F_ROOK); army.set_glow(bi, .12, F_TOP)
qs = 260.; ZO = (-.55, 0., .55); sh = obj("BP_sheet", army.mesh("BP_sheet", [(x_*qs, y_*qs, z_) for z_ in ZO for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(len(ZO))]], [B.sheet_mat()], smooth=False), blade, col=C_FX); sh.data.attributes.new("off", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.array([(0, 0, z_) for z_ in ZO for _ in range(4)], np.float32).ravel()); sh.visible_shadow = sh.visible_diffuse = False
for f, h in ((F_BLADE-1, True), (F_BLADE, False), (F_CUT+4, False), (F_CUT+5, True), (F_ROOK-6, True), (F_ROOK-5, False), (F_ROOK2+4, False), (F_ROOK2+5, True)): sh.hide_render = h; sh.keyframe_insert("hide_render", frame=f)
HV = []; HF = []
for y_ in (-15., 0., 14., 34., 64.): k = len(HV); HV += [(-150, y_, -8), (150, y_, -8), (150, y_, 8), (-150, y_, 8)]; HF.append((k, k+1, k+2, k+3))
o = obj("BP_halo", army.mesh("BP_halo", HV, [HF], [B.halo_mat()], smooth=False), blade, col=C_FX); o.visible_shadow = o.visible_diffuse = False; show(o, F_BLADE-1, F_ROOK2+4)
# dust everywhere in the hall; it only lights up where the blade touches it
MO = []; rm_ = random.Random(77)
for i in range(15000): MO.append(((rm_.uniform(-36, 36), rm_.uniform(-66, 40), rm_.uniform(.3, 46)), (rm_.uniform(-.02, .02), rm_.uniform(-.02, .02), rm_.uniform(-.018, .006)), 0, (0, 0, 0), rm_.random(), 0.))
V = np.array([(1, 0, -.7), (-1, 0, -.7), (0, 1, .7), (0, -1, .7)], float)*.7; C_MO = coll("BP_mote_lib"); mo_ = obj("BP_mote", army.mesh("BP_mote", V, [[(0, 1, 3), (0, 2, 1), (0, 3, 2), (1, 2, 3)]], [B.emit_mat("BP_mote", (1., .95, .86), [(F_BLADE, 7.), (F_ROOK2+12, 7.)])], smooth=False), col=C_MO); mo_.location = (0, 0, -4000)
def mote_tree():
    g, gi, go = gn("BP_motes"); f = frame(g); r = ga(g, "rid"); P_ = out(node(g, "GeometryNodeInputPosition")); T = f-F_BLADE; p = vm(g, "ADD", vm(g, "ADD", P_, vm(g, "SCALE", ga(g, "rot", "FLOAT_VECTOR"), T)), vec(g, (T*.05+r*50).sin()*.4, 0, (T*.04+r*90).cos()*.3))
    ob = node(g, "GeometryNodeObjectInfo", {"Object": blade}, transform_space="RELATIVE"); nz = node(g, "FunctionNodeRotateVector", {"Vector": (0., 0., 1.), "Rotation": out(ob, "Rotation")}); rel = vm(g, "SUBTRACT", p, out(ob, "Location")); lz = vm(g, "DOT_PRODUCT", rel, E(g, nz.outputs[0]), o=1); rr = vm(g, "LENGTH", rel, o=1)
    k = keyed(g, "dustI", [(F_BLADE, 0.), (F_BLADE+2, 1.), (F_CUT-1, 1.), (F_CUT, 1.6), (F_CUT+7, 0.), (F_ROOK-5, 0.), (F_ROOK-2, 1.), (F_ROOK2+3, 1.), (F_ROOK2+12, 0.)], "LINEAR"); tw = ((T*(.5+r*.7)+r*60).sin()*.5+.5)**2.; s = ((lz*(1/.75))**2.*-1).exp()*k*(.020+(r**6.)*.075)*(.35+tw*.9)*(1-(rr*(1/75.)).clamp()*.5)
    sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Position": p}); oi = node(g, "GeometryNodeObjectInfo", {"Object": mo_, "As Instance": True}); io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Selection": s.gt(.006), "Instance": out(oi, "Geometry"), "Rotation": vec(g, r*60, r*31, T*.2), "Scale": s*1.35}); g.links.new(io.outputs[0], go.inputs[0]); return g
o = obj("BP_motes", points("BP_motes", MO), col=C_FX); o.modifiers.new("motes", "NODES").node_group = mote_tree(); o.visible_shadow = o.visible_diffuse = False; show(o, F_BLADE, F_ROOK2+12)
RV, RF, _ = tube(np.stack([np.linspace(-1, 1, 3), np.zeros(3), np.zeros(3)], 1), .085, 10); rod_m = B.emit_mat("BP_rod", (1., .97, .92), [(F_BLADE-1, 0.), (F_BLADE, 14.), (F_CUT-1, 14.), (F_CUT, 40.), (F_CUT+4, 0.)]); rod = obj("BP_rod", army.mesh("BP_rod", RV, [RF], [rod_m]), blade, col=C_FX); rod.visible_shadow = False
key(rod, "scale", [(F_BLADE-1, 0.01), (F_BLADE+1, 9.), (F_BLADE+9, 160.), (F_CUT+4, 160.)], "LINEAR", 0); show(rod, F_BLADE, F_CUT+4)
edge_m = B.emit_mat("BP_edge", (1., .97, .92), [(F_ROOK-5, 0.), (F_ROOK-3, 16.), (F_ROOK2+6, 16.), (F_ROOK2+12, 0.)]); edge = obj("BP_edge", army.mesh("BP_edge", RV, [RF], [edge_m]), blade, col=C_FX); edge.visible_shadow = False; key(edge, "scale", [(F_ROOK-5, 1.), (F_ROOK, 40.)], "LINEAR", 0); key(edge, "location", [(F_ROOK-5, 2.), (F_ROOK, D-6), (F_ROOK2, D+7), (F_ROOK2+12, D+120)], "LINEAR", 1); show(edge, F_ROOK-5, F_ROOK2+12)

# ------------------------------------------------------------------ the obsidian fortress, really cut
rk = PR.build("b", 0, "BP_rook_src"); me = rk.data; me.calc_loop_triangles(); n = len(me.vertices); V = np.empty(n*3, np.float32); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3).astype(float); T = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); MI = np.empty(len(T), np.int32); me.loop_triangles.foreach_get("material_index", MI)
_, F0 = np.unique(np.round(V, 7), axis=0, return_inverse=True)
rm = [B.rook_edge(m, "BP_rook_%d" % i) for i, m in enumerate(me.materials)]+[B.lava_mat("BP_lava_cap", False)]; halves = slice_mesh(V, T, MI, np.zeros((n, 3)), P0/KR, NRM, 3, 3); RK = []
for nm, q, par in (("lo", halves[0], lower), ("hi", halves[1], None)):
    q = list(q); q[4] = q[4]*KR; o = obj("BP_rook_"+nm, mk("BP_rook_"+nm, q, rm), par); o.scale = (KR,)*3; RK.append(o); army.set_glow(o, 0., F_TOP); army.set_glow(o, .55, F_TOP+24)
bpy.data.objects.remove(rk); hv = halves[1][0]*KR; poses, com = rook_top(hv[::29]); hi = RK[1]; hi.rotation_mode = "XYZ"
for f, (a, c) in poses.items():
    m = Matrix.Rotation(a, 3, "Y")@Vector(com); hi.location = Vector(c)-m; hi.rotation_euler = (0, a, 0); hi.keyframe_insert("location", frame=f); hi.keyframe_insert("rotation_euler", frame=f)
gate.set_interp(hi, "LINEAR"); print("ROOK halves", [len(o.data.polygons) for o in RK], "cap faces", [int((h[2] == 3).sum()) for h in halves])

# ------------------------------------------------------------------ lava
LM = B.lava_mat(); rn = .0965*KR; NA, NS = 520, 440; INN = 4.2
def flow_path(al):
    """centre line of the falling sheet at angle al (0 = towards -X): over the cut face, over the lip, free fall, out on the floor. -> points, way, outward normals"""
    e = np.array([-cos(al), sin(al), 0]); zl = plane_z(e[0]*rn); L2, L3 = zl-.45, 7.; u = np.linspace(0, INN+L2+L3, NS); C = np.zeros((NS, 3)); r = np.where(u < INN, rn-(INN-u)*.95, 0); h = np.clip(u-INN, 0, L2); r2 = rn+.55*np.minimum(h, 1)+1.30*np.sqrt(h)
    rr = np.where(u < INN, r, np.where(u < INN+L2, r2, r2+np.maximum(u-INN-L2, 0))); z = np.where(u < INN, plane_z(e[0]*rr)+.15, np.where(u < INN+L2, zl-h, .45)); C = np.stack([e[0]*rr, e[1]*rr, z], 1)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; side = np.array([-e[1], e[0], 0]); n = np.cross(side, T); n *= np.sign((n@(e+[0, 0, .6])))[:, None]; k = np.ones(9)/9; n = np.stack([np.convolve(np.pad(n[:, i], 4, "edge"), k, "valid") for i in range(3)], 1); return C, u, n/np.linalg.norm(n, axis=1)[:, None], side
AL = np.radians(np.linspace(-92, 92, NA)); FPp = [flow_path(a) for a in AL]; C = np.stack([q[0] for q in FPp]); NN = np.stack([q[2] for q in FPp]); UU = np.stack([q[1] for q in FPp]); SD = np.repeat(np.stack([q[3] for q in FPp])[:, None], NS, 1)
i, j = np.meshgrid(np.arange(NA-1), np.arange(NS-1), indexing="ij"); i, j = i.ravel(), j.ravel(); q0 = np.stack([i*NS+j, i*NS+j+1, (i+1)*NS+j+1, (i+1)*NS+j], 1); nv = NA*NS; two = lambda x: np.concatenate([x.reshape(-1, x.shape[-1] if x.ndim == 3 else 1)]*2).squeeze()
lv = army.mesh("BP_lava", np.concatenate([(C+NN*.01).reshape(-1, 3), (C-NN*.01).reshape(-1, 3)]), [q0, q0[:, ::-1]+nv], [LM], sharp=None); al2 = np.repeat(AL[:, None], NS, 1)
def attrs(me, **k):
    for n, v in k.items(): v = np.asarray(v, np.float32); ty = "FLOAT_VECTOR" if v.ndim == 2 else "FLOAT"; me.attributes.new(n, ty, "POINT").data.foreach_set("vector" if v.ndim == 2 else "value", v.ravel())
attrs(lv, c=two(C), nn=two(NN), sd=two(SD), uvw=two(np.stack([al2*8, UU, 0*UU], -1)), side=np.concatenate([np.ones(nv), -np.ones(nv)]))
THR = [(-9.0, .30, 17), (-7.0, .52, 11), (-5.4, .30, 15), (-3.4, .62, 8), (-1.4, .32, 14), (.6, .50, 10), (3.0, .30, 16), (5.4, .46, 13)]      # thin threads that run first: angle*8, half width, frame at the lip
def lava_tree():
    """a closed skin: thin threads with round cross-sections run first, then a sheet whose thickness is the flow noise above a threshold that rises on the way down, so it tears into ropes"""
    g, gi, go = gn("BP_lavaflow"); T = (frame(g)-F_TOP-2).max(0); a0_, s, _ = xyz(g, ga(g, "uvw", "FLOAT_VECTOR")); ns = lambda v, d=1.: out(node(g, "ShaderNodeTexNoise", {"Vector": v, "Scale": 1., "Detail": d}), 0)
    q = s-T*.80; wide = T.step(4, 32)*.62+.40; early = 1-T.step(9, 31); down = ((s-INN-1)/15).clamp(); x = s-INN; xp = x.max(0); ts = ((xp*(2*LAVA_G)+LAVA_V0**2).sqrt()-LAVA_V0)*(1/LAVA_G)+x.min(0)*(1/LAVA_V0); vs = ts.max(0)*LAVA_G+LAVA_V0; mr = (xp.sqrt()*1.3+rn)*(1/8.)
    TH_ = [(ak, (ns(vec(g, k*7.3, s*.13-T*.02, 1.), 2.)-.5)*2.2*down+ak, ((ns(vec(g, k*5.1, (ts-T)*.20, 4.), 1.)-.30).max(.02)*2.3)*wk, (T-lk-ts)*vs) for k, (ak, wk, lk) in enumerate(THR)]; TH_ = [(c_, w_, d_, (1-(d_/(w_*mr*1.6)).clamp())) for _, c_, w_, d_ in TH_]
    def field(a):
        """-> outline (>0 inside), sheet height, thickness of the threads at angle a"""
        edge = (a/12.9).abs(); late = ns(vec(g, a*.26, 3., 1.))*11+edge*8; fr = ((T-3-late).max(0)**2.)*.050; rope = ns(vec(g, a*.62+ns(vec(g, a*.2, s*.10-T*.03, 5.))*1.6, q*.040, 0), 1.); fine = ns(vec(g, a*1.7, q*.15, 9.), 2.); n = rope*.86+fine*.14
        tap = ((s-fr+11)*(1/11.)).clamp()*.55+((edge-wide+.22)*(1/.22)).clamp()*.55; raw = (n-(early*.10+.20+down*.27*(1-early*.4)+tap)).min((s+.2)*.5); tb = keep = None                                  # the front and the ends taper into pointed tongues
        for c_, w_, d_, it in TH_:
            u_ = (a-c_)/w_; pr = 1-u_*u_-it*it; hk = pr.max(0).sqrt()*w_*mr; pr = pr.min(d_*4); tb = hk if tb is None else tb.max(hk); keep = pr if keep is None else keep.max(pr)
        return (raw*8).max(keep), raw.max(0), tb
    da = 25.7/(NA-1); f0, h, tb = field(a0_); fp, _, _ = field(a0_+da); fm, _, _ = field(a0_-da); out_ = f0.gt(0)*-1+1
    sl_ = (fp-fm)*(1/(2*da)); mv = (f0*-1)*sl_/(sl_*sl_+.002); mv = mv.max(-1.05*da).min(1.05*da)*out_                                                          # points just outside move onto the outline: smooth edges, no stairs
    th = ((h**.55)*(h*22).min(1)*(2.35-down*.55-early*.75)*1.15).max(tb); sway = (ns(vec(g, a0_*.30, s*.07-T*.045, 2.))-.5)*down*2.4-mv*mr; floor = (s-INN-15).step(0, 3)
    p = vm(g, "ADD", vm(g, "ADD", ga(g, "c", "FLOAT_VECTOR"), vm(g, "SCALE", ga(g, "nn", "FLOAT_VECTOR"), th*ga(g, "side")*(1-floor*.45))), vm(g, "SCALE", ga(g, "sd", "FLOAT_VECTOR"), sway)); st = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Position": p})
    ring_ = out(node(g, "GeometryNodeBlurAttribute", {"Value": f0.gt(0), "Iterations": 1}, data_type="FLOAT"), 0)                                                # one ring of zero thickness stays and closes the skin
    de = node(g, "GeometryNodeDeleteGeometry", {"Geometry": E(g, st.outputs[0]), "Selection": (ring_*-1).gt(-.02)}, domain="POINT"); g.links.new(de.outputs[0], go.inputs[0]); return g
la = obj("BP_lava", lv, lower, col=C_FX); la.modifiers.new("flow", "NODES").node_group = lava_tree(); show(la, F_TOP+2, F_HIT+36)
DR = []; rd_ = random.Random(33)
for i in range(300):                                          # heavy drops: torn off the lip, later thrown up by the impact
    a = rd_.gauss(0, .75); e = np.array([-cos(a), sin(a), 0]); hit = i >= 110; s = (.20 if hit else .16)+(1.7 if hit else 1.0)*rd_.random()**2.8
    if hit: p = (-18+rd_.uniform(-5, 5), rd_.uniform(-6, 6), .6); az, v0 = rd_.uniform(0, 2*pi), rd_.uniform(.2, 1.9); v = (cos(az)*v0*.62, sin(az)*v0*.62, rd_.uniform(.5, 2.3)*(1.25-v0*.35)); d_ = F_HIT+rd_.uniform(-.5, 1.5)
    else: p = tuple(e*rn*1.02+[0, 0, plane_z(e[0]*rn)-.2]); k_ = rd_.uniform(.10, .34); v = (e[0]*k_, e[1]*k_, rd_.uniform(-.05, .13)); d_ = F_TOP+13+rd_.random()*44; s = s if d_ > F_TOP+27 else .07+.16*rd_.random()
    DR.append((p, v, 0, (0, 0, 0), rd_.random(), d_)); DR[-1] = DR[-1][:3]+((s, 0, 0),)+DR[-1][4:]
C_DRP = coll("BP_drop_lib"); import bmesh; from mathutils import noise as mno; LMD = B.drop_mat()
for i_ in range(5):
    bm_ = bmesh.new(); bmesh.ops.create_icosphere(bm_, subdivisions=4, radius=.5)
    for q_ in bm_.verts:
        d_ = q_.co.normalized(); t_ = max(-d_.z, 0)**1.3; k_ = 1+.42*mno.noise(d_*1.35+Vector((i_*7.3, 1.7, 3.1)))+.20*mno.noise(d_*3.1+Vector((2.2, i_*5.1, 9.)))+.06*mno.noise(d_*8.+Vector((i_*3., 4., 4.)))
        side_ = Vector((mno.noise(Vector((i_*3.1, 0, 5))), mno.noise(Vector((i_*4.7, 8, 1))), 0)); q_.co = Vector((d_.x*(1-.62*t_), d_.y*(1-.62*t_), d_.z*(1+.95*t_)))*.5*k_+side_*t_*.55
    dm_ = bpy.data.meshes.new("BP_drp"); bm_.to_mesh(dm_); bm_.free(); dm_.materials.append(LMD); [setattr(p_, "use_smooth", True) for p_ in dm_.polygons]; dr_ = obj("BP_drp%d" % i_, dm_, col=C_DRP); dr_.location = (0, 0, -4000)
def drop_tree():
    g, gi, go = gn("BP_drops"); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": C_DRP, "Separate Children": True, "Reset Children": True}); T = frame(g)-ga(g, "delay"); T0 = T.max(0); v = ga(g, "rot", "FLOAT_VECTOR"); r = ga(g, "rid"); s, _, _ = xyz(g, ga(g, "col", "FLOAT_VECTOR")); vel = vm(g, "ADD", v, vec(g, 0, 0, T0*-.060)); sp_ = vm(g, "LENGTH", vel, o=1)
    pz = xyz(g, out(node(g, "GeometryNodeInputPosition")))[2]; of = vm(g, "ADD", vm(g, "SCALE", v, T0), vec(g, 0, 0, T0*T0*-.030)); zz = pz+xyz(g, of)[2]; sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Offset": of}); al = node(g, "FunctionNodeAlignRotationToVector", {"Vector": vel}, axis="Z"); st_ = (sp_*.75).min(1.6); wob = (T0*.55+r*20).sin()*.12
    io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Selection": T.gt(0), "Instance": E(g, ci.outputs[0]), "Pick Instance": True, "Instance Index": (r*4.999)._m("FLOOR"), "Rotation": E(g, al.outputs[0]), "Scale": vm(g, "SCALE", vec(g, 1-st_*.22+wob, 1-st_*.22-wob, 1+st_), s*T.step(0, 3)*zz.step(-.3, .5))}); g.links.new(io.outputs[0], go.inputs[0]); return g
o = obj("BP_drops", points("BP_drops", DR), col=C_FX); o.modifiers.new("drops", "NODES").node_group = drop_tree(); show(o, F_TOP+12, F_HIT+24)
NT, NRr = 220, 60; th, uu = np.meshgrid(np.arange(NT)/NT*2*pi, np.linspace(0, 1, NRr), indexing="ij"); i, j = np.meshgrid(np.arange(NT), np.arange(NRr-1), indexing="ij"); i, j = i.ravel(), j.ravel(); k = (i+1) % NT
pm = army.mesh("BP_pool", np.stack([np.cos(th)*uu, np.sin(th)*uu, .1*(1-uu)], -1).reshape(-1, 3), [np.stack([i*NRr+j, i*NRr+j+1, k*NRr+j+1, k*NRr+j], 1)], [LM], sharp=None); attrs(pm, tu=np.stack([th, uu, 0*uu], -1).reshape(-1, 3))
def pool_tree():
    g, gi, go = gn("BP_poolflow"); T = (frame(g)-F_TOP-27).max(0); th, u, _ = xyz(g, ga(g, "tu", "FLOAT_VECTOR")); ns = lambda v, d=1.: out(node(g, "ShaderNodeTexNoise", {"Vector": v, "Scale": 1., "Detail": d}), 0); cx, cy = th.cos(), th.sin()
    R = (T**.62)*1.62*(.62+ns(vec(g, cx*1.6, cy*1.6, T*.010), 3.)*.80); r = u*R; z = ((1-(u**5.)).max(0)**.5)*(.62+(ns(vec(g, cx*r*.35, cy*r*.35, T*.02), 2.)-.5)*.7)*T.step(0, 8); st = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Position": vec(g, cx*r*1.15-12.5, cy*r*1.25, z+.02)})
    sa = node(g, "GeometryNodeStoreNamedAttribute", {"Geometry": E(g, st.outputs[0]), "Name": "uvw", "Value": vec(g, cx*r*.9+cy*r*.5, cy*r*1.6+T*.55+9, u+1.)}, data_type="FLOAT_VECTOR", domain="POINT"); g.links.new(sa.outputs[0], go.inputs[0]); return g
po = obj("BP_pool", pm, lower, col=C_FX); po.modifiers.new("flow", "NODES").node_group = pool_tree(); show(po, F_TOP+28, F_HIT+36)

# ------------------------------------------------------------------ light shafts, lamps, world
V, F, UVS, CC = [], [], [], []
for i in range(30):
    x, y, w = rnd.choice((-1, 1))*rnd.uniform(5, 19), -128+i*6.2+rnd.uniform(-3, 3), rnd.uniform(1.4, 4.2); a = np.array([x, y, .02]); b = a+B.SUN/B.SUN[2]*50; c = B.PAL[rnd.randrange(3)][rnd.choice((1, 2, 3, 4))]; k = len(V)
    V += [a-(w/2, 0, 0), a+(w/2, 0, 0), b+(w*.38, 0, 0), b-(w*.38, 0, 0)]; F.append((k, k+1, k+2, k+3)); UVS += [(-1, 0, i), (1, 0, i), (1, 1, i), (-1, 1, i)]; CC += [c]*4
ls = army.mesh("BP_lightshafts", V, [F], [B.shaftlight_mat()], smooth=False)
for k, v in (("uvw", UVS), ("col", CC)): ls.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(v, np.float32).ravel())
o = obj("BP_lightshafts", ls, col=C_FX); o.visible_shadow = o.visible_diffuse = False; show(o, 800, F_OFF1+4)
MV, MF = [], []
for i in range(7): y = -84+i*D*1.6; k = len(MV); MV += [(-125, y, 0), (125, y, 0), (125, y, 30), (-125, y, 30)]; MF.append((k, k+1, k+2, k+3))
o = obj("BP_mist", army.mesh("BP_mist", MV, [MF], [B.mist_mat()], smooth=False), col=C_FX); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; show(o, 931, F_HIT-1)
# doves: something small and alive next to the giants
DM = B.dove_mat(); C_DV = coll("BP_dove_lib"); SPAN, HU = 1.22, .42
def sheet_(P_, n, k):                                             # two skins (upper, lower) of a grid -> V, F
    V = P_.reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(k), indexing="ij"); a = (i*(k+1)+j).ravel(); q = np.concatenate([np.stack([a, a+1, a+k+2], 1), np.stack([a, a+k+2, a+k+1], 1)]); return V, np.concatenate([q[:, ::-1], q+(n+1)*(k+1)])
def wing(u0, u1, n, k=9, sx=1):
    u, v = np.meshgrid(np.linspace(u0, u1, n+1), np.linspace(0, 1, k+1), indexing="ij"); le = .24+.15*np.sin(pi*np.clip(u/.84, 0, 1))-.62*np.clip(u-.42, 0, 1)**1.5; ch = .54*(1-.22*u)*np.sqrt(np.clip(1-u**6, 0, 1))+.03
    fin = np.abs(np.sin(u*pi*10.5)); ch = ch*(1-(.05+.26*np.clip((u-.45)/.55, 0, 1)**1.4)*(1-fin)); y = le-v*ch; cz = .07*np.sin(pi*u*.9)+.055*np.sin(pi*v)*(1-.5*u); th = .060*(1-.75*u)*np.sqrt(v)*(1-v)*2.2
    V = np.concatenate([np.stack([sx*u*SPAN, y, cz+s*th], -1).reshape(-1, 3) for s in (1, -.55)]); _, F = sheet_(V[:(n+1)*(k+1)], n, k); uv = np.tile(np.stack([u, v, 1+0*u], -1).reshape(-1, 3), (2, 1)); return V, F if sx > 0 else F[:, ::-1], np.zeros(len(F), int), uv
sy = np.linspace(-.40, .60, 17); br = np.interp(sy, [-.40, -.25, -.05, .12, .26, .36, .44, .52, .57, .60], [.045, .10, .165, .19, .165, .105, .095, .085, .035, .008]); BV, BF, _ = tube(np.stack([0*sy, sy, np.interp(sy, [-.4, .1, .45, .6], [.02, -.03, .05, .045])], 1), br, 16)
a_, t_ = np.meshgrid(np.linspace(-.52, .52, 29), np.linspace(0, 1, 5), indexing="ij"); rr_ = .06+t_*(.46-.035*(1-np.abs(np.sin((a_/.52*.5+.5)*pi*7)))); TV = np.stack([np.sin(a_)*rr_*1.15, -.34-np.cos(a_)*rr_, .02+.02*np.cos(a_*3)], -1); TV = np.concatenate([(TV+[0, 0, .006]).reshape(-1, 3), (TV-[0, 0, .006]).reshape(-1, 3)]); _, TF = sheet_(TV[:145], 28, 4); TU = np.tile(np.stack([(a_/.52*.5+.5)*.333, t_, 1+0*a_], -1).reshape(-1, 3), (2, 1))
dvb = obj("BP_dove_b", mk("BP_dove_b", (np.concatenate([BV, TV]), np.concatenate([BF, TF+len(BV)]), np.zeros(len(BF)+len(TF), int), np.concatenate([np.zeros((len(BV), 3)), TU])), [DM]), col=C_DV); DP = [(dvb, 0., 0)]
for sg, sx in ((1., -1), (-1., 1)):
    for part, (u0, u1, n) in enumerate(((0., HU, 14), (HU, 1., 34))): nm = "BP_dove_%s%d" % ("l" if sx < 0 else "r", part); DP.append((obj(nm, mk(nm, wing(u0, u1, n, 9, sx), [DM], sharp=None), col=C_DV), sg, part))
for o, _, _ in DP: o.location = (0, 0, -4000)
DV = []; rv = random.Random(17)
while len(DV) < 24:
    if len(DV) < 13: p = (rv.gauss(0, 6.), -106+rv.uniform(-9, 9), rv.uniform(8, 18)); v = (rv.gauss(0, .035), rv.uniform(1.10, 1.40), rv.uniform(.02, .22)); d = 928; f1 = 1020
    else: s_ = rv.choice((-1, 1)); p = (s_*rv.uniform(9, 22), rv.uniform(-26, 40), rv.uniform(20, 32)); v = (-s_*rv.uniform(.05, .34), rv.uniform(-.25, .45), rv.uniform(.20, .52)); d = F_CUT+rv.uniform(0, 7); f1 = 1110
    if min((Vector(p)+Vector(v)*(f-d)-Vector(PC(f)[0])).length for f in range(int(d)+1, f1, 2)) < 9 or any((Vector(p)-Vector(q[0])).length < 4.2 for q in DV): continue
    DV.append((p, v, 0, (0, 0, 0), rv.random(), d))
def dove_tree():
    g, gi, go = gn("BP_doves"); T = frame(g)-ga(g, "delay"); T0 = T.max(0); v = ga(g, "rot", "FLOAT_VECTOR"); r = ga(g, "rid"); wob = vec(g, (T0*.11+r*40).sin()*.8, 0, (T0*.17+r*70).sin()*.6); sp = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Offset": vm(g, "ADD", vm(g, "SCALE", v, T0), wob)})
    a1 = node(g, "FunctionNodeAlignRotationToVector", {"Vector": vm(g, "ADD", v, vec(g, (T0*.11+r*40).cos()*.05, 0, 0))}, axis="Y"); a2 = node(g, "FunctionNodeAlignRotationToVector", {"Rotation": E(g, a1.outputs[0]), "Vector": (0., 0., 1.)}, axis="Z", pivot_axis="Y"); ph = T0*(.52+r*.16)+r*40; f1, f2 = ph.sin()*.72-.18, (ph-1.0).sin()*.62-.10; j = node(g, "GeometryNodeJoinGeometry")
    for ob, sg, part in DP:
        oi = node(g, "GeometryNodeObjectInfo", {"Object": ob, "As Instance": True}); io = node(g, "GeometryNodeInstanceOnPoints", {"Points": E(g, sp.outputs[0]), "Selection": T.gt(0), "Instance": out(oi, "Geometry"), "Rotation": E(g, a2.outputs[0]), "Scale": 1.35+r*.65}); q = node(g, "GeometryNodeRotateInstances", {"Instances": E(g, io.outputs[0]), "Rotation": vec(g, 0, f1*sg, 0), "Local Space": True})
        if part: q = node(g, "GeometryNodeRotateInstances", {"Instances": E(g, q.outputs[0]), "Rotation": vec(g, 0, f2*sg, 0), "Pivot Point": (-sg*HU*SPAN, 0., .07*sin(pi*HU*.9)), "Local Space": True})
        g.links.new(q.outputs[0], j.inputs[0])
    g.links.new(j.outputs[0], go.inputs[0]); return g
o = obj("BP_doves", points("BP_doves", DV), col=C_FX); o.modifiers.new("doves", "NODES").node_group = dove_tree(); show(o, 928, F_HIT+10)
def lamp(n, ty, col, keys, loc=(0, 0, 0), look_=None, size=1., parent=None, only=None, skip=None, size_y=None, gloss=False, shadow=True):
    l = bpy.data.lights.new(n, ty); l.color = col; l.use_shadow = shadow; o = bpy.data.objects.new(n, l); C_FX.objects.link(o); o.location = loc; o.parent = parent
    o.visible_camera = False; o.visible_glossy = gloss or ty == "SUN"
    if only: rc = bpy.data.collections.get("BP_link_"+only[0].name) or bpy.data.collections.new("BP_link_"+only[0].name); [rc.objects.link(x) for x in only if x.name not in rc.objects]; o.light_linking.receiver_collection = rc
    if skip: rc = bpy.data.collections.get("BP_skipfloor") or bpy.data.collections.new("BP_skipfloor"); [rc.objects.link(x) for x in skip if x.name not in rc.objects]; [setattr(c.light_linking, "link_state", "EXCLUDE") for c in rc.collection_objects]; o.light_linking.receiver_collection = rc
    if ty == "AREA" and size_y: l.shape = "RECTANGLE"; l.size, l.size_y = size, size_y
    elif ty == "AREA": l.shape = "DISK"; l.size = size
    elif ty == "SUN": l.angle = size
    else: l.shadow_soft_size = size
    if look_ is not None: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(look_)-Vector(loc)).to_track_quat("-Z", "Y")
    key(l, "energy", keys, "LINEAR"); return o
sn = B.SUN; lamp("BP_sun", "SUN", (1., .90, .72), [(F_OFF0+4, 3.4), (F_OFF0+13, 0.)], tuple(sn*100), (0, 0, 0), .02, skip=[fl, birds]); lamp("BP_sunfloor", "SUN", (1., .82, .54), [(F_OFF0+4, 3.1), (F_OFF0+13, 0.)], tuple(sn*100), (0, 0, 0), .02, only=[fl])
lamp("BP_front", "SUN", (1., .90, .74), [(F_OFF0+4, 5.2), (F_OFF0+14, .0)], (-60, -110, 45), (0, 0, 0), .3, only=[bi], shadow=False)
lamp("BP_moon", "SUN", (.42, .55, 1.), [(F_OFF0+6, 0.), (F_OFF1, .10), (F_CUT, .10), (F_THUD, .22), (F_TOP, .22), (F_TOP+24, .10), (F_HIT, .10), (F_HIT+12, 2.0), (X_OUT, 2.0)], (-60, -70, 90), (0, 0, 0), .15)
lamp("BP_slit_a", "POINT", (1., .97, .92), [(F_BLADE-1, 0.), (F_BLADE+2, 6000.), (F_CUT-1, 6000.), (F_CUT, 13000.), (F_CUT+6, 700.), (F_ROOK-8, 1100.), (F_ROOK, 7000.), (F_ROOK2+8, 600.)], (0, 9, Z0+3), size=1., parent=broot)
lamp("BP_slit_b", "POINT", (1., .97, .92), [(F_BLADE-1, 0.), (F_BLADE+2, 4600.), (F_CUT-1, 4600.), (F_CUT, 11000.), (F_CUT+6, 800.), (F_ROOK2+8, 500.)], (-4, -9, Z0+5), size=1., parent=broot)
lamp("BP_cutlight", "AREA", (.75, .62, 1.), [(F_CUT-1, 0.), (F_CUT, 26000.), (F_THUD, 16000.), (F_ROOK, 7000.), (F_TOP, 5000.), (F_TOP+22, 1500.), (F_HIT, 1200.)], (-26, -34, 44), (0, -8, 8), 18.)
lamp("BP_lavalight", "AREA", (1., .16, .02), [(F_TOP+4, 0.), (F_TOP+18, 2300.), (F_TOP+34, 7000.), (F_HIT-1, 7000.), (F_HIT, 35000.), (F_HIT+5, 10000.), (F_HIT+24, 0.)], (-15.5, -7, 10), (-26, -30, 9), 10., skip=[fl, birds])
lamp("BP_lavalight2", "POINT", (1., .16, .02), [(F_TOP+4, 0.), (F_TOP+20, 600.), (F_TOP+34, 2300.), (F_HIT-1, 2300.), (F_HIT, 12000.), (F_HIT+5, 3500.), (F_HIT+20, 0.)], (-13, -9, 5), size=2.5, skip=[fl, birds])
bk = [(F_BLADE, 0.), (F_BLADE+6, .5), (F_CUT-1, .55), (F_CUT+6, .52), (F_ROOK, .52), (F_TOP+10, .55), (F_HIT, .5), (F_HIT+20, .3)]; bl = lambda e: [(f, e*v) for f, v in bk]
lamp("BP_warm", "AREA", (1., .87, .70), bl(12500.), (-15, -17, 30), (0, 0, 16), 7., parent=broot, only=[bi], gloss=True, shadow=False); lamp("BP_warm2", "AREA", (1., .76, .50), bl(8000.), (13, 9, 27), (0, 0, 18), 5., parent=broot, only=[bi], gloss=True, shadow=False)
on = [(F_CUT+8, 0.), (F_THUD, 1.), (F_TOP+20, 1.), (F_HIT, .8), (F_HIT+20, .3)]; vk = lambda e: [(f, e*v) for f, v in on]      # the victim: a cold rim on both sides and tall coloured windows that run along its polished body
lamp("BP_rim_l", "AREA", (.55, .78, 1.), vk(15000.), (-22, 20, 24), (0, 0, 16), 5., only=RK, size_y=36., gloss=True); lamp("BP_rim_r", "AREA", (.70, .62, 1.), vk(13000.), (21, 14, 24), (0, 0, 16), 4., only=RK, size_y=36., gloss=True)
lamp("BP_win_g", "AREA", (.03, 1., .30), vk(5200.), (-27, -8, 20), (0, 0, 15), 2.2, only=RK, size_y=34., gloss=True); lamp("BP_win_v", "AREA", (.42, .08, 1.), vk(6200.), (9, -30, 22), (0, 0, 15), 2.2, only=RK, size_y=30., gloss=True); lamp("BP_win_r", "AREA", (1., .03, .10), vk(4600.), (24, -14, 20), (0, 0, 15), 2.2, only=RK, size_y=34., gloss=True)
sw_ = lamp("BP_sweep", "AREA", (1., .62, .30), [(F_ROOK2+4, 0.), (F_ROOK2+12, 9000.), (F_TOP+22, 9000.), (F_TOP+34, 0.)], (0, 0, 20), (0, 0, 16), 1.8, only=RK, size_y=40., gloss=True)
for f in range(F_ROOK2+2, F_TOP+36, 2): a_ = lerp(radians(-150), radians(20), sm(f, F_ROOK2+2, F_TOP+34)); p_ = Vector((26*sin(a_), -26*cos(a_), 20)); sw_.location = p_; sw_.rotation_quaternion = (Vector((0, 0, 16))-p_).to_track_quat("-Z", "Y"); sw_.keyframe_insert("location", frame=f); sw_.keyframe_insert("rotation_quaternion", frame=f)
B.world(sc)

# ------------------------------------------------------------------ camera, gate, debris
cd = bpy.data.cameras.new("BP_cam"); cam = bpy.data.objects.new("BP_cam", cd); COL.objects.link(cam); sc.camera = cam; cd.clip_start, cd.clip_end = .08, 60000
def pose(f): l, q, le = PZ(f); return l+Vector(shake(f)), q, le
gate.bake_camera(cam, pose, 898, 1171); gate.key_approach(cam, X_OUT, tuple(gc), GATE_SIZE, tuple(GATE_DIR), blend=14)
root, win, rim = gate.add_gate(X_OUT, tuple(gc), GATE_SIZE, normal=tuple(-GATE_DIR), up=(0, 0, 1), rim=army.gold(1), rim_width=.045, rim_depth=.03, cam=cam)
q1 = root.rotation_quaternion.copy(); show(rim, F_HIT+2); root.rotation_mode = "QUATERNION"
for f in range(F_HIT, X_OUT+3):
    k = sm(f, F_HIT, F_GATE-1); a = (1-k)**1.6*9.5; ax = Vector((.5, 1, .25)).normalized(); root.location = Vector(gc)*k+Vector((gc[0]+2*math.sin(k*3.1), gc[1], 0))*(1-k); root.rotation_quaternion = q1@Quaternion(ax, a); root.keyframe_insert("location", frame=f); root.keyframe_insert("rotation_quaternion", frame=f)
gate.set_interp(root, "LINEAR")
for w_, sg in ((wA, -1), (wB, 1)):
    piv = empty("BP_lid_%d" % sg, root); piv.rotation_mode = "XYZ"; o = obj("BP_lid", w_.data, piv, col=C_FX); show(o, F_HIT, F_GATE-1)
    for k_, v_ in (("k", 1.), ("wb", 1.), ("bcol", [.62, .03, .66]), ("rid", .37), ("rest", [0., 0., 0.])): o[k_] = v_
    for f in range(F_HIT, F_GATE+1): a = (math.sin((f-F_HIT)*.5)*.8+.2)*(1-sm(f, F_HIT+12, F_GATE-3)); piv.rotation_euler = (Euler((0, 0, pi/4)).to_matrix()@Matrix.Rotation(a*sg, 3, "Y")).to_euler("XYZ"); piv.keyframe_insert("rotation_euler", frame=f)
    gate.set_interp(piv, "LINEAR")
def shard_mat():
    m, nt = B.mat("BP_shard"); r = out(node(nt, "ShaderNodeNewGeometry"), "Random Per Island"); c = B.ramp(nt, r, [(0., (.004, .6, .17)), (.3, (.02, .8, .3)), (.5, (.3, .02, .85)), (.75, (.88, .01, .04)), (1., (1., .45, .03))]); f = out(node(nt, "ShaderNodeLayerWeight", {0: .4}), 1)
    b = node(nt, "ShaderNodeBsdfPrincipled", {"Base Color": B.scale(nt, c, .3), "Roughness": .05, "Emission Color": B.scale(nt, c, .25+f*1.1), "Emission Strength": 1.}); o = node(nt, "ShaderNodeOutputMaterial"); nt.links.new(b.outputs[0], o.inputs[0]); return m
gate.add_debris(cam, X_IN, shard_mat(), scale=1.5, n=60, kind="shard", size=(.012, .06))
# everything that falls shrinks into its own foot 1157-1161 and is gone from 1162: only the galaxy stays under the window
nfall = 0
for o in list(COL.all_objects):
    if o.type != "MESH" or o.parent not in (lower, upper_e, broot): continue
    if not o.name.startswith("BP_leaves"):
        if o.animation_data and o.animation_data.action and any("scale" == c.data_path for c in gate.fcurves(o)): continue
        s0 = tuple(o.scale)
        for f, k in ((F_HIT+15, 1.), (F_HIT+20, .06)): o.scale = tuple(v*k for v in s0); o.keyframe_insert("scale", frame=f)
        gate.set_interp(o, "LINEAR", "scale"); o.scale = s0
    o.hide_render = o.hide_viewport = True; o.keyframe_insert("hide_render", frame=F_HIT+21); o.keyframe_insert("hide_viewport", frame=F_HIT+21); nfall += 1
    for c in gate.fcurves(o):                                 # a later "visible" key (lava, pool) must not bring it back
        if c.data_path.startswith("hide_"):
            for k in c.keyframe_points:
                if k.co[0] > F_HIT+21: k.co[1] = 1.
    if not any(k.co[0] < F_HIT+21 for c in gate.fcurves(o) if c.data_path == "hide_render" for k in c.keyframe_points): o.hide_render = o.hide_viewport = False; o.keyframe_insert("hide_render", frame=800); o.keyframe_insert("hide_viewport", frame=800)
print("FALLING", nfall)
look.apply(sc, "bishop"); sc.frame_set(X_IN)
print("OBJECTS", len(bpy.data.objects), "mesh polys", sum(len(m.polygons) for m in bpy.data.meshes))
if "--nosave" not in sys.argv:
    dst = os.path.join(HERE, "bishop.blend" if PUB else "bishop_dev.blend"); bpy.ops.wm.save_as_mainfile(filepath=dst, compress=True); print("SAVED", dst, "%.0f MB" % (os.path.getsize(dst)/2**20))
