"""Several looks in one GPU turn.  bl.py script TABLE out/table.blend views.py -- out=DIR pct=75 samples=64 views=final:1249,side:1249,film:1130 [ev=1.0]"""
import bpy,sys,time,os
a=dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]); sys.path.insert(0,r"{{FOLDER}}/seats/TABLE")
sc=bpy.context.scene; r=sc.render; pf=bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type='OPTIX'; pf.get_devices()
for d in pf.devices: d.use=d.type=='OPTIX'
r.engine='CYCLES'; sc.cycles.device='GPU'; sc.cycles.use_denoising=a.get('dn','1')=='1'; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu=True; r.use_persistent_data=True; r.threads_mode='FIXED'; r.threads=8
sc.cycles.samples=int(a.get('samples',64)); r.resolution_x,r.resolution_y=1920,1080; r.resolution_percentage=int(a.get('pct',75))
ARGS={'view':'film',**a}; p=r"{{FOLDER}}/seats/TABLE/"+a.get('rig','rig.py'); exec(compile(open(p,encoding='utf8').read(),p,'exec'),globals())
out=os.path.abspath(a['out']); os.makedirs(out,exist_ok=True); film=sc.camera if a.get('rig','rig.py')!='rig.py' else bpy.data.objects['CAM_film']
if a.get('mb')=='0': r.use_motion_blur=False
if 'border' in a: r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=[float(q) for q in a['border'].split(',')]
if a.get('comp','0')=='0': r.use_compositing=False
sc.cycles.use_adaptive_sampling=a.get('adapt','0')=='1'; sc.cycles.use_light_tree=a.get('tree','0')=='1'
for q in a['views'].split(','):
    v,f=q.split(':'); t=time.time(); sc.camera=film if v=='film' else view_cam(v);
    for fr in ([int(f)] if '-' not in f else range(int(f.split('-')[0]),int(f.split('-')[1].split('x')[0])+1,int(f.split('x')[1]) if 'x' in f else 1)):
        sc.frame_set(fr); r.filepath=f'{out}/{v}_{fr:04d}.png'; r.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('VIEW',v,fr,round(time.time()-t,2),flush=True); t=time.time()
