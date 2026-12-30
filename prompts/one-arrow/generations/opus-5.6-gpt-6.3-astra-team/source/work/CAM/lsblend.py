import bpy, sys
for p in sys.argv[sys.argv.index("--")+1:]:
    with bpy.data.libraries.load(p) as (a, b): print("LS", p, "COLL", a.collections[:40], "OBJ", len(a.objects), a.objects[:30])
