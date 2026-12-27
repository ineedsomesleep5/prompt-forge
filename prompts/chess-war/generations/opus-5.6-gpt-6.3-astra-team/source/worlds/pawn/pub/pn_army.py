"""the two armies: 72 ranks x 152 files each, as instances with three levels of detail; the leaping front rank; the giants in the haze"""
import bpy, sys, math, numpy as np
sys.path[:0] = [r"{{FOLDER}}\shared", r"{{FOLDER}}\shared\pieces"]
import army, pawn
import pn_core as C
from pn_nodes import geogroup, add_mod
from pn_wheat import G, lib, points

def hazed(m, haze):
    """copy of a shared material with the distance haze of this world in front of the output"""
    n = "PN_"+m.name; k = bpy.data.materials.get(n)
    if k: return k
    from pn_nodes import NT
    k = m.copy(); k.name = n; t = NT(k.node_tree); o = next(x for x in k.node_tree.nodes if x.type == "OUTPUT_MATERIAL"); src = o.inputs[0].links[0].from_socket; t.link(haze(t, src), o.inputs[0]); return k
def meshes(side, haze):
    r = []
    for lod in (0, 1, 2):
        o = pawn.build(side, lod, "PN_lib_%s%d" % (side, lod), fine=(1., 1.75, 2.2)[lod]); me = o.data; bpy.data.objects.remove(o); me.transform(__import__("mathutils").Matrix.Scale(C.K, 4))
        for i, m in enumerate(me.materials): me.materials[i] = hazed(veined(scaled(m)) if "marble_%d" % lod in m.name and "inside" not in m.name and lod < 2 else scaled(m), haze)
        me.materials.append(foot(side)); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); ce = np.empty(len(me.polygons)*3); me.polygons.foreach_get("center", ce); nz = np.empty(len(me.polygons)*3); me.polygons.foreach_get("normal", nz); q = (ce.reshape(-1, 3)[:, 2] < .02) & (nz.reshape(-1, 3)[:, 2] < -.9); mi[q] = 3; me.polygons.foreach_set("material_index", mi)
        r.append(me)
    return r
def foot(side):
    """underside of a pawn: light pours out while it is in the air"""
    n = "PN_foot_"+side; m = bpy.data.materials.get(n)
    if m: return m
    from pn_nodes import material
    m, t, out = material(n); g = t.n("ShaderNodeAttribute", attribute_type="INSTANCER", attribute_name="army_glow").outputs["Fac"]; P = t.v("SCALE", t.n("ShaderNodeTexCoord").outputs["Object"], scale=1/C.PR); r = t.v("LENGTH", t.v("MULTIPLY", P, (1, 1, 0))); a = t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 3.2, "Detail": 6., "Roughness": .62}, 0); v = t.n("ShaderNodeTexVoronoi", {"Vector": t.v("ADD", P, t.v("SCALE", t.n("ShaderNodeTexNoise", {"Vector": P, "Scale": 3.}, 1), scale=.35)), "Scale": 3.4}, 0, feature="DISTANCE_TO_EDGE")
    k = t.m("ADD", t.m("MULTIPLY", t.rng(v, .10, .0), .9), t.m("MULTIPLY", t.rng(a, .42, .70), .55)); k = t.m("MULTIPLY", k, t.rng(r, 1.0, .72)); st = [(0, (.0, .0, .0)), (.35, (.55, .22, .03)), (.7, (1.6, .85, .20)), (1, (3.2, 2.2, .8))] if side == "w" else [(0, (0, 0, 0)), (.35, (1.0, .08, .004)), (.7, (3.6, .80, .05)), (1, (8., 4.0, .60))]
    b = t.n("ShaderNodeBsdfPrincipled", {"Base Color": (.55, .53, .50, 1) if side == "w" else (.01, .009, .01, 1), "Roughness": .5 if side == "w" else .2, "Emission Color": t.ramp(k, st), "Emission Strength": t.m("MULTIPLY", g, 5.)}); t.link(b.outputs[0], out.inputs[0]); return m
def veined(k):
    """our pawns stand right in front of the lens: the same Carrara, but every piece shows its veins (wider, darker, no empty patches). Works on our own copy only"""
    if k.get("pn_veined"): return k
    k["pn_veined"] = 1; hit = 0
    R = {(.135, 0, 0, 1): (.175, 0, 0, 1), (.33, .60, .25, 1): (.25, .50, .55, 1), (.017, 0, 0, 1): (.027, 0, 0, 1), (.36, .56, 0, 1): (.26, .44, .25, 1), (.034, 0, 0, 1): (.044, 0, 0, 1), (.44, .60, 0, 1): (.36, .52, .10, 1)}
    K = {(.50, .525, .565): (.36, .385, .435), (.235, .255, .29): (.13, .145, .175), (.42, .375, .32): (.30, .26, .215), (.31, .335, .375): (.20, .22, .26)}
    for q in k.node_tree.nodes:
        if q.type == "MAP_RANGE":
            v = [q.inputs[i] for i in (1, 2, 3, 4)]; key = tuple(round(x.default_value, 4) for x in v)
            for a, b in R.items():
                if all(abs(x-y) < 1e-3 for x, y in zip(key, a)): hit += 1; [setattr(x, "default_value", y) for x, y in zip(v, b)]; break
        elif q.type == "MIX":
            for x in (q.inputs[6], q.inputs[7]):
                if x.is_linked: continue
                for a, b in K.items():
                    if all(abs(p-r) < 2e-3 for p, r in zip(x.default_value[:3], a)): hit += 1; x.default_value = (*b, 1); break
    print("VEINED", k.name, hit, "of", len(R)+len(K)); return k
def scaled(m):
    """the army materials think in piece units (object coordinates): our mesh is in metres, so scale the coordinates instead of the object"""
    n = m.name+"_m"; k = bpy.data.materials.get(n)
    if k: return k
    k = m.copy(); k.name = n; nt = k.node_tree
    for tc in [x for x in nt.nodes if x.type == "TEX_COORD"]:
        ls = [l for l in nt.links if l.from_node == tc and l.from_socket.name == "Object"]
        if not ls: continue
        v = nt.nodes.new("ShaderNodeVectorMath"); v.operation = "SCALE"; v.inputs["Scale"].default_value = 1/C.K; to = [l.to_socket for l in ls]; nt.links.new(tc.outputs["Object"], v.inputs[0])
        for s in to: nt.links.new(v.outputs[0], s)
    for b in nt.nodes:
        if b.type == "BUMP" and not b.inputs["Distance"].is_linked: b.inputs["Distance"].default_value *= C.K
        if b.type == "BSDF_PRINCIPLED": b.inputs["Subsurface Scale"].default_value *= C.K
    for oi in [x for x in nt.nodes if x.type == "OBJECT_INFO"]:      # Blender's own random number changes with the detail level (it mixes in the object's name): the veins would jump. Our number stays with the pawn
        to = [l.to_socket for l in nt.links if l.from_node == oi and l.from_socket.name == "Random"]
        if to: a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_type = "INSTANCER"; a.attribute_name = "pn_seed"; [nt.links.new(a.outputs["Fac"], q) for q in to]
    return k

def place(t, geo, cam, coll, rot, near=9.5, mid=90.):
    """instances with level of detail by distance to the lens; rot = rotation socket, evaluated on the points"""
    X, Y, D, R = t.cam(cam); lod = t.m("ADD", t.m("GREATER_THAN", R, near), t.m("GREATER_THAN", R, mid))
    return t.n("GeometryNodeInstanceOnPoints", {"Points": geo, "Instance": t.coll(coll), "Pick Instance": True, "Instance Index": lod, "Rotation": rot, "Scale": t.xyz(t.rnd(.985, 1.015, 31), t.rnd(.985, 1.015, 31), t.rnd(.98, 1.02, 32))}, 0)
def euler(t, x=0., y=0., z=0.): return t.n("FunctionNodeEulerToRotation", {0: t.xyz(x, y, z)}, 0)
def axang(t, ax, deg): return t.n("FunctionNodeAxisAngleToRotation", {"Axis": ax, "Angle": t.m("RADIANS", deg)}, 0)
def rmul(t, first, then): return t.n("FunctionNodeRotateRotation", {0: first, 1: then}, 0, rotation_space="GLOBAL")

def build(cam, haze):
    T = C.tau(C.FR); hy, hz, ha, hw = C.hop(T); libs = {s: lib("PN_lod_"+s, meshes(s, haze)) for s in "wb"}
    for s, d in (("w", 1.), ("b", -1.)):                            # everything behind the front rank
        P = np.array([(10*i+5., -d*(C.GAP0+5+10*r), 0) for r in range(1, C.RANKS) for i in C.FILES]); o = points("PN_army_"+s, P, pn_seed=np.random.default_rng(61 if s == "w" else 62).random(len(P))); g, t, gi, go = geogroup("PN_army_"+s); t = G(g)
        off = t.xyz(0., t.m("MULTIPLY", t.key("hop_y", hy), d), t.key("hop_z", hz)); geo = t.n("GeometryNodeSetPosition", {"Geometry": gi.outputs[0], "Offset": off}, 0); geo = t.n("GeometryNodeStoreNamedAttribute", {"Geometry": geo, "Name": "army_glow", "Value": t.key("glow", C.glow(T)*(1. if s == "w" else .22))}, 0, data_type="FLOAT", domain="POINT")
        wd = t.rnd(0., 6.283, 21); wob = axang(t, t.xyz(t.m("COSINE", wd), t.m("SINE", wd), 0.), t.m("ADD", t.m("MULTIPLY", t.key("wobble", hw), t.rnd(.3, 1.2, 22)), t.rnd(-.5, .5, 23)))
        rot = rmul(t, rmul(t, euler(t, 0., 0., t.rnd(0., 6.283, 24)), axang(t, (1, 0, 0), t.m("MULTIPLY", t.key("tilt", ha), -d))), wob); g.links.new(place(t, geo, cam, libs[s], rot, 21. if s == "w" else 9.5), go.inputs[0]); add_mod(o, g)
    # front rank: position from a table (file x frame), because every pawn jumps at its own time
    N = np.array(list(C.FILES)); nf = len(C.FR)
    def table(name, pos, tilt, gl): return points(name, pos.reshape(-1, 3), tilt=tilt.ravel(), gl=gl.ravel())
    n = N[:, None]+1; tt = np.broadcast_to(T[None], (len(N), nf)); ST = C.strike(n); air = np.clip((tt-(ST-C.LEAP))/3., 0, 1)*np.where(tt < ST, 1., np.exp(-np.clip(tt-ST, 0, 99)/6.)); GW = np.maximum(np.broadcast_to(C.glow(T)[None], tt.shape), np.where(tt > 262, air*.8, 0)); GB = np.broadcast_to(C.glow(T)[None]*.22, tt.shape)
    tt = np.broadcast_to(T[None], (len(N), nf)); n = N[:, None]+1; X, Y, Z, A = C.leap(tt, np.broadcast_to(n, tt.shape)); before = tt < C.strike(n)-np.where(n == 0, 12.6, C.LEAP*1.36+3.5); before &= tt < 268
    P = np.stack([np.where(before, N[:, None]*10+5., X), np.where(before, -(C.GAP0+5.)+hy[None], Y), np.where(before, hz[None], Z)], -1); A = np.where(before, 0, A); tw = table("PN_table_w", P, A, GW)
    late = tt >= C.strike(N[:, None]); Q = np.stack([np.broadcast_to(N[:, None]*10+5., tt.shape), np.broadcast_to((C.GAP0+5.)-hy[None], tt.shape), np.where(late, -500., hz[None])], -1); tb = table("PN_table_b", Q, np.zeros_like(tt), GB)
    for s, tab, d in (("w", tw, 1.), ("b", tb, -1.)):
        tab.hide_render = True; o = points("PN_front_"+s, np.stack([N*10+5., 0*N, 0*N], -1), pn_seed=np.where((s == "b") & (N == 0), 0., np.random.default_rng(63 if s == "w" else 64).random(len(N)))); g, t, gi, go = geogroup("PN_front_"+s); t = G(g)
        src = t.n("GeometryNodeObjectInfo", {"Object": tab}, "Geometry", transform_space="ORIGINAL"); fr = t.key("frame", C.FR-C.FR[0]); idx = t.m("ADD", t.m("MULTIPLY", t.n("GeometryNodeInputIndex", out=0), float(nf)), t.m("FLOOR", t.m("ADD", fr, .5)))
        smp = lambda val, ty: t.n("GeometryNodeSampleIndex", {"Geometry": src, "Value": val, "Index": idx}, 0, data_type=ty, domain="POINT")
        p = smp(t.n("GeometryNodeInputPosition", out=0), "FLOAT_VECTOR"); a = smp(t.attr("tilt"), "FLOAT"); geo = t.n("GeometryNodeSetPosition", {"Geometry": gi.outputs[0], "Position": p}, 0); geo = t.drop(geo, t.cmp("LESS_THAN", t.sep(t.n("GeometryNodeInputPosition", out=0))[2], -100.))
        wd = t.rnd(0., 6.283, 21); wob = axang(t, t.xyz(t.m("COSINE", wd), t.m("SINE", wd), 0.), t.m("ADD", t.m("MULTIPLY", t.key("wobble", hw), t.rnd(.3, 1.2, 22)), t.rnd(-.3, .3, 23)))
        lean = rmul(t, axang(t, (1, 0, 0), t.m("MULTIPLY", t.key("tilt", np.where(T < 266, ha, 0)), -d)), axang(t, (-1, 1, 0), t.attr("lean"))) if s == "w" else axang(t, (1, 0, 0), t.m("MULTIPLY", t.key("tilt", np.where(T < 266, ha, 0)), -d))
        cap = t.n("GeometryNodeStoreNamedAttribute", {"Geometry": gi.outputs[0], "Name": "lean", "Value": a}, 0, data_type="FLOAT", domain="POINT"); cap = t.n("GeometryNodeStoreNamedAttribute", {"Geometry": cap, "Name": "army_glow", "Value": smp(t.attr("gl"), "FLOAT")}, 0, data_type="FLOAT", domain="POINT"); sp = next(x for x in g.nodes if x.bl_idname == "GeometryNodeSetPosition"); g.links.new(cap, sp.inputs["Geometry"])
        rot = rmul(t, rmul(t, euler(t, 0., 0., t.rnd(0., 6.283, 24)), lean), wob); g.links.new(place(t, geo, cam, libs[s], rot, 22. if s == "w" else 14.5, 100.), go.inputs[0]); add_mod(o, g)
        if s == "w":                                                # between slam 3 and slam 4 the wheat in front of the lens stays in the sun
            for f, v in ((100, True), (233, False), (250, True)): o.visible_shadow = v; o.keyframe_insert("visible_shadow", frame=f)
    return libs

GIANT = 2000./.56                                                   # the field is ONE square of the big board: its pieces are kilometres high
POSITION = {"a1": "wrook", "b1": "wknight", "c1": "wbishop", "d1": "wqueen", "e1": "wking", "f1": "wbishop", "f3": "wknight", "h1": "wrook", "a2": "wpawn", "b2": "wpawn", "c2": "wpawn", "f2": "wpawn", "g2": "wpawn", "h2": "wpawn",
            "a8": "brook", "b8": "bknight", "d8": "bqueen", "e8": "bking", "f8": "bbishop", "g8": "bknight", "h8": "brook", "g4": "bbishop", "a7": "bpawn", "b7": "bpawn", "c7": "bpawn", "d6": "bpawn", "f7": "bpawn", "g7": "bpawn", "h7": "bpawn"}
def giants(haze):
    """the position before 4.dxe5 (d4 and e4 left out: they are the armies themselves), seen from e5"""
    import importlib
    cache = {}
    for sq, pc in POSITION.items():
        s, k = pc[0], pc[1:]
        if pc not in cache:
            me = None
            try:
                mod = importlib.import_module(k); o = mod.build(s, 1, "PN_giant_"+pc); me = o.data; bpy.data.objects.remove(o)
            except Exception as e:
                print("GIANT", pc, "not there yet:", str(e)[:80]); H, R = army.HEIGHT[k], army.RADIUS[k]; p = army.base(R, R*.32, H*.6); army.collar(p, R*.33, R*.58); r, z = p.end
                hr = R*.5; p.arc(0, H-hr, hr, hr, -40, 90, n=20); p.p[-1] = (0., H); me = army.lathe(p, s, 1, "PN_giant_"+pc, chips=False)
            for i, m in enumerate(me.materials): me.materials[i] = hazed(m, haze) if m else m
            cache[pc] = me
        o = bpy.data.objects.new("PN_giant_"+sq, cache[pc]); i, j = "abcdefgh".index(sq[0])-4, int(sq[1])-5; o.location = (i*2000., j*2000., -40.); o.scale = (GIANT,)*3; o.rotation_euler = (0, 0, 0 if s == "w" else math.pi); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o["army_fine"] = 1.
