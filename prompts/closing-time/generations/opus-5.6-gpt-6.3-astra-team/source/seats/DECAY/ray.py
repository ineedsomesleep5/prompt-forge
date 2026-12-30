import bpy, sys, json
from mathutils import Vector
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
def hit(o, d, n=4):
    o, d = Vector(o), Vector(d).normalized(); out = []
    for _ in range(n):
        ok, loc, nn, i, ob, m = sc.ray_cast(dg, o, d, distance=30)
        if not ok: break
        out.append((ob.name, tuple(round(v, 2) for v in loc))); o = loc + d * .01
    return out
for x in (30.4, 31.2, 32.0, 33.2, 34.4, 35.2, 36.0, 37.0, 38.2, 39.4): print("WALL", x, hit((x, 2.2, 1.4), (0, 1, 0), 2)); print("  FLOOR", x, hit((x, 4.2, 1.0), (0, 0, -1), 1), hit((x, 5.5, 1.0), (0, 0, -1), 1))
print("BOOTH", [(o.name, [round(v, 2) for v in o.location], [round(v, 2) for v in o.dimensions]) for o in bpy.data.objects if "BOOTH" in o.name][:14])
