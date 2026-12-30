"""close look at one near fire with its wood: t_close.py -- NAME frame dist"""
import sys, os; sys.path[:0] = ['core', 'beats']
from common import *
import film, fire
A = args(); nm = A[0]; f = int(A[1]); S = film.build([f], None, None, ["FIRE", "WORLD"]); film.settings(S, 32, .5)
s = S.scene; s.frame_set(f); film.gpu_slot(); s.render.filepath = P("stills/FIRE", f"close_{nm}_{f}.png"); s.render.image_settings.file_format = 'PNG'
if len(A) > 2: c = S.cam; c.animation_data_clear(); c.data.animation_data_clear(); at = Vector(fire.FIRES[nm]["at"]); e = Vector(S.cam_at(f).loc); d = (e - at).normalized(); c.location = at + d * float(A[2]) + Vector((0, 0, .6)); q = (at + Vector((0, 0, .9)) - c.location).to_track_quat('-Z', 'Y'); c.rotation_quaternion = q; c.data.lens = 35; c.data.dof.use_dof = False
bpy.ops.render.render(write_still=True)
