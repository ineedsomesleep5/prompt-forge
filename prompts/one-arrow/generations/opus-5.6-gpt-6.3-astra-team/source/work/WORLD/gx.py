"""look for the gravel: B4 ground through the film camera, parts switched off. gpu -- --python work/WORLD/gx.py -- tag frame variant..."""
import sys; sys.path.insert(0, "core"); from common import *
import film, time
a = args(); f = int(a[1]); S = film.build([f], None, None, ["WORLD", "FIRE"], ()); s = S.scene; film.settings(S, 40, .5); s.frame_set(f)
O = {o.name: o for o in s.objects}
if "cam" not in a[2:]:
    c = camera((33, -.8, 1.55), (39, .6, .1), 28); c.data.clip_end = 3000
for v in a[2:]:
    if v == "cam": continue
    for o in s.objects:
        if o.name in ("WORLD_clods", "WORLD_straw", "WORLD_grass"): o.hide_render = v == "noclods"
    m = bpy.data.materials.get("WORLD_ground")
    film.fmt(s, "png"); s.render.filepath = P("stills", "WORLD", f"gx_{a[0]}_{v}.png"); t = time.time(); bpy.ops.render.render(write_still=True); print("VIEW", v, round(time.time() - t, 1), flush=True)
