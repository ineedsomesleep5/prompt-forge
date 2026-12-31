import bpy, numpy as np, sys
from pathlib import Path
H = Path(__file__).resolve().parent
with bpy.data.libraries.load(str(H.parents[1] / "seats/o3/parts.blend"), link=False) as (a, b): b.objects = [x for x in a.objects if x in ("O3_hero_drop", "O3_oct20", "O3_drop_m")]; print("MATS", list(a.materials))
o = bpy.data.objects["O3_hero_drop"]; v = np.array([x.co for x in o.data.vertices]); np.save(H / "cache/hero_v.npy", v); print("verts", len(v), v.min(0), v.max(0), [m.name for m in o.data.materials])
f = [(p.area, tuple(round(x, 4) for x in p.center), tuple(round(x, 2) for x in p.normal), p.material_index) for p in o.data.polygons]; f.sort(reverse=True)
for x in f[:6]: print("big", x)
# chip = small faces with no mirror partner in x
c = np.array([p.center for p in o.data.polygons]); m = c * [-1, 1, 1]; d = np.sqrt(((c[:, None] - m[None]) ** 2).sum(2)).min(1); i = np.flatnonzero(d > .0012); print("unpaired", len(i), c[i].mean(0) if len(i) else "", c[i][:8].round(4).tolist())
