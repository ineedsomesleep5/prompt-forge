import bpy, sys, os, collections
src, dst = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); pub = os.path.abspath("publish")
for l in list(bpy.data.libraries):
    p = os.path.abspath(bpy.path.abspath(l.filepath))
    if not os.path.exists(p): q = os.path.join(pub, os.path.basename(p)); print("REPOINT", l.filepath, "->", q, os.path.exists(q)); l.filepath = q; l.reload()
m = [i for i in bpy.data.user_map() if getattr(i, "is_missing", False)]; print("STILL MISSING", len(m), [i.name for i in m][:9])
print("DUP", collections.Counter(type(i).__name__ for i in bpy.data.user_map() if i.library)); [print("  LIB", l.filepath) for l in bpy.data.libraries]
if m: sys.exit("not saved")
if os.path.abspath(dst).startswith(pub + os.sep):
    tmp = os.path.join(pub, f"_fix_{os.getpid()}.blend")
    for l in bpy.data.libraries: l.filepath = "//" + l.filepath.replace("\\", "/").split("/")[-1]
    bpy.ops.wm.save_as_mainfile(filepath=tmp, copy=True, relative_remap=False, compress=True); os.replace(tmp, os.path.abspath(dst))
else: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(dst), copy=True, relative_remap=True, compress=True)
print("SAVED", dst)
