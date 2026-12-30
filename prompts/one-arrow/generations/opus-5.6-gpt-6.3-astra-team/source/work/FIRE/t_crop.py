"""full-size crop of a film frame: t_crop.py -- frame x0 x1 y0 y1 [only]  (0..1, y from the top) -> stills/FIRE/crop_<f>.exr"""
import sys; sys.path[:0] = ['core', 'beats']
from common import *
import film
A = args(); f = int(A[0]); x0, x1, y0, y1 = map(float, A[1:5]); S = film.build([f], None, None, (A[5] if len(A) > 5 else "FIRE,B5,ARROW,LOOK").split(",")); film.settings(S, 48, 1); s = S.scene; r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
s.frame_set(f); film.gpu_slot(); film.fmt(s, "exr"); r.filepath = P("stills/FIRE", f"crop_{f}.exr"); bpy.ops.render.render(write_still=True)
