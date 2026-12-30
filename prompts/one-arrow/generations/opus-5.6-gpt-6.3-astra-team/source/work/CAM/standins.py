"""grey stand-ins for the rough cut (only with --set rough=1). Each is skipped as soon as the owner's real proxy exists (SKIP decided in build)."""
import bpy, math, random, os, sys
from mathutils import Vector, Matrix, Quaternion
import samurai as A
from common import append_collection, P
def dummy(S, name, w, pose, loc, col=None, parts=("KABUTO", "MASK", "KATANA", "HANDS"), motion=None, key=None):
    c = append_collection("publish/BODY.blend", "BODY"); c.name = "CAM_D_" + name; rig = A.fix_rig(c, "CAM_RIG_" + name)
    old = A.SKIP; A.SKIP = {"HAIR"}
    n0 = set(c.objects)
    for p in parts: A.proxy(p, w, c)
    A.SKIP = old
    for o in list(c.objects):
        if o in n0 or o.type != 'MESH': continue
        if (o.name.startswith("POSE_px_KATANA") and pose.get("noblade")) : bpy.data.objects.remove(o); continue
        A.attach(o, rig)
    for o in c.objects:
        if o.name.startswith("BODY_mesh"): o.data.materials.clear(); o.data.materials.append(S.mat("CAM_body" + w, (.035, .036, .042) if w == "A" else (.10, .03, .025), .6))
        if o.type == 'ARMATURE': o.hide_render = True
        o["cam_standin"] = 1
    p = dict(pose); p["place"] = loc; D = A.solve(p); rig.matrix_world = A.place_matrix(p); A.apply(rig, D); return c, rig
def draw_pose():
    import battle as Bt
    return dict(pelvis=(0, 0, .86), pelvis_r=(-6, 0, 0), spine=(0, 0, 0), chest=(2, -2, 0), head=(80, 0, -4), footL=(.05, .34, 20, 0), footR=(.05, -.36, -30, 0), kneeL=(1, .3, 0), kneeR=(1, -.3, 0),
        holdL=Bt.fist((.15, .80, 1.435), (0, 0, 1), (0, 1, 0), "L"), holdR=Bt.fist((.15, -.10, 1.50), (.1, .1, 1), (0, 1, 0), "R"), hands="grip", elbowR=(-.5, -1, .1), elbowL=(.0, .2, -1))
def catch_pose():
    import battle as Bt
    return dict(pelvis=(0, 0, .86), pelvis_r=(10, 2, 0), spine=(2, 2, 0), chest=(4, 2, 0), head=(-2, 2, 0), footL=(.25, .22, 12, 0), footR=(-.3, -.26, -34, 0), kneeL=(1, .2, 0), kneeR=(1, -.3, 0),
        holdR=Bt.fist((.355, .035, 1.60), (0.0, .95, .3), (.0, -.3, .95), "R"), holdL=Bt.fist((.05, .34, .82), (.5, .1, -.8), (1, 0, 0), "L"), hands="grip", elbowR=(.2, -1, -.6), elbowL=(-.4, .8, -.5))
def bow(S):
    m = S.mat("CAM_bow", (.02, .015, .012), .35); st = S.mat("CAM_string", (.5, .45, .35), .7); c = bpy.data.collections.new("CAM_BOW"); S.scene.collection.children.link(c)
    def curve(nm, pts, r, mt):
        k = bpy.data.curves.new(nm, 'CURVE'); k.dimensions = '3D'; k.bevel_depth = r; k.use_fill_caps = True; s = k.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True
        for q, p in zip(s.points, pts): q.co = (*p, 1)
        k.materials.append(mt); o = bpy.data.objects.new(nm, k); c.objects.link(o); return o
    top, low = Vector((.42, .02, 2.62)), Vector((.50, .02, .72)); g = Vector((.80, .022, 1.45))
    curve("CAM_stave", [low, (.66, .02, .86), (.80, .022, 1.15), g, (.82, .022, 1.75), (.74, .02, 2.2), (.58, .02, 2.5), top], .012, m)
    a = curve("CAM_string_drawn", [low, (-.05, 0, 1.49), (-.05, 0, 1.51), top], .0016, st); a.data.splines[0].type = 'POLY'; S.show([a], 1, 98)
    b = curve("CAM_string_free", [low, (.55, .02, 1.5), top], .0016, st); S.show([b], 99, 864); return c
def foe(S):
    bpy.data.meshes
    n0 = set(bpy.data.objects); S._fb_arrow(); obs = [o for o in bpy.data.objects if o not in n0]; e = next(o for o in obs if o.type == 'EMPTY'); return e, obs
def build(S):
    have = lambda *a: os.path.exists(P(*a)); X = str(S.opt.get("skip", "")).split("+")
    if "B" not in X and S.needs(1, 175): dummy(S, "B", "B", {**draw_pose(), "noblade": 1}, (0, .15, -90))
    if "BOW" not in X and S.needs(1, 175): bow(S)
    if "A" not in X and S.needs(560, 864): dummy(S, "A", "A", {**catch_pose(), "noblade": 1}, (80.045, .035, 180))
    if "DUEL" not in X and S.needs(200, 470):
        for nm, w, pose, loc in DUELS:
            p = A.POSES["S_" + pose]; dummy(S, nm, w, p, loc)
            if p.get("weapon") in ("yari", "naginata"):
                pass
    if "ARROW" not in X: S._fb_arrow()
    if "FOE" not in X and S.needs(540, 640):
        e, obs = foe(S); e.name = "CAM_FOE"; e.animation_data_clear(); fx = lambda f: 64 + .95 * (64 - S.path.tip(f)[0]) if f < 602 else 64.0
        S.bake(e, "location", lambda f: (fx(f), 0, 1.66)); e.rotation_quaternion = Quaternion((0, 0, 1), math.pi); S.show(obs, 540, 640)
DUELS = [("cut", "B", "CUT", (28.0, -1.4, -70)), ("guard", "A", "GUARD", (28.6, -2.8, 110)), ("thrust", "B", "THRUST", (30.4, 1.3, 50)), ("parry", "A", "PARRY", (31.9, 3.0, 230)), ("kick", "B", "KICK", (33.4, -1.5, -60)), ("thrown", "A", "THROWN", (34.2, -2.9, 120)),
    ("kneel", "B", "KNEEL", (35.9, 1.45, 115)), ("smash", "A", "SMASH", (35.3, 2.75, -65)), ("cr1", "A", "CROSS_1", (38, .95, -90)), ("cr2", "B", "CROSS_2", (38, -.95, 90)), ("gr1", "B", "GRAP_1", (41.6, -1.6, -90)), ("gr2", "A", "GRAP_2", (41.6, -2.6, 90)), ("charge", "A", "CHARGE", (43.2, 1.45, 190)), ("stagger", "A", "STAGGER", (44.6, -1.7, 150))]
