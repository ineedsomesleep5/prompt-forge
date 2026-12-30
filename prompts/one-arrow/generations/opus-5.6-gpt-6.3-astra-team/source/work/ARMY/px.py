"""proxies + pose check: body mannequins with a cone hat in every pose. publishes ARMY_px meshes into work/ARMY/data/pose_*.npz and a workbench sheet"""
import sys; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import numpy as np; import apose as A
reset(); names = [a for a in args() if a in A.APOSES] or list(A.APOSES); os.makedirs(P('work/ARMY/data'), exist_ok=True)
c = append_collection("publish/BODY.blend", "BODY"); b = bpy.data.objects["BODY_mesh"]; me = b.data; n = len(me.vertices); V = np.zeros(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
gn = [g.name for g in b.vertex_groups]; W = np.zeros((n, len(gn)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
W /= W.sum(1, keepdims=True); me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
np.savez_compressed(P('work/ARMY/data/body.npz'), v=V, t=T, W=W, bones=np.array(gn)); 
h = append_collection("publish/HANDS.blend", "HANDS_A"); hv = {}
for s in "RL":
    o = bpy.data.objects[f"HANDS_A_{s}_glove"]; m = o.modifiers.new("d", 'DECIMATE'); o.modifiers.move(1, 0); m.ratio = .16; o.modifiers[1].show_viewport = False; o.modifiers[1].show_render = False
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); q.calc_loop_triangles(); hv[s] = (np.array([v.co for v in q.vertices]), np.array([t.vertices for t in q.loop_triangles])); print(s, len(hv[s][0]), len(hv[s][1]))
np.savez_compressed(P('work/ARMY/data/hands.npz'), Rv=hv["R"][0], Rt=hv["R"][1], Lv=hv["L"][0], Lt=hv["L"][1])
bpy.data.collections.remove(c); bpy.data.collections.remove(h); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def mesh(nm, v, f, loc=(0, 0, 0)):
    m = bpy.data.meshes.new(nm); m.from_pydata(np.asarray(v).tolist(), [], np.asarray(f).tolist()); m.polygons.foreach_set("use_smooth", [True] * len(m.polygons)); o = bpy.data.objects.new(nm, m); bpy.context.scene.collection.objects.link(o); o.location = loc; return o
rows = 8
for i, nm in enumerate(names):
    log = []; D, H, Wp = A.asolve(A.APOSES[nm], log); print(nm, log)
    M = np.array([np.array(D[g]) for g in gn]); X = np.einsum('vb,bij,vj->vi', W, M[:, :3, :3], V) + W @ M[:, :3, 3]
    np.savez(P(f'work/ARMY/data/pose_{nm}.npz'), M=M, HR=np.array(H["R"]), HL=np.array(H["L"]), **{k: np.r_[np.array(p), np.array(d), s.get("butt") if s.get("butt") is not None else 0] for k, (p, d, s) in Wp.items()})
    loc = Vector(((i % rows) * 1.6, -(i // rows) * 2.6, 0)); hand = np.isin(W.argmax(1), [gn.index("hand.L"), gn.index("hand.R")]); mesh(nm, X, T[~hand[T].any(1)], loc)
    for s in "RL": hh = np.array(H[s]); mesh(nm + s, hv[s][0] @ hh[:3, :3].T + hh[:3, 3], hv[s][1], loc)
    hd = np.array(D["head"]); a = np.linspace(0, 2 * np.pi, 25)[:-1]; k = np.r_[[[0, -.03, 1.88]], np.c_[.235 * np.cos(a), -.03 + .235 * np.sin(a), np.full(24, 1.72)]]; mesh(nm + "hat", k @ hd[:3, :3].T + hd[:3, 3], [(0, 1 + j, 1 + (j + 1) % 24) for j in range(24)], loc)
    for kk, (p, d, s) in Wp.items():
        p0, p1 = (p + d * (s.get("butt") or 0), p + d * ((s.get("butt") or 0) + s["len"])) if kk == "spear" else (p - d * (.25 if kk == "sword" else .8), p + d * (.75 if kk == "sword" else 1.4)); z = d.to_track_quat('Z', 'Y')
        bpy.ops.mesh.primitive_cylinder_add(radius=.015, depth=(p1 - p0).length, location=loc + (p0 + p1) / 2, rotation=z.to_euler())
s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.show_cavity = True; s.render.resolution_x = 1920; s.render.resolution_y = 1080
for v, loc in (("front", (5.6, -14, 3.4)), ("back", (5.6, 13, 4.4))): camera(loc, (5.6, -1.6, 1.0), 34, name=v); render(f'stills/ARMY/poses_{v}.png')
