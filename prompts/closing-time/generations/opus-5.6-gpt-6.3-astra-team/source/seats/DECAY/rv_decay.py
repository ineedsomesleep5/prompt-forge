"""swap the DECAY collection in the staged scene for the newest decay.blend, then run rayview (no full restage needed)"""
import bpy, sys; sys.path[:0] = [r"{{FOLDER}}/common"]; import ct
c = bpy.data.collections.get("DECAY")
for o in list(c.all_objects): bpy.data.objects.remove(o)
def rm(q):
    for k in list(q.children): rm(k)
    bpy.data.collections.remove(q)
rm(c); ct.append(ct.ROOT + "/seats/DECAY/out/decay.blend", "DECAY"); exec(open(ct.ROOT + "/seats/DECAY/rayview.py").read())
