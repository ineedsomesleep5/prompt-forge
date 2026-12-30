"""is the names version the same geometry, UVs, lamps and materials as the main file?"""
import sys, hashlib; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
def prints(fn):
    s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/" + fn, "SHOPS"); bpy.context.view_layer.update(); R = {}
    for o in bpy.data.objects:
        h = hashlib.md5(np.array(o.matrix_world).round(6).tobytes() + str(sorted((k, str(o[k])) for k in o.keys() if k.startswith("ct_"))).encode())
        if o.type == "MESH":
            d = o.data; v = np.empty(len(d.vertices) * 3, "f"); d.vertices.foreach_get("co", v); l = np.empty(len(d.loops), "i"); d.loops.foreach_get("vertex_index", l); m = np.empty(len(d.polygons), "i"); d.polygons.foreach_get("material_index", m); h.update(v.tobytes() + l.tobytes() + m.tobytes() + str([x.name for x in d.materials]).encode())
            for u in d.uv_layers: a = np.empty(len(d.loops) * 2, "f"); u.data.foreach_get("uv", a); h.update(a.tobytes())
        R[o.name] = h.hexdigest()
    I = {i.name: (tuple(i.size), hashlib.md5(i.packed_file.data).hexdigest()[:10] if i.packed_file else 'NOT PACKED') for i in bpy.data.images if i.users}
    return R, I
OTHER = sys.argv[-1] if sys.argv[-1].endswith(".blend") else "shops_names.blend"
(A, I), (B, J) = prints("shops.blend"), prints(OTHER); print("OBJECTS", len(A), len(B), "DIFFERENT", [k for k in set(A) | set(B) if A.get(k) != B.get(k)][:10])
print("IMAGES", len(I), len(J), "only here", sorted(set(I) - set(J)), "only there", sorted(set(J) - set(I)), "same name, other data", [k for k in set(I) & set(J) if I[k] != J[k]]); print("SIZES there", {k: J[k][0] for k in J if k not in I}, "UNPACKED", [k for k in J if J[k][1] == "NOT PACKED"])
