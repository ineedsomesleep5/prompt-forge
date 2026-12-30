"""the embers of B8 alone on dark grey, Cycles CPU, small: q.py cpu --gb 3 -- --python work/CATCH/pv_emb.py -- frames out.png cols"""
import sys; sys.path.insert(0,'core'); sys.path.insert(0,'beats'); from common import *; import film, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; F=[int(x) for x in a[0].split(',')]; out=a[1]; S=film.build(F,only={'B8'}); s=S.scene
for o in s.objects:
    if o.type!='CAMERA' and 'bokeh' not in o.name: o.hide_render=True; o.animation_data_clear() if o.animation_data else None
w=bpy.data.worlds.new('PV'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.018,.020,.024,1)
s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=48; s.cycles.use_denoising=False; s.render.use_compositing=False; s.render.resolution_x=640; s.render.resolution_y=360; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'
P_=[]
for f in F:
    s.frame_set(f); s.render.filepath=P('work/CATCH/tmp',f'pve_{f}.png'); bpy.ops.render.render(write_still=True); P_.append(s.render.filepath); print('EMB',f,[(o.name,o.hide_render,[round(x,4) for x in o.scale]) for o in s.objects if 'bokeh' in o.name],flush=True)
import subprocess; print(subprocess.run([P('venv/Scripts/python.exe'),P('work/CATCH/sheet.py'),out,a[2] if len(a)>2 else '4','480',*P_],capture_output=True,text=True)); print('PV DONE')
