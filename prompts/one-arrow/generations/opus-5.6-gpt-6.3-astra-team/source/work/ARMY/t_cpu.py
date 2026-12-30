"""does the next army.py / B3.py build, and what does it look like in plain light: small CPU picture. t_cpu.py -- frame only out   (cpu queue, honest --gb)"""
import sys, time; sys.path[:0] = ['core', 'work/ARMY']; import f as FF, film; from common import *
a = args(); fr = int(a[0]); t0 = time.time(); S = film.build([fr], None, {"army": "stage"}, a[1].split(","), []); s = S.scene; film.settings(S, 8, .35, False, False, False); print("built %.0f s" % (time.time() - t0), flush=True)
s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.threads_mode = "FIXED"; s.render.threads = 10; s.cycles.max_bounces = 4; s.render.use_persistent_data = False
s.frame_set(fr); print("frame set %.0f s" % (time.time() - t0), "objects", len(s.objects), flush=True); s.render.image_settings.file_format = 'PNG'; s.render.filepath = P(a[2]); bpy.ops.render.render(write_still=True); print("done %.0f s" % (time.time() - t0))
