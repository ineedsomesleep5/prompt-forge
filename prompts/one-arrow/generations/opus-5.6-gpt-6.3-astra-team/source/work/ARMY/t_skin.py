"""one cutout with the film's light, live army.py (old) or army_next.py (new): t_skin.py -- frame u0,u1,v0,v1 out old|new (v from the top)"""
import sys, time; sys.path[:0] = ['core', 'work/ARMY']; import film, f as FF; from common import *
a = args(); fr = int(a[0]);
if a[3] == 'old': film.FILE['army'] = P('core/army.py')      # the live one
S = film.build([fr], None, {}, ["ARMY","FIRE","LOOK","ARROW"], []); s = S.scene; film.settings(S, 48, 1., True, True, False); s.cycles.device = "CPU"; s.render.threads_mode = "FIXED"; s.render.threads = 7; s.cycles.max_bounces = 4
u0, u1, v0, v1 = map(float, a[1].split(",")); s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = u0, u1, 1 - v1, 1 - v0
s.frame_set(fr); c = s.camera; L = bpy.data.lights.new("t", 'AREA'); L.energy = 0; L.size = 1.5; o = bpy.data.objects.new("t", L); s.collection.objects.link(o); o.matrix_world = c.matrix_world @ Matrix.Translation((-.8, .9, .6)); s.render.image_settings.file_format = 'PNG'; s.render.filepath = P(a[2]); bpy.ops.render.render(write_still=True); print("done")
