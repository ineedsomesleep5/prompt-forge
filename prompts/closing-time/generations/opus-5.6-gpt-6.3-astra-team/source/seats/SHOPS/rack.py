"""does the turning cassette rack touch anything? every vertex of my record store within its sweep"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np
s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); bpy.context.view_layer.update(); P = np.array(bpy.data.objects["SHOPS_pivot_SPINNER"].matrix_world.translation); print("PIVOT", P.round(3))
def W(o): v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
sp = W(bpy.data.objects["SHOPS_RECORD_spinner"]); R = np.hypot(*(sp[:, :2] - P[:2]).T).max(); print("SWEEP radius %.3f z %.2f to %.2f" % (R, sp[:, 2].min(), sp[:, 2].max()))
for o in bpy.data.objects:
    if o.type == "MESH" and "spinner" not in o.name and len(o.data.vertices):
        v = W(o); d = np.hypot(*(v[:, :2] - P[:2]).T); k = (d < R + .02) & (v[:, 2] > .06) & (v[:, 2] < sp[:, 2].max())
        if k.any(): print("NEAR", o.name, int(k.sum()), "closest %.3f" % d[k].min(), "z %.2f-%.2f" % (v[k, 2].min(), v[k, 2].max()))
