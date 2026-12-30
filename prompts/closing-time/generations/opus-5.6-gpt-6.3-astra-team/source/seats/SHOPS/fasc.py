"""what lies in front of my fascia boards? rays from the concourse against SHELL's wall"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct
from mathutils import Vector as V
s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS")
import glob, os
for n in ("SHELL",):
    for f in sorted(glob.glob(ct.ROOT + f"/seats/{n}/out/*.blend")): print("SHELL FILE", os.path.basename(f), os.path.getsize(f) // 1000)
ct.append(ct.ROOT + "/seats/SHELL/out/shell.blend", "SHELL"); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
st = {"RECORD": (12.4, -1), "TV": (15.5, 1), "FASHION": (21.4, -1), "ARCADE": (25.5, 1)}
for k, (X, sg) in st.items():
    for z in (3.08, 3.2, 3.45, 3.7, 3.84):
        row = []
        for u in (-2.9, -2, -1, 0, 1, 2, 2.9):
            hits = []; o = V((X + u, sg * 5.0, z)); d = V((0, sg, 0))
            for _ in range(4):
                ok, p, nn, i, ob, m = s.ray_cast(dg, o, d)
                if not ok or abs(p.y) > 6.3: break
                hits.append(f"{ob.name.replace('SHOPS_','*')[:20]}@{abs(p.y):.4f}"); o = p + d * .0004
            row.append(hits[:3])
        print(k, z); [print("    ", r) for r in row]
