"""LIGHT, section B only (director, round 18). Run once inside section B before saving; a second run changes nothing:
  exec(compile(open(r'{{FOLDER}}/seats/LIGHT/out/v2d_B.py').read(), 'v2d_B', 'exec'))
1. the three fountain spots at one third   2. SHELL_DIRECTORY strikes with bank B1 at f0158 (f0158, f0162, f0165), fully lit at f0170, unlit its print shows faintly. At f0276 it has exactly its old value"""
import bpy
exec(compile(open(r"{{FOLDER}}/seats/LIGHT/out/fountain_third.py").read(), "fountain_third", "exec"))
_o = bpy.data.objects.get("SHELL_DIRECTORY")
if _o and not _o.get("strike158"):
    _a = _o.animation_data.action; _f = _a.fcurve_ensure_for_datablock(_o, '["lit"]'); _e = _f.evaluate(276)
    _K = [(1, 0), (110, 0), (150, .02), (157, .025), (158, .34), (159, .34), (160, .025), (161, .025), (162, .46), (163, .40), (164, .05), (165, .56), (166, .58), (170, .64 / .692 * _e), (276, _e)] + [(k.co[0], k.co[1]) for k in _f.keyframe_points if k.co[0] > 276.5]
    def _set(fc, K):
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(K)); fc.keyframe_points.foreach_set("co", [v for k in K for v in k]); fc.keyframe_points.foreach_set("interpolation", [1] * len(K)); fc.update()
    _set(_f, _K)
    for _i in range(3):                              # colour: pink-white as in f0793 (SHELL's calculation: the print itself is yellowed), constant
        _g = _a.fcurve_ensure_for_datablock(_o, '["lit_rgb"]', index=_i); _set(_g, [(1, (1.05, .87, 1.55)[_i]), (276, (1.05, .87, 1.55)[_i])])
    _o["strike158"] = 1; print("DIRECTORY strike f0158, full f0170", flush=True)
