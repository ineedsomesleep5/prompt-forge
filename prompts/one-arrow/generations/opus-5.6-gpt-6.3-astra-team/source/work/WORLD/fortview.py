"""castle close up in the real light. gpu -- --python work/WORLD/fortview.py -- TAG"""
import sys, time; sys.path.insert(0, "core"); from common import *
import film; a = args(); S = film.build([700], None, None, ["WORLD", "FIRE"], ()); s = S.scene; film.settings(S, 40, .6); s.frame_set(700)
for k, (l, t, f) in {"wide": ((84, 1.5, 2.4), (140, 3, 13.5), 42), "gate": ((106, 6, 5.5), (138, 2, 13), 40)}.items(): c = camera(l, t, f); c.data.clip_end = 3000; film.fmt(s, "png"); s.render.filepath = P("stills", "WORLD", f"castle_{a[0]}_{k}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True); print("VIEW", k, round(time.time() - t0, 1), flush=True)
