"""which positions of the cassette rack and the red lamp are free of window posts, seen from the film camera"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct
from mathutils import Vector as V
s = ct.reset(); ct.append(ct.ROOT + "/seats/SHELL/out/shell.blend", "SHELL"); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); cam = ct.film_camera(s); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def block(f, t, own):
    o = cam.matrix_world.translation.copy(); d = t - o; L = d.length; d.normalize(); q = o.copy()
    for _ in range(14):
        h, p, n, i, ob, m = s.ray_cast(dg, q, d)
        if not h or (p - o).length > L - .02: return None
        mt = ob.material_slots[ob.data.polygons[i].material_index].name if ob.material_slots and i < len(ob.data.polygons) else "?"
        if not any(w in ob.name + mt for w in own + ("glass", "Glass", "pane")): return ob.name[:26]
        q = p + d * .004
from bpy_extras.object_utils import world_to_camera_view as wc
F1 = (298, 302, 306, 310, 314, 319); F2 = (770, 782, 793, 805, 820)
for f in F1 + F2:
    s.frame_set(f); bpy.context.view_layer.update()
    if f in F1:
        for x in (13.1, 13.3, 13.5, 13.7, 13.85, 14.0, 14.2):
            r = [block(f, V((x + a, -7.15 + .15, z)), ("spinner", "SPINNER")) for a in (-.2, 0, .2) for z in (.8, 1.2, 1.6)]; u = wc(s, cam, V((x, -7.15, 1.2))); print(f"RACK f{f} x{x} screen {u.x:.2f},{u.y:.2f} free {sum(k is None for k in r)}/9", sorted({k for k in r if k})[:3])
    else:
        S = ct.UPPER_STORES if hasattr(ct, "UPPER_STORES") else {}
        o = bpy.data.objects["SHOPS_UP_PHOTO_safelight"]; w = o.matrix_world.translation
        for dx in (-.6, -.3, 0, .3, .6):
            for dy in (0, .4, .8): t = w + V((dx * 0, 0, 0)) + V((dx, dy * (1 if w.y > 0 else -1), -.02)); u = wc(s, cam, t); print(f"LAMP f{f} dx{dx} dy{dy} at {[round(v, 2) for v in t]} screen {u.x:.2f},{u.y:.2f}", block(f, t, ("safelight",)) or "FREE")
