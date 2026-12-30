"""Published files that link other published files must find them (ASM).  Blender: --python tools/fixlib.py -- publish/X.blend [out.blend]
A file saved from an unsaved session can point to C:\\KABUTO.blend: such libraries are pointed back to publish/ and the file is replaced, only if nothing is missing afterwards. Healthy files are not touched. core/common.publish() calls this by itself."""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; src, dst = os.path.abspath(a[0]), os.path.abspath(a[-1]); bpy.ops.wm.open_mainfile(filepath=src); pub = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "publish"); base = lambda p: p.replace("\\", "/").split("/")[-1]; n = 0
for l in list(bpy.data.libraries):
    if not os.path.exists(os.path.abspath(bpy.path.abspath(l.filepath, library=l.parent))):
        q = os.path.join(pub, base(l.filepath))
        if os.path.exists(q): l.filepath = q; l.reload(); n += 1
gone = [i.name for i in bpy.data.user_map() if getattr(i, "is_missing", False)]
if gone: print("!! FIXLIB", base(src), "still misses", len(gone), gone[:8], "- not changed"); sys.exit(1)
if n or src != dst:
    for l in bpy.data.libraries:
        if os.path.dirname(os.path.abspath(bpy.path.abspath(l.filepath))) == pub: l.filepath = "//" + base(l.filepath)
    tmp = os.path.join(os.path.dirname(dst), f"_fix_{os.getpid()}.blend"); bpy.ops.wm.save_as_mainfile(filepath=tmp, copy=True, relative_remap=False, compress=True); os.replace(tmp, dst); print("FIXLIB", base(src), f"{n} library paths repaired")
else: print("FIXLIB", base(src), "ok")
