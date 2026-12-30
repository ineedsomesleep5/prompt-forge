import bpy, sys, types; sys.path.insert(0, "core"); import look
from mathutils import Matrix
sc = bpy.context.scene; m = bpy.data.materials.new("WORLD_ground"); me = bpy.data.meshes.new("g"); me.materials.append(m); g = bpy.data.objects.new("WG_near0", me); sc.collection.objects.link(g)
fly = bpy.data.objects.new("fly", bpy.data.meshes.new("fly")); sc.collection.objects.link(fly)
l = bpy.data.lights.new("ARCHER_BACK", 'AREA'); l.energy = 95; q = bpy.data.objects.new("ARCHER_BACK", l); sc.collection.objects.link(q); q.location = (.9, 2.9, 2.35); q.rotation_euler = (.5, .2, .1)
ex = q.light_linking.receiver_collection = bpy.data.collections.new("x"); ex.objects.link(fly)
for z in ex.collection_objects: z.light_linking.link_state = 'EXCLUDE'
look.pool(types.SimpleNamespace(scene=sc)); o = bpy.data.objects["LOOK_B_POOL"]; bpy.context.view_layer.update()
print("RESULT", o.data.energy, tuple(round(v, 3) for v in o.matrix_world.translation), tuple(round(v, 3) for v in o.rotation_euler), [x.name for x in o.light_linking.receiver_collection.objects], "| BACK", q.data.energy, [(x.name, k.light_linking.link_state) for x, k in zip(q.light_linking.receiver_collection.objects, q.light_linking.receiver_collection.collection_objects)])
