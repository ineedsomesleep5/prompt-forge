import sys; sys.path.insert(0, "core"); from common import *
import numpy as np; bpy.ops.wm.open_mainfile(filepath=P("publish", "WORLD_FORT.blend"))
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); print("CHK", o.name, "nan", int(np.isnan(v).any(1).sum()), "lo", np.nanmin(v, 0).round(1), "hi", np.nanmax(v, 0).round(1), "at", [round(q, 1) for q in o.location], "hide", o.hide_render)
