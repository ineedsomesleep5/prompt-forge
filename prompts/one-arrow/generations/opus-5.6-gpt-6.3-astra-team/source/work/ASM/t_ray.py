"""SCENE.blend --python work/ASM/t_ray.py -- 324 .06,.24 .55,.27 ...   what a pixel looks through (render visible meshes, also instances), and every haze-like object with its values"""
import bpy, sys, re, numpy as np; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; f = int(a[0]); s.frame_set(f); d = bpy.context.evaluated_depsgraph_get(); cam = s.camera.evaluated_get(d); M = cam.matrix_world; fr = [v for v in cam.data.view_frame(scene=s)]; x0, x1 = min(v.x for v in fr), max(v.x for v in fr); y0, y1 = min(v.y for v in fr), max(v.y for v in fr); z = fr[0].z
for q in a[1:]:
    u, v = map(float, q.split(",")); D = (M.to_3x3() @ Vector((x0 + (x1 - x0) * u, y1 - (y1 - y0) * v, z))).normalized(); o = M.translation.copy(); H = []; t = 0
    for _ in range(80):
        ok, loc, n, i, ob, mx = s.ray_cast(d, o, D)
        if not ok: break
        t = (loc - M.translation).length; m = ob.data.materials[0].name if getattr(ob.data, "materials", None) and len(ob.data.materials) else "-"; H.append(f"{ob.original.name}@{t:.1f}" + ("h" if ob.original.hide_render else "")); o = loc + D * .002
    print("RAY", q, len(H), " ".join(H)[:1500], flush=True)
for o in sorted(s.objects, key=lambda o: o.name):
    if re.search(r"haze|mist|steam|drift|smoke|fog|phat|soft|cloud|powder|breath|dust|vol", o.name, re.I): e = o.evaluated_get(d); print("HZ", o.name, o.type, "hide" if e.hide_render else "show", [round(v, 2) for v in e.matrix_world.translation], [round(v, 2) for v in e.dimensions], "blur" if o.cycles.use_motion_blur else "-", "vis", int(o.visible_camera), int(o.visible_shadow), [x.name for x in o.users_collection][:3])
for c in bpy.data.collections:
    if re.search(r"LOOK|NOT|only|LINK", c.name): print("COL", c.name, len(c.all_objects), sorted(x.name for x in c.all_objects)[:0])
for l in s.objects:
    if l.type == "LIGHT":
        e = l.evaluated_get(d); r = l.light_linking.receiver_collection; b = l.light_linking.blocker_collection
        print("LT", l.name, "hide" if e.hide_render else "on", round(e.data.energy, 1), "R:" + (f"{r.name}/{len(r.all_objects)}/{sum(k.light_linking.link_state == 'EXCLUDE' for k in list(r.collection_objects) + list(r.collection_children))}" if r else "-"), "B:" + (f"{b.name}/{len(b.all_objects)}" if b else "-"))
