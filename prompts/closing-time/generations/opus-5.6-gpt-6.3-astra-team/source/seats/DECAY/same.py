import bpy, hashlib, numpy as np, sys
def load(p):
    with bpy.data.libraries.load(p) as (a, b): b.objects = [o for o in a.objects]
    d = {}
    for o in b.objects:
        if o is None: continue
        h = ""
        if o.type == "MESH": v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); h = hashlib.md5(v.tobytes()).hexdigest()[:8] + f" {len(v)//3}"
        d[o.name.split(".0")[0]] = (h, tuple(round(x, 4) for r in o.matrix_world for x in r))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    return d
R = r"{{FOLDER}}/seats/DECAY/"; a, b = load(R + "frozen/decay_CD_0005.blend"), load(R + "out/decay.blend")
for n in sorted(set(a) | set(b)):
    if a.get(n) != b.get(n): print("DIFF", n, a.get(n, ("-",))[0], "->", b.get(n, ("-",))[0])
print("SAME", sum(a.get(n) == b.get(n) for n in a), "of", len(a))
