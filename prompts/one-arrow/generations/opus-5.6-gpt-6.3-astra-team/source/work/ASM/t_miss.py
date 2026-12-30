import bpy, sys, os, collections
R = os.getcwd()
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f)); print("FILE", f)
    for l in bpy.data.libraries: p = os.path.abspath(bpy.path.abspath(l.filepath, library=l.parent)); print("  LIB", l.filepath, "exists" if os.path.exists(p) else "NOT THERE", "| parent", l.parent and l.parent.name)
    m = [i for i in bpy.data.user_map() if getattr(i, "is_missing", False)]; print("  missing data:", collections.Counter(type(i).__name__ for i in m), [i.name for i in m][:12])
