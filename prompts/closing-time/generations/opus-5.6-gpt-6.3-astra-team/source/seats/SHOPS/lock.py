"""fingerprint of everything I have on the ground floor of the hall (sections C and D). -- save | check"""
import sys, json, hashlib; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
mode = sys.argv[-1]; FN = ct.ROOT + "/seats/SHOPS/lock_CD.json"; s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/" + ("shops_names" if "names" in sys.argv else "shops") + ".blend", "SHOPS"); bpy.context.view_layer.update(); H = {}
def img(m):
    return sorted(hashlib.md5(n.image.packed_file.data).hexdigest()[:8] for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and n.image.packed_file) if m and m.node_tree else []
cache = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not any(c.name.startswith("SHOPS.CONC") for c in o.users_collection): continue
    v = np.empty(len(o.data.vertices) * 3, "f"); o.data.vertices.foreach_get("co", v); f = np.empty(len(o.data.polygons), "i"); o.data.polygons.foreach_get("material_index", f); h = hashlib.md5(v.tobytes() + f.tobytes() + np.array(o.matrix_world).round(5).tobytes())
    for m in o.data.materials:
        if m.name not in cache: cache[m.name] = m.name + str(img(m)) + str(sorted((n.type, [tuple(np.round(i.default_value[:], 4)) if hasattr(i.default_value, "__len__") and not isinstance(i.default_value, str) else round(i.default_value, 4) if isinstance(i.default_value, (int, float)) else "" for i in n.inputs if hasattr(i, "default_value")]) for n in m.node_tree.nodes))
        h.update(cache[m.name].encode())
    h.update(str(sorted((k, str(o[k])) for k in o.keys() if k.startswith("ct_"))).encode()); H[o.name] = h.hexdigest()
if mode == "save": json.dump(H, open(FN, "w")); print("LOCKED", len(H), "objects")
else: A = json.load(open(FN)); d = [k for k in set(A) | set(H) if A.get(k) != H.get(k)]; print("CHANGED", len(d), "of", len(A), sorted(d)[:12])
