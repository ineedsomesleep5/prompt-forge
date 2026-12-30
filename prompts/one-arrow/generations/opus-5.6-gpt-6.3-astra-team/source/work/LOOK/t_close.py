import bpy, sys, types; sys.path.insert(0, "core"); import path, importlib.util as iu; q_ = iu.spec_from_file_location("look", "work/LOOK/look_new.py"); look = iu.module_from_spec(q_); sys.modules["look"] = look; q_.loader.exec_module(look)
sc = bpy.context.scene; K = {}
def col(n, p): c = bpy.data.collections.new(n); p.children.link(c); return c
def mesh(n, c): o = bpy.data.objects.new(n, bpy.data.meshes.new(n)); c.objects.link(o); return o
[mesh(n, sc.collection) for n in ("ARMY_men_Bn_mv1", "ARMY_spears_Bn_mv1")]
F = col("POSE_FIGHTERS", sc.collection); [mesh(n + "_body", col(n, F)) for n in ("F_cross1", "F_cross2", "F_cut1")]
A = col("AR", sc.collection); hd, sh = mesh("ARROW_HEAD", A), mesh("ARROW_SHAFT", A); sn = mesh("WORLD_snow_near", sc.collection); g = mesh("WG_near0", sc.collection); g.data.materials.append(bpy.data.materials.new("WORLD_ground"))
for n in ("ARCHER_KEY", "ARCHER_BACK"): l = bpy.data.lights.new(n, 'AREA'); sc.collection.objects.link(bpy.data.objects.new(n, l))
S = types.SimpleNamespace(scene=sc, info={}, made={"arrow": [hd, sh], "B6": [], "army": []}, path=path, needs=lambda *a: True, key=lambda o, p, k: K.__setitem__(o.name, k), bake=lambda *a, **k: None)
look.finish(S)
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        c = o.light_linking.receiver_collection; k = K.get(o.data.name); print("RESULT", o.name, "->", [(q.name, z.light_linking.link_state[:3]) for q, z in zip(c.objects, c.collection_objects)] if c else "everything", [(f, round(v, 1)) for f, v in k.items()][:9] if k else round(o.data.energy, 1))
