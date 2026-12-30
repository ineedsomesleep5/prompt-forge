"""quick look with the film camera, no Cycles: q.py cpu --gb 3 -- --python work/CATCH/pv_film.py -- 745,752 out.png [cols] [zoom x0,y0,x1,y1]"""
import sys; sys.path.insert(0,'core'); sys.path.insert(0,'beats'); from common import *; import film, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; F=[int(x) for x in a[0].split(',')]; out=a[1]; S=film.build(F,only={'B7','B8','ARROW'}); s=S.scene
s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; sh.cavity_type='BOTH'; sh.show_shadows=True; sh.background_type='VIEWPORT'; sh.background_color=(.45,.47,.5); s.display.render_aa='5'
for o in s.objects:
    n=o.name; o.color=(.55,.35,.2,1) if o.get('part')=='CLOTH' else (.35,.22,.13,1) if 'glove' in n else (.75,.6,.25,1) if 'tekko' in n or 'crest' in n else (.95,.95,.97,1) if 'snow' in n else (.9,.9,.88,1) if 'sclera' in n else (.4,.2,.08,1) if 'iris' in n else (.02,.02,.02,1) if 'pupil' in n else (.6,.42,.35,1) if 'lids' in n else (.30,.31,.35,1)
    if any(k in n for k in ('breath','flame','powder','smoke','film','tear','bokeh','ember')): o.hide_render=True
s.render.use_motion_blur=False; s.use_nodes=False; s.render.use_compositing=False; s.render.resolution_x=640; s.render.resolution_y=360; s.render.resolution_percentage=100; s.render.image_settings.file_format='PNG'
if len(a)>3: x0,y0,x1,y1=(float(q) for q in a[3].split(',')); s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=x0,x1,1-y1,1-y0; s.render.resolution_percentage=int(100/(x1-x0))
P_=[]
for f in F: s.frame_set(f); s.render.filepath=P('work/CATCH/tmp',f'pvx_{f}.png'); bpy.ops.render.render(write_still=True); P_.append(s.render.filepath)
import subprocess; print(subprocess.run([P('venv/Scripts/python.exe'),P('work/CATCH/sheet.py'),out,a[2] if len(a)>2 else '3','640',*P_],capture_output=True,text=True)); print('PV DONE')
