"""Quick, independent A1 inspection. Never loaded by the film's master script."""
from pathlib import Path
import sys, os, time
import bpy
from mathutils import Vector
import math
import runpy
import numpy as np
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parents[1]/'common'))
import freefall_common as ff
ff.low_priority()
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
source=os.getenv('A1_SOURCE','build.py')
scene=bpy.context.scene
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob,do_unlink=True)
collection=bpy.data.collections.new('HOUSE')
scene.collection.children.link(collection)
a=runpy.run_path(str(base / source))
a['build'](scene,collection)
bpy.context.view_layer.update()
meshes=set(o.data for o in collection.objects if o.type=='MESH')
print('A1 | %d unique meshes, %s verts, %s faces, %s instanced faces'%
      (len(meshes),sum(len(m.vertices) for m in meshes),sum(len(m.polygons) for m in meshes),sum(len(o.data.polygons) for o in collection.objects if o.type=='MESH')),flush=True)
obj=bpy.data.objects['A1_Impact']
print('Impact bounds',obj.bound_box[0][:],obj.bound_box[-2][:])
nverts=len(obj.data.vertices)
verts=np.empty(nverts*3,dtype=np.float32)
obj.data.vertices.foreach_get('co',verts)
assert np.min(np.linalg.norm(verts.reshape(-1,3),axis=1))<.0001
if 'check' in opts:
    for m in meshes:
        if m.validate(verbose=False):
            print('!! fixed invalid mesh',m.name)
    print('shades',bpy.data.materials['A1_Silk'].cycles.emission_sampling)
    assert len([o for o in collection.objects if o.type=='LIGHT'])==6
    assert all(o.name.startswith('A1_') for o in collection.objects)
    # Probe physically important interfaces separately from render tests.
    dg=bpy.context.evaluated_depsgraph_get()
    def cast(p,d):
        hit,q,n,idx,ob,_=scene.ray_cast(dg,Vector(p),Vector(d),distance=65.)
        assert hit,(p,d)
        return ob.name,q,n
    for x,y in [(0.,0.),(.063,.125),(-.275,-.28),(.585,-7.365),(.60,-7.6),(-.126,-1.34)]:
        name,q,n=cast((x,y,.03),(0,0,-1))
        if abs(x)<.30 and abs(y)<.30:assert name=='A1_Impact',name
        assert abs(q.z)<.0013 and n.z>.97,(name,q,n)
        print('deck sample',name,round(q.z*1000.,4),'mm',flush=True)
    for x in (-8.4,-3.36,-.56,0.,2.94,7.7):
        edge=5.-.023*x*x
        _,q,n=cast((x,edge-.013,.07),(0,0,-1))
        assert abs(q.z)<.004
        _,q,n=cast((x,edge+.124,.07),(0,0,-1))
        assert q.z<-.13,(x,q)
    _,q,n=cast((0,0,16),(0,0,1))
    print('vault crown z',q.z)
    assert 20.99<q.z<21.17
    _,q,n=cast((0.,-8.6,5.),(0,-1,0))
    print('curtain y',q.y)
    assert -10.28<q.y<-9.72
    for level in range(5):
        name,q,n=cast((.53,6,1.26+3*level),(0,1,0))
        assert 16.56<q.y<18.24 or level==2 and q.y<21.5,(level,name,q)
    if 'lamp_levels' in a:
        sconces=[o for o in collection.objects if 'A1_lamp_id' in o]
        washes=[o for o in collection.objects if o.name.startswith('A1_Loge wash')]
        ghost=bpy.data.objects['A1_Ghost practical']
        print('dimmer check',len(sconces),len(washes))
        for f in (1,560,447,497.75,452,492.25,608,513,527.25,715,430):
            scene.frame_set(int(f),subframe=f%1)
            expected=a['lamp_levels'](f)
            fact=np.zeros_like(expected)
            for o in sconces:
                fact[o['A1_lamp_id']]=o.color[0]
            assert np.max(np.abs(fact-expected))<.0001, (f,np.max(np.abs(fact-expected)))
            assert max(abs(o.data.energy/35.-a['house_level'](f)) for o in washes)<.0001
            assert ghost.data.energy==8.
            assert (ghost.location-Vector((2.85,-3.2,1.496))).length<.0001
            assert bpy.data.materials['A1_Ghost rim'].cycles.emission_sampling=='NONE'
            for k in ['A1_Leaf','A1_Burnish','A1_Apricot','A1_Wine','A1_Ciel']:
                m=bpy.data.materials[k]
                v=m.node_tree.nodes['A1_HouseLevel'].outputs[0].default_value
                assert abs(v-a['house_level'](f))<.0001,(k,f,v,a['house_level'](f))
            print('f',f,'on',int((fact>.01).sum()),'fill',round(v,4))
    print('Build validated',flush=True)
else:
    W=int(os.getenv('A1_W','896'))
    ff.setup_render(scene,int(os.getenv('A1_SPP','14')),(W,int(W*9/16)),False)
    assert any(d.type=='OPTIX' and d.use and '5090' in d.name for d in bpy.context.preferences.addons["cycles"].preferences.devices)
    scene.cycles.max_bounces=6
    scene.cycles.diffuse_bounces=1
    scene.cycles.glossy_bounces=3
    world=scene.world
    world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.012,.01,.009,1)
    bg.inputs[1].default_value=1.
    camdata=bpy.data.cameras.new('A1_Inspection')
    cam=a['place']('Inspection',camdata)
    camdata.clip_start=.003
    camdata.clip_end=80.
    scene.camera=cam
    cold=a['light']('TEST follow',(-4.2,15.4,14.66),3000,(.79,.866,1.),.16,(0,0,.64),cone=.47)
    warm=a['light']('TEST source',(0,0,14.),1600,(1.,.49,.187),1.73)
    views={
      'hero':((-2,-8.5,1.3),(0,0,1.86),26,0),
      'lit':((-2,-8.5,1.3),(0,0,1.86),26,14),
      'reveal':((.19,-.4,.22),(0,0,20.9),18,12),
      'crystal':((.22,-.3,12.6),(0,14,6.8),16,14),
      'fall':((-.3,-.3,8.1),(10,7,5),22,9),
      'curtain':((0,.44,9.7),(0,-9.28,9.),18,14),
      'probe':((.637,-7.62,.045),(.62,-7.31,0.),46,3),
      'floor':((.8,-3.02,.156),(0,0,.266),28,2.7),
      'pit':((.5,-.66,14.),(.1,4.44,-.15),21,14),
      'detail':((-3.3,10.,3.3),(.7,16.87,6.3),39,14),
      'side':((-3.,7.,7.6),(-12.,7.,7.1),48,14),
      'ghost':((1.58,-5.02,.87),(2.85,-3.2,.85),25,0),
      'dentpre':((.085,-.433,.402),(0,0,0),48,3.5),
      'dentpost':((.085,-.433,.402),(0,0,0),48,3.5),
      'dentlow':((0,-.425,.121),(0,0,0),39,3.5),
      'td':((.585,-7.605,.045),(.585,-7.365,.01),52,0),
      'dl':((.51,-7.76,.122),(.59,-7.32,.0),41,0),
      'props':((-4.52,-5.17,1.33),(-6.52,-2.86,.59),39,7),
      'ropes':((-6.88,-4.13,.42),(-7.31,-3.019,.063),46,4),
      'stalls':((-3.5,4.14,2.09),(-.4,11,.04),38,6),
      'desk':((.3,8.23,3.1),(0.,5.61,-1.95),26,7),
      'ending':((.6,-7.60,.045),(.585,-7.365,.015),52,0),
      'plate':((.71,-7.78,.26),(.564,-7.334,.0),60,1.5),
      'stage':((.1,3.94,6.8),(.6,-4.,1.2),25,9),
      'end':((.62,-7.62,.04),(.6,-7.05,.05),50,0)}
    import json
    from mathutils import Matrix
    cam_keys=json.loads((base.parents[1]/'layout'/'camera.json').read_text())['frames']
    rig=os.getenv('A1_RIG')
    if rig:
        warm.hide_render=True
        cold.hide_render=True
        lights=bpy.data.collections.new('LIGHTS')
        scene.collection.children.link(lights)
        runpy.run_path(str(base.parent/'a2'/'build.py'))['build'](scene,lights)
    if os.getenv('A1_FULL'):
        scene.cycles.max_bounces=10
        scene.cycles.glossy_bounces=6
        pieces=bpy.data.collections.new('CHANDELIER')
        scene.collection.children.link(pieces)
        for seat in ('o3','o2'):
            sys.path.insert(0,str(base.parent / seat))
            runpy.run_path(str(base.parent / seat / 'build.py'),run_name='freefall_'+seat+'_build')['build'](scene,pieces)
    group=os.getenv('A1_RUN','v0')
    out=base / 'tests' / group
    out.mkdir(parents=True,exist_ok=True)
    for name in opts or ['hero']:
        start=time.monotonic()
        co,to,mm,h=views.get(name,views['hero'])
        warm.data.energy=1600 if h else 0.
        warm.location.z=h
        cam.location=co
        cam.rotation_euler=(Vector(to)-Vector(co)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=mm
        if name in ('dentpre','dentpost','dentlow','td','dl'):
            scene.frame_set(dict(dentpre=447,dentpost=450,dentlow=453,td=715,dl=715)[name])
        camdata.dof.use_dof=False
        if name.isnumeric():
            frame=int(name)
            scene.frame_set(frame)
            rec=cam_keys[frame-1]
            cam.matrix_world=Matrix(rec['matrix'])
            camdata.lens=rec['lens']
            camdata.dof.focus_distance=rec['focus']
            camdata.dof.aperture_fstop=rec['fstop']
            camdata.dof.use_dof=not bool(os.getenv('A1_SHARP'))
            camdata.dof.aperture_blades=11
            if not rig:
                warm.location.z=float(ff.fall_z(frame))+2.5
                warm.data.energy=270. if frame<500 else 0.
        if os.getenv('A1_RAYS'):
            bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            for j in range(11):
                row=[]
                for k in (1,3,5,7,9):
                    d=cam.matrix_world.to_3x3() @ Vector(((k/10-.5)*36,(.5-j/10)*20.25,-camdata.lens))
                    hit,p,n,idx,ob,t=scene.ray_cast(dg,cam.matrix_world.translation,d.normalized(),distance=60.)
                    row.append(f'{p.x:.1f} {p.y:.1f} {p.z:.1f} {ob.name[3:8] if hit else "None"}')
                print('ray',j,'|'.join(row))
            continue
        scene.render.filepath=str(out / (name+'.exr'))
        bpy.ops.render.render(write_still=True)
        ff.save_look_png(scene.render.filepath,out / (name+'.png'))
        print('A1 |',name,'time',round(time.monotonic()-start,3),flush=True)

