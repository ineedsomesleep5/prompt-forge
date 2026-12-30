import bpy, json; from mathutils import Vector
r = []
for o in bpy.data.objects:
    if o.name.startswith(("TABLE_table_i", "TABLE_chair", "TABLE_set_i")): b = [o.matrix_world @ Vector(c) for c in o.bound_box]; r.append([o.name.split("_i")[0], *[round((min(q[k] for q in b) + max(q[k] for q in b)) / 2, 3) for k in range(3)], *[round(max(q[k] for q in b) - min(q[k] for q in b), 3) for k in range(3)]])
json.dump(r, open(r"{{FOLDER}}/seats/DECAY/food_layout.json", "w")); print("CHK", len(r))
