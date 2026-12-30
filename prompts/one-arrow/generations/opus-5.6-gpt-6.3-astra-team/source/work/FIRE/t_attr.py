import sys; sys.path[:0] = ['core', 'beats']
from common import *
import film, fire, numpy as np
S = film.build([496], None, None, ["FIRE", "B5"]); s = S.scene; s.frame_set(496); dg = bpy.context.evaluated_depsgraph_get()
for n in ("FIRE_EMBERS", "FIRE_BURST"):
    o = bpy.data.objects.get(n)
    if not o: print(n, "missing"); continue
    m = o.evaluated_get(dg).data; print(n, type(m), len(getattr(m, "vertices", [])), [(a.name, a.domain, a.data_type) for a in m.attributes][:12], "mat", [x.name if x else None for x in m.materials], "hide", o.hide_render)
    if "heat" in m.attributes: v = np.empty(len(m.attributes["heat"].data), np.float32); m.attributes["heat"].data.foreach_get("value", v); print("heat", np.percentile(v, [0, 25, 50, 75, 100]))
nt = bpy.data.materials["FIRE_EMBER"].node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for k in ("Emission Color", "Emission Strength"): print(k, [(l.from_node.type, l.from_node.name) for l in bs.inputs[k].links], bs.inputs[k].default_value if not k.endswith("Color") else "")
