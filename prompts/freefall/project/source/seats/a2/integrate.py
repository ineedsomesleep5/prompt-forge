"""Render the current film with candidate A2 settings. Temporary direct instancing if O2 is still authoring."""
import bpy,os,sys,ctypes,time,json
from pathlib import Path
import numpy as np
if sys.platform=='win32':
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
sys.path[:0]=[str(D),str(ROOT/'seats/o1'),str(ROOT/'common')]
import master,freefall_common as ff,materials,standin
S=bpy.context.scene
A=sys.argv[sys.argv.index('--')+1:]
opt=dict(a.split('=',1) for a in A)
res=tuple(map(int,opt.get('res','960x540').split('x')))
samples=int(opt.get('s','40'))
frames=list(map(int,opt.get('f','1').split(',')))
assert len(frames)<=40
out=D/'proof'/opt.get('o','T')
out.mkdir(parents=True,exist_ok=True)
for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
ff.setup_render(S,samples,res,opt.get('blur','1')=='1')
assert any('5090' in d.name and d.use for d in bpy.context.preferences.addons['cycles'].preferences.devices)
real=(ROOT/'seats/o2/build.py').is_file() and 'static' not in opt
def stand():
    with bpy.data.libraries.load(str(ROOT/'seats/o3/parts.blend')) as (src,dst):
        dst.objects=[k for k in src.objects if k.startswith('O3_')]
    parts={}
    for o in dst.objects:
        for slot in o.material_slots:slot.material=materials.get(slot.material.name.split('.')[0])
        parts[o.name.split('O3_',1)[-1]]=o
    T=np.load(ROOT/'layout/pieces.npz')
    K=json.loads((ROOT/'layout/kinds.json').read_text())
    coll=bpy.data.collections.get('CHANDELIER')
    lv=np.where(T['lamp']>=0,T['lamp_gain'][np.maximum(T['lamp'],0)],0.)
    parent=bpy.data.objects.new('A2_bench_root',None);coll.objects.link(parent)
    for k in K:
        idx=np.flatnonzero(T['kind']==k['id'])
        if not len(idx):continue
        inst=standin.points(k['name'],T['pos'][idx],T['scale'][idx],parts[k['name']],coll,T['quat'][idx])
        inst.parent=parent
        at=inst.data.attributes.new('lamp_level','FLOAT','POINT')
        at.data.foreach_set('value',np.ascontiguousarray(lv[idx],np.float32))
    import lighting
    fr=np.arange(0,449)
    lighting.keys(parent,'location',fr,np.column_stack((np.zeros(len(fr)),np.zeros(len(fr)),ff.fall_z(fr))))
if real:
    assert all(v for k,v in master.assemble(S).items())
    for c in ('O2_PARTS','O2_SHARD_PARTS'):
        objects=bpy.data.collections.get(c)
        if not objects:continue
        for ob in objects.objects:
            for sl in ob.material_slots:
                if sl.material and not sl.material.name.startswith("A2_"):
                    try: sl.material=materials.get(sl.material.name.split('.')[0])
                    except KeyError:sl.material=materials.get("crystal_break")
            if not len(ob.material_slots): ob.data.materials.append(materials.get("crystal_break"))
else:
    for n in master.COLLS:
        c=bpy.data.collections.new(n);S.collection.children.link(c)
    master.o1cam.build(S,bpy.data.collections["CAM"])
    assert master.run_seat('a1','build.py',bpy.data.collections['HOUSE'],S)
    assert master.run_seat('a2','build.py',bpy.data.collections['LIGHTS'],S)
    stand()
if 'realize' in opt:
    choice=opt['realize']
    for name in ['O2_shards','O2_rows']:
        ob=bpy.data.objects.get(name)
        if not ob or choice!='all' and choice not in name:continue
        g=ob.modifiers[0].node_group
        end=next(n for n in g.nodes if n.type=='GROUP_OUTPUT')
        previous=end.inputs[0].links[0].from_socket
        if previous.node.bl_idname=='GeometryNodeRealizeInstances':continue
        r=g.nodes.new('GeometryNodeRealizeInstances')
        g.links.new(previous,r.inputs[0]);g.links.new(r.outputs[0],end.inputs[0])
        print('A2 Realize',ob.name,flush=True)
        if name=='O2_rows':
            for mat in bpy.data.materials:
                if not mat.node_tree:continue
                for n in mat.node_tree.nodes:
                    if n.type=='ATTRIBUTE' and n.attribute_name=='lamp_level':n.attribute_type='GEOMETRY'
if 'fast' in opt:
    S.cycles.use_light_tree=False
    S.cycles.debug_bvh_time_steps=0
S.cycles.adaptive_threshold=float(opt.get('th','.055')); S.cycles.adaptive_min_samples=min(samples,int(opt.get('min','16')))
S.cycles.sample_clamp_indirect=float(opt.get('clamp','8.5'))
S.cycles.sample_clamp_direct=float(opt.get('dir','32'))
S.cycles.max_bounces=int(opt.get('b','10'));S.cycles.diffuse_bounces=1
S.cycles.blur_glossy=.2
S.render.image_settings.color_mode='RGB';S.render.image_settings.exr_codec='DWAA'
S.render.use_sequencer=False;S.render.use_compositing=False
times=[]
for f in frames:
    t=time.perf_counter()
    if hasattr(master.o1cam,'shutter'):S.render.motion_blur_shutter=master.o1cam.shutter(f)
    S.frame_set(f)
    raw=out/f'{f:04}.exr'
    S.render.filepath=str(raw)
    bpy.ops.render.render(write_still=True)
    times.append(time.perf_counter()-t)
    im=master.read(raw)
    master.save(ff.tonemap(im),raw.with_suffix('.png'))
    print('proof',f,round(times[-1],3),'quantiles',np.round(np.percentile(im,[25,50,80,98,99.9]),3),flush=True)
print('mean',np.mean(times),'steady',np.mean(times[1:]) if len(times)>1 else 0)

