"""Does Cycles take a new shutter for every frame with persistent data on? f130 (fast turn): .5, .05, .5 again in one session; sharpness must go low, high, low."""
import sys, numpy as np; sys.path.insert(0, 'core'); import film; from common import *
S = film.build([130], (128, 132), only=["ARROW"]); s = S.scene; film.settings(S, 16, .25); film.fmt(s, "png"); s.cycles.use_denoising = False; film.gpu_slot()
for i, v in enumerate((.5, .05, .5)):
    s.frame_set(130); s.render.motion_blur_shutter = v; s.render.filepath = P("work/ASM/fin", f"shut{i}.png"); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(s.render.filepath); a = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)[..., :3].mean(-1); print("SHUTTER", v, "sharpness", round(float(np.percentile(np.abs(np.diff(a, axis=1)), 99.5)) * 1000, 1))
