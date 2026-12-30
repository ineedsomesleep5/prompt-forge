"""what lies between the film camera and a point. args: frame x,y,z [frame x,y,z ...]"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; s = ct.reset(); ct.append(ct.ROOT + "/seats/SHELL/out/shell.blend", "SHELL"); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); cam = ct.film_camera(s); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
for f, p in zip(a[::2], a[1::2]):
    s.frame_set(int(f)); o = cam.matrix_world.translation.copy(); t = Vector(map(float, p.split(","))); d = (t - o); L = d.length; d.normalize(); print("RAY f", f, "from", [round(v, 2) for v in o], "to", p); q = o.copy(); n = 0
    while n < 14:
        hit, loc, nor, idx, ob, _ = s.ray_cast(dg, q, d)
        if not hit or (loc - o).length > L + .3: print("   clear to the target"); break
        m = ob.material_slots[ob.data.polygons[idx].material_index].name if ob.material_slots and idx < len(ob.data.polygons) else "?"; print("   HIT %.2f" % (loc - o).length, "of %.2f" % L, ob.name, m, [round(v, 2) for v in loc]); q = loc + d * .004; n += 1
