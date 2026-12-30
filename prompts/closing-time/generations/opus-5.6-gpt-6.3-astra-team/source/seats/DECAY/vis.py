"""For every staged mesh object: in which frames the film camera has it in frame, its largest size in pixels at 1080p and its nearest distance. -> test/vis.json (no rendering)"""
import sys, json; sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, numpy as np, ct
from mathutils import Quaternion
F = ct.load("camera.json")["frames"]; S = 4; K = []
for f in F[::S]: q = Quaternion(f["quat"]); K.append((np.array(q.to_matrix()).T, np.array(f["pos"]), f["lens"] / 36 * 1920))
R = np.array([k[0] for k in K]); P = np.array([k[1] for k in K]); L = np.array([k[2] for k in K]); out = {}
def project(pts):
    d = np.einsum("fij,fnj->fni", R, pts[None] - P[:, None]); z = -d[..., 2]; ok = z > .02; zz = np.maximum(z, .02); u = d[..., 0] / zz * L[:, None]; v = d[..., 1] / zz * L[:, None]; return u, v, z, ok
dg = bpy.context.evaluated_depsgraph_get()
def add(name, pts, col):
    u, v, z, ok = project(pts); inside = ok & (np.abs(u) < 960) & (np.abs(v) < 540); fr = inside.any(1) & ok.all(1);
    if not fr.any(): return
    w = np.hypot(np.clip(u, -960, 960).max(1) - np.clip(u, -960, 960).min(1), np.clip(v, -540, 540).max(1) - np.clip(v, -540, 540).min(1)) * fr; c = pts.mean(0); out[name] = dict(col=col, pos=[round(float(x), 2) for x in c], size=round(float(np.linalg.norm(np.ptp(pts, 0))), 3), px=[int(x) for x in w], near=round(float(np.linalg.norm(P - c, axis=1)[fr].min()), 2))
for o in bpy.context.scene.objects:
    if o.type not in ("MESH", "CURVE", "FONT") or not o.visible_get(): continue
    M = np.array(o.matrix_world); b = np.array([c[:] for c in o.bound_box]); add(o.name, b @ M[:3, :3].T + M[:3, 3], o.users_collection[0].name if o.users_collection else "")
for d in json.load(open(ct.ROOT + "/seats/DECAY/out/details.json")): c, s = np.array(d["pos"]), d["size"] / 2; add("REG:" + d["name"], c + np.array([[x, y, z] for x in (-s, s) for y in (-s, s) for z in (-s * .3, s * .3)]) * .7, "DECAY")
json.dump(dict(step=S, objects=out), open(ct.ROOT + "/seats/DECAY/test/vis.json", "w")); print("VIS", len(out))
