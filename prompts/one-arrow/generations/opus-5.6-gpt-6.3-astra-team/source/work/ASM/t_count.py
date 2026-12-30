import sys; sys.path.insert(0,'core'); from common import *; import time
reset(); c = append_collection("publish/SAM_A_CLASH.blend", "SAM_A_CLASH"); O = list(c.all_objects); print("N", len(O), {t: sum(o.type == t for o in O) for t in {o.type for o in O}}, "hidden", sum(o.hide_render for o in O))
t = time.time(); dg = bpy.context.evaluated_depsgraph_get(); print("dg", round(time.time() - t, 1)); n = p = inst = 0
for i in dg.object_instances: n += 1; inst += i.is_instance; p += len(i.object.data.polygons) if i.object.type == 'MESH' else 0
print("instances", n, inst, "Mpolys", p / 1e6, round(time.time() - t, 1)); M = {m.type for o in O for m in o.modifiers}; print("mods", M, "mats", len(bpy.data.materials), "imgs", [(i.name, i.size[0]) for i in bpy.data.images][:40])
print(sorted(((len(o.data.polygons), o.name) for o in O if o.type == 'MESH'), reverse=True)[:14])
