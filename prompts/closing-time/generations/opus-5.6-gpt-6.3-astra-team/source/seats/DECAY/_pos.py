import bpy, sys, json, numpy as np
s = bpy.context.scene; D = {}
for f in (577, 500):
    s.frame_set(f)
    for o in s.objects:
        if o.name.startswith("MACHINES_ESC_") : D.setdefault(o.name, []).append([round(x, 3) for r in o.matrix_world for x in r] + [o.parent.name if o.parent else ""])
json.dump(D, open(sys.argv[-1], "w")); print("POS", len(D))
