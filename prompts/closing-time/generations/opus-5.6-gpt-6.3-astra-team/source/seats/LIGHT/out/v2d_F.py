"""LIGHT, section F only (director, round 18). Run once inside section F before saving; a second run changes nothing:
  exec(compile(open(r'{{FOLDER}}/seats/LIGHT/out/v2d_F.py').read(), 'v2d_F', 'exec'))
The tube rows nearest to the camera (ESC_BAR above it, B5_BAR and B3_BAR at the top of the picture; B4_BAR is dead) go 0.4 stop down, tubes and their light: f0745 to f0797 down, hold, f0812 to f0850 back. f0745 and f0851 and later are exactly as before"""
import bpy
def _env(f):
    s = lambda a, b: (lambda q: q * q * (3 - 2 * q))(min(max((f - a) / (b - a), 0), 1)); return 2 ** (-.4 * (s(745, 797) - s(812, 850)))
_n = []
for _o in bpy.data.objects:
    if not _o.name.startswith(tuple(p + b + "_BAR" for p in ("LIGHT_", "SHELL_") for b in ("ESC", "B5", "B3"))): continue
    if _o.type == "LIGHT": _id, _p = _o.data, "energy"
    elif "lit" in _o: _id, _p = _o, '["lit"]'
    else: continue
    if _id.get("near04") or not (_id.animation_data and _id.animation_data.action): continue
    _f = _id.animation_data.action.fcurve_ensure_for_datablock(_id, _p); _k = {round(k.co[0], 3): k.co[1] for k in _f.keyframe_points}; _v = {float(f): _f.evaluate(f) * _env(f) for f in range(745, 852)}
    _K = sorted({**{a: b for a, b in _k.items() if a < 745 or a > 851}, 744.0: _f.evaluate(744), 852.0: _f.evaluate(852), **_v}.items()); _q = _f.keyframe_points; _q.clear(); _q.add(len(_K)); _q.foreach_set("co", [x for k in _K for x in k]); _q.foreach_set("interpolation", [1] * len(_K)); _f.update(); _id["near04"] = 1; _n.append(_o.name)
print("NEAR ROWS 0.4 stop down:", _n, flush=True)
