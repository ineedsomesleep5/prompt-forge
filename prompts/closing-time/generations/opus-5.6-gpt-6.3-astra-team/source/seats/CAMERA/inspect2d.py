import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
for n in ['TABLE/out/table','SHOPS/out/shops','DECAY/out/decay','SHELL/out/shell_side2']:
    with bpy.data.libraries.load(str(root/f'seats/{n}.blend'),link=False) as (src,dst):
        print('PICK',n,[x for x in src.objects if x.startswith(('TABLE_','SHOPS_CASE','DECAY_palms','DECAY_litter_UPPER','SHELL_floor_'))])
s=bpy.context.scene
for o in s.objects:
    if o.name.startswith(('SHOPS_CASE','TABLE_','DECAY_palms','DECAY_litter_UPPER')):
        print(o.name,[m.name for m in o.material_slots],o.parent,o.animation_data,o.get('ct_ev'))
for im in bpy.data.images:
    if any(k in im.name for k in ['cup','hero','steam']):print('IMAGE',im.name,im.size[:])
