"""H only, OPTIONAL, only if the director says yes: the moonlit patch behind the cup at half strength. Run once inside section H before saving. A second run changes nothing"""
import bpy
_o = bpy.data.objects.get("LIGHT_court_moon")
if _o and not _o.data.get("half"):
    _d = _o.data; _d.energy /= 2; _d["half"] = 1; _fc = _d.animation_data.action.fcurve_ensure_for_datablock(_d, "energy")
    for _k in _fc.keyframe_points:
        if _k.co[0] > 1000: _k.co[1] /= 2; _k.handle_left[1] /= 2; _k.handle_right[1] /= 2
    _fc.update(); print("COURT half", flush=True)
