"""cost of my snow in a whole-film section build: tools/q.py cpu -- --python work/WORLD/t_full.py"""
import sys, time; sys.path.insert(0, "core"); from common import *
import film, inspect
t = time.time(); S = film.build(list(range(300, 420, 8)), None, None, ["WORLD"], ()); print("FULL build s", round(time.time() - t, 1))
for o in sorted((o for o in S.scene.objects if o.type == 'MESH' and o.name.startswith("WORLD_snow")), key=lambda o: -len(o.data.polygons))[:6]: print("FULL", o.name, len(o.data.polygons), o.data.name)
import lod; O = [o for o in S.scene.objects if o.type == 'MESH' and o.name.startswith("WORLD_snow")]
t = time.time(); lod.join_instances(O); print("FULL join s", round(time.time() - t, 1)); t = time.time(); lod.fit(S, O); print("FULL fit s", round(time.time() - t, 1), "faces M", round(sum(len(o.data.polygons) for o in O) / 1e6, 2))
