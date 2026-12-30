"""B only (director 00:33): LIGHT's fountain spots at one third. Run once inside the opened / freshly baked section B, before saving:
  exec(compile(open(r'{{FOLDER}}/seats/LIGHT/out/fountain_third.py').read(), 'fountain_third', 'exec'))      A second run changes nothing (marker on the lamp)."""
import bpy
_n = []
for _o in bpy.data.objects:
    if _o.type != "LIGHT" or not _o.name.startswith("LIGHT_hal_FOUNTAIN") or _o.data.get("third"): continue
    _d = _o.data; _d.energy /= 3; _d["third"] = 1
    if _d.animation_data and _d.animation_data.action:
        _fc = _d.animation_data.action.fcurve_ensure_for_datablock(_d, "energy")
        for _k in _fc.keyframe_points: _k.co[1] /= 3; _k.handle_left[1] /= 3; _k.handle_right[1] /= 3
        _fc.update()
    _n.append(_o.name)
print("FOUNTAIN third:", _n, flush=True)
