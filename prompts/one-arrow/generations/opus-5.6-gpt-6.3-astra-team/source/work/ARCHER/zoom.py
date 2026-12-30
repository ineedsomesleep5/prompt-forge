import sys; sys.path.insert(0, 'core'); from common import *
import film
S = film.build([57], None, {}, ['B1', 'ARROW', 'LOOK'], []); s = S.scene; s.frame_set(57)
s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = False; s.cycles.transparent_max_bounces = 32; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1920, 1080, 100; s.render.use_motion_blur = False; s.render.image_settings.file_format = 'PNG'
s.render.use_border = True; s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = .74, .94, .38, .64
br = bpy.data.objects['ARCHER_breath']
def go(n): s.render.filepath = os.path.abspath(f'work/ARCHER/zoom_{n}.png'); bpy.ops.render.render(write_still=True)
go('all'); br.hide_render = True; br.animation_data_clear(); go('nobreath'); br.hide_render = False
for o in bpy.data.objects:
    if o is not br and o.type not in ('CAMERA', 'LIGHT') and o.name != br.name: o.animation_data_clear() if o.animation_data and any('hide_render' in fc.data_path for fc in fcurves(o)) else None; o.hide_render = True
go('only')
print('OBJS', [(o.name, o.type) for o in bpy.data.objects if o.type in ('POINTCLOUD', 'CURVES', 'VOLUME') or 'dust' in o.name.lower() or 'flake' in o.name.lower() or 'CRYST' in o.name][:20])
