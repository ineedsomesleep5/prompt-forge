"""Only run with tools/bl.py script RENDER fixture.blend profile.py -- ..."""
from pathlib import Path
import time,json,sys,os,bpy
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'common'),str(root/'farm')]
from quality import configure
import ct
s=bpy.context.scene;r=s.render
pf=bpy.context.preferences.addons['cycles'].preferences
pf.compute_device_type='OPTIX';pf.refresh_devices()
for d in pf.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in pf.devices)
s.cycles.device='GPU';r.threads_mode='FIXED';r.threads=8
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
out=root/'bench'/'profile';out.mkdir(parents=True,exist_ok=True)
def toggle(group,visible):
    bpy.data.collections['TEST.'+group].hide_render=not visible
m=bpy.data.materials.new('TEST_veil');m.use_nodes=True
nt=m.node_tree;nt.nodes.remove(nt.nodes.get('Principled BSDF'))
tr=nt.nodes.new('ShaderNodeBsdfTransparent')
em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.08,.12,.18,1)
mx=nt.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.025
for a,b in [(tr.outputs[0],mx.inputs[1]),(em.outputs[0],mx.inputs[2]),(mx.outputs[0],nt.nodes['Material Output'].inputs['Surface'])]:nt.links.new(a,b)
m.cycles.emission_sampling='NONE'
for x in (ct.CONC_X[0], (ct.CONC_X[0]+ct.CONC_X[1])/2, ct.ESC_X0):
    o=ct.box('TEST_card',(x,x+.001),(-ct.STORE_Y,ct.STORE_Y),(0,ct.CEIL),ct.coll('TEST.card'),m)
    o.visible_diffuse=o.visible_shadow=o.visible_transmission=False
start=time.monotonic()
for arg in sys.argv[sys.argv.index('--')+1:]:
    tag,seconds,*params=arg.split(',')
    args=dict(p.split('=',1) for p in params)
    f=ct.f(float(seconds))+int(args.get('offset',0))
    c=configure(s,args)
    s.view_settings.exposure=float(args.get('ev',.75))
    toggle('card','card' in args)
    toggle('fog','fog' in args)
    toggle('shaft','shaft' in args)
    toggle('dust','nodust' not in args)
    toggle('glass','noglass' not in args)
    for i,l in enumerate(bpy.data.collections['TEST.lights'].objects):
        l.hide_render=(i%int(args.get('skip',1))!=0)
    for ob in bpy.data.collections['TEST.glass'].objects:
        ob.data.materials[0]=bpy.data.materials['TEST_glass' if 'refract' in args else 'TEST_thin']
    for m in bpy.data.materials:
        if m.name.startswith('TEST_bulb'):m.cycles.emission_sampling='AUTO' if 'mis' in args else 'NONE'
    r.image_settings.color_depth=args.get('bits','8')
    s.camera.data.dof.use_dof='nodof' not in args
    r.filepath=str(out/(tag+'.png'))
    t0=time.monotonic();s.frame_set(f)
    bpy.ops.render.render(write_still=True)
    row={'tag':tag,'f':f,'seconds':round(time.monotonic()-t0,3),'elapsed':round(time.monotonic()-start,3),'args':args,'samples':c.samples,'threshold':round(c.adaptive_threshold,4),'Mb':round(Path(r.filepath).stat().st_size/1e6,2),'seed':c.seed,'first':arg==sys.argv[sys.argv.index('--')+1]}
    print('MEASURE',json.dumps(row),flush=True)
    with (out/'measures.jsonl').open('a') as file:file.write(json.dumps(row)+'\n')
    if time.monotonic()-start>50:break
