"""ground views in the real light: tools/q.py gpu -- --python work/WORLD/gv.py -- tag name name"""
import sys; sys.path.insert(0, "core"); from common import *
import film, time
V = {"mud": ((33, -.8, 1.55), (39, .6, .1), 28), "low": ((35.5, 1.6, .55), (39.5, .6, .05), 35), "mac": ((36.5, .9, .55), (37.4, 1.05, .0), 45), "open": ((58, -.4, 1.4), (66, 1.6, .2), 30), "olow": ((62, 1.2, .35), (65, 2.0, .05), 40), "army": ((9, 0, 2.2), (15, 1.0, .1), 26), "A": ((78.2, -1.2, 1.2), (80.2, .3, .1), 35), "back": ((1.4, -.5, 1.55), (-10, 1.5, 1.7), 35), "side": ((40, 0, 1.6), (44, 9, 1.2), 24)}
a = args(); S = film.build([392], None, None, ["WORLD"] + [x for x in ("FIRE",)], ()); s = S.scene; film.settings(S, 48, .5); s.frame_set(392)
for k in a[1:]:
    l, t, f = V[k]; c = camera(l, t, f); c.data.clip_end = 3000; t0 = time.time(); film.fmt(s, "png"); s.render.filepath = P("stills", "WORLD", f"gv_{a[0]}_{k}.png"); bpy.ops.render.render(write_still=True); print("VIEW", k, round(time.time() - t0, 1), flush=True)
