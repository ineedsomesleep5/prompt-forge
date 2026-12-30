import bpy, sys, os; sys.path.insert(0, "core")
import look, types
sc = bpy.context.scene
def mesh(n, c=None): o = bpy.data.objects.new(n, bpy.data.meshes.new(n)); (c or sc.collection).objects.link(o); return o
A = bpy.data.collections.new("SAM_A_CATCH"); sc.collection.children.link(A); [mesh(n, A) for n in ("MASK_A_shell", "CATCH_eye.L_film", "CATCH_eye.R_film", "CATCH_eye.L_iris")]
hd, sh = mesh("ARROW_HEAD"), mesh("ARROW_SHAFT"); hd.data.from_pydata([(0,0,0)],[],[])
for n in ("CAM_FIRE_R", "CAM_SKY_1"): l = bpy.data.lights.new(n, 'AREA'); sc.collection.objects.link(bpy.data.objects.new(n, l))
S = types.SimpleNamespace(scene=sc, info={"A": A}, made={"arrow": [hd, sh]}, path=types.SimpleNamespace(tip=lambda f: (0, 0, 1)), key=lambda *a, **k: None, bake=lambda *a, **k: None)
look.heroes(S); look.arrow_light(S)
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        c = o.light_linking.receiver_collection; print("RESULT", o.name, "->", c.name if c else "everything", [(q.name, k.light_linking.link_state) for q, k in zip(c.objects, c.collection_objects)] if c else "")
