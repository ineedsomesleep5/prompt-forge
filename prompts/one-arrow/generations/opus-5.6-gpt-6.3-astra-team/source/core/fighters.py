"""POSE: every full-detail fighter near the path (x 27..46). build(S) for core/film.py.
Places: core/fighters.json (groups; CAM may edit). Poses: core/battle.py. Dressed men: publish/F_<name>.blend, grey mannequins until then.
Each man hangs under one Empty (POSE_at_<name>); his rig is keyed over the whole film at FIXED frames, so sections always agree."""
import bpy, os, sys, math, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import samurai as SM, battle as BT, path as PT
RANGE = (1, 864)
T0 = PT.tw(PT.EV["swords"])
FKEYS = [1, 13, 25, 37, 49, 61, 73, 85, 97] + list(range(109, 268, 12)) + list(range(268, 313, 6))[:-1] + list(range(312, 433, 3)) + list(range(444, 817, 12)) + list(range(816, 848, 2)) + [864]
def data(): return json.load(open(P("core", "fighters.json")))
def men():
    """name -> dict(pose, side, var, M = world matrix of the place)"""
    r = {}
    for g, G in data()["groups"].items():
        MG = Matrix.Translation((G["x"], G["y"], 0)) @ Matrix.Rotation(math.radians(G["rot"]), 4, 'Z')
        for n, (pose, side, var, dx, dy, h, z) in G["members"].items(): r[n] = dict(pose=pose, side=side, var=var, group=g, M=MG @ Matrix.Translation((dx, dy, z)) @ Matrix.Rotation(math.radians(h), 4, 'Z'))
    return r
def ground(x, y):
    import ground as G; return float(G.ground_z(x, y))
RATE = 3.         # the men's own clock runs three times as fast as the world clock of the arrow: a blow is seen to land, at about twenty-fold slow motion
_TP = {}
def moment(name):
    """world seconds at which the lens has this man right before it (his tuned pose, s = 0); path.py and the places are frozen, so this is a constant"""
    if not _TP:
        for n, m in men().items():
            x = (m["M"] @ SM.place_matrix(BT.P[m["pose"]])).translation.x - 1.55; _TP[n] = PT.tw(380) if n.startswith("cross") else PT.tw(next((f for f in range(100, 846) if PT.tip(f)[0] - .85 > x), 846))
    return _TP[name]
def own(name, t):
    """seconds of own motion of a man at world time t (absolute): fast through his moment, slower far from it, never quite still"""
    u = t - moment(name); return .10 * math.tanh(RATE * u / .10) + .0002 * u
def clock(f, name): return own(name, PT.tw(f))
def swing(f, seed):
    """seconds of own motion at film frame f: straight through the moment of the arrow, calms down far from it, never quite still"""
    t = PT.tw(f) - T0; return .11 * math.tanh(t / .11) + .010 * math.sin(t * 5.3 + seed) - .010 * math.sin(seed)
def keys(rig, pose, seed, frames=None, name=None):
    pr = bpy.context.preferences.edit; old = pr.keyframe_new_interpolation_type; pr.keyframe_new_interpolation_type = 'LINEAR'; last = None
    for f in frames or FKEYS: q = BT.moved(BT.P[pose], clock(f, name) if name else swing(f, seed)); D = SM.solve(q); SM.apply(rig, D, f)
    pr.keyframe_new_interpolation_type = old
def at(name, m, coll):
    e = bpy.data.objects.new("POSE_at_" + name, None); coll.objects.link(e); e.empty_display_size = .2; M = m["M"].copy(); M.translation.z += ground(*M.translation.xy) + .02; e.matrix_world = M; return e
PX = {}
def mannequin(name, m, coll):
    """grey body with helmet, mask, hands and weapon"""
    c = bpy.data.collections.new("POSE_" + name); coll.children.link(c)
    if not PX:
        b = append_collection("publish/BODY.blend", "BODY"); PX["src"] = b; bpy.context.scene.collection.children.unlink(b)
    mp = {}
    for o in PX["src"].objects:
        if o.name.startswith("BODY_eye"): continue
        n = o.copy(); mp[o] = n; c.objects.link(n)
        if o.type == 'ARMATURE': n.data = o.data.copy(); rig = n
    for n in mp.values():
        if n.parent in mp: n.parent = mp[n.parent]
        for md in n.modifiers:
            if md.type == 'ARMATURE': md.object = rig
    SM.fix_rig(c, "POSE_RIG_" + name); w = m["side"]; col = (.10, .11, .15) if w == "A" else (.20, .055, .04); body = next(n for n in mp.values() if n.type == 'MESH'); g = SM.mat("POSE_px" + w, col, .6); body.data = PX.setdefault("body" + w, body.data.copy()); body.data.materials.clear(); body.data.materials.append(g)
    for part in ("KABUTO", "MASK", "HANDS"): SM.proxy(part, w, c)
    wp = BT.P[m["pose"]].get("weapon"); wood = SM.mat("POSE_pole", (.10, .06, .03)); st = SM.mat("POSE_steel", (.6, .62, .65), .25, 1)
    if wp == "katana": SM.proxy("KATANA", w, c)
    if wp == "yari": SM.tube("YARI", [(0, 0, -1.5), (0, 0, 1.9)], [.016, .014], c, wood, "sword"); SM.tube("YARI_h", [(0, 0, 1.9), (0, 0, 2.05), (0, 0, 2.2)], [.012, .016, .001], c, st, "sword", 8, .4)
    if wp == "naginata": SM.tube("NAGI", [(0, 0, -1.0), (0, 0, 1.15)], [.017, .015], c, wood, "sword"); SM.tube("NAGI_h", [(0, 0, 1.15), (0, -.01, 1.4), (0, .04, 1.68)], [.018, .022, .002], c, st, "sword", 8, .25)
    for o in list(c.objects):
        if "crest" in o.name or "saya" in o.name or "horn" in o.name or "mane" in o.name: bpy.data.objects.remove(o); continue
        if o != rig and o != body and o.parent is None: SM.attach(o, rig)
    return c, rig
def place(name, m, c, rig, coll):
    e = at(name, m, coll); rig.parent = e; rig.matrix_parent_inverse = Matrix.Identity(4); p = BT.P[m["pose"]]; rig.matrix_basis = SM.place_matrix(p)
    return e
def build_px(S, coll=None):
    coll = coll or bpy.data.collections.new("POSE_FIGHTERS"); 
    if coll.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(coll)
    for i, (n, m) in enumerate(men().items()): c, rig = mannequin(n, m, coll); keys(rig, m["pose"], i * 1.7, name=n); place(n, m, c, rig, coll)
    return coll
def seat(m):
    """dressing space (man at the origin, facing +X) -> world"""
    W = m["M"] @ SM.place_matrix(BT.P[m["pose"]]); z = ground(*W.translation.xy) if m["group"] != "C" else 0.
    return Matrix.Translation((0, 0, z + SINK)) @ W @ SM.place_matrix(dict(place=(0, 0, 0))).inverted()
def bring(f, names):
    """published collections: materials, meshes and actions stay LINKED (appending gets slower with every material in the scene, linking does not), the objects are local copies, so they can be keyed and parented. film.py makes everything local when it saves a scene."""
    with bpy.data.libraries.load(f, link=True, relative=False) as (x, y): y.collections = [n for n in names if n in x.collections]
    r = {}
    for lc in y.collections:
        c = bpy.data.collections.new(lc.name); mp = {}; r[lc.name] = c
        for o in lc.all_objects: n = o.copy(); n.name = o.name; mp[o] = n; c.objects.link(n)
        for n in mp.values():
            if n.parent in mp: M = n.matrix_parent_inverse.copy(); n.parent = mp[n.parent]; n.matrix_parent_inverse = M
            for md in n.modifiers:
                if getattr(md, "object", None) in mp: md.object = mp[md.object]
    return r
def dressed(S, name, m, coll):
    """publish/F_<name>.blend: animated for the whole film; only its place comes from fighters.json"""
    c = bring(P("publish", f"F_{name}.blend"), [f"F_{name}"])[f"F_{name}"]; coll.children.link(c); stand(c, "POSE_at_" + name, m); return c
def stand(c, name, m):
    e = bpy.data.objects.new(name, None); c.objects.link(e); e.empty_display_size = .2; e.matrix_world = seat(m)
    for o in c.objects:
        if o.parent is None and o != e: o.parent = e; o.matrix_parent_inverse = Matrix.Identity(4)
SINK = .012       # soles sink into trampled snow: body sole is 16 mm under 0 in pose space
NEAR = 9.         # metres: closer than this = the animated, detailed man; further = a light mesh on the same moving skeleton (publish/F_FAR_*.blend). The change happens at a fixed film frame per man.
def split(S, p, a, b):
    """first film frame in which the lens is closer than NEAR to p; the same answer in every section"""
    for f in range(max(1, a), min(846, b) + 1):
        if (S.cam_at(f).loc - p).length < NEAR: return f
    return b + 1
def FARS():
    import glob; return sorted(glob.glob(glob.escape(P("publish")) + "/F_FAR_*.blend"))
def build(S=None):
    coll = bpy.data.collections.new("POSE_FIGHTERS"); bpy.context.scene.collection.children.link(coll); n = 0; px = 0; out = []; far = []; film = S is not None and hasattr(S, "window") and hasattr(S, "cam_at")
    for i, (name, m) in enumerate(men().items()):
        if os.environ.get('POSE_ONLY') and name not in os.environ['POSE_ONLY'].split(','): continue      # tests
        a, b = (-99, 9999)
        if S is not None and hasattr(S, "window"):
            q = (m["M"] @ SM.place_matrix(BT.P[m["pose"]])).translation; a, b = S.window((q.x, q.y, 1.), 1.4)
            if not S.needs(a, b): out.append(name); continue
            if film and FARS():
                k = split(S, Vector((q.x, q.y, 1.)), a, b)
                if a < k and S.needs(a, k - 1, 0): far.append((name, m, a, k - 1))
                if k > b or not S.needs(k, b): continue
                a = k
        if os.path.exists(P("publish", f"F_{name}.blend")): c = dressed(S, name, m, coll); n += 1
        else: c, rig = mannequin(name, m, coll); keys(rig, m["pose"], SM.hash_(name), name=name); place(name, m, c, rig, coll); px += 1
        if S is not None and hasattr(S, "show") and a > -99: S.show([o for o in c.objects if o.type in ("MESH", "CURVE", "CURVES")], a, b)
    if far:
        got = {}; want = ["FAR_" + q[0] for q in far]
        for f in FARS(): got.update(bring(f, want))
        for name, m, a, b in far:
            c = got.get("FAR_" + name)
            if c is None: print("POSE: NO FAR VERSION OF", name); continue
            coll.children.link(c); stand(c, "POSE_far_" + name, m)
            if S is not None: S.show([o for o in c.objects if o.type == "MESH"], a, b)
    print("POSE:", n, "dressed men,", px, "mannequins,", len(far), "far versions, not in these frames:", *out); return coll
