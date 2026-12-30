p = r"{{FOLDER}}/seats/SHOPS/geo2.py"; t = open(p, encoding="utf8").read()
t = t.replace("        R[o.name] = h.hexdigest()\n    return R\n", "        R[o.name] = h.hexdigest()\n    I = {i.name: (tuple(i.size), hashlib.md5(i.packed_file.data).hexdigest()[:10] if i.packed_file else 'NOT PACKED') for i in bpy.data.images if i.users}\n    return R, I\n")
i = t.index("A, B = prints("); t = t[:i] + '''OTHER = sys.argv[-1] if sys.argv[-1].endswith(".blend") else "shops_names.blend"
(A, I), (B, J) = prints("shops.blend"), prints(OTHER); print("OBJECTS", len(A), len(B), "DIFFERENT", [k for k in set(A) | set(B) if A.get(k) != B.get(k)][:10])
print("IMAGES", len(I), len(J), "only here", sorted(set(I) - set(J)), "only there", sorted(set(J) - set(I)), "same name, other data", [k for k in set(I) & set(J) if I[k] != J[k]]); print("SIZES there", {k: J[k][0] for k in J if k not in I}, "UNPACKED", [k for k in J if J[k][1] == "NOT PACKED"])
'''
open(p, "w", encoding="utf8").write(t)
