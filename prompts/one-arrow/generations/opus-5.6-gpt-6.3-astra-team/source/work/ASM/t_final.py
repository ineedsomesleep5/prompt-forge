"""Final settings: one build, several variants, 4 consecutive frames each, 1080p crop, EXR.   t_final.py -- FRAME x0,y0,x1,y1 name:key=v:key=v ..."""
import sys, time; sys.path.insert(0, 'core'); import film, lod, json; from common import *
a = args(); f = int(a[0]); x0, y0, x1, y1 = map(float, a[1].split(",")); only = next((x[5:].split(',') for x in a if x.startswith('only=')), None); a = [x for x in a if not x.startswith('only=')]; S = film.build([f], (f - 6, f + 10), only=only); s = S.scene; film.settings(S, 48, 1, final=True); film.still_blur(S); s.frame_set(f); lod.join_instances(list(s.objects)); lod.fit(S, list(s.objects), 1.0)
r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0; film.fmt(s, "exr"); film.gpu_slot(); os.makedirs(P("work/ASM/fin"), exist_ok=True)
for v in a[2:]:
    n, *kv = v.split(":")
    for k in kv: k, x = k.split("="); setattr(s.cycles, k, type(getattr(s.cycles, k))(float(x) if x[0].isdigit() or x[0] == '.' else x))
    T = [0]; hold = 'seed' in v; s.cycles.use_animated_seed = not hold
    for g in ([f] if hold else range(f, f + 4)): t = time.time(); s.frame_set(g); r.filepath = P("work/ASM/fin", f"{n}_{g:04d}.exr"); bpy.ops.render.render(write_still=True); T.append(time.time() - t)
    print(f"FINAL {n}: {T[-1]:.1f} s per frame", flush=True)
