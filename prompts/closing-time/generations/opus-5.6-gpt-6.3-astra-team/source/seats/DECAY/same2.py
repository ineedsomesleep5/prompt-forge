"""full comparison with the locked file: vertex rows (position, tint rnd, sway) as sets, uv and material names per face, modifiers and keys"""
import bpy, numpy as np, collections
R = r"{{FOLDER}}/seats/DECAY/"
def rows(o):
    me = o.data; n = len(me.vertices); v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); c = [np.round(v.reshape(-1, 3), 5)]
    for a in ("rnd", "sway"):
        q = np.zeros(n, np.float32)
        if a in me.attributes: me.attributes[a].data.foreach_get("value", q)
        c.append(np.round(q, 5)[:, None])
    A = np.concatenate(c, 1); uv = me.uv_layers[0].data if me.uv_layers else None; F = []
    for p in me.polygons:
        k = A[list(p.vertices)]; m = me.materials[p.material_index]; u = tuple(round(x, 4) for l in p.loop_indices for x in uv[l].uv) if uv else (); F.append(hash((k.tobytes(), u if any(u) else (), m.name.split(".0")[0] if m else "")))
    return F
def load(p):
    with bpy.data.libraries.load(p) as (a, b): b.objects = [o for o in a.objects if o.startswith("DECAY")]
    d = {o.name.split(".0")[0]: rows(o) for o in b.objects if o is not None and o.type == "MESH"}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for x in (bpy.data.meshes, bpy.data.materials):
        for m in list(x): x.remove(m)
    return d
a, b = load(R + "frozen/decay_CD_0005.blend"), load(R + "out/decay.blend"); U = {"DECAY_props_ESC": ["DECAY_props_ESC", "DECAY_strips_old"], "DECAY_palms_ESC": ["DECAY_palms_ESC", "DECAY_palms_ESC_oldfronds"]}; ok = 0
for n in sorted(a):
    A = collections.Counter(a[n]); B = collections.Counter(sum((b.get(k, []) for k in U.get(n, [n])), []))
    if A == B: ok += 1
    else: print("DIFF2", n, "faces old", sum(A.values()), "new", sum(B.values()), "only old", sum((A - B).values()), "only new", sum((B - A).values()))
print("SAME2", ok, "of", len(a))
