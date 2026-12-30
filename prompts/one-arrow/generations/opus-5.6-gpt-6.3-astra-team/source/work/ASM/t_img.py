import bpy, sys, os
sys.path.insert(0, "core"); f = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f)); um = bpy.data.user_map()
for i in bpy.data.images:
    if i.library: print("IMG", i.name, "|lib", i.library.name, "|parent", i.library.parent and i.library.parent.name, "|src", i.source, "|packed", bool(i.packed_file), "|path", i.filepath, "|in map", i in um, "|users", i.users, "|indirect", i.is_library_indirect, "| used by", [x.name for x in um.get(i, ())][:3])
