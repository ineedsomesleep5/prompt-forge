"""the place through the film camera, graded, few frames. tools/q.py gpu -- --python work/WORLD/fv.py -- TAG f,f,f [spp] [mods] [scale]
Small: WORLD + FIRE + ARROW only (peak < 9 GB, the gpu slot reserves 10)."""
import sys, time, subprocess; sys.path.insert(0, "core"); from common import *
import film
a = args(); ov = P("tmp", "WORLD", f"fv_{a[0]}.txt"); a[1] = open(ov).read().strip() if os.path.exists(ov) else a[1]; fr = [int(x) for x in a[1].split(",")]; spp = int(a[2]) if len(a) > 2 else 24; mods = (a[3] if len(a) > 3 else "WORLD,FIRE,ARROW").split(","); sc = float(a[4]) if len(a) > 4 else .4
S = film.build(fr, None, None, mods, ()); s = S.scene; S.camera(); film.settings(S, spp, sc); film.fmt(s, "exr"); E, O = [], []
for f in fr:
    s.frame_set(f); e = P("tmp", "WORLD", f"fv_{a[0]}_{f:04d}.exr"); s.render.filepath = e; t = time.time(); bpy.ops.render.render(write_still=True); E.append(e); O.append(P("stills", "WORLD", f"fv_{a[0]}_{f:04d}.png")); print("VIEW", f, round(time.time() - t, 1), flush=True)
subprocess.run([P("venv", "Scripts", "python.exe"), P("post", "grade.py"), "--shot", "FILM", "--frames", a[1], "--in", *E, "--out", *O]); print("VIEW graded", flush=True)
