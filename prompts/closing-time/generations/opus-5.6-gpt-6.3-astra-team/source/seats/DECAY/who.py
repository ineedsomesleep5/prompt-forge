import bpy, sys, json
from mathutils import Vector
sys.path[:0] = [r"{{FOLDER}}/common"]; import ct
A = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene; ct.film_camera(s)
for a in A:
    f, p = a.split(":"); x, y = map(float, p.split(",")); s.frame_set(int(f)); dg = bpy.context.evaluated_depsgraph_get(); c = s.camera; fr = [c.matrix_world @ v for v in c.data.view_frame(scene=s)]; u, v = x / 1920, y / 1080; q = fr[3] + (fr[0] - fr[3]) * u + (fr[2] - fr[3]) * v; o = c.matrix_world.translation; h = s.ray_cast(dg, o, (q - o).normalized()); ob = h[4]; print("WHO", a, ob.name if ob else None, tuple(round(k, 2) for k in h[1]), ob.data.materials[ob.data.polygons[h[3]].material_index].name if ob and ob.type == "MESH" and ob.data.materials and h[3] < len(ob.data.polygons) else "")
