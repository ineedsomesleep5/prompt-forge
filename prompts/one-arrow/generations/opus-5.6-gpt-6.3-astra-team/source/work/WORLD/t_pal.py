import sys; sys.path.insert(0, "core"); from common import *
import numpy as np; bpy.ops.wm.open_mainfile(filepath=P("publish", "WORLD_FORT.blend")); o = bpy.data.objects["WORLD_PALISADE"]; m = [x.name for x in o.data.materials]; ci = m.index("WORLD_char"); V = {}
for p in o.data.polygons:
    if p.material_index == ci and len(p.vertices) == 4 and abs(p.normal.z) < .5:
        zs = [o.data.vertices[i].co for i in p.vertices]; h = max(v.z for v in zs) - min(v.z for v in zs)
        if h > 1.6: c = p.center; V.setdefault(round(c.y * 2) / 2, []).append((c.x, max(v.z for v in zs)))
print("PAL", " ".join(f"({np.mean([a[0] for a in v]):.1f},{y},top {np.max([a[1] for a in v]):.1f})" for y, v in sorted(V.items()) if len(v) >= 6))
