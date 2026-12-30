"""is a lamp of mine lit? args: frame name-part ..."""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, power
a = sys.argv[sys.argv.index("--") + 1:]; s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); f = int(a[0]) - 1
for o in bpy.data.collections["SHOPS"].all_objects:
    if "ct_kind" in o and any(p in o.name for p in a[1:]): c = power.curve_of(o); print("LIT", o.name, o["ct_kind"], o["ct_ev"], c.fate, "on", c.on, "off", c.off, "lit@%d %.2f" % (f + 1, c.lit[f]), "max %.2f" % c.lit.max(), [round(v, 2) for v in o.matrix_world.translation])
