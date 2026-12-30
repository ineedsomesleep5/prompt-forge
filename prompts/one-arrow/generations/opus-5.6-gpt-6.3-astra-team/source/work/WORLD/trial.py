"""builds SNOW from tmp/WORLD/trial/snow.py without render: errors, counts, seconds, memory.  q.py cpu --gb 3 -- --python work/WORLD/trial.py -- f,f"""
import sys, time, types; sys.path.insert(0, "core"); from common import *
import film; film.FILE["snow"] = P("tmp", "WORLD", "trial", "snow.py")
t = time.time(); S = film.build([int(x) for x in args()[0].split(",")], None, None, ["SNOW"], ()); print("TRY build", round(time.time() - t, 1)); t = time.time(); bpy.context.scene.frame_set(int(args()[0].split(",")[0])); dg = bpy.context.evaluated_depsgraph_get(); tot = {}
for o in bpy.data.collections["WORLD_SNOW"].objects:
    if o.type != 'MESH': continue
    e = o.evaluated_get(dg); m = e.to_mesh(); k = o.name.split('.')[0].rstrip('0123456789abc') + "_" + o.name.split('.')[0][-1:].strip('0123456789'); tot[k] = tot.get(k, 0) + len(m.polygons); e.to_mesh_clear()
print("TRY faces", {k: v for k, v in sorted(tot.items(), key=lambda q: -q[1])[:6]}, "sum", sum(tot.values()), "eval", round(time.time() - t, 1), "s")
