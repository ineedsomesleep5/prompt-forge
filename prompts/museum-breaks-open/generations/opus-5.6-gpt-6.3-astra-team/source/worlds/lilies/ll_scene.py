r"""LILIES world (4), frames 931-1200, plates 901-930. Builds worlds\lilies\lilies.blend (dev: lilies_dev.blend). Run through the queue."""
import bpy, os, sys, math, json, time
import numpy as np
T0 = time.time(); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); PUB = LL_PUB; sys.path[:0] = [os.path.join(HERE, "pub") if PUB else HERE, os.path.join(ROOT, "shared")]
import ramgate; ramgate.enter(heavy=False)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
import gate, look, ll_geo as G, ll_time as T, ll_mat as B, ll_fx as FX
from gate import E, put, node, out, vec, vm, xyz
R = np.random.default_rng(5); pi = math.pi
def coll(n, lib=False):
    c = bpy.data.collections.new("LL_"+n); sc.collection.children.link(c); c.hide_render = c.hide_viewport = lib; return c
C_LIB, C_A, C_B, C_X = coll("lib", True), coll("garden"), coll("dream"), coll("rig")
mesh, put_attr = FX.mesh, FX.put_attr
def obj(name, me, col, parent=None, loc=(0, 0, 0), scale=1.): o = bpy.data.objects.new("LL_"+name, me); col.objects.link(o); o.parent = parent; o.location = loc; o.scale = (scale,)*3; return o
def show(o, a=None, b=None):
    """visible only from frame a to b"""
    for f, h in (((a-1, True), (a, False)) if a else ())+(((b, False), (b+1, True)) if b else ()): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    return o
def lib(name, meshes):
    """collection of instance sources, picked by index"""
    c = bpy.data.collections.new("LL_lib_"+name); C_LIB.children.link(c)
    for i, me in enumerate(meshes): o = bpy.data.objects.new("LL_%s_%02d" % (name, i), me); c.objects.link(o); o.visible_shadow = name not in ("dewdome", "rill", "fly", "flake", "glow", "shaft", "bubble", "pollen", "thread")
    return c
def gn(name):
    g = bpy.data.node_groups.new("LL_"+name, "GeometryNodeTree"); g.is_modifier = True
    for io in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=io, socket_type="NodeSocketGeometry")
    return g, node(g, "NodeGroupInput"), node(g, "NodeGroupOutput")
def ga(g, n, t="FLOAT"): return out(node(g, "GeometryNodeInputNamedAttribute", {"Name": n}, data_type=t))
def fr(g): return out(node(g, "GeometryNodeInputSceneTime"), "Frame")
def scatter(name, src, P, rot, size, kind, where, parent=None, anim=None, **attrs):
    """instances on points. anim(g, frame, position, rotation, scale, index) -> the same four, changed"""
    n = len(P); me = bpy.data.meshes.new("LL_"+name); me.vertices.add(n); me.vertices.foreach_set("co", np.asarray(P, "f").ravel()); rot = np.asarray(rot, float); rot = np.stack([0*rot, 0*rot, rot], 1) if rot.ndim == 1 else rot; size = np.asarray(size, float); size = np.repeat(size[:, None], 3, 1) if size.ndim == 1 else size
    for k, v in dict(rot=rot, size=size, kind=np.asarray(kind).astype(int), **attrs).items(): put_attr(me, k, v)
    g, gi, go = gn(name); ci = node(g, "GeometryNodeCollectionInfo", {"Collection": src, "Separate Children": True, "Reset Children": True}); q = [out(node(g, "GeometryNodeInputPosition")), ga(g, "rot", "FLOAT_VECTOR"), ga(g, "size", "FLOAT_VECTOR"), ga(g, "kind", "INT")]
    pts = E(g, gi.outputs[0])
    if anim: p0 = q[0]; q = list(anim(g, fr(g), *q)); pts = out(node(g, "GeometryNodeSetPosition", {"Geometry": pts, "Position": q[0]}))
    io = node(g, "GeometryNodeInstanceOnPoints", {"Points": pts, "Instance": out(ci), "Pick Instance": True, "Instance Index": q[3], "Rotation": q[1], "Scale": q[2]}); g.links.new(io.outputs[0], go.inputs[0])
    o = obj(name, me, where, parent); o.modifiers.new("scatter", "NODES").node_group = g; return o

# ------------------------------------------------------------------ rig
A_ROOT, B_ROOT = [bpy.data.objects.new("LL_%s_root" % n, None) for n in "AB"]; [C_X.objects.link(o) for o in (A_ROOT, B_ROOT)]; A_ROOT.rotation_euler = (0, pi, 0); B_ROOT.scale = (-1, 1, 1)
cd = bpy.data.cameras.new("LL_cam"); cam = bpy.data.objects.new("LL_cam", cd); C_X.objects.link(cam); sc.camera = cam; cd.clip_start = .002; cd.clip_end = 3000; gate.bake_camera(cam, T.camera(gate), 899, 1203)
sc.world = sc.world or bpy.data.worlds.new("LL_world"); B.sky(sc.world)
MP = [B.petal(), B.sepal(), B.gold_petal("filament"), B.gold_petal("anther")]; M_PAD, M_PADG, M_PADX = B.pad(), B.pad(False), B.pad(True, True); M_DROP, M_THREAD = B.water_glass(), B.water_thin(.30); M_W, M_TW, M_GR, M_BARK = B.willow(), B.twig(), B.grass(), B.bark(); M_BR = [B.paint(), B.paint(True)]

# ------------------------------------------------------------------ libraries
L_FL = lib("flower", [mesh("fl%d" % i, G.flower_static(20+i, t, n, 17, 9, 40), MP) for i, (t, n) in enumerate(((1., 26), (.92, 24), (.80, 28), (.66, 24), (.46, 22), (.18, 20)))])
L_PADG = lib("padg", [mesh("padg%d" % i, G.pad(40+i, 18, 150, rim=.035+.02*(i % 3), holes=3), [M_PADG]) for i in range(8)]); L_PAD = lib("pad", [mesh("pad%d" % i, G.pad(60+i, 14, 110, rim=.05+.02*(i % 3), holes=3), [M_PAD]) for i in range(7)])
NU = 6; L_WIL = lib("willow", [mesh("wil%d_%d" % (u, i), G.willow_strand(80+i, 3.3+.25*i, 135, 2, up=u/(NU-1)), [M_W, M_TW]) for u in range(NU) for i in range(6)])
L_TUFT = lib("tuft", [mesh("tuft%d" % i, G.tuft(100+i, 60, 1.25+.12*i, 1., .010+.002*(i % 2), 1.0), [M_GR]) for i in range(5)]+[mesh("iris%d" % i, G.tuft(120+i, 34, 1.0, .9, .019, .35, 7, True), [M_GR]) for i in range(3)])
L_DROP = lib("drop", [mesh("drop", G.sphere(), [M_DROP])]); L_DOME = lib("dome", [mesh("dome", G.dome(), [M_DROP])]); L_THR = lib("thread", [mesh("thr%d" % i, G.thread(140+i), [M_THREAD]) for i in range(4)])

# ------------------------------------------------------------------ A: the garden of Giverny (coordinates of the garden, z up)
def pond(x, y):
    """>0 on the water, distance to the bank in metres (rough)"""
    x, y = np.asarray(x, float), np.asarray(y, float); wl = np.interp(y, [-16, -7, -3, 0, 3, 7, 9.4], [9, 7.6, 6.2, 5.0, 4.6, 4.2, 2.6])+.25*np.sin(y*1.3); wr = np.interp(y, [-16, -7, -3, 0, 3, 7, 9.4], [9, 6.6, 5.4, 4.5, 3.7, 3.5, 2.2])+.25*np.sin(y*1.7+1); return np.minimum(np.minimum(x+wl, wr-x), 9.6+.35*np.sin(x*1.1)-y)
nx, ny = 150, 170; gx, gy = np.meshgrid(np.linspace(-34, 34, nx), np.linspace(-18, 48, ny), indexing="ij"); d = -pond(gx, gy); z = np.where(d > 0, .06+.42*(1-np.exp(-np.maximum(d, 0)/1.1))+.05*np.sin(gx*2.1)*np.sin(gy*1.7), -1.2*(1-np.exp(d/1.2))-.02)
z = np.maximum(z, -.05); F = G.grid_faces(nx, ny)[:, ::-1]; F = F[(d.reshape(-1)[F] > -.25).any(1)]; bank = obj("bank", mesh("bank", [G.part(np.stack([gx, gy, z], -1).reshape(-1, 3), F)], [B.soil()]), C_A, A_ROOT)
FLW = np.array(json.load(open(os.path.join(HERE, "monet_flowers.json"))))
def place(n, sampler, radius, taken=None, tight=.80):
    """dart throwing with growing neighbour lists: sampler() -> (x, y), radius(x, y) -> r"""
    P = [] if taken is None else list(taken); cell = {}; cs = 2.*max([1e-3]+[p[2] for p in P]+[radius(*sampler()) for _ in range(60)]); [cell.setdefault((int(p[0]//cs), int(p[1]//cs)), []).append(p) for p in P]; k0 = len(P)
    for _ in range(n):
        x, y = sampler(); r = radius(x, y)
        if r <= 0: continue
        cx, cy = int(x//cs), int(y//cs)
        if any((x-q[0])**2+(y-q[1])**2 < ((r+q[2])*tight)**2 for i in (-1, 0, 1) for j in (-1, 0, 1) for q in cell.get((cx+i, cy+j), ())): continue
        p = (x, y, r); P.append(p); cell.setdefault((cx, cy), []).append(p)
    return np.array(P[k0:])
def bandmask(x, y): return math.sin(y*1.55+.6*math.sin(x*.55)+.8)*.6+math.sin(x*1.1+y*.7)*.30+math.sin(x*2.3-y*1.9)*.25          # groups of leaves with dark water between them, as in the picture
def rA(x, y):
    if pond(x, y) < .12 or bandmask(x, y) < (.30 if -2.5 < y+.25*math.sin(x*1.3) < -1.15 else -.12 if y < -4.3 else -.42) or math.hypot(x, (y+7.75)*1.0) < .85 or (abs(x) < .55 and y < -4.7): return 0
    return R.uniform(.040, .088)*(1.2 if y < -4.4 else 1.)
PA = place(60000, lambda: (R.uniform(-9, 9), R.uniform(-15, 9.5)), rA, [(f[0], f[1], .040) for f in FLW], .68); n = len(PA)
scatter("garden_pads", L_PADG, np.c_[PA[:, :2], R.uniform(.001, .012, n)], np.stack([R.normal(0, .025, n), R.normal(0, .025, n), R.uniform(0, 6.28, n)], 1), PA[:, 2], R.integers(0, 8, n), C_A, A_ROOT)
n = len(FLW); c = np.clip(FLW[:, 3:6], .02, 1); c = c/c.max(1, keepdims=True); sat = np.where((c[:, 1] < .93)[:, None], np.stack([np.full(n, .92), c[:, 1]**2.2*.80, c[:, 2]**1.8*.85], 1), np.array([.93, .90, .80])); ex = place(500, lambda: (R.uniform(-7, 7), R.uniform(-15, 8.5)), lambda x, y: .10 if pond(x, y) > .4 and (y < -6 or R.random() < .10) and math.hypot(x, y+7.75) > 1.1 and not (abs(x) < .6 and y < -4.4) else 0, [(f[0], f[1], .3) for f in FLW], 1.5)[:60]
PAL = np.array([(.92, .20, .36), (.94, .42, .52), (.94, .90, .84), (.95, .80, .36), (.78, .07, .22)]); m = len(ex); P = np.r_[np.c_[FLW[:, :2], np.full(n, .045)], np.c_[ex[:, :2], np.full(m, .045)]]; sz = np.r_[np.clip(FLW[:, 2]*2.0, .070, .115), R.uniform(.065, .10, m)]; k = np.r_[R.integers(1, 5, n), R.integers(0, 6, m)]
def unproj(f, u, v, z=.045):
    """point of the picture (0..1, from the upper left) -> point on the garden pond"""
    c, q, ln = T.camera(gate)(f)[:3]; d = q @ gate.Vector(((u-.5)*28.8/ln, (.5-v)*36/ln, -1)); c = gate.Vector((-c.x, c.y, -c.z)); d = gate.Vector((-d.x, d.y, -d.z)); return c+d*((z-c.z)/d.z)
XB = np.array([unproj(T.F_MATCH, u+R.normal(0, .028), v+R.normal(0, s_))[:2] for us, v0, s_, c_ in (((.10, .24, .33, .53, .66, .84, .93), .830, .017, 4), ((.13, .22, .36, .47, .58, .72, .86), .628, .007, 4)) for i_, u in enumerate(us) for v in [v0+s_*2.2*math.sin(i_*2.1+v0*9)] for _ in range(c_)]); mb = len(XB); P = np.r_[P, np.c_[XB, np.full(mb, .05)]]; sz = np.r_[sz, R.uniform(.070, .112, mb)]; k = np.r_[k, R.integers(1, 5, mb)]; cB_ = PAL[R.choice(5, mb, p=[.42, .24, .22, .02, .10])]
scatter("garden_flowers", L_FL, P, np.stack([R.normal(0, .16, n+m+mb), R.normal(0, .16, n+m+mb), R.uniform(0, 6.28, n+m+mb)], 1), sz, k, C_A, A_ROOT, col=np.r_[sat, PAL[R.integers(0, 5, m)], cB_])
R3 = np.random.default_rng(91); XM = np.array([unproj(T.F_MATCH, u, v)[:2] for u, v in zip(R3.uniform(.03, .97, 44), R3.choice([.600, .640, .665, .560], 44, p=[.35, .35, .2, .1])+R3.normal(0, .006, 44))]); XM = XM[[pond(x, y) > .3 for x, y in XM]]; mm_ = len(XM); print("BAND", mm_)
scatter("garden_flowers2", L_FL, np.c_[XM, np.full(mm_, .05)], np.stack([R3.normal(0, .16, mm_), R3.normal(0, .16, mm_), R3.uniform(0, 6.28, mm_)], 1), R3.uniform(.065, .105, mm_), R3.integers(1, 5, mm_), C_A, A_ROOT, col=PAL[R3.choice(5, mm_, p=[.44, .26, .12, .06, .12])])
POSTS = np.arange(-4, 5)*1.70+.27; ME_BR = mesh("bridge", G.bridge(3, posts=POSTS), M_BR); obj("bridge", ME_BR, C_A, A_ROOT); BB = show(obj("bridge_dream", ME_BR, C_B, B_ROOT), T.F_PEEK-1, 1040)
# banks: arching grasses and iris
L = []
for _ in range(6000):
    x, y = R.uniform(-9, 9), R.uniform(-9, 11); q = pond(x, y)
    if -1.3 < q < .10 and not (abs(y) < 1.1 and abs(x) < 6): L.append((x, y, max(.0, -q*.25)+.066))
L = np.array(L[:900]); n = len(L); print("GRASS", n, "garden pads", len(PA)); scatter("grasses", L_TUFT, L, np.stack([R.normal(0, .12, n), R.normal(0, .12, n), R.uniform(0, 6.28, n)], 1), R.uniform(.65, 1.25, n)*np.where(L[:, 1] > 7.5, .85, np.where(L[:, 1] > 1, .62, .8)), R.choice(8, n, p=[.17, .17, .17, .15, .12, .08, .07, .07]), C_A, A_ROOT)
# weeping willows
def tube(C, r, k=9): C = np.asarray(C, float); t = G.nrm(np.gradient(C, axis=0)); X = G.nrm(np.cross(t, [.31, .17, .93])); Y = np.cross(t, X); a = np.arange(k)/k*2*pi; return G.part((C[:, None]+(np.cos(a)[None, :, None]*X[:, None]+np.sin(a)[None, :, None]*Y[:, None])*np.asarray(r)[:, None, None]).reshape(-1, 3), G.grid_faces(len(C), k, wrap=True))
def weeping(name, seed, H, W, n, col, parent, loc, scale=1., anim=None, low=1.1, src=None):
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 14); w = r.uniform(0, 6, 4); zt = H*.50; tr = np.stack([.35*np.sin(t*3+w[0]), .35*np.sin(t*2.4+w[1]), t*zt-.3], 1); parts = [tube(tr, .26*(1.25-.6*t)+.18*np.exp(-t*14), 12)]; m = 36; tips = []; own = []
    for i in range(m):                                                                    # a dome of boughs, every bough carries a bunch of rods
        a = i*2.39996+r.normal(0, .15); ro = W*math.sqrt((i+.6)/m)*r.uniform(.88, 1.10); e_ = np.array([math.cos(a)*ro, math.sin(a)*ro, zt+(H-zt)*(1-min(1, ro/W/1.12)**2.3)*r.uniform(.86, 1.10)]); s = tr[int(r.integers(7, 14))]; c_ = s*.45+e_*.55+np.array([0, 0, (H-zt)*r.uniform(.30, .55)]); u = np.linspace(0, 1, 16)[:, None]; C = s*(1-u)**2+c_*2*u*(1-u)+e_*u*u; C = C+np.stack([np.sin(u[:, 0]*8+i), np.cos(u[:, 0]*7+i*2), 0*u[:, 0]], 1)*.07*u; parts.append(tube(C, (.085*(1-u[:, 0])**.8+.010), 7)); tips.append(C)
    tips = np.stack(tips); b = r.integers(0, m, n); P = tips[b, np.where(r.random(n) < .45, r.integers(3, 16, n), np.clip((16-np.abs(r.normal(0, 4.2, n))).astype(int), 5, 15))]+r.normal(0, 1, (n, 3))*np.array([.34, .34, .10])*W/4.6; lowr = r.random(n) < .34+.055*max(0, H-9.5); P[lowr, 2] = low+1.8+(P[lowr, 2]-low-1.8)*r.uniform(.25, .9, int(lowr.sum())); s = np.clip((P[:, 2]-low-r.uniform(0, 1.9, n)*r.random(n))/3.9, .40, 1.55)
    root = bpy.data.objects.new("LL_%s_root" % name, None); C_X.objects.link(root); root.parent = parent; root.location = loc; root.scale = (scale,)*3; obj(name+"_wood", mesh(name+"_wood", parts, [M_BARK]), col, root)
    return scatter(name+"_curtain", src or L_WIL, P, np.stack([r.normal(0, .07, n), r.normal(0, .07, n), r.uniform(0, 6.28, n)], 1), s, r.integers(0, 6, n), col, root, anim or sway, delay=r.uniform(0, 1, n))
def sway(g, f, p, rot, size, kind): w = ga(g, "delay")*6.28; return p, vm(g, "ADD", rot, vec(g, (f*.045+w).sin()*.030, (f*.037+w*1.7).sin()*.030, 0)), size, kind
for i, (x, y, H, W, n) in enumerate(((-5.4, 11.6, 13.5, 4.9, 1300), (-4.3, 15.0, 15.5, 4.7, 1200), (-11, 7.5, 9, 4.5, 600), (9.6, 13.6, 14.5, 4.5, 1200), (12, 8, 9, 4.2, 500), (-6.3, 6.6, 9.5, 4.6, 1300))): weeping("willow%d" % i, 200+i, H, W, n, C_A, A_ROOT, (x, y, .3), low=(2.5 if i == 5 else 1.1))
# broad-leaved trees and bushes behind, from the leaf scans of an earlier film
LIBT = r"D:\Blender Videos\eldermere\modules\trees_broadleaf\lib.blend"; TREES = {}
want = ["hazelbush_hero", "beech_young_hero", "oak_a_hero", "beech_b_hero", "thornbush_b_mid", "alder_b_mid"]
with bpy.data.libraries.load(LIBT, link=False) as (src, dst): have = [n for w in want for n in src.collections if n == "trees_broadleaf_"+w]; dst.collections = have
for c in dst.collections: TREES[c.name.replace("trees_broadleaf_", "").split(".")[0]] = [o for o in c.objects if o.type == "MESH"][0]
for o in TREES.values():                                                                  # roots end in the ground: nothing may stick through the mirror into the dream
    q = np.empty(len(o.data.vertices)*3, "f"); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); print("ROOT", o.name, round(float(q[:, 2].min()), 2)); q[:, 2] = np.maximum(q[:, 2], -.18); o.data.vertices.foreach_set("co", q.ravel()); o.data.update()
print("TREES", {k: len(o.data.polygons) for k, o in TREES.items()})
SEEN = {}                                                                                 # the scanned leaves are darker than a summer morning: lift them, a little towards yellow
for o in TREES.values():
    for m in o.data.materials:
        if not m or m.name in SEEN or any(w in m.name.lower() for w in ("bark", "trunk", "branch", "twig", "wood")): continue
        SEEN[m.name] = 0
        for q in list(m.node_tree.nodes):
            s_ = q.inputs.get("Base Color") if q.type == "BSDF_PRINCIPLED" else q.inputs.get("Color") if q.type in ("BSDF_TRANSLUCENT", "BSDF_DIFFUSE") else None
            if s_ and s_.is_linked: h_ = m.node_tree.nodes.new("ShaderNodeHueSaturation"); h_.inputs["Hue"].default_value = .485; h_.inputs["Saturation"].default_value = 1.05; h_.inputs["Value"].default_value = 1.75; m.node_tree.links.new(s_.links[0].from_socket, h_.inputs["Color"]); m.node_tree.links.new(h_.outputs[0], s_); SEEN[m.name] += 1
print("LEAVES lifted", SEEN, "not", sorted({m.name for o in TREES.values() for m in o.data.materials if m and m.name not in SEEN}))
def tree(kind, x, y, s=1., z=.25):
    o = bpy.data.objects.new("LL_tree", TREES[kind].data); C_A.objects.link(o); o.parent = A_ROOT; o.location = (x, y, z); o.scale = (s, s, s*R.uniform(.92, 1.1)); o.rotation_euler = (0, 0, R.uniform(0, 6.28))
for q in (("hazelbush_hero", -.6, 11.7, .62), ("hazelbush_hero", 1.5, 12.4, .80), ("hazelbush_hero", 3.4, 11.0, .75), ("hazelbush_hero", 5.6, 9.0, .8), ("thornbush_b_mid", 6.4, 5.5, .9), ("hazelbush_hero", -6.8, 5.6, .7), ("hazelbush_hero", -3.6, 11.4, .6), ("beech_young_hero", 4.6, 15.0, 1.05), ("beech_young_hero", 1.0, 18.0, 1.1), ("beech_young_hero", -3.4, 19, 1.1), ("beech_young_hero", 8.5, 19, 1.2),
          ("oak_a_hero", .8, 27, .85), ("beech_b_hero", -9, 25, .9), ("beech_b_hero", 9, 28, .95), ("oak_a_hero", 16, 21, .8), ("oak_a_hero", -17, 17, .8), ("beech_b_hero", 3, 35, 1.), ("alder_b_mid", 15, 11, 1.), ("alder_b_mid", -15, 8, 1.), ("oak_a_hero", -7, 36, .9), ("oak_a_hero", 13, 38, .9)): tree(*q)
for _ in range(26): a = R.uniform(3.3, 6.1); tree(("beech_b_hero", "oak_a_hero")[R.integers(0, 2)], 17*math.cos(a)*R.uniform(.9, 1.5), -9+15*math.sin(a)*R.uniform(.9, 1.4), R.uniform(.7, 1.))
for _ in range(60): x = R.uniform(-30, 30); y = R.uniform(15, 40) if abs(x) < 13 else R.uniform(2, 40); tree(("beech_young_hero", "oak_a_hero", "beech_b_hero", "hazelbush_hero", "alder_b_mid")[R.integers(0, 5)], x, y, R.uniform(.75, 1.1))
for _ in range(30): a = R.uniform(0, 6.28); tree("hazelbush_hero", 8.6*math.cos(a)*R.uniform(1, 1.5), 13+5.*math.sin(a) if math.sin(a) > -.2 else 13.5, R.uniform(.7, 1.15))
for o in list(C_A.objects):
    if o.name.startswith("LL_tree") and o.location.x < 1 and o.location.y < 15: o.visible_shadow = False                         # the morning sun comes from there: only one tree throws its dapples on the pond
tree("beech_young_hero", -7.6, -1.6, .85)
[tree(*q) for q in (("beech_young_hero", 5.2, 10.8, .95), ("alder_b_mid", 8.0, 12.5, .95), ("beech_young_hero", 2.9, 13.2, 1.0))]
# under water: stems, murk, shafts of light
S = []; LENS = np.array([np.array(T.camera(gate)(f)[0])*np.array([-1, 1, -1]) for f in np.arange(899, 940, .5)])
R4 = np.random.default_rng(44)
for i_, p in enumerate(PA[(PA[:, 1] < -4) & (np.abs(PA[:, 0]) < 5)]):                      # not every leaf shows its stem: open water between them, soft bends instead of strings
    t = np.linspace(0, 1, 12); D = R.uniform(4, 6.5); a = R.uniform(0, 6.28); C_ = np.stack([p[0]+np.cos(a)*(.5*t**2+.10*np.sin(t*5+a)), p[1]+np.sin(a)*(.5*t**2+.10*np.sin(t*4+a))-.6*t**2, -D*t], 1); far_ = lambda C: np.sqrt(((C[:, None]-LENS[None])**2).sum(-1)).min() > .75; ok0 = far_(C_); q4 = R4.uniform(0, 1, 6); th_ = R.uniform(.0045, .008)*(.8+.7*q4[4]**2) if ok0 else 0; C_[:, :2] += (np.sin(t*(3+4*q4[0])+q4[1]*6)*t)[:, None]*np.array([q4[2]-.5, q4[3]-.5])*.75
    if ok0 and q4[5] < .42 and far_(C_): S.append(tube(C_, np.full(12, th_), 7))
M_ST, nt = B.M("stem"); c = B.mix(nt, B.noise(nt, B.pos(nt), 6., 3.), (.10, .16, .04), (.22, .12, .05)); B.finish(nt, B.smix(nt, .3, B.bsdf(nt, c, .45, .4), B.transl(nt, c))); show(obj("stems", mesh("stems", G.join(S), [M_ST]), C_A, A_ROOT), None, 952)
bx = np.array([(x, y, z) for x in (-25, 25) for y in (-32, 12) for z in (-7.5, -.004)], float); me = bpy.data.meshes.new("LL_murk"); me.from_pydata(bx.tolist(), [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(B.murk()); mk = show(obj("murk", me, C_A, A_ROOT), None, 940); mk.visible_shadow = False
me = bpy.data.meshes.new("LL_deep"); me.from_pydata([(x, y, z) for x in (-13., 13.) for y in (-27., 10.5) for z in (-7.2, -.002)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4)]); me.materials.append(B.deep()); dp = show(obj("deep", me, C_A, A_ROOT), None, 956); dp.visible_shadow = False
M_KOI = [B.koi(), B.koi("fin"), B.koi("eye")]
def swim(name, seed, L, P0, P1, f0, f1, phase=0., depth=.0):
    """a carp on a straight course with a slow bow, its body beats"""
    o = obj(name, mesh(name, G.koi(seed), M_KOI), C_A, A_ROOT, P0, L); g, gi, go = gn(name); p = xyz(g, out(node(g, "GeometryNodeInputPosition"))); s_ = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Position": FX.swim(g, p, fr(g), phase)}); g.links.new(s_.outputs[0], go.inputs[0]); o.modifiers.new("swim", "NODES").node_group = g; o.rotation_mode = "QUATERNION"; P0, P1 = [gate.Vector((*p[:2], min(p[2], -.45))) for p in (P0, P1)]; d = P1-P0; dq = d.to_track_quat("X", "Z")
    for q in range(0, 13): t = q/12; F = f0+(f1-f0)*t; o.location = gate.Vector(P0)+d*t+gate.Vector((0, 0, depth*math.sin(t*pi))); o.rotation_quaternion = dq @ gate.Quaternion((0, 0, 1), .16*math.sin(t*5+phase)); o.keyframe_insert("location", frame=F); o.keyframe_insert("rotation_quaternion", frame=F)
    return show(o, None, 952)
cA = lambda f, r=0, u=0, d=0: (lambda c, q: gate.Vector((-c.x, c.y, -c.z))+gate.Vector((-1*(q @ gate.Vector((r, u, -d))).x, (q @ gate.Vector((r, u, -d))).y, -1*(q @ gate.Vector((r, u, -d))).z)))(*T.camera(gate)(f)[:2])      # garden coordinates of a point in front of the lens: r right, u up, d deep
swim("koi0", 1, .74, cA(912, 1.9, .55, 2.6), cA(929, -1.7, .10, 1.9), 896, 934, 0., .1); swim("koi1", 2, .62, cA(914, 2.6, .95, 3.9), cA(934, -2.1, .75, 3.3), 898, 940, 2., -.1); swim("koi2", 3, .85, cA(918, -2.4, -.5, 4.6), cA(936, 2.2, .2, 3.6), 900, 944, 4., .1); swim("koi3", 5, .5, cA(908, -1.5, .9, 3.4), cA(926, 1.9, 1.3, 4.4), 892, 936, 1., 0.)
L_BUB = lib("bubble", [mesh("bubble", G.sphere(10, 16), [B.bubble()])]); n = 1100; cl = R.integers(0, 16, n); cc = np.stack([R.uniform(-1.7, 1.7, 16), R.uniform(-13.5, -6.0, 16)], 1); P = np.stack([cc[cl, 0]+R.normal(0, .13, n), cc[cl, 1]+R.normal(0, .13, n), R.uniform(-9.5, -.4, n)], 1); s = .003+.020*R.random(n)**3
def bub_an(g, f, p, rot, size, kind): q = xyz(g, p); w = ga(g, "delay")*6.283; z = q[2]+(f-900)*(ga(g, "delay")*.022+.030); top = z.step(-.02, -.06, 0., 1.); return vec(g, q[0]+(f*.33+w).sin()*.022, q[1]+(f*.29+w*2).cos()*.022, z), rot, vm(g, "SCALE", size, top), kind
show(scatter("bubbles", L_BUB, P, np.zeros(n), np.stack([s, s, s*.78], 1), np.zeros(n), C_A, A_ROOT, bub_an, delay=R.uniform(0, 1, n)), None, 945)
n = 34; L_SH = lib("shaft", (lambda m_: [mesh("shaft%d" % i, G.shaft(500+i), [m_]) for i in range(6)])(B.shaft())); shf = show(scatter("shafts", L_SH, np.stack([R.uniform(-5, 5, n), R.uniform(-13, 1.5, n), np.full(n, -.01)], 1), np.stack([R.normal(.17, .03, n), R.normal(.33, .03, n), R.uniform(-.7, .7, n)], 1), R.uniform(.6, 1.2, n), R.integers(0, 6, n), C_A, A_ROOT), None, 939); shf.visible_shadow = False
xs = lambda w, h: [G.part(np.array([(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)], float), np.array([[0, 1, 2, 3]]), np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float))]
MIST = B.mist(.13)
for i, y in enumerate((.9, 2.6, 4.3, 6.0, 7.8, 9.4)): c = obj("mist%d" % i, mesh("mist%d" % i, xs(17, 1.5+.12*i), [MIST]), C_A, A_ROOT, (.4*i-1, y, .01)); c.visible_shadow = c.visible_glossy = c.visible_diffuse = False
n = 170; L_FLY = lib("fly", [mesh("fly", G.sphere(5, 7), [B.fly()])]); P = np.stack([R.uniform(-3.5, 3.5, n), R.uniform(-4.2, 6, n), .15+2.4*R.random(n)**1.4], 1)
def fly_an(g, f, p, rot, size, kind): w = ga(g, "delay")*6.283; z = xyz(g, p); t = f*.085; return vec(g, z[0]+(t*1.7+w).sin()*.32+(t*5.1+w*3).sin()*.05, z[1]+(t*1.3+w*2).cos()*.32, z[2]+(t*2.3+w*4).sin()*.14+(t*6.3+w).sin()*.03), rot, size, kind
fo = show(scatter("flies", L_FLY, P, np.zeros(n), np.stack([.0024+.0022*R.random(n)]*3, 1)*np.array([1.6, .6, .8]), np.zeros(n), C_A, A_ROOT, fly_an, delay=R.uniform(0, 1, n)), 938, 1012); fo.visible_shadow = False
# we break the surface: water thrown up around the lens; later the pond rains upwards
def ballistic(name, src, P0, V0, t0, s, g0, col, parent, a, b, stretch=True, grow=3., gone=None):
    n = len(P0)
    def an(g, f, p, rot, size, kind): t = (f-ga(g, "t0"))/30; al = t.gt(0); q = vm(g, "ADD", vm(g, "ADD", p, vm(g, "SCALE", ga(g, "v0", "FLOAT_VECTOR"), t)), vec(g, 0, 0, t*t*.5*g0)); return q, rot, vm(g, "SCALE", size, (t*30/grow).clamp()*al*(1 if gone is None else f.step(gone[1], gone[0]))), kind
    return show(scatter(name, src, P0, np.zeros(n), s, np.zeros(n), col, parent, an, v0=V0, t0=np.asarray(t0, float)), a, b)
n = 900; a = R.uniform(0, 6.28, n); sp = R.uniform(.3, 1.9, n); rr = R.uniform(.15, .75, n); s = .003+.017*R.random(n)**3; ballistic("burst", L_DROP, np.stack([np.cos(a)*rr, -7.85+np.sin(a)*rr, 0*a], 1), np.stack([np.cos(a)*sp, np.sin(a)*sp+1.0, R.uniform(1.8, 5.6, n)], 1), R.uniform(934.5, 940, n), s, -9.8, C_A, A_ROOT, 934, 954)
n = 2600; x = R.uniform(-4.6, 4.2, n); y = R.uniform(-5.4, 6.5, n); x = np.where((np.abs(x) < .24) & (y < -3.9), np.sign(x)*(.24+np.abs(x)*3), x); s = .006+.030*R.random(n)**2.4; ballistic("uprain", L_DROP, np.stack([x, y, 0*x], 1), np.stack([0*x, 0*x, R.uniform(.05, .35, n)], 1), T.F_RAIN+R.uniform(0, 1, n)**.8*36, np.stack([s*.9, s*.9, s*1.25], 1), 1.7, C_A, A_ROOT, T.F_RAIN-1, 1014)
ballistic("bigdrop", L_DROP, np.array([[PK, B.PEEK[1], 0] for PK in (B.PEEK[0],)]), np.array([[.10, -.35, .30]]), [T.F_PEEK-3], [.105], 1.5, C_A, A_ROOT, T.F_PEEK-3, 1012, grow=6.)
for o in C_A.objects:
    if not o.animation_data: show(o, None, 1013)

# ------------------------------------------------------------------ B: the dream. The giant flower
def giant_k(g): return B.frame_value(g, "k0", T.open_k, 1024, 1100)
def giant_sway(g, az, u, k): f = fr(g); return (f*.075+az*3).sin()*.012*(k+.3)+((f-T.F_TOUCH)*.42).sin()*((f-T.F_TOUCH)*-.09).exp()*(f-T.F_TOUCH).gt(0)*.05*u
OPEN = FX.open_group("open", giant_k, G.GRC, giant_sway)
SPEC = G.giant_spec(); FP = G.flower_parts(SPEC, 90, 41, 9, .9); giant = obj("giant", mesh("giant", G.flower_parts(SPEC, 124, 41, 9, .9, tip=1.7), [B.petal(True), B.sepal(True)]), C_B, None, T.FL, T.LP); giant.location = (*T.FL[:2], -.4); giant.modifiers.new("open", "NODES").node_group = OPEN
D = []                                                                                    # dew as big as houses, rides on the petals
for i, q in enumerate(FP):
    for _ in range(3 if i < 22 else 1): j = int(R.integers(15, 80))*41+int(R.integers(8, 33)); D.append([q["extra"][e][j] for e in ("pa", "pb", "pc", "pd")]+[R.uniform(.35, 1.0)**2*.85/T.LP*(i != 0)])
me = bpy.data.meshes.new("LL_dew"); me.vertices.add(len(D)); [put_attr(me, e, np.array([d[i] for d in D])) for i, e in enumerate(("pa", "pb", "pc", "pd"))]; put_attr(me, "s", np.array([d[4] for d in D])); g, gi, go = gn("dew"); og = node(g, "GeometryNodeGroup", {}, node_tree=OPEN); g.links.new(gi.outputs[0], og.inputs[0]); al = node(g, "FunctionNodeAlignEulerToVector", {"Vector": ga(g, "nn", "FLOAT_VECTOR")}, axis="Z") if hasattr(bpy.types, "FunctionNodeAlignEulerToVector") else node(g, "FunctionNodeAlignRotationToVector", {"Vector": ga(g, "nn", "FLOAT_VECTOR")}, axis="Z")
io = node(g, "GeometryNodeInstanceOnPoints", {"Points": out(og), "Instance": out(node(g, "GeometryNodeCollectionInfo", {"Collection": lib("dewdome", [mesh("dewdome", [dict(q, V=q["V"]+np.array([0, 0, .07])) for q in G.dome()], [B.dew()])])})), "Rotation": out(al), "Scale": ga(g, "s")}); g.links.new(io.outputs[0], go.inputs[0]); dew = obj("dew", me, C_B, None, giant.location, T.LP); dew.modifiers.new("dew", "NODES").node_group = g; dew.visible_shadow = False
# water runs down the closed bud: drops along the middle of the outer petals, on their outside
D = []
for i in list(range(4))*16+[4, 5, 6, 7, 8, 9]*7: q = FP[i]; j = int(R.integers(62, 89)); v_ = int(np.clip(20+R.normal(0, 6), 8, 32)); D.append([q["extra"][e_][j*41+v_] for e_ in ("pa", "pb", "pc", "pd")]+[(.16+.50*R.random()**2.2)/T.LP*(i != 0), R.uniform(0, 1), R.uniform(1014, 1044)])
me = bpy.data.meshes.new("LL_rill"); me.vertices.add(len(D)); [put_attr(me, e_, np.array([d[i] for d in D])) for i, e_ in enumerate(("pa0", "pb", "pc", "pd"))]; [put_attr(me, k_, np.array([d[4+i] for d in D])) for i, k_ in enumerate(("s", "delay", "t0"))]
g, gi, go = gn("rill"); q = xyz(g, ga(g, "pa0", "FLOAT_VECTOR")); t = (fr(g)-ga(g, "t0")).max(0); u_ = (q[0]-t*t*.00042*(ga(g, "delay")*.8+.6)-t*.0022).max(.02); nar = (u_/q[0].max(.05))._m("POWER", .5).min(1); sa = node(g, "GeometryNodeStoreNamedAttribute", {"Geometry": E(g, gi.outputs[0]), "Name": "pa", "Value": vec(g, u_, q[1]*nar, q[2]*.8)}, data_type="FLOAT_VECTOR", domain="POINT"); og = node(g, "GeometryNodeGroup", {}, node_tree=OPEN); g.links.new(sa.outputs[0], og.inputs[0]); nn = ga(g, "nn", "FLOAT_VECTOR")
al = node(g, "FunctionNodeAlignEulerToVector", {"Vector": nn}, axis="Z") if hasattr(bpy.types, "FunctionNodeAlignEulerToVector") else node(g, "FunctionNodeAlignRotationToVector", {"Vector": nn}, axis="Z"); sp = node(g, "GeometryNodeSetPosition", {"Geometry": out(og), "Offset": vm(g, "SCALE", nn, ga(g, "s")*-.35)})
io = node(g, "GeometryNodeInstanceOnPoints", {"Points": out(sp), "Instance": out(node(g, "GeometryNodeCollectionInfo", {"Collection": lib("rill", [mesh("rill", G.sphere(14, 22), [B.dew()])])})), "Rotation": out(al), "Scale": vm(g, "SCALE", vec(g, 1., 1., .62), ga(g, "s")*u_.step(.03, .08))}); g.links.new(io.outputs[0], go.inputs[0]); rill = show(obj("rill", me, C_B, None, giant.location, T.LP), 1000, 1072); rill.modifiers.new("rill", "NODES").node_group = g; rill.visible_shadow = False
u = np.linspace(0, 1, 24); a = np.arange(80)/80*2*pi; rc = np.interp(u, [0, .35, .7, 1], [8.5, 10.6, 11.9, 12.2])[:, None]*(1+.035*np.cos(a*9)); V = np.stack([rc*np.cos(a), rc*np.sin(a), np.repeat((-3.5+3.7*u)[:, None], 80, 1)], -1).reshape(-1, 3); cup = obj("cup", mesh("cup", [G.part(V, G.grid_faces(24, 80, wrap=True)[:, ::-1], np.stack([np.repeat(u, 80), np.tile(np.arange(80)/80*9, 24)], 1)), G.part(np.stack([np.linspace(12.15, .05, 14)[:, None]*(1+.035*np.cos(a*9)*np.linspace(1, 0, 14)[:, None])*np.cos(a), np.linspace(12.15, .05, 14)[:, None]*(1+.035*np.cos(a*9)*np.linspace(1, 0, 14)[:, None])*np.sin(a), np.repeat((.18+.42*np.linspace(0, 1, 14)**.6)[:, None], 80, 1)+.10*np.sin(a*23+np.arange(14)[:, None]*1.7)*np.sin(np.linspace(0, pi, 14))[:, None]], -1).reshape(-1, 3), G.grid_faces(14, 80, wrap=True)[:, ::-1], np.stack([np.repeat(np.linspace(0, 1, 14), 80), np.tile(np.arange(80)/80*30, 14)], 1), (.3, .12, .5), 1)], [giant.data.materials[1], MP[2]]), C_B, None, T.FL)
for f in range(1024, 1101, 2): k = T.sm(T.open_k(f)*1.55, 0, 1); cup.scale = (.42+.58*k, .42+.58*k, 1); cup.keyframe_insert("scale", frame=f)
show(cup, T.F_PEEK-1)
L_ST = lib("stamen", [mesh("stamen%d" % i, G.stamen(300+i, (0, .15, .35, .5, .65, .8, .9, 1.)[i], 44, 0), [MP[2], MP[3]]) for i in range(8)]); n = 1050; w = (np.arange(n)+.5)/n; a = np.arange(n)*2.39996; r = 9.0+4.8*(1-w)+R.normal(0, .25, n); H = (15.0-5.5*w)*R.uniform(.80, 1.15, n)
def st_an(g, f, p, rot, size, kind): k = f.step(T.F_OPEN+16, 1096); q = xyz(g, rot); wv = (f*.06+q[2]*5).sin()*.02*f.step(1144, 1152); z = xyz(g, p); x0, y0 = float(T.FL[0]), float(T.FL[1]); m = k*.80+.20; size = vm(g, "SCALE", size, k*.45+.55); rr = ((z[0]-x0)*(z[0]-x0)+(z[1]-y0)*(z[1]-y0)).sqrt(); t_ = f-1148-(rr-9.)*2.2; op = (t_/14).step(0, 1)*.36+(t_*.42).sin()*(t_*-.09).exp()*t_.gt(0)*.07; return vec(g, (z[0]-x0)*m+x0, (z[1]-y0)*m+y0, z[2]), vec(g, q[0]*k, q[1]*k+wv+op, q[2]), size, kind                                       # the forest bows aside for us, from the inside outwards
scatter("stamens", L_ST, np.stack([T.FL[0]+np.cos(a)*r, T.FL[1]+np.sin(a)*r, 2.2+.8*w], 1), np.stack([R.normal(0, .07, n), .66*(1-w)**1.2-.12*w+R.normal(0, .07, n), a+R.normal(0, .25, n)], 1), H, np.clip((w*8+R.normal(0, .6, n)).astype(int), 0, 7), C_B, None, st_an)
obj("heart", mesh("heart", G.stigma(), [B.gold_petal("heart")]), C_B, None, (*T.FL[:2], 2.2), 9.6)
ht = bpy.data.objects["LL_heart"]
for f in range(1024, 1101, 2): k = T.sm(T.open_k(f)*1.55, 0, 1); ht.scale = (9.6*(.30+.70*k),)*2+(9.6*(.55+.45*k),); ht.keyframe_insert("scale", frame=f)
R.random(3100); R2 = np.random.default_rng(77); n = 1500; a = R2.uniform(0, 6.28, n); r = 3+12*R2.random(n)**.7; L_PO = lib("pollen", [mesh("pollen", G.sphere(8, 12), [B.pollen()])])
def po_an(g, f, p, rot, size, kind): w = ga(g, "delay")*6.28; z = xyz(g, p); return vec(g, z[0]+(f*.030+w).sin()*.9, z[1]+(f*.026+w*2.3).cos()*.9, z[2]+(f-1165)*.05*(ga(g, "delay")+.3)), rot, vm(g, "SCALE", size, f.step(1135, 1160)), kind
P = np.stack([T.FL[0]+np.cos(a)*r, T.FL[1]+np.sin(a)*r, R2.uniform(4, 27, n)], 1); cs = np.array([np.array(T.camera(gate)(f)[0]) for f in range(1134, 1204)]); ok = np.sqrt(((P[:, None]-cs[None])**2).sum(-1)).min(1) > 3.6; P, a, n = P[ok], a[ok], int(ok.sum())                    # no grain may fill the lens
show(scatter("pollen", L_PO, P, a, .016+.075*R2.random(n)**4, np.zeros(n), C_B, None, po_an, delay=R2.uniform(0, 1, n)), 1135)

# the four lowest petals crash onto the lake
M_VEIL = B.veil(); L_SPR = lib("spray", [mesh("spray", G.sphere(6, 8), [B.spray()])])
def crown(name, seed, loc, col, parent, rows, rz=0., mat=None):
    """wall of water, rows: (frame, radius along, radius across, height)"""
    o = obj(name, mesh(name, G.splash_crown(seed), [mat or M_DROP]), col, parent, loc); o.rotation_euler = (0, 0, rz); [(setattr(o, "scale", r[1:]), o.keyframe_insert("scale", frame=r[0])) for r in rows]; return show(o, rows[0][0], rows[-1][0])
for i, (a, r) in enumerate(((0., 37.), (1.54, 38.), (-3.07, 37.), (-1.53, 36.))):
    c_ = (T.FL[0]+math.cos(a)*r, T.FL[1]+math.sin(a)*r, -.25); crown("slap%d" % i, 700+i, c_, C_B, None, [(1073, 9, 4.5, .1), (1075, 11, 7, 7.), (1078, 13, 9.6, 15.), (1083, 15, 12, 16.5), (1090, 17, 14.5, 10.), (1099, 19, 17, 1.2), (1103, 19.5, 17.5, .05)], a, M_VEIL)
    n = 2600; t = R.uniform(0, 6.28, n); la, lb = np.cos(t)*10.5, np.sin(t)*7; o_ = R.uniform(2, 11, n); vx, vy = np.cos(t)*o_*.8, np.sin(t)*o_; ca, sa = math.cos(a), math.sin(a); ballistic("slapdrops%d" % i, L_DROP, np.stack([c_[0]+la*ca-lb*sa, c_[1]+la*sa+lb*ca, 0*t], 1), np.stack([vx*ca-vy*sa, vx*sa+vy*ca, R.uniform(5, 19, n)], 1), R.uniform(1073.5, 1077, n), .030+.46*R.random(n)**9, -13., C_B, None, 1073, 1104, gone=(1086, 1103))
    n = 9000; t = R.uniform(0, 6.28, n); q_ = R.uniform(.86, 1.08, n); la, lb = np.cos(t)*11*q_, np.sin(t)*7.6*q_; o_ = R.uniform(1, 15, n); vz = R.uniform(.12, 1., n)**.8*42; vx, vy = np.cos(t)*o_*.8, np.sin(t)*o_; ballistic("slapspray%d" % i, L_SPR, np.stack([c_[0]+la*ca-lb*sa, c_[1]+la*sa+lb*ca, 0*t], 1), np.stack([vx*ca-vy*sa, vx*sa+vy*ca, vz], 1), 1074+2.6*R.random(n)**2, .035+.13*R.random(n)**4, -27., C_B, None, 1073, 1100, gone=(1082, 1099))
crown("burstcrown", 710, (0, -7.85, -.01), C_A, A_ROOT, [(936, .55, .55, .01), (938, .80, .80, .10), (941, 1.15, 1.15, .17), (945, 1.5, 1.5, .13), (949, 1.8, 1.8, .03), (950, 1.9, 1.9, .005)])
crown("dropcrown", 711, (-B.PEEK[0], B.PEEK[1], -.004), C_A, A_ROOT, [(969, .05, .05, .01), (971, .12, .12, .16), (974, .22, .22, .20), (979, .36, .36, .10), (984, .46, .46, .005)])

# ------------------------------------------------------------------ the dragonfly: goes with us through the mirror
DF = obj("dragonfly", mesh("dragonfly", G.dragonfly(), [B.dfly("body"), B.dfly("wing"), B.dfly("eye")]), C_X, None, (0, 0, 0), .165); g, gi, go = gn("wings"); p = xyz(g, out(node(g, "GeometryNodeInputPosition")))
s_ = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Position": FX.wings(g, p, fr(g))}); g.links.new(s_.outputs[0], go.inputs[0]); DF.modifiers.new("wings", "NODES").node_group = g
WAY = [(960, 1.05, .60, .9), (965, .62, .20, 1.25), (971, .10, -.02, 1.55), (978, -.30, .12, 1.45), (985, -.42, .05, 1.35), (992, -.40, -.10, 1.30), (998, -.26, .16, 1.30), (1003, .02, .22, 1.30), (1008, .30, .10, 1.35), (1014, .42, -.12, 1.35), (1021, .20, -.26, 1.45), (1028, -.16, -.10, 1.7), (1035, -.30, .28, 2.3), (1042, .2, 1.1, 3.4), (1050, 1.6, 3.8, 5.)]      # frame, right, up, depth in the picture
cam_ = T.camera(gate)
def df_at(f): c, q = cam_(f)[:2]; r, u, d = T.cr(WAY, f)[0]; u += .035*math.sin(f*.55)+.02*math.sin(f*1.13); r += .03*math.sin(f*.41+1); return c+q @ gate.Vector((r, u, -d)), q
DF.rotation_mode = "QUATERNION"; last = None
for f in range(960, 1051):
    p0, q = df_at(f); p1, _ = df_at(f+1.5); v = (p1-p0).normalized(); look_ = (q @ gate.Vector((0, .10, -1))).normalized(); v = (v*.55+look_*.75).normalized(); up_ = q @ gate.Vector((T.cr(WAY, f)[1][0]*3.0, 1, .25)); z_ = (up_-v*up_.dot(v)).normalized(); y_ = z_.cross(v); M3 = gate.Matrix((v, y_, z_)).transposed(); Q = M3.to_quaternion()
    if last and last.dot(Q) < 0: Q.negate()
    last = Q.copy(); DF.location = p0; DF.rotation_quaternion = Q; DF.keyframe_insert("location", frame=f); DF.keyframe_insert("rotation_quaternion", frame=f)
show(DF, 960, 1050)

# ------------------------------------------------------------------ B: the lake, its leaves and flowers, the hours, the lift
nr, na = 760, 540; q = np.linspace(0, 1, nr); rr = 1+q*(T.RL+60); aa = np.arange(na)/na*2*pi; V = np.stack([rr[:, None]*np.cos(aa), rr[:, None]*np.sin(aa), np.zeros((nr, na))], -1).reshape(-1, 3); g, gi, go = gn("swell")
def ringval(g, i):
    """radius of ring i, keyed"""
    n = g.nodes.get("R%d" % i)
    if n: return E(g, n.outputs[0])
    return B.frame_value(g, "R%d" % i, B._ringfn(i), T.F_TOUCH-1, T.X_OUT+2)
def swell(g, f, r):
    """the wave of every ring: a ridge 6 to 7 m high, steep in front, long behind, with a trough before it"""
    z = None
    for i in range(7):
        Rk = ringval(g, i); t = f-((T.RING[i][0]) if i < 6 else T.F_TOUCH+25); d_ = r-Rk+2.4; fw = d_.max(0)/6.; bw = d_.min(0)/9.5; tr = (d_-14.)/6.; q = (((fw*fw+bw*bw)*-1).exp()*(7.6 if i == 0 else 1.8 if i == 6 else 6.4)-(tr*tr*-1).exp()*1.3)*(t*-.0045).exp()*((t/7).clamp()*.65+.35)*t.gt(0)*(r/34).min(1); z = q if z is None else z+q
    return z
p = xyz(g, out(node(g, "GeometryNodeInputPosition"))); zz = swell(g, fr(g), (p[0]*p[0]+p[1]*p[1]).sqrt()+B.wob(g, p[0], p[1])); s_ = node(g, "GeometryNodeSetPosition", {"Geometry": E(g, gi.outputs[0]), "Offset": vec(g, 0, 0, zz)}); g.links.new(s_.outputs[0], go.inputs[0])
wat = obj("water", mesh("water", [G.part(V, G.grid_faces(nr, na, wrap=True))], [B.water()]), C_X, None, T.FL); wat.modifiers.new("swell", "NODES").node_group = g
def grow(x, y): return float(np.interp(math.hypot(x, y), [0, 7, 16, 40, 70], [.16, .22, .9, 2.3, 2.9]))                          # tiny at the bridge, as big as rooms around the giant
def rB(x, y):
    d = math.hypot(x, y-T.FL[1])
    if -7.5 < y < 6 and abs(x) < (.62 if y < -2 else .62+.11*(y+2)): return 0
    if d < 17 or d > T.RL-8: return 0
    if bandmask(x*.11, y*.11) < (.02 if d > 45 else -.2) and R.random() < .955 or math.hypot(x, y) < 3 and abs(x) < 1.3: return 0
    return grow(x, y)*R.uniform(.50, 1.35)
near = place(5000, lambda: (R.uniform(-9, 9), R.uniform(-6, 14)), rB); far = place(44000, lambda: (lambda a, r: (math.cos(a)*r, 60+math.sin(a)*r))(R.uniform(0, 6.28), (T.RL-6)*math.sqrt(R.random())), rB, near, .86); PB = np.r_[near, far]; n = len(PB); print("LAKE pads", len(near), len(far))
def lift(g, f, dl, Hm): t = ((f-T.F_LIFT-dl)/12).max(0); x = t*t*(t*.30+1)*16; return Hm*(1-(x/Hm*-1).exp())                                                         # slow start, then faster
def pad_an(g, f, p, rot, size, kind):
    z = xyz(g, p); x, y = z[0]-float(T.FL[0]), z[1]-float(T.FL[1]); r = (x*x+y*y).sqrt(); rw = r+B.wob(g, x, y); sw = swell(g, f, rw); sw2 = swell(g, f, rw+.8); q = xyz(g, rot); tl = ((sw2-sw)/.8)._m("ARCTANGENT"); L_ = lift(g, f, ga(g, "delay"), ga(g, "lift").max(.01)); yw = q[2]+L_*.045; a_, b_ = tl*(y/r), tl*(x/r)*-1; cy, sy = yw.cos(), yw.sin(); return vec(g, z[0], z[1], z[2]+sw*1.03+L_), vec(g, q[0]+a_*cy+b_*sy+L_*.012, q[1]+b_*cy-a_*sy, yw), vm(g, "SCALE", size, xyz(g, size)[0].gt(.75).max(1-f.step(1074, 1078))), kind                  # the slope is turned back by the own turn of the leaf (Euler: x, y, then z)
up = ((R.random(n) < .30) & (np.hypot(PB[:, 0], PB[:, 1]-60) > 78)).astype(float); dl = np.hypot(PB[:, 0], PB[:, 1]-60)*.045+4+R.uniform(0, 7, n)
show(scatter("lake_pads", L_PAD, np.c_[PB[:, :2], R.uniform(.002, .012, n)*np.maximum(1, PB[:, 2]*3)], np.stack([R.normal(0, .014, n), R.normal(0, .014, n), R.uniform(0, 6.28, n)], 1), PB[:, 2], R.integers(0, 7, n), C_B, None, pad_an, delay=dl, lift=up*R.uniform(8, 30, n)), T.F_PEEK-1)
i = R.permutation(len(far))[:2900]; FB = far[i]; n = len(FB); r = np.hypot(FB[:, 0], FB[:, 1]-60); tier = np.floor((r-20)/13); a = np.arctan2(FB[:, 1]-60, FB[:, 0]); dl = tier*.55+((a/6.283*3) % 1)*3; hh = np.array([66., 30., 84., 44.])[(tier % 4).astype(int)]*R.uniform(.95, 1.05, n); ok = np.ones(n, bool); pose_ = T.camera(gate)
for f in range(T.F_LIFT, T.F_GATE+4): L_ = T.lift_h(f, dl, hh); q = a+L_*.0085; c = np.array(pose_(f)[0]); ok &= np.sqrt((r*np.cos(q)-c[0])**2+(60+r*np.sin(q)-c[1])**2+(L_-c[2])**2) > 7.5
print("LIFT", n, "lilies,", int((~ok).sum()), "removed because the lens flies there"); FB, r, tier, a, dl, hh, n = FB[ok], r[ok], tier[ok], a[ok], dl[ok], hh[ok], int(ok.sum())                                    # they rise in rings, like a corps de ballet
def fl_an(g, f, p, rot, size, kind):
    z = xyz(g, p); x, y = z[0]-float(T.FL[0]), z[1]-float(T.FL[1]); r = (x*x+y*y).sqrt(); sw = swell(g, f, r+B.wob(g, x, y)); L_ = lift(g, f, ga(g, "delay"), ga(g, "lift")); ang = L_*.0085; c, s = ang.cos(), ang.sin(); q = xyz(g, rot); tilt = (L_*.03).min(.42); tl = ((swell(g, f, r+B.wob(g, x, y)+.8)-sw)/.8)._m("ARCTANGENT")*(1-L_*.08).max(0)*.85; yw = q[2]+L_*.11; a_, b_ = tl*(y/r), tl*(x/r)*-1; cy, sy = yw.cos(), yw.sin(); return vec(g, x*c-y*s+float(T.FL[0]), x*s+y*c+float(T.FL[1]), z[2]+sw*1.03+L_), vec(g, q[0]*(1-L_*.02).max(0)+a_*cy+b_*sy, q[1]*(1-L_*.02).max(0)+tilt*.6+b_*cy-a_*sy, yw), vm(g, "SCALE", size, xyz(g, size)[0].gt(.75).max(1-f.step(1074, 1078))), kind
fz = np.clip(FB[:, 2]*R.uniform(.75, 1.30, n), .10, 3.6); cB = PAL[R.choice(5, n, p=[.28, .30, .24, .10, .08])]
flowers = show(scatter("lake_flowers", L_FL, np.c_[FB[:, :2], fz*.10+.03], np.stack([R.normal(0, .10, n), R.normal(0, .10, n), R.uniform(0, 6.28, n)], 1), fz, R.integers(0, 6, n), C_B, None, fl_an, col=cB, delay=dl, lift=hh), T.F_PEEK-1)
def th_an(g, f, p, rot, size, kind):
    z = xyz(g, p); x, y = z[0]-float(T.FL[0]), z[1]-float(T.FL[1]); L_ = lift(g, f, ga(g, "delay"), ga(g, "lift")); ang = L_*.0085; c, s = ang.cos(), ang.sin(); q = xyz(g, size); sn = ga(g, "snap"); ln = L_.min(sn)*(1-(L_/(sn*5)).step(.35, 1.)); w_ = L_.gt(.01)*ln.step(.05, .8); return vec(g, x*c-y*s+float(T.FL[0]), x*s+y*c+float(T.FL[1]), z[2]+L_-ln), vec(g, 0, 0, L_*.11), vec(g, q[0]*w_, q[1]*w_, ln+.01), kind
show(scatter("threads", L_THR, np.c_[FB[:, :2], fz*.10+.03], np.zeros(n), np.stack([fz*.80]*3, 1), R.integers(0, 4, n), C_B, None, th_an, delay=dl, lift=hh, snap=fz*R.uniform(1.8, 4.6, n)), T.F_LIFT)
def bead_an(g, f, p, rot, size, kind):
    """the thread tears and becomes a string of beads that follows its lily"""
    z = xyz(g, p); x, y = z[0]-float(T.FL[0]), z[1]-float(T.FL[1]); L_ = lift(g, f, ga(g, "delay"), ga(g, "lift")); ang = L_*.0085; c, s = ang.cos(), ang.sin(); w = f*.9+ga(g, "delay")*9; q = xyz(g, size); b = w.sin()*.18; return vec(g, x*c-y*s+float(T.FL[0]), x*s+y*c+float(T.FL[1]), z[2]+L_), rot, vm(g, "SCALE", vec(g, q[0]*(1-b), q[1]*(1-b), q[2]*(1+b)), L_.step(.2, 2.)), kind
j = np.repeat(np.arange(n), 5); nb = len(j); lag = np.tile([1.1, 2.0, 3.1, 4.4, 6.0], n)*R.uniform(.8, 1.2, nb); show(scatter("beads", L_DROP, np.stack([FB[j, 0]+R.normal(0, .05, nb)*fz[j], FB[j, 1]+R.normal(0, .05, nb)*fz[j], 0*fz[j]], 1), np.zeros(nb), fz[j]*(.018+.075*R.random(nb)**2.2), np.zeros(nb), C_B, None, bead_an, delay=dl[j]+lag, lift=hh[j]), T.F_LIFT)
M_WF = B.willow(300.); L_WILF = bpy.data.collections.new("LL_lib_willow_far"); C_LIB.children.link(L_WILF)
for o in list(L_WIL.objects): q = bpy.data.objects.new(o.name.replace("willow", "willowf"), o.data); L_WILF.objects.link(q); q.material_slots[0].link = "OBJECT"; q.material_slots[0].material = M_WF
def up_an(g, f, p, rot, size, kind): d = ga(g, "delay"); k = ((f-T.F_LIFT-4-d*14)/34).step(0, 1); w = d*6.28; return p, vm(g, "ADD", rot, vec(g, (f*.05+w).sin()*.03, (f*.04+w).sin()*.03, 0)), size, kind+(k*(NU-1)+.5)._m("FLOOR")*6
WB = [(a0+R.normal(0, .035)+da, 236+R.uniform(-9, 12), R.uniform(2.1, 3.7)) for a0 in np.linspace(0, 2*pi, 18)[:-1]+.18 for da in (0., .075+.05*R.random())]
for i, (a, r, s) in enumerate(WB): weeping("giantwillow%d" % i, 230+i, R.uniform(8.6, 10.6), R.uniform(4.6, 6.4), 1100, C_B, None, (T.FL[0]+math.cos(a)*r, T.FL[1]+math.sin(a)*r, -.4), s, up_an, .6, L_WILF)
# egrets: they sit on the leaves, the crash of the petals throws them into the air
NB = 12; mb_ = [B.feather(), B.horn()]; L_EGR = lib("egret", [mesh("egret%02d" % i, G.egret(i/NB), mb_) for i in range(NB)]); n = 200; a = R.uniform(-3.1, 3.1, n); r = R.uniform(50, 104, n); hd_ = a+R.normal(0, .45, n)
def egr_an(g, f, p, rot, size, kind):
    d = ga(g, "delay"); t = ((f-ga(g, "t0"))/30).max(0); v = ga(g, "v0", "FLOAT_VECTOR"); go_ = t.step(0, .8); s_ = t*t/(t+.55); w = d*6.283; q = vm(g, "ADD", p, vm(g, "SCALE", v, s_)); q = vm(g, "ADD", q, vec(g, (t*.9+w).sin()*2.2*go_, (t*.8+w*2).cos()*2.2*go_, (t*7.5+w).sin()*.10*go_)); z = xyz(g, rot)
    return q, vec(g, z[0]+(t*.9+w).cos()*.22*go_, (go_*-.35)*(1-t.step(.5, 2.2)), z[2]+(t*.8+w).sin()*.18*go_), vm(g, "SCALE", size, (t*7.5).clamp()), ((f*(d*.35+.55)+d*37)._m("FLOOR"))._m("MODULO", NB)
sp = R.uniform(13, 25, n); P = np.stack([T.FL[0]+r*np.cos(a), T.FL[1]+r*np.sin(a), np.full(n, .7)], 1); V0 = np.stack([np.cos(hd_)*sp, np.sin(hd_)*sp, R.uniform(5, 13, n)], 1); t0 = T.F_TOUCH-2.5+(r-44)*.085+R.uniform(0, 3, n); ok = np.ones(n, bool)
for f in range(T.F_TOUCH, 1151): t = np.maximum((f-t0)/30, 0); ok &= np.sqrt(((P+V0*(t*t/(t+.55))[:, None]-np.array(pose_(f)[0]))**2).sum(1)) > 8.5
print("EGRETS", int(ok.sum()), "of", n, "(the others would fly into the lens)"); k_ = int(ok.sum())
show(scatter("egrets", L_EGR, P[ok], np.stack([0*a, 0*a, hd_], 1)[ok], R.uniform(1.9, 2.7, k_), np.zeros(k_), C_B, None, egr_an, v0=V0[ok], t0=t0[ok], delay=R.uniform(0, 1, k_)), T.F_TOUCH-1, 1150)
# every ring has its own weather: snow falls only on the winter, leaves only on the autumn, fireflies only in the night, petals blow through the dawn
def weather(name, src, k, n, size, H, v, drift, spin, kinds=1):
    """k = number of the ring: things that fall (or rise: v < 0) only between its two borders"""
    a = R.uniform(0, 6.28, n); rk = [q[1] for q in T.RING]+[B.R_BASE]; r = np.sqrt(R.uniform(max(46, rk[k+1]-16)**2, (rk[k]+9)**2, n))
    def an(g, f, p, rot, sz, kind):
        z = xyz(g, p); d = ga(g, "delay"); w = d*6.283; x, y = z[0]+(f*.05+w).sin()*drift-float(T.FL[0]), z[1]+(f*.041+w*2).cos()*drift-float(T.FL[1]); rr = (x*x+y*y).sqrt()+B.wob(g, x, y); h = (z[2]/H-(f-1076)*v/30/H*(d*.6+.7))._m("FRACT")*H; on = rr.gt(ringval(g, k+1)+.8)*(1-rr.gt(ringval(g, k)-.8))*(h/H).step(1., .8)*(1 if v > 0 else (h/H).step(0, .1)); q = xyz(g, rot)
        return vec(g, x+float(T.FL[0]), y+float(T.FL[1]), h), vec(g, q[0]+f*spin*(d+.4), q[1]+f*spin*.7, q[2]), vm(g, "SCALE", sz, on), kind
    o = show(scatter(name, src, np.stack([T.FL[0]+r*np.cos(a), T.FL[1]+r*np.sin(a), R.uniform(0, H, n)], 1), R.uniform(0, 6.28, (n, 3)), size*R.uniform(.55, 1.25, n), R.integers(0, kinds, n), C_B, None, an, delay=R.uniform(0, 1, n)), 1077); o.visible_shadow = False; return o
u, v_ = np.meshgrid(np.linspace(0, 1, 7), np.linspace(-1, 1, 4), indexing="ij"); leafm = lambda c, w, name: (lambda m_: [mesh("%s%d" % (name, i), [G.part(np.stack([(u-.5)*2, v_*w*np.sin(np.clip(u*.96+.02, 0, 1)*pi)**.7, .25*(u-.5)**2*(1+i)+.18*v_**2], -1).reshape(-1, 3), G.grid_faces(7, 4))], [m_]) for i in range(3)])(B.leaf(name, c))
weather("snowfall", lib("flake", [mesh("flake", G.sphere(5, 7), [B.flake()])]), 5, 6500, .115, 22., 3.2, 1.6, 0.); weather("leaffall", lib("leaf", leafm((.80, .24, .02), .5, "leaf")), 4, 1700, .85, 20., 3.4, 3., .11, 3); weather("fireflies", lib("glow", [mesh("glow", G.sphere(6, 8), [B.glow()])]), 3, 900, .125, 14., -1.1, 3., 0.); weather("petals", lib("petal", leafm((.95, .55, .62), .7, "rosepetal")), 0, 1500, .75, 18., 1.6, 6., .08, 3)
M_HILL, nt = B.M("hill"); tb = xyz(nt, B.attr(nt, "tb")); n_ = B.noise(nt, B.pos(nt), .55, 6., .7); c = B.ramp(nt, tb[0], [(0., (.014, .040, .012)), (.4, (.030, .070, .016)), (.75, (.062, .095, .020)), (1., (.105, .090, .022))]); c = B.mix(nt, (tb[1]*.8+n_*.5).step(.25, .85), B.vm(nt, "SCALE", c, .22), c); B.finish(nt, B.smix(nt, .25, B.bsdf(nt, c, .85, .1, B.bump(nt, n_, 1.4, 1.)), B.transl(nt, c)), 240., .92)
obj("hills", mesh("hills", G.hills(T.RL-6, 520), [M_HILL]), C_B, None, T.FL)
HAZED = {}
def hazed(m):
    """copy of a leaf or bark material of the older film with our morning mist"""
    if m.name not in HAZED:
        c = m.copy(); c.name = "LL_far_"+m.name[:30]; nt = c.node_tree; o = [x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"][0]; s = E(nt, o.inputs[0].links[0].from_socket); nt.nodes.remove(o); B.finish(nt, s, 260., .62); HAZED[m.name] = c
    return HAZED[m.name]
L_TREE = lib("tree", [TREES[k].data for k in ("oak_a_hero", "beech_b_hero", "alder_b_mid", "beech_young_hero", "hazelbush_hero", "hazelbush_hero", "thornbush_b_mid")])
for o in L_TREE.objects:
    for sl in o.material_slots: m = sl.material; sl.link = "OBJECT"; sl.material = hazed(m)
n = 1500; a = R.uniform(0, 2*pi, n); r = T.RL-7+R.random(n)**1.6*120; hh_ = np.maximum(0, (r-T.RL+6)/520-.02)**.8*np.maximum(14, 34+26*np.sin(a*3+1)+16*np.sin(a*7+2)+9*np.sin(a*17))*1.4-1.4-np.clip((r-T.RL-8)/25, 0, 1)*6.5          # trees up on the hills stand in the canopy, not above it
scatter("far_wood", L_TREE, np.stack([T.FL[0]+r*np.cos(a), T.FL[1]+r*np.sin(a), hh_], 1), R.uniform(0, 6.28, n), *(lambda k: (np.where(k < 4, R.uniform(1.0, 1.8, n), R.uniform(2.6, 5.0, n)), k))(R.choice(7, n, p=[.14, .14, .16, .10, .20, .16, .10])), C_B)
for o in C_B.objects:
    if not o.animation_data: show(o, T.F_PEEK-1)

for o in bpy.data.objects:                                                                  # small things that fly: no soft light bounces off them (time)
    if any(o.name.startswith("LL_"+n_) for n_ in ("snowfall", "leaffall", "fireflies", "petals", "slapspray", "slapdrops", "beads", "threads", "pollen", "egrets", "flies", "rill", "dew", "uprain", "burst", "far_wood", "giantwillow")): o.visible_diffuse = False
for o in C_B.objects:
    if o.name.startswith(("LL_far_wood", "LL_giantwillow", "LL_hills")):
        for p_ in ("hide_render", "hide_viewport"): setattr(o, p_, False); o.keyframe_insert(p_, frame=1153); setattr(o, p_, True); o.keyframe_insert(p_, frame=1154)
# ------------------------------------------------------------------ light, gates
def sun(name, d, e, c, a=.6): l = bpy.data.lights.new("LL_"+name, "SUN"); l.energy = e; l.color = c; l.angle = math.radians(a); o = bpy.data.objects.new("LL_"+name, l); C_X.objects.link(o); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = gate.Vector(d).to_track_quat("Z", "Y"); return o
sg = sun("sun_garden", B.SUN_A, 11.0, (1., .90, .68)); q0 = sg.rotation_quaternion.copy(); q1 = gate.Vector((.60, -.30, -.62)).to_track_quat("Z", "Y"); q1.negate() if q0.dot(q1) < 0 else None
for f_, q_ in ((900, q0), (936, q0), (944, q1), (1010, q1)): sg.rotation_quaternion = q_; sg.keyframe_insert("rotation_quaternion", frame=f_)
show(sg, None, 1016); fl = show(sun("fill_garden", (.10, -.80, -.45), 4.8, (.70, .84, 1.), 30), None, 1016)
show(sun("fill_dream", (-.35, -.80, .42), .55, (.80, .84, 1.), 45), 1012, 1100); l = bpy.data.lights.new("LL_sun_dream", "SPOT"); DS = 1800.; v = gate.Vector(B.SUN_B).normalized(); l.energy = 3.4*4*pi*DS*DS; l.spot_size = math.radians(25); l.spot_blend = 0; l.shadow_soft_size = DS*math.tan(math.radians(.35)); B.sun_lamp_nodes(l); o = bpy.data.objects.new("LL_sun_dream", l); C_X.objects.link(o); o.location = gate.Vector(T.FL)+v*DS; hl = show(sun("light_heart", (.66, -.40, .50), 0., (1., .78, .50), 3), 1124); [(setattr(hl.data, "energy", e_), hl.data.keyframe_insert("energy", frame=f_)) for f_, e_ in ((1126, 0.), (1152, 4.2), (1201, 5.2))]; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = v.to_track_quat("Z", "Y"); show(o, 945)
# a light inside the flower: while it opens it glows like a lantern as big as a cathedral
l = bpy.data.lights.new("LL_lantern", "POINT"); l.color = (1., .62, .26); l.shadow_soft_size = 3.2; ln_ = bpy.data.objects.new("LL_lantern", l); C_X.objects.link(ln_); ln_.location = (*T.FL[:2], 11.5); show(ln_, 1024)
for f_, e_ in ((1024, 0.), (1030, 900.), (1042, 7000.), (1056, 11500.), (1070, 10500.), (1080, 6000.), (1096, 3000.), (1128, 3000.), (1160, 1200.)): l.energy = e_; l.keyframe_insert("energy", frame=f_)
gate.add_paint(cam, T.X_IN, scale=.5); root, win, rim = gate.add_gate(T.X_OUT, tuple(T.HEART), T.GATE_SIZE, normal=tuple(-T.GATE_DIR), up=(0, 1, 0), rim="frame", cam=cam, open=1138, flat=(1171, 1190), paint=(1173, 1191))
me = win.data.copy(); me.name = "LL_lid"; me.materials.clear(); me.materials.append(B.lid()); lid = obj("lid", me, C_X, root, (0, 0, .03)); lid.visible_shadow = False
for o in [root, rim, win, lid]:
    if o and o is not win: show(o, 1120)
sc.frame_start, sc.frame_end = 931, 1200; look.base(sc, "lilies"); f = os.path.join(HERE, "lilies.blend" if PUB else "lilies_dev.blend")
bpy.context.preferences.filepaths.save_version = 0
if not os.environ.get("LL_NOSAVE"): bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, copy=False)
print("BUILT %s in %.0fs, %.0f MB" % (f, time.time()-T0, os.path.getsize(f)/1e6 if os.path.exists(f) else 0), flush=True)
