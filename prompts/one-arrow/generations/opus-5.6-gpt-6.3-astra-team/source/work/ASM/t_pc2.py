"""blender -- FILE.blend copied to render/locked/T_B6.blend: do the Mesh Cache / volume paths resolve there and does the mesh move?"""
import bpy, os, sys, numpy as np
f = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); bpy.ops.wm.open_mainfile(filepath=f); s = bpy.context.scene
lib = [l.filepath for l in bpy.data.libraries]; print("libraries", lib)
M = [(o, m) for o in bpy.data.objects for m in o.modifiers if m.type == 'MESH_CACHE']; print("mesh caches", len(M))
for o, m in M: p = bpy.path.abspath(m.filepath); print(" ", o.name, m.filepath, "OK" if os.path.exists(p) else "MISSING", len(o.data.vertices))
for im in bpy.data.images:
    if im.users and im.source == 'FILE' and not im.packed_file: print("  image not packed", im.name, im.filepath)
for v in bpy.data.volumes: print("  volume", v.filepath, os.path.exists(bpy.path.abspath(v.filepath)))
def co(o, fr):
    s.frame_set(fr); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.data; a = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get("co", a); return a
for o, m in M:
    a, b = co(o, 640), co(o, 660); print(f"  {o.name}: moves {np.abs(a-b).max():.4f} between f640 and f660")
print("shutter", str(s.get("shutter"))[:80])
