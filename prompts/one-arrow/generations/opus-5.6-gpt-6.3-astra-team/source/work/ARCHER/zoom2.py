import sys; sys.path.insert(0, 'core'); from common import *
import film, cam
S = film.build([57], None, {}, ['B1', 'ARROW', 'LOOK'], []); s = S.scene
try: film.settings(S, 24, 1.)
except Exception as e: print('SETT', e)
s.frame_set(57); s.render.image_settings.file_format = 'PNG'; c = s.cycles; c.samples = 24
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100; s.render.use_border = True; s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = .58, .98, .32, .68
print('SET', c.denoiser, c.denoising_input_passes, c.use_adaptive_sampling, c.adaptive_threshold, s.render.use_motion_blur, s.render.motion_blur_shutter, c.sample_clamp_indirect, c.sample_clamp_direct)
def go(n): s.render.filepath = os.path.abspath(f'work/ARCHER/zz_{n}.png'); bpy.ops.render.render(write_still=True)
c.use_denoising = False; go('raw'); c.use_denoising = True; go('optix'); c.denoising_input_passes = 'RGB'; go('optixrgb'); c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoiser = 'OPENIMAGEDENOISE'; go('oidn')
