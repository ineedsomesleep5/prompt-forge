"""The one scene of both worlds: board (frames 1-150) and king (1471-1800). Frame 1800 flows into frame 1. build("board"|"king")"""
import os, sys, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SH = r"{{FOLDER}}\shared"; sys.path[:0] = [SH, SH+r"\pieces", HERE]
import bpy, army, gate, look, game, bk_sky, bk_lands as L
from army import N, _vnoise, FIRE
from mathutils import Vector, Matrix, Quaternion, Euler
from math import pi, sin, cos
S = 10/army.SQUARE                                  # piece units -> scene units (a square is 10)
def sq(n): return np.array([("abcdefgh".index(n[0])-3.5)*10, (int(n[1])-4.5)*10, 0.])
SQ = [f+r for f in "abcdefgh" for r in "12345678"]
TY = dict(K="king", Q="queen", R="rook", B="bishop", N="knight", P="pawn")
sm = L.sm
def ease(x, p=2.): x = np.clip(x, 0, 1); return x**p/(x**p+(1-x)**p)

# which land lies where. light squares: S snow G glacier D desert W wheat L lagoon C cherry K cloud T terraces, dark: O ocean V volcano J jungle P pines N city X storm B basalt A amethyst
PLAN = """
G P T N L V C B
A W O S J D X K
T V C N K O L V
J S P G X W P T
C B D V W N L O
N G J S A K B D
K B D O C P T J
V W X L O S N G""".split()
ROWS = [PLAN[i*8:i*8+8] for i in range(8)]          # first row = rank 8, a..h
def code(n): return ROWS[8-int(n[1])]["abcdefgh".index(n[0])]
for n_ in SQ: assert (code(n_) in L.LIGHT) == game.light(n_), (n_, code(n_))
FLAT = set(game.GAME[0]) | set(game.GAME[-1]) | {"e4", "e5"}            # burned squares
def var(n): return "f" if n[1] in "18" else ("s" if n[1] in "27" or n in ("e4", "e5") else "p")

def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c
def obj(name, me, c, loc=(0, 0, 0), scale=1.): o = bpy.data.objects.new(name, me); coll(c).objects.link(o); o.location = loc; o.scale = (scale,)*3; return o
def key(o, path, frames, vals, index=None, interp=1):
    """fast linear keys. vals (n,) or (n, k)"""
    ad = o.animation_data or o.animation_data_create(); act = ad.action or bpy.data.actions.new("BD_"+o.name[:40]); ad.action = act; vals = np.asarray(vals, float); vals = vals[:, None] if vals.ndim == 1 else vals; fr = np.asarray(frames, float)
    for k in range(vals.shape[1]):
        v = vals[:, k]; keep = np.ones(len(v), bool)
        if len(v) > 2: keep[1:-1] = (np.abs(v[1:-1]-v[:-2]) > 1e-7) | (np.abs(v[1:-1]-v[2:]) > 1e-7)
        fc = act.fcurve_ensure_for_datablock(o, path, index=(k if index is None else index)); fc.keyframe_points.clear(); fc.keyframe_points.add(int(keep.sum())); fc.keyframe_points.foreach_set("co", np.stack([fr[keep], v[keep]], -1).ravel()); fc.keyframe_points.foreach_set("interpolation", np.full(int(keep.sum()), interp, np.int32)); fc.update()
def prop(o, name, frames, vals): o[name] = float(vals[0]); key(o, '["%s"]' % name, frames, vals, 0)
def hide(o, spans, first, last):
    """visible only inside the spans [(a, b)]"""
    fr = np.arange(first, last+1); v = np.array([0. if any(a <= f <= b for a, b in spans) else 1. for f in fr])
    for p in ("hide_render", "hide_viewport"): key(o, p, fr, v, 0, 0)
def load(names, f):
    with bpy.data.libraries.load(os.path.join(r"{{FOLDER}}\worlds\board\cache", f)) as (a, b): b.meshes = [n for n in a.meshes if names(n)]
    return {m.name: m for m in b.meshes}

def fresh_materials():
    """the caches hold old copies of the materials: swap in the current shaders, so shader work needs no new cache"""
    n = 0
    for m in list(bpy.data.materials):
        nm = m.name; q = nm.split("_")
        if nm.startswith("ARMY_") and q[-1 if q[-1] != "rest" else -2].isdigit():
            rest = q[-1] == "rest"; q = q[:-1] if rest else q; lod = int(q[-1]); fn = getattr(army, "_".join(q[1:-1])); args = dict(coords="rest") if rest else {}
        elif nm.startswith("BD_") and nm[3:] in L.MATS: fn, lod, args = L.mat, nm[3:], {}
        else: continue
        m.name = "OLD_"+nm; new = fn(lod, **args); m.user_remap(new); bpy.data.materials.remove(m); n += 1
    print("FRESH materials", n)

# ---------------------------------------------------------------- shock ring: how a slab / piece at distance d moves, u = frames since the hit
def ring(u, d, amp, speed=2.3, fall=34.):
    t = u-d/speed; a = amp*np.exp(-d/fall); w = np.where(t > 0, np.sin(np.minimum(t, 60)*.42)*np.exp(-np.maximum(t, 0)*.115), 0.); return a*w*sm(0, 2.5, t)

OLD = bool(os.environ.get("BK_OLDCLOUDS"))
def clouds(T):
    """the sea of clouds the board floats over"""
    n = 520; r = np.concatenate([np.linspace(0, 260, 330), 260*np.exp(np.linspace(0, 1, n-330+1)[1:]*1.5)]); a = np.linspace(0, 2*pi, 641)[:-1]; R, A_ = np.meshgrid(r, a, indexing="ij"); X, Y = R*np.cos(A_), R*np.sin(A_)
    q = L.P3(X, Y)/46; w = L.P3(L.fbm(q*.8, 3, 1), L.fbm(q*.8+5, 3, 2)); b = L.fbm(q+w*.8, 4, 3); bi = np.abs(L._vnoise(q*2.3+w, 4))*.62+np.abs(L._vnoise(q*4.9+w, 5))*.34+np.abs(L._vnoise(q*10.3+w, 6))*.10+np.abs(L._vnoise(q*21., 7))*.03; Z = 21*b+25*(bi-.3)*(.45+.55*sm(-.35, .35, b))
    me = army.mesh("BD_cloudsea", L.P3(X, Y, Z).reshape(-1, 3), [L.grid(n, 640, True)], [cloud_mat()], None, True, None); o = obj("BD_cloudsea", me, "BD_env", (0, 0, -46 if OLD else -120)); g = np.random.default_rng(77)
    if not OLD:                                                                    # real volumes above a plain ground of cloud
        import bk_clouds; bk_clouds.volumes(T, None if T["world"] == "board" else 1702)
        if T["world"] == "board": o.visible_camera = False                         # this old ground only throws light: by day nobody may see it
        else: ob = obj("BD_cloudsea_day", me, "BD_env", tuple(o.location)); ob.visible_camera = False; ng = bk_clouds.NIGHT; hide(o, [(1543 if ng else 1400, 1694)], 1468, 1802); hide(ob, [(1695, 1802)]+[(1400, 1542)]*ng, 1468, 1802)
        return o
    banks = []; h = np.random.default_rng(91)                                       # sculpted cumulus banks lie on the sea, so that it is never a cloth
    for i in range(5): m = 8; c = np.stack([h.normal(0, .62, m), h.normal(0, .62, m), h.uniform(-.1, .22, m)], -1); V, F = L.cumulus(h, c, h.uniform(.42, .78, m), 700+i, 20, 3); banks.append(army.mesh("BD_bank_%d" % i, V, [F], [cloud_mat()], None, True, None))
    r_, i = 45., 0
    while r_ < 470:
        s_ = 9.5+max(r_-60, 0)*.075; k = int(2*pi*r_/(s_*1.75)); a0 = h.uniform(0, 6.3)
        for j in range(k):
            a_ = a0+(j+h.uniform(-.35, .35))/k*2*pi; q_ = r_+h.uniform(-.5, .5)*s_; y_ = int(np.argmin(np.abs(r-q_))); z_ = -46+float(Z[y_, int(a_/(2*pi)*640) % 640]); w_ = s_*h.uniform(.65, 1.35); z_ = min(z_+.12*w_, (-7 if q_ > 62 else -11)-1.05*w_ if q_ < 130 else 40); b_ = obj("BD_bank%04d" % i, banks[int(h.integers(5))], "BD_env", (q_*cos(a_), q_*sin(a_), z_)); b_.scale = (w_, w_, w_*h.uniform(.8, 1.15)); b_.rotation_euler = (0, 0, h.uniform(0, 6.3)); i += 1
        r_ += s_*1.35
    print("BANKS", i)
    for i in range(17):                                                             # towers that stand across the horizon
        a = pi*((.04+.30*i/8) if i < 9 else (.66+.34*(i-9)/8))+g.normal(0, .04); r = g.uniform(300, 560); s_ = r/11*g.uniform(.7, 1.3); m = 9; t = np.linspace(0, 1, m); c = np.stack([g.normal(0, .8, m)*(1.4-t), g.normal(0, .8, m)*(1.4-t), t*1.5-.3], -1); V, F = L.cumulus(g, c, .95-.45*t, 300+i, 20, 2); tm = army.mesh("BD_tower_%d" % i, V, [F], [cloud_mat()], None, True, None); obj("BD_tower_%d" % i, tm, "BD_env", (r*cos(a), r*sin(a), -42), s_)
    return o
def haze(n, col, start=90., full=640., amount=1., strength=1.):
    """distance haze as a surface mix (cheap): fades to the sky colour of the horizon"""
    c = n("ShaderNodeCameraData", out=1); return n.mul(n.mr(c, start, full, 0., amount, "LINEAR"), strength)
def cloud_mat():
    m, n = army._begin("BD_cloudsea")
    if n is None: return m
    P = n("ShaderNodeNewGeometry", out=None).outputs["Position"]; a = n.noise(P, .16, 4., .62); k = m.node_tree.nodes.new("ShaderNodeValue"); k.name = "BD_DAY"; k.outputs[0].default_value = 1.
    s = n("ShaderNodeBsdfPrincipled", Base_Color=n.mix(k.outputs[0], (.045, .052, .080), (.86, .80, .80)), Roughness=1., Specular_IOR_Level=0., Emission_Color=n.mix(n.mx(n.mul(n.mr(n.v("LENGTH", P).node.outputs[1], 112., 34.), n.mr(a, .35, .75, .12, 1.), n.mr(n("ShaderNodeSeparateXYZ", P, out=2), -13., -40., .10, 1.)), n.mul(n.mr(n.v("LENGTH", P).node.outputs[1], 520., 90.), n.mr(n("ShaderNodeSeparateXYZ", P, out=2), -16., -46.), n.mr(a, .35, .70, .05, .60))), (.011, .015, .029), (.20, .016, .0012)), Emission_Strength=n.sub(1., k.outputs[0])); h = haze(n, None); q = n("ShaderNodeGroup", out=None, node_tree=bk_sky.sky_group(True)); n.put(q.inputs[0], n.v("SCALE", n("ShaderNodeNewGeometry", out=None).outputs["Incoming"], None)); q.inputs[0].links[0].from_node.inputs["Scale"].default_value = -1.; e = n("ShaderNodeEmission", Color=q.outputs[0], Strength=1.)
    army._end(n, n("ShaderNodeMixShader", h, s, e)); return m

# ---------------------------------------------------------------- the board
def slabs(lands, world):
    out = {}; g = np.random.default_rng(64)
    for n in SQ:
        c = code(n); v = var(n); o = obj("BD_slab_"+n, lands["BD_%s_%s" % (L.NAMES[c], v)], "BD_slabs", sq(n)); rot = int(g.integers(4))*(n != "e5"); out[n] = o; o["code"] = c; o["turn"] = rot*pi/2; o.rotation_euler = (0, 0, rot*pi/2)
        if c == "O": o.rotation_euler = (0, 0, 0); o["turn"] = 0.
    return out
def slab_keys(o, n, frames, z, tx, ty):
    """z lift and a tilt (tx about x, ty about y) on top of the slab's own quarter turn"""
    p = sq(n); fr = np.asarray(frames); key(o, "location", fr, np.stack([np.full(len(fr), p[0]), np.full(len(fr), p[1]), z], -1)); E = np.empty((len(fr), 3)); prev = Euler((0, 0, o["turn"]))
    for i in range(len(fr)): prev = (Matrix.Rotation(ty[i], 3, "Y")@Matrix.Rotation(tx[i], 3, "X")@Matrix.Rotation(o["turn"], 3, "Z")).to_euler("XYZ", prev); E[i] = prev
    key(o, "rotation_euler", fr, E)
def face(piece): return 0. if piece[0] == "w" else pi      # white looks to +y
def build(world, lands=None, save=None):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; T = dict(lands=load(lambda n: n.startswith("BD_"), "lands.blend"), pieces=load(lambda n: True, "pieces.blend"), world=world, s=s); fresh_materials(); T["sky"] = bk_sky.setup(s, 1.); T["clouds"] = clouds(T); T["slabs"] = slabs(T["lands"], world)
    cam = bpy.data.objects.new("BD_cam", bpy.data.cameras.new("BD_cam")); s.collection.objects.link(cam); s.camera = cam; cam.data.sensor_width = 36; cam.data.lens = 24; cam.data.clip_start = .05; cam.data.clip_end = 9000; T["cam"] = cam
    m = __import__("bk_"+world); m.run(T); look.apply(s, world)
    if world == "board": import bk_k; bk_k.run(T)                                    # soft cloud squares from frame 20 on
    dead = []                                                                       # designs and shards nobody uses cost memory only
    for me in bpy.data.meshes: me.use_fake_user = False
    dead = [me for me in bpy.data.meshes if me.users == 0]; k = sum(len(me.polygons) for me in dead); bpy.data.batch_remove(dead); print("PURGED %d meshes, %.2f M faces, left %.2f M" % (len(dead), k/1e6, sum(len(me.polygons) for me in bpy.data.meshes)/1e6))
    for nt in [m.node_tree for m in bpy.data.materials if m.node_tree]+[g for g in bpy.data.node_groups]:       # one clock for all moving textures
        k = nt.nodes.get("BD_TIME")
        if k:
            a, b = (-3, 153) if world == "board" else (1468, 1803); off = 0 if world == "board" else -1800
            for f in (a, b): k.outputs[0].default_value = f+off; k.outputs[0].keyframe_insert("default_value", frame=f)
            for c in gate.fcurves(nt):
                for q in c.keyframe_points: q.interpolation = "LINEAR"
    return T
