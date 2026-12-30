"""lamps that are on at one frame, for several sections:  -- FRAME R03,229,327 R04,322,413"""
import sys, os; sys.path.insert(0, "core"); import bpy, film
A = sys.argv[sys.argv.index("--") + 1:]; F = int(A[0])
for t in A[1:]:
    n, lo, hi = t.split(","); lo, hi = int(lo), int(hi); S = film.build([F], (lo, hi), {}, ["FIRE", "ARROW", "B2", "B3", "B4", "B5"], []); bpy.context.scene.frame_set(F); dg = bpy.context.evaluated_depsgraph_get()
    for o in sorted((o for o in bpy.context.scene.objects if o.type == 'LIGHT'), key=lambda o: o.name):
        e = o.evaluated_get(dg); d = e.data; ll = o.light_linking.receiver_collection; p = e.matrix_world.translation
        print("RESULT", n, o.name, "hid" if e.hide_render else "on", round(d.energy, 1), tuple(round(v, 1) for v in p), ll.name if ll else "-", len(ll.objects) if ll else 0, flush=True)
    for o in sorted((o for o in bpy.context.scene.objects if o.type != 'LIGHT' and o.name.startswith(("FIRE", "B2", "B3", "B4", "CAM"))), key=lambda o: o.name): print("OBJ", n, o.name, "hid" if o.evaluated_get(dg).hide_render else "on", flush=True)
