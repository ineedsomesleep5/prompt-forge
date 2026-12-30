import bpy, os
with bpy.data.libraries.load(os.path.abspath("publish/CLODS_HERO.blend")) as (a, b): b.collections = list(a.collections)
for c in b.collections: print("HE", c.name, len(c.objects), "faces", [len(o.data.polygons) for o in c.objects if o.type == 'MESH'][:12], "half", [round(max(o.dimensions) / 2, 2) for o in c.objects][:6], "loc", [tuple(round(v, 1) for v in o.location) for o in c.objects][:2])
