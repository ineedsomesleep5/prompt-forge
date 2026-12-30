# Preview only. Preserve real lighting, depth of field, exact samples and all motion keys.
import bpy
s=bpy.context.scene
s.cycles.use_adaptive_sampling=False
s.render.use_motion_blur=False
s.render.image_settings.compression=10
s.cycles.max_bounces=3
s.cycles.glossy_bounces=2
s.cycles.diffuse_bounces=1
print("PREVIEW",s.cycles.samples,s.render.resolution_percentage,"motion blur",s.render.use_motion_blur,flush=True)
# Bound decoded GPU images for this 576x324 review. Preserve high-resolution source packs.
if hasattr(s.cycles,'texture_limit'):
    modes=[v.identifier for v in s.cycles.bl_rna.properties['texture_limit'].enum_items]
    if '2048' in modes:
        s.render.use_simplify=True
        s.cycles.texture_limit='2048'
        print('PREVIEW max texture dimension',s.cycles.texture_limit,flush=True)

# v1c-only hotfixes supplied by LIGHT and TABLE. No changes to the master bake.
from pathlib import Path
p=Path(bpy.data.filepath).resolve().parent
if p.name=='v1c':
    if s.get('ct_section') in {'A','B'}:
        exec(compile((p/'fix_moon.py').read_text(encoding='utf-8-sig'),'fix_moon.py','exec'),{'bpy':bpy})
    if s.get('ct_section') in {'G','H'}:
        cup=bpy.data.objects.get('TABLE_coffee')
        if cup:
            with bpy.data.libraries.load(str(p/'coffee_fix.blend'),link=False) as (src,dst):
                assert 'TABLE_ripple' in src.node_groups
                dst.node_groups=['TABLE_ripple']
            cup.modifiers['ripple'].node_group=dst.node_groups[0]
            print('TABLE_ripple replaced with finite decay',flush=True)
