"""triangles per object and, for the mannequins, per material"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct
from collections import Counter
s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); seen = {}
for o in bpy.data.collections["SHOPS"].all_objects:
    if o.type == "MESH": seen.setdefault(o.data.name, [o.name, sum(p.loop_total - 2 for p in o.data.polygons), 0])[2] += 1
print("TOTAL", sum(v[1] for v in seen.values()))
for v in sorted(seen.values(), key=lambda v: -v[1])[:24]: print(v)
for o in bpy.data.collections["SHOPS"].all_objects:
    if "_mann_" in o.name or "TOYS_store" in o.name:
        c = Counter()
        for p in o.data.polygons: c[o.data.materials[p.material_index].name] += p.loop_total - 2
        print(o.name, sum(c.values()), c.most_common(9))
