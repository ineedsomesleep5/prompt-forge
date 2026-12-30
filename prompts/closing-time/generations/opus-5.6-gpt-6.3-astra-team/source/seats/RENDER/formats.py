"""Run with tools/bl.py script using the fixture or a proposed master."""
import bpy,time,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'common'),str(root/'farm')]
import ct
from quality import configure
s=bpy.context.scene;r=s.render
pf=bpy.context.preferences.addons['cycles'].preferences;pf.compute_device_type='OPTIX';pf.refresh_devices()
for d in pf.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';r.threads_mode='FIXED';r.threads=8
s.frame_set(ct.f(13));configure(s,{})
r.image_settings.color_mode='RGB'
out=root/'bench'/'formats';out.mkdir(exist_ok=True)
bpy.ops.render.render()
rr=bpy.data.images['Render Result'];opts=r.image_settings
for it in range(3):
    for fmt,code in [('PNG','8'),('PNG','16'),('OPEN_EXR','DWAA'),('OPEN_EXR','ZIP'),('OPEN_EXR','PIZ'),('OPEN_EXR','NONE')]:
        opts.file_format=fmt;opts.color_mode='RGB'
        opts.color_depth='16' if fmt=='OPEN_EXR' else code
        if fmt=='OPEN_EXR':opts.exr_codec=code
        else:opts.compression=12
        path=out/(code+('.png' if fmt=='PNG' else '.exr'));t=time.perf_counter()
        rr.save_render(str(path),scene=s)
        row=dict(fmt=fmt,code=code,sec=round(time.perf_counter()-t,3),MB=round(path.stat().st_size/1e6,3),run=it)
        print('FORMAT',json.dumps(row),flush=True)
        with (out/'save.jsonl').open('a') as h:h.write(json.dumps(row)+'\n')
