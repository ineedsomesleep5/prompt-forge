"""horse mesh + own skeleton + bone-heat weights + CC0 clips as world rotation deltas -> work/rig.npz.  Frame: +Y forward, Z up, hooves on 0, height 1.888"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kn_boot import *
import bmesh, numpy as np
D = os.path.join(ROOT, "downloads", "knight"); wipe(); s = bpy.context.scene
ob = [o for o in imp(os.path.join(D, "mint/arabian-horse.glb")) if o.type == "MESH"][0]; bpy.context.view_layer.update(); me = ob.data; me.transform(ob.matrix_world); ob.parent = None; ob.matrix_world = Matrix()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); me.transform(Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Translation((0, 0, .9458))); ob.name = "horse"
# name: (parent, (x, f, z))   head positions; the tail of a bone = head of its child or the given end
B = [("hips", None, (0, -.45, 1.20)), ("spine_1", "hips", (0, -.25, 1.19)), ("spine_2", "spine_1", (0, -.02, 1.17)), ("spine_3", "spine_2", (0, .14, 1.17)), ("spine_4", "spine_3", (0, .27, 1.17)),
     ("spine_5", "spine_4", (0, .36, 1.36)), ("spine_6", "spine_5", (0, .43, 1.54)), ("head", "spine_6", (0, .565, 1.69)), ("mouth", "head", (0, .66, 1.575)),
     ("tail_1", "hips", (0, -.68, 1.235)), ("tail_2", "tail_1", (0, -.80, 1.165)), ("tail_3", "tail_2", (0, -.875, 1.00)), ("tail_4", "tail_3", (0, -.895, .75)), ("tail_5", "tail_4", (0, -.89, .52))]
END = {"head": (0, .93, 1.49), "mouth": (0, .90, 1.44), "tail_5": (0, -.885, .32), "spine_4": (0, .36, 1.36)}
for sd, x in (("l", 1), ("r", -1)):            # left of a horse that looks along +Y is -X
    B += [("ear_"+sd, "head", (x*.065, .615, 1.765)), ("front_scapula_"+sd, "spine_4", (x*.08, .13, 1.27)), ("front_humerus_"+sd, "front_scapula_"+sd, (x*.15, .385, .985)), ("front_leg_upper_"+sd, "front_humerus_"+sd, (x*.155, .22, .87)), ("front_leg_lower_"+sd, "front_leg_upper_"+sd, (x*.133, .245, .475)), ("front_leg_ankle_"+sd, "front_leg_lower_"+sd, (x*.137, .238, .175)), ("front_leg_foot_"+sd, "front_leg_ankle_"+sd, (x*.14, .30, .085)),
          ("back_leg_pelvis_"+sd, "hips", (x*.07, -.40, 1.20)), ("back_leg_upper_"+sd, "back_leg_pelvis_"+sd, (x*.125, -.56, 1.06)), ("back_leg_lower_"+sd, "back_leg_upper_"+sd, (x*.165, -.43, .87)), ("back_leg_ankle_"+sd, "back_leg_lower_"+sd, (x*.135, -.655, .54)), ("back_leg_foot_"+sd, "back_leg_ankle_"+sd, (x*.137, -.66, .175)), ("back_leg_toe_"+sd, "back_leg_foot_"+sd, (x*.14, -.60, .085))]
    END.update({"ear_"+sd: (x*.068, .67, 1.88), "front_leg_foot_"+sd: (x*.14, .36, .01), "back_leg_toe_"+sd: (x*.14, -.55, .01)})
names = [b[0] for b in B]; head = {b[0]: b[2] for b in B}; par = {b[0]: b[1] for b in B}
kid = {"hips": "tail_1", "spine_1": "spine_2", "spine_2": "spine_3", "spine_3": "spine_4", "spine_4": "spine_5", "spine_5": "spine_6", "spine_6": "head"}
kid["hips"] = "spine_1"
for n in names:
    if n in END or n in kid: continue
    c = [m for m in names if par[m] == n]; kid[n] = c[0]
tail = {n: END.get(n) or head[kid[n]] for n in names}
arm = bpy.data.armatures.new("rig"); ao = bpy.data.objects.new("rig", arm); s.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; ao.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
for n in names: e = arm.edit_bones.new(n); e.head = head[n]; e.tail = tail[n]
for n in names:
    if par[n]: arm.edit_bones[n].parent = arm.edit_bones[par[n]]
bpy.ops.object.mode_set(mode="OBJECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ao; bpy.ops.object.parent_set(type="ARMATURE_AUTO")
nv = len(me.vertices); W = np.zeros((nv, len(names)), np.float32); gi = {g.index: names.index(g.name) for g in ob.vertex_groups if g.name in names}
for v in me.vertices:
    for g in v.groups: W[v.index, gi[g.group]] = g.weight
print("INFO unweighted", int((W.sum(1) < 1e-4).sum()), "of", nv)
V = np.empty(nv*3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); me.calc_loop_triangles(); F = np.array([t.vertices[:] for t in me.loop_triangles], np.int32)
# fix unweighted + smooth the weights a little over the mesh
E = np.empty(len(me.edges)*2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
def blur(W, k):
    for _ in range(k):
        S = W.copy(); c = np.ones(nv); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); W = S/c[:, None]
    return W
bad = W.sum(1) < 1e-4
for _ in range(200):
    if not bad.any(): break
    S = blur(W, 1); W[bad] = S[bad]; bad = W.sum(1) < 1e-4
W = blur(W, 7); W /= W.sum(1)[:, None]
# ---- clips
def rots(ao): return {b.name: np.array((ao.matrix_world @ b.matrix).to_3x3().normalized()) for b in ao.pose.bones}, {b.name: np.array((ao.matrix_world @ b.matrix).translation) for b in ao.pose.bones}
clips = {}; Fl = np.diag([-1., -1., 1.])
for c in ("run", "rear", "trot", "kick", "headbut", "idle"):
    before = set(bpy.data.objects); acts = set(bpy.data.actions); obs = imp(os.path.join(D, "m2m/a_%s.glb" % c)); a = [o for o in obs if o.type == "ARMATURE"][0]
    act = a.animation_data.action if a.animation_data and a.animation_data.action else None
    if act is None and a.animation_data and a.animation_data.nla_tracks: act = a.animation_data.nla_tracks[0].strips[0].action; a.animation_data.action = act
    for t in (a.animation_data.nla_tracks if a.animation_data else []): t.mute = True
    a.data.pose_position = "REST"; bpy.context.view_layer.update(); R0, P0 = rots(a); a.data.pose_position = "POSE"
    f0, f1 = act.frame_range; n = int(round(f1-f0))+1; Q = np.tile(np.eye(3), (n, len(names), 1, 1)); T = np.zeros((n, 3))
    for i in range(n):
        s.frame_set(int(f0)+i); R, P = rots(a)
        for k, nm in enumerate(names):
            src = {"tail_5": "tail_4", "ear_l": "ear_1_l", "ear_r": "ear_1_r"}.get(nm, nm)
            if src in R: Q[i, k] = Fl@(R[src]@R0[src].T)@Fl
        T[i] = Fl@(P["hips"]-P0["hips"])
    clips["Q_"+c] = Q.astype(np.float32); clips["T_"+c] = (T*1.2/1.305).astype(np.float32); print("INFO clip", c, n, "frames, fps", s.render.fps, "range", f0, f1, "root T", T.min(0).round(2), T.max(0).round(2))
    for o in obs: bpy.data.objects.remove(o)
np.savez_compressed(os.path.join(HERE, "work", "rig.npz"), V=V.astype(np.float32), F=F, W=W.astype(np.float32), names=np.array(names), par=np.array([names.index(par[n]) if par[n] else -1 for n in names]), head=np.array([head[n] for n in names]), tail=np.array([tail[n] for n in names]), **clips)
print("INFO rig saved", nv, len(F))
