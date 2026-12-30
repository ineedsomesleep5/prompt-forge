"""Read-only render dependency and geometry estimate through tools/bl.py build RENDER <blend>."""
import bpy,os,sys,json,collections
from pathlib import Path
root=Path(__file__).resolve().parents[2]
s=bpy.context.scene
seen=set();groups=collections.defaultdict(collections.Counter)
for o in s.objects:
    k=o.name.split('_')[0].split('.')[0]
    if k not in ('SHELL','FOOD','GREY','CLOCK','CUP','ESC','RIDE','SMALL','SHOPS','SCREENS','TABLE','MACHINES','DECAY','LIGHT','CAM','TEST'):k='other'
    a=groups[k];a['objects']+=1
    a['lamps']+=o.type=='LIGHT';a['modifiers']+=len(o.modifiers)
    if o.type=='MESH' and o.data not in seen:
        m=o.data;seen.add(m);a['mesh']+=1;a['tri_est']+=len(m.loops)-2*len(m.polygons)
images=[];broken=[];unpacked=[];relative=[]
for im in bpy.data.images:
    if not im.users or not im.filepath or im.source not in {'TILED','SEQUENCE','MOVIE','FILE'}:continue
    path=bpy.path.abspath(im.filepath,library=im.library)
    if not im.packed_file:
        unpacked.append(im.name)
        if im.filepath.startswith('//'):relative.append(im.name)
        if not os.path.isfile(path):broken.append(im.name)
    if im.packed_file:images.append({'name':im.name,'packed_mb':round(im.packed_file.size/1e6,2)})
r=s.render;c=s.cycles
info={'file':bpy.data.filepath,'camera':s.camera.name,'frame':[s.frame_start,s.frame_end],'dimensions':[r.resolution_x,r.resolution_y],
 'air':{ob.name:ob.hide_render for ob in s.objects if ob.name in ('LIGHT_moon_air','LIGHT_haze')},'geometry':dict(sorted(groups.items())),'objects':len(s.objects),'tri_est':sum(v['tri_est'] for v in groups.values()),'lights':sum(v['lamps'] for v in groups.values()),'mb':r.use_motion_blur,'settings':[c.samples,c.max_bounces,c.volume_bounces,c.sample_clamp_indirect],
 'packed_image_count':len(images),'broken':broken,'unpacked':unpacked,'relative':relative,'libraries':[i.name for i in bpy.data.libraries if i.users],
 'packed_images':images,'file_mb':round(os.path.getsize(bpy.data.filepath)/1e6,1)}
tag=sys.argv[sys.argv.index('--')+1]
out=root/'bench'/(tag+'.audit.json');out.write_text(json.dumps(info,indent=2),encoding='utf8')
print('SCENE',tag,info['objects'],info['tri_est'],info['lights'],info['settings'],'images',len(images),'unpacked',len(unpacked),'relative',len(relative),'broken',len(broken))
