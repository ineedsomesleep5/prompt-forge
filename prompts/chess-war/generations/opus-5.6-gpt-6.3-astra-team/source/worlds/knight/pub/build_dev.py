"""KNIGHT world, builds worlds/knight/knight_dev.blend (or knight.blend when run as build.py)"""
import os, sys, ctypes, time, math, hashlib, inspect
if sys.platform == "win32": k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, "shared"), os.path.join(ROOT, "shared", "pieces")]
import bpy, numpy as np, ramgate
if "--norender" in sys.argv: ramgate.enter(heavy=False)
from mathutils import Vector, Matrix
T0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
import army, gate, look, game, kn_bl as B, kn_mats as M, kn_land as L, kn_anim as A, kn_cam, kn_rig as K, kn_noise
from kn_const import *
import importlib
WORK = os.path.join(HERE, "work"); g = np.random.default_rng(1)
def cached(name, fn, *a):
    key = hashlib.md5((inspect.getsource(fn)+inspect.getsource(kn_noise)+inspect.getsource(sys.modules["kn_const"])+repr(a)).encode()).hexdigest()[:10]; p = os.path.join(WORK, "c_%s_%s.npz" % (name, key))
    if os.path.exists(p): d = np.load(p, allow_pickle=True); return tuple(d["r"])
    r = fn(*a); q = np.empty(len(r), object); [q.__setitem__(i, v) for i, v in enumerate(r)]; [os.remove(os.path.join(WORK, f)) for f in os.listdir(WORK) if f.startswith("c_%s_" % name)]; np.savez(p, r=q); return r
def piece(n): return importlib.import_module(n)
def seen(V, F, f0, f1, step=5, m=.22):
    """only the faces that come near the picture in some frame, with a margin: half the valley is never seen"""
    V = np.asarray(V); c = V[F].mean(1); ok = np.zeros(len(c), bool); KF = [k[0] for k in kn_cam.KEYS]; KL = [k[3] for k in kn_cam.KEYS]
    for f in range(f0, f1+1, step):
        p, l_ = kn_cam.where(f); D = l_-p; D = D/np.linalg.norm(D); R = np.cross(D, [0, 0, 1]); R /= np.linalg.norm(R); U = np.cross(R, D); d = c-p; z = d@D; i = 1/np.maximum(z, .5)*float(np.interp(f, KF, KL))/36; ok |= ((z > -3) & (np.abs(d@R*i*1.25) < .5+m) & (np.abs(d@U*i) < .5+m)) | ((d**2).sum(1) < 900)
    F = F[ok]; u, inv = np.unique(F, return_inverse=True); return V[u], inv.reshape(F.shape)
# ---------------------------------------------------------------- light, sky, camera
M.world(s); l = bpy.data.lights.new("KN_sun", "SUN"); l.energy = 8.5; l.color = (1., .60, .35); l.angle = .02; so = B.obj("KN_sun", l); so.rotation_mode = "QUATERNION"
for f in range(505, 604, 3): so.rotation_quaternion = Vector(-sun_dir(f)).to_track_quat("-Z", "Y"); so.keyframe_insert("rotation_quaternion", frame=f)
cd = bpy.data.cameras.new("KN_cam"); cam = B.obj("KN_cam", cd); cd.clip_start = .03; cd.clip_end = 3000; s.camera = cam; kn_cam.make(cam)
snow, ice, rock = M.snow(), M.snow("KN_ice_top", False), M.flat("KN_blackrock", (.022, .024, .032), .34)
import kn_shape as Sh, kn_tree, kn_sim, kn_hair as H, knight
npz = lambda n: dict(np.load(os.path.join(WORK, n+".npz")))
# ---------------------------------------------------------------- the board of summits. set A = whole board above the clouds, set B = the valley of b5
cA, cB = B.col("KN_setA"), B.col("KN_setB"); SW = 452; var = {}; raw = {}
for kind in (0, 1):
    for v in range(4): V, F, fan, at = cached("summit%d%d" % (kind, v), L.summit, 1+v+kind*4, kind); raw[kind, v] = (V, F, fan, at["tag"]); var[kind, v] = B.mesh("KN_summit%d%d" % (kind, v), V, [F, fan], [(ice, rock)[kind], snow], mi=np.concatenate([(at["tag"][F[:, 0]] > .9).astype(int), np.zeros(len(fan), int)]), attrs=at)
def breaking(sq, kind, v, loc, keys, fall, spin, f0, f1, origin):
    """a summit whose top bursts: static lower part + thick pieces"""
    V, F, fan, tag = raw[kind, v]; V = np.asarray(V, float); T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]], fan]); m = np.concatenate([(tag[F[:, 0]] > .9).astype(int)]*2+[np.zeros(len(fan), int)]); hi = V[T][..., 2].mean(1) > -4.2; mt = [(ice, rock)[kind], snow, rock]
    lo = B.obj("KN_low_"+sq, B.mesh("KN_low_"+sq, V, T[~hi], mt[:2], mi=m[~hi]), loc=loc); u, inv = np.unique(T[hi], return_inverse=True); o = Sh.shatter("KN_break_"+sq, V[u], inv.reshape(-1, 3), mt, m[hi], 150, .55, origin, keys, fall, spin, seed=5+kind, power=1.7, near=3.2, bias=(-.10, 0, .35)); o.location = loc; B.show(lo, f0, None); B.show(o, f0, f1)
pos = game.GAME[18]; Zs = {}
for i, fl in enumerate("abcdefgh"):
    for r in range(1, 9):
        sq = fl+str(r); x, y = (i-2)*S, (r-3)*S; rn = np.random.default_rng(i*17+r); z = {"c3": 0., "c4": -3., "c5": -.8, "b3": 0., "b4": -.6}.get(sq, rn.uniform(-3.2, .4)-.10*max(0, i-3)); Zs[sq] = z; light = game.light(sq); kind = 0 if light else 1; v = int(rn.integers(4)); rt_ = math.pi/2*int(rn.integers(4))
        o = B.obj("KN_sq_"+sq, var[kind, v], loc=(x, y, z), rot=(0, 0, 0 if sq in ("c3", "c5") else rt_)); valley_sq = i < 2 and r >= 5
        if valley_sq: B.show(o, None, SW)
        if sq == "c5": B.show(o, None, 501); breaking(sq, kind, v, (x, y, z), [(502, 0), (504, .045), (509, .06), (514, .065), (516, .30), (520, .95), (528, 2.2), (540, 3.4)], [(514, 0), (518, .10), (526, 1.5), (534, 5.), (542, 11.)], [(502, 0), (504, .02), (514, .04), (520, .8), (540, 3.6)], 502, 543, (0, -.4, -2.6))
        if sq == "c3": B.show(o, None, 480); breaking(sq, kind, v, (x, y, z), [(481, 0), (484, .22), (489, .75), (497, 1.6), (512, 2.8)], [(482, 0), (488, .25), (497, 2.6), (512, 10.)], [(481, 0), (489, .8), (512, 3.2)], 481, 513, (0, .2, -2.4))
        pc = pos.get(sq)
        if pc and sq != "c3":
            nm = dict(P="pawn", N="knight", B="bishop", R="rook", Q="queen", K="king")[pc[1]]; near = max(abs(x), abs(y-7)) < 10
            q = piece(nm).build(pc[0], 0 if sq in ("c4", "b3") else 1, "KN_pc_"+sq); q.location = (x, y, z); q.scale = (PK,)*3; q.rotation_euler.z = 0 if pc[0] == "w" else math.pi
            if valley_sq: B.show(q, None, SW)
V, F, at = cached("clouds", L.clouds); cl = B.obj("KN_clouds", B.mesh("KN_clouds", V, F, [M.flat("KN_cloud", (.92, .86, .88), .9)])); B.show(cl, None, SW)
cen = V[F].mean(1); keep = ~((cen[:, 0] < -12) & (cen[:, 0] > -160+DX) & (np.abs(cen[:, 1]-14) < 82)); V, F = seen(V, F[keep], SW, 690); cl2 = B.obj("KN_clouds2", B.mesh("KN_clouds2", V, F, [cl.data.materials[0]])); B.show(cl2, SW+1, None)
V, F, at = cached("valley", L.valley); zq = V[F][..., 2]; xq = V[F][..., 0].mean(1); yq = V[F][..., 1].mean(1); F = F[~((np.ptp(zq, axis=1) > 1.6) & (np.abs(xq-EDGE) < 1.2) & (np.abs(yq-14) < 70))]; V, F = seen(V, F, SW, 690); vo = B.obj("KN_valley", B.mesh("KN_valley", V, F, [snow])); B.show(vo, SW+1, None)
V, F, at = cached("cliff", L.cliff); V, F = seen(V, F, 500, 690); co = B.obj("KN_cliff", B.mesh("KN_cliff", V, F, [M.cliff()])); B.show(co, SW+1, None)
ms = []; tops = []; peak = []
for v in range(3): V, F, at = cached("massif%d" % v, L.massif, 1+v); peak.append(np.asarray(V)[np.argmax(np.asarray(V)[:, 2])]); ms.append(B.mesh("KN_massif%d" % v, V, F, [snow]))
for k in range(26):
    a = k/26*2*math.pi+g.uniform(-.08, .08); d = g.uniform(120, 230); o = B.obj("KN_mt%d" % k, ms[k % 3], loc=(math.cos(a)*d, math.sin(a)*d+7, g.uniform(-14, -4)), rot=(0, 0, g.uniform(0, 6.28)), scale=g.uniform(.7, 1.35))
    ang = math.degrees(math.acos(max(-1, min(1, (math.cos(a)*SUN[0]+math.sin(a)*SUN[1])/math.hypot(*SUN[:2])))))
    if ang < 13: o.location.x *= 1.5; o.location.y *= 1.5; o.scale = (.7,)*3
    if math.cos(a) < -.35 and abs(math.sin(a)*d+7-14) < 90: B.show(o, None, SW)
    elif ang < 75: r_ = o.rotation_euler.z; p_ = peak[k % 3]*o.scale[0]; tops.append((o.location.x+p_[0]*math.cos(r_)-p_[1]*math.sin(r_), o.location.y+p_[0]*math.sin(r_)+p_[1]*math.cos(r_), o.location.z+p_[2], o.scale[0]))
# ---------------------------------------------------------------- the knight, the burst, the horse
BURST = 452; kp = knight.build("w", 0, "KN_piece"); kp.scale = (PK,)*3; B.show(kp, None, BURST-1)
for f, v in ((436, 0), (451, 1.)): army.set_crack(kp, v, f)
for f, v in ((436, 0), (445, .25), (451, 1.6)): army.set_glow(kp, v, f)
me = knight.mesh("w", 0); me.calc_loop_triangles(); V = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); F = np.array([t.vertices[:] for t in me.loop_triangles])
sh = Sh.shatter("KN_shell", V, F, [army.stone("w", 0, "rest"), army.inlay("w", 0), army.inside("w", 0, "rest")], np.zeros(len(F), int), 74, .026, (0, 0, .30), [(BURST-1, 0), (BURST+3, .26), (BURST+8, .42), (BURST+18, .58), (BURST+26, .92), (BURST+44, 1.9)], [(BURST+8, 0), (BURST+18, .02), (BURST+26, .16), (BURST+44, 1.6)], None, seed=8, rng=(.45, 1.35), near=.34, bias=(0, 0, .12)); sh.scale = (PK,)*3
B.show(sh, BURST, BURST+44); army.set_glow(sh, .5, BURST); army.set_glow(sh, .06, BURST+12)
hm = [army.marble(0, "rest"), army.inlay("w", 0), army.inside("w", 0, "rest"), knight.head_material("w", 0, "rest"), knight.pupil()]; RS = .72/1.888
me = B.mesh("KN_horse", K.V, K.F, hm, mi=K.MI, attrs=dict(army_rest=K.V*RS)); me.uv_layers.new(name="UVMap").data.foreach_set("uv", K.UV.ravel()); hs = B.obj("KN_horse", me); B.baked_mesh(hs, B.bake_obj("KN_hero_bake", np.load(os.path.join(WORK, "hero.npy"))), A.F0, A.F1, len(K.V)); md = hs.modifiers.new("sub", "SUBSURF"); md.levels = 0; md.render_levels = 1; B.show(hs, BURST, None)
SP = H.spec(); hv = np.load(os.path.join(WORK, "hero_hair.npy")); mn = B.obj("KN_mane", B.mesh("KN_mane", hv[0], H.faces(len(SP["l"])), [hm[0]], attrs=dict(army_rest=H.rest_attr(SP)*RS))); B.baked_mesh(mn, B.bake_obj("KN_hair_bake", hv), A.F0, A.F1, hv.shape[1]); md = mn.modifiers.new("sub", "SUBSURF"); md.levels = 0; md.render_levels = 1; B.show(mn, BURST, None)
lc = B.col("KN_lit", False); [lc.objects.link(o) for o in (hs, mn)]
def lamp(name, col_, coll, dirs, en):
    """soft light that only the horses receive. dirs, en: keys"""
    kl = bpy.data.lights.new(name, "SUN"); kl.color = col_; kl.angle = .30; ko = B.obj(name, kl); ko.rotation_mode = "QUATERNION"; ko.light_linking.receiver_collection = coll; kl.use_shadow = False          # the light comes up from the snow: the ground must not block it (a blocker collection does the same but costs 5 x the time)
    for f, d in dirs: ko.rotation_quaternion = Vector(d).to_track_quat("-Z", "Y"); ko.keyframe_insert("rotation_quaternion", frame=f)
    for f, e in en: kl.energy = e; kl.keyframe_insert("energy", frame=f)
lamp("KN_kicker", (1., .97, .965), lc, [(588, (.62, -.55, -.42)), (598, (.66, -.35, .55)), (613, (.64, -.35, .55)), (618, (.62, -.36, .58)), (622, (.70, -.46, .16)), (628, (.72, -.44, .10)), (634, (.70, -.40, .34)), (643, (.72, -.44, .16)), (655, (.72, -.52, -.30))], [(470, 0.), (490, .9), (520, 1.0), (590, 1.1), (600, 1.4), (618, 1.9), (624, 1.6), (634, 1.5), (645, 1.5), (690, 1.3)])
lamp("KN_rim", (1., .93, .86), lc, [(f, tuple(-(sun_dir(f)+np.array([-.10, .55, .10])))) for f in (590, 606, 624, 650)], [(588, 0.), (598, 6.5), (620, 7.), (650, 7.), (690, 5.)])
SV = np.load(os.path.join(WORK, "hero_strands.npy")); ns = SV.shape[1]//H.KN; cu = bpy.data.hair_curves.new("KN_threads"); cu.add_curves([H.KN]*ns); cu.position_data.foreach_set("vector", SV[0].ravel()); u_ = np.tile(np.linspace(0, 1, H.KN), ns); rn_ = np.repeat(np.random.default_rng(2).uniform(.7, 1.25, ns), H.KN); (cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", (.0115*rn_*(1-.86*u_**1.8)).astype(np.float32)); cu.materials.append(M.threads()); th = B.obj("KN_threads", cu); B.baked_mesh(th, B.bake_obj("KN_threads_bake", SV), A.F0, A.F1, SV.shape[1]); B.show(th, BURST, None); lc.objects.link(th)
for o in [kp, sh, hs, mn]: o["army_fine"] = 1.
# ---------------------------------------------------------------- the herd of snow, the powder, the blocks
lb = npz("lib"); cH = B.col("KN_herdlib", False); hsnow = M.powder("KN_horsesnow", "horse")
for k in range(kn_sim.NRUN): B.obj("KN_h%02d" % k, B.mesh("KN_h%02d" % k, lb["V"][k], lb["F"], [hsnow], attrs=dict(rest=lb["rest"], fade=lb["fade"])), cH)
h = npz("herd"); wf0 = np.arange(528, 691); ww = np.where(wf0 < 600, wf0, np.interp(wf0, np.array(kn_sim.WARP)[:, 0], np.array(kn_sim.WARP)[:, 1]))-528
def slow(a, near=False):
    """the herd hangs in the air while time stands still after the stamp (world time of WARP)"""
    t = np.minimum(ww, len(a)-1.001); i = np.floor(t).astype(int); q = (t-i).reshape(-1, *[1]*(a.ndim-1)); return a[np.minimum(np.round(t).astype(int), len(a)-1)] if near else (a[i]*(1-q)+a[i+1]*q).astype(np.float32)
hv_ = kn_sim.herd_seen(h); print("INFO herd in view", hv_.sum(), "of", len(hv_)); h = {k: slow(h[k][:, hv_], k in "IS") for k in "PRSID"}; B.show(B.baked_instances("KN_herd", cH, h["P"], h["R"], h["S"], h["I"], 528, 690, extra=dict(dis=h["D"])), 530, 668); lh_ = B.col("KN_lit_herd", False); lh_.objects.link(bpy.data.objects["KN_herd"]); lamp("KN_bounce", (.90, .89, 1.), lh_, [(588, (.72, -.3, .30)), (598, (.66, -.2, .70))], [(586, 0.), (596, .6), (618, .7), (630, .25), (655, 0.)]); lamp("KN_herdrim", (1., .90, .82), lh_, [(f, tuple(-(sun_dir(f)+np.array([-.10, .60, .05])))) for f in (586, 606, 624)], [(584, 0.), (596, 6.5), (640, 6.), (655, 0.)])
white, blue = M.icy("KN_ice_white", False), M.icy("KN_ice_blue", True); block = M.snow("KN_snowblock", False, 1.); cC = B.col("KN_blocklib", False); chip = M.chip(); Sh.blocks(cC, [block, block, chip, block, block, chip, block, block]); cS = B.col("KN_splinterlib", False); Sh.splinters(cS, [chip, white, chip, chip]); gl = M.glint()

import puffs as PF
def haze_(nt, sk): q = nt.nodes.new("ShaderNodeGroup"); q.node_tree = M.haze_group(); nt.links.new(sk, q.inputs[0]); return q.outputs[0]
pd = npz("puffs"); LK = dict(sun=tuple(sun_dir(585)), sun_energy=8.5, sun_color=(1., .60, .35), sky=(.17, .20, .36), haze=haze_)
def tame(o, k):
    """no bright rims (soap foam): strong light is compressed, the thin edge of every puff fades softly, and each puff has its own brightness kn_sh"""
    n = len(o.data.vertices); sh = pd[k+"_sh"] if k+"_sh" in pd else np.ones(n, np.float32); o.data.attributes.new("kn_sh", "FLOAT", "POINT").data.foreach_set("value", sh); t = bpy.data.objects[o.name+"_card"].data.materials[0].node_tree; N_ = t.nodes; em = next(q for q in N_ if q.type == "EMISSION"); mx = next(q for q in N_ if q.type == "MIX_SHADER")
    al = next(q for q in N_ if q.type == "MIX" and q.data_type == "FLOAT" and q.inputs[2].is_linked and q.inputs[2].links[0].from_node.type == "TEX_IMAGE" and q.inputs[2].links[0].from_node.image.name.startswith("puff_0")).outputs[0]
    def vm(op, a, b=None, sc=None):
        q = N_.new("ShaderNodeVectorMath"); q.operation = op; t.links.new(a, q.inputs[0])
        if b is not None: (t.links.new(b, q.inputs[1]) if isinstance(b, bpy.types.NodeSocket) else setattr(q.inputs[1], "default_value", b))
        if sc is not None: t.links.new(sc, q.inputs["Scale"])
        return q.outputs[0]
    def ma(op, a, b): q = N_.new("ShaderNodeMath"); q.operation = op; t.links.new(a, q.inputs[0]); (t.links.new(b, q.inputs[1]) if isinstance(b, bpy.types.NodeSocket) else setattr(q.inputs[1], "default_value", b)); return q.outputs[0]
    at = N_.new("ShaderNodeAttribute"); at.attribute_type = "INSTANCER"; at.attribute_name = "kn_sh"; c = em.inputs[0].links[0].from_socket; c = vm("DIVIDE", c, vm("ADD", vm("DIVIDE", c, (.95, .82, .86)), (1., 1., 1.))); cool = N_.new("ShaderNodeMix"); cool.data_type = "RGBA"; t.links.new(at.outputs["Fac"], cool.inputs[0]); cool.inputs[6].default_value = (1.00, 1.02, 1.90, 1); cool.inputs[7].default_value = (1.45, 1.42, 1.42, 1); t.links.new(vm("SCALE", vm("MULTIPLY", c, cool.outputs[2]), None, at.outputs["Fac"]), em.inputs[0])
    t.links.new(ma("MULTIPLY", mx.inputs[0].links[0].from_socket, ma("POWER", al, .9)), mx.inputs[0]); return o
def soft_end(o, e):
    """a puff never reaches the last ages of the atlas: there it is only a thin ring (soap bubbles in the sky)"""
    N_ = bpy.data.objects[o.name+"_card"].data.materials[0].node_tree.nodes
    for n in N_:
        if n.type == "TEX_IMAGE" and n.image.name.startswith("puff_1"): n.interpolation = "Linear"          # light from behind: soft anyway, a third cheaper
    for n in N_:
        if n.type == "MIX" and n.data_type == "FLOAT" and not n.inputs[3].is_linked and n.inputs[3].default_value == 1. and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type == "MATH" and n.inputs[0].links[0].from_node.operation == "POWER": n.inputs[3].default_value = e; return o
    raise SystemExit("soft_end: node not found")
WF = np.arange(380, 692); WC = np.interp(WF, np.array(kn_sim.WARP)[:, 0], np.array(kn_sim.WARP)[:, 1]); WC = np.where(WF < 600, WF, WC)
SK = (.40, .38, .50); END = dict(wall=.64, spill=.64, mist=.72, plume=.72)
def cloud(k, a, b, **kw): return B.show(tame(soft_end(PF.puffs("KN_"+k, cam, kind="snow", **{q: pd[k+"_"+q] for q in ("pos", "v", "born", "life", "s0", "s1")}, **{**LK, **dict(frames=WF, clock=WC), **kw}), END.get(k, .54)), k), a, b)
cloud("wall", 520, 690, density=.66, a0=.34, drag=.045, near=1.6); cloud("spray", 534, 660, sky=SK, density=.42, a0=.44, drag=.07, stretch=2.1, near=3.); cloud("low", 520, 652, sky=SK, density=.46, a0=.45, drag=.05, stretch=1.5, near=1.2); cloud("trail", 528, 668, sky=SK, density=.48, a0=.40, drag=.05, stretch=1.6, near=4.5); cloud("spill", 580, 690, density=.80, a0=.30, drag=.02, stretch=1.3, near=1.6); cloud("hit", 480, 580, sky=SK, density=.36, a0=.40, drag=.08, near=1.2)
gp = np.random.default_rng(31); pl = [[] for _ in range(6)]                                       # snow banners blown off the far summits, lit from behind
for x, y, z, q in tops: m = 34; pl[0].append(np.stack([x+gp.normal(0, 1.2, m), y+gp.normal(0, 1.2, m), z-gp.uniform(.2, 2.2, m)*q], -1)); pl[1].append(np.stack([gp.normal(0, .02, m), gp.uniform(.14, .30, m), gp.uniform(-.005, .035, m)], -1)); pl[2].append(gp.uniform(300, 690, m)); pl[3].append(gp.uniform(70, 120, m)); pl[4].append(gp.uniform(2., 3.4, m)); pl[5].append(gp.uniform(9, 15, m))
pd.update({"plume_"+q: np.concatenate(v).astype(np.float32) for q, v in zip(("pos", "v", "born", "life", "s0", "s1"), pl)}); print("INFO banners on", len(tops), "summits"); cloud("plume", 380, 690, density=.34, a0=.5, drag=.004, stretch=1.7, near=20.)
cloud("mist", 380, 690, density=.20, a0=.62, drag=.05, near=3., spin=0.)
B.show(B.emitter("KN_blocks", npz("chunks"), cC, k=.010, warp=[(380, 380.)]+kn_sim.WARP), 480, 690); B.show(B.emitter("KN_grains", npz("specks"), mat=gl, k=.045, warp=[(380, 380.)]+kn_sim.WARP), 480, 690); B.emitter("KN_needles", npz("crystals"), mat=gl, k=.001)
# ---------------------------------------------------------------- the forest, the black sentinels
cF = B.col("KN_firlib", False); fm = [M.needles(), M.flat("KN_bark", (.035, .024, .018), .8), block]
for k in range(4): V, F, m = kn_tree.fir(1+k); B.obj("KN_fir%d" % k, B.mesh("KN_fir%d" % k, V, F, fm, mi=m, smooth=False), cF)
t = npz("trees"); B.show(B.baked_instances("KN_forest", cF, t["P"], t["R"], t["S"], t["I"], 526, 606), SW+1, None); B.show(B.baked_instances("KN_forest_far", cF, t["fP"], t["fR"], t["fS"], t["fI"], 1, 1), SW+1, None)
gd = npz("guards")
for q in gd["G"]:
    k, x, y, z, sc, hit, tw = q; o = piece(str(gd["kinds"][int(k)])).build("b", 0, "KN_guard%02d" % int(k)); o.scale = (float(sc),)*3; o.location = (x, y, z); o.rotation_mode = "XYZ"; o.rotation_euler = (0, 0, -math.pi/2+tw)
    for f, a, dx, dz in ((hit, 0, 0, 0), (hit+3, 16, -.5, .1), (hit+7, 58, -2.2, .1), (hit+12, 98, -4.6, -.7), (hit+22, 118, -7.5, -5.0)): o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Matrix.Rotation(-math.radians(a), 3, "Y").to_quaternion() @ Matrix.Rotation(-math.pi/2+tw, 3, "Z").to_quaternion(); o.location = (x+dx, y, z+dz+dx*SG*.9); o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    o["army_fine"] = 1.; B.show(o, 500, hit+22)
# ---------------------------------------------------------------- the lake and the pawn
t = npz("tiles"); cT = B.col("KN_tilelib", False); NV = 4; W_ = kn_sim.WARP
for kd in (0, 1):
    for v in range(NV): V, F, fan = Sh.tile_data(v+kd*NV); B.obj("KN_tile%d" % (kd*NV+v), B.mesh("KN_tile%d" % (kd*NV+v), V, [F, fan], [(white, blue)[kd]], sharp=math.radians(40)), cT)
TT, n = t["P"].shape[:2]; idx = np.tile(t["kind"]*NV+np.random.default_rng(3).integers(0, NV, n), (TT, 1)).astype(np.float32); B.show(B.baked_instances("KN_tiles", cT, t["P"], t["R"], t["S"], idx, kn_sim.TF0, kn_sim.TF1), SW+1, None)
gi = np.arange(-26, 10); gj = np.arange(-20, 21); H_ = {tuple(q): f for q, f in zip(t["ij"], t["hit"])}; gr0 = math.hypot(*kn_sim.GIJ); wz = np.array(W_); H_[kn_sim.GIJ] = float(np.interp(kn_sim.HIT_+gr0*1.15, wz[:, 1], wz[:, 0]))
V, F, ht = [], [], []
for i in gi:
    for j in gj: x0, y0 = PAWN[0]+(i-.5)*TILE, PAWN[1]+(j-.5)*TILE; k = len(V); V += [(x0, y0, LAKE), (x0+TILE, y0, LAKE), (x0+TILE, y0+TILE, LAKE), (x0, y0+TILE, LAKE)]; F.append((k, k+1, k+2, k+3)); ht.append(H_.get((i, j), 9999.))
me = B.mesh("KN_sheet", V, np.array(F), [blue], smooth=False); me.attributes.new("hit", "FLOAT", "FACE").data.foreach_set("value", np.array(ht, np.float32)); so_ = B.obj("KN_sheet", me); B.cut_after(so_); B.show(so_, SW+1, None)
mw, nw = M.begin("KN_water"); pw = nw("ShaderNodeNewGeometry", out=None).outputs["Position"]; dw = nw("ShaderNodeVectorMath", pw, tuple(PAWN), operation="DISTANCE", out=None).outputs[1]; ev = nw("ShaderNodeValue", out=None)
for f, k in ((621, 0), (624, 26), (628, 20), (638, 15), (650, 6), (690, 3)): ev.outputs[0].default_value = k; ev.outputs[0].keyframe_insert("default_value", frame=f)
em = nw("ShaderNodeEmission", (1., .20, .035), nw.mul(ev.outputs[0], nw.m("POWER", nw.mr(dw, 11., 0., 0., 1., "LINEAR"), 2.2), nw.mr(nw.noise(pw, .9, 6., .65), .36, .66, .05, 1.5))); M.finish(mw, nw, nw("ShaderNodeAddShader", nw("ShaderNodeBsdfPrincipled", Base_Color=(.004, .014, .022, 1), Roughness=.05, Normal=nw.bump(nw.noise(pw, 1.6, 4.), .5, .15)), em)); mw["cw_real_light"] = True
wz_ = LAKE-1.32; w = B.obj("KN_water", B.mesh("KN_water", [(PAWN[0]-68, -40, wz_), (EDGE+3, -40, wz_), (EDGE+3, 70, wz_), (PAWN[0]-68, 70, wz_)], [[(0, 1, 2, 3)]], [mw])); B.show(w, SW+1, None)
bp = piece("pawn").build("b", 0, "KN_pawn"); bp.scale = (PK,)*3; bp.location = PAWN; B.show(bp, SW+1, None)
for f in range(A.TOUCH, 664): sinkz = min(0., A.hoof(f)[2]-(LAKE+5.5)+.12) if f <= A.HIT+1 else -5.55-2.4*float(ss(626, 652, f)); bp.location.z = LAKE+sinkz; bp.keyframe_insert("location", frame=f)
for f, v in ((A.TOUCH-1, 0), (A.TOUCH+1, 1.)): army.set_crack(bp, v, f)
for f, v in ((A.TOUCH-1, .3), (A.TOUCH+2, 3.)): army.set_glow(bp, v, f)
cr = npz("crown"); co_ = B.obj("KN_crown", B.mesh("KN_crown", cr["P"][0], cr["F"], [M.splash()])); B.baked_mesh(co_, B.bake_obj("KN_crown_bake", cr["P"]), kn_sim.CF0, kn_sim.CF1, cr["P"].shape[1]); B.show(co_, 623, kn_sim.CF1)
B.show(B.emitter("KN_s_ice", npz("s_ice"), cS, k=.02, warp=W_), 621, 690); cloud("stamp", 621, 690, density=.30, a0=.50, drag=.12, near=2.6, ground=LAKE+.02, stretch=1.3); B.show(B.emitter("KN_s_drops", npz("s_drops"), mat=M.glint("KN_drops", (.75, .93, .97), .7), k=.02, warp=W_), 621, 690)
# ---------------------------------------------------------------- the gate: one square of the ring turns to us and opens
rt, win, rim = gate.add_gate(691, kn_cam.GATE, kn_cam.GSIZE, normal=-kn_cam.GV, up=(0, 0, 1), rim=None, cam=cam); V, F = Sh.frame_data(kn_cam.GSIZE, .30, .55); fr_ = B.obj("KN_gateframe", B.mesh("KN_gateframe", V, F, [white], sharp=math.radians(38))); fr_.parent = rt
h1 = float(np.interp(kn_sim.HIT_+gr0*1.15, wz[:, 1], wz[:, 0])); q1 = rt.rotation_quaternion.copy(); up_ = Vector((0, 0, 1)); tan = (q1 @ Vector((0, 0, 1))); q0 = tan.rotation_difference(up_) @ q1; p0 = Vector((*(PAWN[:2]+np.array(kn_sim.GIJ)*TILE), LAKE+.02)); p1 = Vector(kn_cam.GATE)
for f in range(int(h1)-1, 662):
    k = float(ss(638, 660, f)); k = k+.05*math.sin(k*math.pi)*float(ss(645, 655, f)); e = f-h1; b = .16*math.exp(-max(0, e)/9)*math.sin(max(0, e)*.5) if e > 0 else 0; rt.location = p0.lerp(p1, k)+Vector((0, 0, b+1.1*math.sin(math.pi*min(1, k))*.5)); rt.rotation_quaternion = q0.slerp(q1, k); rt.keyframe_insert("location", frame=f); rt.keyframe_insert("rotation_quaternion", frame=f)
lid = Sh.plates("KN_lid", kn_cam.GSIZE/2-.006, 30, .30, [M.icy("KN_ice_top_w", False, 1.), M.icy("KN_ice_side_w", False, 0.)], 12, [(652, 0), (653, .008), (658, .030), (660, .08), (662, .30), (666, 1.0), (674, 2.6), (690, 5.)], [(661, 0), (690, 0)], [(659, 0), (663, .4), (690, 3.6)], power=1.5); lid.parent = rt; B.show(lid, 653, 688)
V, F, fan = Sh.tile_data(21, h=kn_cam.GSIZE/2+.01, thick=.40, chip=.3); lid0 = B.obj("KN_lid0", B.mesh("KN_lid0", V, [F, fan], [white], sharp=math.radians(40))); lid0.parent = rt; B.show(lid0, int(h1)+1, 652)
mg, ng = M.begin("KN_seep"); gv = ng("ShaderNodeValue", out=None)
for f, k in ((652, 3), (655, 7), (660, 22), (664, 0)): gv.outputs[0].default_value = k; gv.outputs[0].keyframe_insert("default_value", frame=f)
M.finish(mg, ng, ng("ShaderNodeEmission", (1., .58, .20), gv.outputs[0]), haze=False); hh = kn_cam.GSIZE/2-.01; sp0 = B.obj("KN_seep", B.mesh("KN_seep", [(-hh, -hh, -.24), (hh, -hh, -.24), (hh, hh, -.24), (-hh, hh, -.24)], [[(0, 1, 2, 3)]], [mg])); sp0.parent = rt; B.show(sp0, 653, 660)
for o in (fr_,): B.show(o, int(h1)+1, None)
gate.add_debris(cam, 421, M.icy("KN_debris", False), .5, kind="chunk")
look.apply(s, "knight"); print("INFO built in %.0fs" % (time.time()-T0), len(bpy.data.objects), "objects", flush=True)
if "--save" in sys.argv or os.environ.get("KN_SAVE"):
    out = os.path.join(HERE, "knight_dev.blend"); bpy.ops.wm.save_as_mainfile(filepath=out, compress=False); print("OUT", out, "%.0f MB" % (os.path.getsize(out)/2**20))
