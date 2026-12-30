import bpy, sys, os, collections
sys.path.insert(0, "core"); import film
S = film.build([60], (1, 120), {}, ["B1"]); m = [i for i in bpy.data.user_map() if getattr(i, "is_missing", False)]
print("LIVE missing:", collections.Counter(type(i).__name__ for i in m)); n = collections.Counter(); ex = {}
for o in bpy.data.objects:
    for s in o.material_slots:
        if s.material: k = "MISSING" if s.material.is_missing else "empty tree" if not (s.material.node_tree and any(x.type.startswith("BSDF") or x.type == "GROUP" for x in s.material.node_tree.nodes)) else "ok"; n[k] += 1; ex.setdefault(k, set()).add(f"{o.name}:{s.material.name}")
print("SLOTS", n); [print(k, len(v), sorted(v)[:14]) for k, v in ex.items() if k != "ok"]
