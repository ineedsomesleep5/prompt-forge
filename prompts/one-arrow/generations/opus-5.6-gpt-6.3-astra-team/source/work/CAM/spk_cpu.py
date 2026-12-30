"""full-size picture of the clash sparks alone, on the CPU: spk_cpu.py -- frame spp x0,y0,x1,y1 OUTDIR   (cpu queue, about 3 GB)"""
import sys, time, subprocess; sys.path[:0] = ['core']; import film; from common import *
a = args(); fr = int(a[0]); t0 = time.time(); film.FILE['B4'] = P(a[4]) if len(a) > 4 else film.FILE['B4']; S = film.build([fr], None, {}, ["B4", "ARROW"], []); s = S.scene; film.settings(S, int(a[1]), 1., True, True, False); n = 0
for o in s.objects:
    if o.type in ('VOLUME',) or (o.type in ('MESH', 'POINTCLOUD', 'CURVES') and not o.name.startswith(("SPARKS", "CAM_bead", "CAM_BEAD")) and not any(k in o.name.upper() for k in ("ARROW", "SPARK", "BEAD", "SHAFT", "HEAD"))): o.hide_render = True; n += 1
s.cycles.device = "CPU"; s.cycles.denoiser = "OPENIMAGEDENOISE"; s.render.threads_mode = "FIXED"; s.render.threads = 8; s.cycles.max_bounces = 3; s.render.use_persistent_data = False
x0, y0, x1, y1 = map(float, a[2].split(",")); r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
s.frame_set(fr); r.motion_blur_shutter = S.cam_at(fr).shutter; film.fmt(s, "exr"); e = P(a[3], f"F_{fr:04d}.exr"); os.makedirs(P(a[3]), exist_ok=True); r.filepath = e; print("built %.0f s, hidden %d, left" % (time.time() - t0, n), [o.name for o in s.objects if not o.hide_render and o.type not in ('LIGHT', 'EMPTY')][:20], flush=True)
bpy.ops.render.render(write_still=True); subprocess.run([film.PY, P("post", "grade.py"), "--shot", "FILM", "--frames", str(fr), "--in", e, "--out", e[:-3] + "png"]); print("done %.0f s" % (time.time() - t0))
