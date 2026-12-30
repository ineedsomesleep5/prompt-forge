import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
with bpy.data.libraries.load(a[0]) as (s, d): d.objects = s.objects
for o in d.objects: bpy.context.scene.collection.objects.link(o) if o and not o.users_scene else None
bpy.context.view_layer.update()
for o in sorted([o for o in d.objects if o], key=lambda o: o.name):
    if o.type != "MESH" or (len(a) > 1 and not any(k.lower() in o.name.lower() for k in a[1:])): continue
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]; print(o.name[:34].ljust(34), " ".join(f"{min(p[i] for p in P):.2f}..{max(p[i] for p in P):.2f}" for i in range(3)), len(o.data.polygons), [m.name for m in o.data.materials if m][:4])
