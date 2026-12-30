"""builds seats/SHOPS/out/<name>.blend. args: parts=signs,record,tv,fashion,arcade,back out=shops"""
import sys, time; sys.path[:0] = [r"{{FOLDER}}/common", r"{{FOLDER}}/seats/SHOPS"]
import bpy, ct, importlib
from lib import finish
a = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else {}
ct.reset(); top = ct.coll("SHOPS"); conc = ct.coll("SHOPS.CONC", top)
import os
PARTS = a.get("parts", "signs,record,tv,fashion,arcade,back").split(","); H = r"{{FOLDER}}/seats/SHOPS/"
for p in PARTS:
    if not os.path.exists(H + p + ".py"): print("MISSING", p); continue
    t = time.time(); m = importlib.import_module(p)
    if p == "signs":
        c = ct.coll("SHOPS.CONC.SIGNS", conc)
        for f in (m.record, m.tv, m.fashion, m.arcade): f(c)
    else: m.build(top, conc)
    print(f"PART {p} {time.time()-t:.1f}s", flush=True)
finish()
sys.path.insert(0, r"{{FOLDER}}/seats/MACHINES")
try:
    import pivots
    for ev in ("SPINNER", "TURNTABLE"):
        o = bpy.data.objects.get("SHOPS_pivot_" + ev)
        if o: pivots.animate(o, ev); print("PIVOT", ev)
except Exception as e: print("PIVOT error", e)
n = {}
for o in top.all_objects:
    if o.type == "MESH": n[o.data] = sum(len(p.vertices) - 2 for p in o.data.polygons)
print("OBJECTS", len(top.all_objects), "TRIS %.2f M" % (sum(n.values()) / 1e6), "biggest", sorted(((v, k.name) for k, v in n.items()), reverse=True)[:8])
bpy.ops.file.pack_all(); print("PACKED", [(i.name, i.size[0], bool(i.packed_file)) for i in bpy.data.images if i.type == "IMAGE"])
ct.save("SHOPS", a.get("out", "shops") + ".blend")
