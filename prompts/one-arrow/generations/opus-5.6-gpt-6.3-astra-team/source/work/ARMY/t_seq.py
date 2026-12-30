"""small CPU sequence, one build: t_seq.py -- first last step modules outprefix   (LIVE files)"""
import sys, time; sys.path[:0] = ['core', 'work/ARMY']; import film; from common import *
a = args(); F = list(range(int(a[0]), int(a[1]) + 1, int(a[2]))); S = film.build(F, None, {}, a[3].split(","), []); s = S.scene; film.settings(S, 4, .25, False, False, False); s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.threads_mode = "FIXED"; s.render.threads = 10; s.cycles.max_bounces = 2; s.render.use_persistent_data = False; s.render.image_settings.file_format = 'JPEG'; t0 = time.time()
for f in F:
    s.frame_set(f); s.render.filepath = P(f"{a[4]}{f:04d}.jpg"); bpy.ops.render.render(write_still=True); print("SEQ", f, "%.0f s" % (time.time() - t0), flush=True)
    if time.time() - t0 > 230: break
