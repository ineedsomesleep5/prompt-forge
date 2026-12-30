import sys, os; sys.path.insert(0, "core"); import bpy, film
a = sys.argv[sys.argv.index("--") + 1:]; lo, hi, f = map(int, a[:3]); S = film.build([f], (lo, hi), {}, ["ARROW", "B6"], [])
print("RESULT", lo, hi, "scene frame", S.scene.frame_current, "made", {k: [(o.name, o.type, o.hide_render) for o in v] for k, v in S.made.items() if v and k in ("arrow", "B6")})
for n in ("LOOK_SPLIT", "LOOK_ARROW_ONLY", "LOOK_ARROW_ONLY_SHAFT"): c = bpy.data.collections.get(n); print("RESULT", n, sorted(o.name for o in c.objects) if c else None)
for q in (600, 625, 640):
    S.scene.frame_set(q); print("RESULT frame", q, {o.name: (round(o.data.energy, 1), [round(v, 2) for v in o.matrix_world.translation], o.hide_render) for o in bpy.data.objects if o.type == 'LIGHT' and ("SPLIT" in o.name or "ARROW" in o.name)})
