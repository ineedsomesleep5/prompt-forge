"""what WORLD costs per section, no render: seconds to build, faces and memory by datablock.  q.py cpu -- --python work/WORLD/cost.py -- f,f"""
import sys, time, ctypes; sys.path.insert(0, "core"); from common import *
import film
def mem():
    class C(ctypes.Structure): _fields_ = [("cb", ctypes.c_ulong), ("pf", ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in "pws ws a b c d pu ppu".split()]
    m = C(); m.cb = ctypes.sizeof(m); k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.K32GetProcessMemoryInfo(ctypes.c_void_p(k.GetCurrentProcess()), ctypes.byref(m), m.cb); return m.pu / 2**30
fr = [int(x) for x in args()[0].split(",")]; m0 = mem(); t = time.time(); S = film.build(fr, None, None, ["WORLD"], ("LOOK",)); print("CST", fr, "build", round(time.time() - t, 1), "s, mem", round(mem() - m0, 2), "GB")
seen = {}
for o in bpy.context.scene.objects:
    if o.type == 'MESH' and not o.hide_render: seen[o.data.name] = (len(o.data.polygons), o.name)
for k, (n, o) in sorted(seen.items(), key=lambda q: -q[1][0])[:14]: print("CST  ", o, n)
print("CST   library", sorted(((sum(len(o.data.polygons) for o in c.all_objects if o.type == 'MESH'), c.name) for c in bpy.data.collections if c.name.startswith(("WT_", "WP_", "WF_", "CL"))), reverse=True)[:10])
