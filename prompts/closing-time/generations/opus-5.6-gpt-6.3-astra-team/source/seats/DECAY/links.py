import bpy, sys
for p in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=p, load_ui=False); print("FILE", p[-30:], "libraries", [l.filepath for l in bpy.data.libraries]); un = [(i.name, i.filepath) for i in bpy.data.images if i.source == "FILE" and not i.packed_file]; print("  images not packed", un[:8], "packed", sum(1 for i in bpy.data.images if i.packed_file)); print("  sounds/caches", [s.filepath for s in bpy.data.sounds][:3], [c.filepath for c in bpy.data.cache_files][:3])
