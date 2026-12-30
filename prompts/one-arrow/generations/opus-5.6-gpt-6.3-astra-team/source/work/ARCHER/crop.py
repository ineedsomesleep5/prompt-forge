"""full-res crop: crop.py -- frames x0,x1,y0,y1 out [spp] [mods]   (y from below)"""
import sys; sys.path.insert(0, 'core'); from common import *
import film
A = sys.argv[sys.argv.index('--') + 1:]; F = [int(x) for x in A[0].split(',')]; B = [float(x) for x in A[1].split(',')]; spp = int(A[3]) if len(A) > 3 else 48; mods = A[4].split(',') if len(A) > 4 else ['B1', 'ARROW', 'LOOK']
S = film.build(F, None, {}, mods, []); s = S.scene; film.settings(S, spp, 1.); r = s.render; r.image_settings.file_format = 'PNG'; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = B; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
import time
if "cpu" in A[5:]: s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; r.threads_mode = "FIXED"; r.threads = 7; r.use_persistent_data = False
if len(A) > 6: r.resolution_percentage = int(A[6])
for f in F: t = time.time(); s.frame_set(f); r.filepath = P(f'{A[2]}_{f:04d}.png'); bpy.ops.render.render(write_still=True); print('CROP', f, '%.1fs' % (time.time() - t))
