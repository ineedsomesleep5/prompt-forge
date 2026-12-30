import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); bpy.context.view_layer.update()
for o in bpy.data.collections["SHOPS"].all_objects:
    if o.type != "MESH" or not len(o.data.vertices): continue
    V = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", V); M = np.array(o.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; z0 = 4.8 if "UP_" in o.name or "CASE" in o.name else 0; k = V[:, 2] < z0 - .03
    if not k.any(): continue
    mi = {}
    for p in o.data.polygons:
        if k[p.vertices[0]]: mi.setdefault(p.material_index, []).append(p.vertices[0])
    for m, vs in mi.items(): print("BELOW", o.name, o.data.materials[m].name, len(vs), V[vs].min(0).round(2).tolist(), V[vs].max(0).round(2).tolist())
