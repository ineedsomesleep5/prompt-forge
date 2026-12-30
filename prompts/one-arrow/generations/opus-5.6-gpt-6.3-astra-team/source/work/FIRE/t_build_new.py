"""builds FIRE with work/FIRE/fire_new.py in place of core/fire.py: q.py cpu --gb 4 -- --python work/FIRE/t_build_new.py -- FRAMES MODULES"""
import sys, os, types; sys.path[:0] = ["core"]; import bpy, time
src = open("work/FIRE/fire_new.py", encoding="utf8").read(); m = types.ModuleType("fire"); m.__file__ = os.path.abspath("core/fire.py"); sys.modules["fire"] = m; exec(compile(src, "fire_new.py", "exec"), m.__dict__)
import film; old = film.Film.load; film.Film.load = lambda S, q, *k: m if os.path.basename(q) == 'fire.py' else old(S, q, *k); a = sys.argv[sys.argv.index("--") + 1:]; t = time.time(); S = film.build([int(x) for x in a[0].split(",")], None, {}, a[1].split(","), [])
import numpy as np
for o in bpy.data.objects:
    if o.name.startswith("FIRE_ASH"): v = np.array([x.co for x in o.data.vertices]); print("ASH", o.name, len(v), [x.name for x in o.data.materials], v.min(0).round(3), v.max(0).round(3), "bad links", [l.from_node.name for x in o.data.materials for l in x.node_tree.links if not l.is_valid], "nan", int(np.isnan(v).sum()))
print("T", round(time.time() - t, 1), len([o for o in bpy.data.objects if o.name.startswith("FIRE")]))
