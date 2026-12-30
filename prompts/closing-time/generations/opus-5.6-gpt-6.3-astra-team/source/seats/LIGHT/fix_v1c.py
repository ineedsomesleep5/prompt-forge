# master/v1c was baked while my test value for the moonlight behind the clock was 40 W; the right value is 3 W. Harmless on every other file
import bpy
o = bpy.data.objects.get("LIGHT_back_moon")
if o:
    a = o.data.animation_data and o.data.animation_data.action
    if a:
        c = a.fcurve_ensure_for_datablock(o.data, "energy"); m = max(k.co[1] for k in c.keyframe_points)
        if m > 10:
            for k in c.keyframe_points: k.co[1] *= 3.0 / m; k.handle_left[1] *= 3.0 / m; k.handle_right[1] *= 3.0 / m
            c.update()
    elif o.data.energy > 10: o.data.energy = 3.0
    print("LIGHT_back_moon corrected", flush=True)
