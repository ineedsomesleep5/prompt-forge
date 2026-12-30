"""technical audit of shops.blend: lamp events, fates, empty slots, unpacked images, objects out of place"""
import sys, json; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
from collections import Counter
s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); bpy.context.view_layer.update(); O = list(bpy.data.collections["SHOPS"].all_objects)
ids = {e["id"] for e in ct.events()}; pre = {i.split("_")[0] for i in ids}; L = [o for o in O if "ct_kind" in o]; bad = [(o.name, o["ct_ev"]) for o in L if o["ct_ev"] not in ids]
print("LAMPS", len(L), dict(Counter(o["ct_kind"] for o in L)), "real lamps wanted", sum(o.get("ct_lamp", 1) != 0 for o in L)); print("UNKNOWN EVENTS", sorted({b[1] for b in bad}), len(bad)); print("FATES", dict(Counter(o.get("ct_fate", "-") for o in L)))
print("EMPTY SLOTS", [o.name for o in O if o.type == "MESH" and (not o.data.materials or any(m is None for m in o.data.materials))][:8]); print("NOT PACKED", [i.name for i in bpy.data.images if i.type == "IMAGE" and not i.packed_file])
print("NAN", [o.name for o in O if o.type == "MESH" and len(o.data.vertices) and not np.isfinite(np.array(o.bound_box)).all()]); far = []
for o in O:
    if o.type == "MESH":
        B = np.array([o.matrix_world @ __import__("mathutils").Vector(c) for c in o.bound_box]); lo, hi = B.min(0), B.max(0)
        if lo[2] < -.12 or hi[2] > 9.5 or hi[0] > 42 or lo[0] < -21.5 or np.abs(B[:, 1]).max() > 14: far.append((o.name, lo.round(2).tolist(), hi.round(2).tolist()))
print("OUT OF PLACE", far[:10]); print("MATERIALS", len({m for o in O if o.type == "MESH" for m in o.data.materials}), "UNUSED DUPES", [o.name for o in O if o.name[-4:-3] == "."][:5])
