"""SCENE.blend --python work/ASM/t_links.py : every outside file the scene reads"""
import bpy, os
R = set()
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == 'MESH_CACHE': R.add(bpy.path.abspath(m.filepath))
for x in list(bpy.data.libraries) + list(bpy.data.volumes) + list(bpy.data.cache_files): R.add(bpy.path.abspath(x.filepath))
for i in bpy.data.images:
    if not i.packed_file and i.source in ('FILE', 'SEQUENCE', 'TILED') and i.users: R.add(bpy.path.abspath(i.filepath, library=i.library))
for g in bpy.data.node_groups:
    for n in g.nodes:
        for k in n.inputs:
            if k.type == 'STRING' and '/' in str(k.default_value): R.add(bpy.path.abspath(k.default_value))
root = os.getcwd().replace("\\", "/").lower() + "/"; out = [os.path.normpath(r).replace("\\", "/") for r in R]; rel = sorted(r[len(root):] if r.lower().startswith(root) else "OUTSIDE " + r for r in out); bad = [r for r in rel if not r.startswith("render/cache/")]
print("LINKS", len(rel), "not in render/cache:", bad[:20])
