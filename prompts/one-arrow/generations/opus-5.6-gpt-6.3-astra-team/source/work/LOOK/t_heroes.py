import bpy, sys, types; sys.path.insert(0, "core"); import look
sc = bpy.context.scene; A = bpy.data.collections.new("SAM_A_CATCH"); sc.collection.children.link(A)
for n in ("MASK", "CATCH_eye.L_film"): o = bpy.data.objects.new(n, bpy.data.meshes.new(n)); A.objects.link(o)
K = {}
def key(o, p, k): K[o.name] = k
look.heroes(types.SimpleNamespace(scene=sc, info={"A": A}, key=key))
for n, k in K.items(): print("RESULT", n, [(f, round(v, 1)) for f, v in k.items() if f in (600, 744, 752, 770, 806, 814, 820, 822, 824, 828, 835, 846)])
