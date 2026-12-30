"""numbers for my moving things: degrees per frame of the pivots, travel of the ribbons"""
import sys; sys.path[:0] = [r"{{FOLDER}}/common"]
import bpy, ct, numpy as np, math
s = ct.reset(); ct.append(ct.ROOT + "/seats/SHOPS/out/shops.blend", "SHOPS"); O = bpy.data.objects
def yaw(n, f): s.frame_set(f); return math.degrees(O[n].matrix_world.to_euler("XYZ").z)
for n, F in (("SHOPS_pivot_VINYL", (280, 286, 296, 312, 700, 1280, 1290, 1310, 1340)), ("SHOPS_pivot_TURNTABLE", (410, 430, 448, 463)), ("SHOPS_pivot_SPINNER", (300, 312, 385))):
    print("PIVOT", n, {f: round((yaw(n, f + 1) - yaw(n, f) + 180) % 360 - 180, 2) for f in F})
def mesh(o, f): s.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); V = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", V); e.to_mesh_clear(); return V.reshape(-1, 3)
for i in range(3):
    o = O[f"SHOPS_FASHION_ribbon_{i}"]; print("RIBBON", i, "max mm per frame", {f: round(1000 * float(np.linalg.norm(mesh(o, f + 1) - mesh(o, f), axis=1).max()), 1) for f in (300, 440, 450, 456, 463, 900, 1330, 1380)}, "span y mm", round(1000 * float(np.ptp([mesh(o, f)[:, 1].max() for f in range(440, 476, 3)])), 0))
