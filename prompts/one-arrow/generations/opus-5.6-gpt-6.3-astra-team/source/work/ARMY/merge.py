"""work/ARMY/data/*.blend -> publish/ARMY.blend + core/army_meta.json. Materials are rebuilt here, so shader changes only need this step (cpu, ~20 s)."""
import sys, glob, json, time; sys.path[:0] = ['core', 'work/ARMY']; from common import *; import props
t0 = time.time(); reset(); M = props.mats(); cs, cp, cf = [coll(n) for n in ("ARMY_SOL", "ARMY_SPEAR", "ARMY_FLAG")]; meta = dict(levels=4, spear_levels=3, soldiers=[], spears=[], flags=[])
def load(f, c):
    with bpy.data.libraries.load(f) as (a, b): b.objects = list(a.objects)
    for o in b.objects:
        o.name = o.name.split(".")[0]; c.objects.link(o)
        for i, m in enumerate(o.data.materials): o.data.materials[i] = M[m.name.split(".")[0][5:]]
J_ = lambda f: json.load(open(f[:-6] + ".json"))
ca = coll("ARMY_ACT"); [load(f, ca) for f in sorted(glob.glob(P("work/ARMY/data/act_*.blend")))]      # men who move (actors)
fs = sorted(glob.glob(P("work/ARMY/data/sol_*.blend")))
for n, f in enumerate(fs):
    i = int(f[-9:-6]); assert i == n, f"hole at {n}: {f}"; load(f, cs); meta["soldiers"].append(J_(f))
U0 = P("work/ARMY/data/l0_used.json"); UU = json.load(open(U0)); used = set(UU['l0'])      # written by layout.py
for i in range(len(fs)):      # nobody of this kind comes near the lens: level 0 = level 1 (saves millions of faces in memory)
    if i not in used: bpy.data.objects[f"AS_{i:03d}_0"].data = bpy.data.objects[f"AS_{i:03d}_1"].data
print("level 0 kept for", len(used))
load(P("work/ARMY/data/spears.blend"), cp); meta["spears"] = J_(P("work/ARMY/data/spears.blend"))
for f in sorted(glob.glob(P("work/ARMY/data/sashi_*.blend"))): load(f, cp); meta["spears"].append(J_(f))
for f in sorted(glob.glob(P("work/ARMY/data/flag_*.blend"))): load(f, cf); meta["flags"].append(J_(f))
bpy.data.orphans_purge(do_recursive=True); names = [o.name for o in cs.objects]; assert all("." not in n for n in names), names[:5]
ST = 1      # always into work/ARMY/stage; only swap.py makes it live
json.dump(meta, open(P("work/ARMY/stage/army_meta.json") if ST else P("core", "army_meta.json"), "w"), indent=0)
if ST: bpy.ops.wm.save_as_mainfile(filepath=P("publish", "_ARMY_stage.blend"), compress=True, relative_remap=True); os.replace(P("publish", "_ARMY_stage.blend"), P("work/ARMY/stage/ARMY.blend"))
else: publish("ARMY")
bpy.data.collections.remove(ca); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('ACT_')]
# ARMY_late: same names and order, for renders that lie wholly after f470 (only A's side is left): whoever is not there becomes his smallest mesh
for i in range(len(fs)):
    for l in range(3):
        if i not in UU["late"]: bpy.data.objects[f"AS_{i:03d}_{l}"].data = bpy.data.objects[f"AS_{i:03d}_3"].data
    if i not in UU["late_l0"] and i in UU["late"]: bpy.data.objects[f"AS_{i:03d}_0"].data = bpy.data.objects[f"AS_{i:03d}_1"].data
bpy.data.orphans_purge(do_recursive=True); out = P("work/ARMY/stage/ARMY_late.blend") if ST else P("publish", "ARMY_late.blend"); bpy.ops.wm.save_as_mainfile(filepath=P("publish", "_ARMY_late.blend"), compress=True, relative_remap=True); os.replace(P("publish", "_ARMY_late.blend"), out); print("late file", os.path.getsize(out) // 2**20, "MB, kinds", len(UU["late"]), "level 0", len(UU["late_l0"]))
print(len(meta["soldiers"]), "soldiers", len(meta["spears"]), "spears/back banners", len(meta["flags"]), "flags", len(bpy.data.materials), "materials", f"{time.time()-t0:.0f}s")
