import bpy, numpy as np, json; from pathlib import Path
R = Path(__file__).resolve().parents[2]
with bpy.data.libraries.load(str(R / "seats/o3/parts.blend")) as (a, b): b.objects = a.objects
o = {}
for ob in b.objects:
    me = ob.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
    m = [v] + [v[e[:, 0]] * (1 - t) + v[e[:, 1]] * t for t in (.25, .5, .75)]; o[ob.name.replace("O3_", "")] = np.concatenate(m).astype(np.float32)
np.savez(R / "seats/o1/_partverts.npz", **o); print("parts", len(o))
