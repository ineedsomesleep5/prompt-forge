"""Check the settled hero on its real face and make a plate of the real wreck."""
from pathlib import Path
import ctypes,time,os,sys
if sys.platform=='win32':ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import bpy,numpy as np
from mathutils import Vector
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
sys.path[:0]=[str(D),str(D.parent/'o1'),str(D.parent/'o2'),str(ROOT/'common')]
import master,freefall_common as fc,hero,materials,presets,lighting
S=bpy.context.scene
opt=dict(s.split('=',1) for s in sys.argv[sys.argv.index('--')+1:])
out=D/'proof'/opt['o']
out.mkdir(parents=True,exist_ok=True)
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
fc.setup_render(S,32,(960,540),motion_blur=False)
if 'wreck' in opt:
    status=master.assemble(S)
    assert status['a2'] and status['o2'] and status['a1']
    import motion
    cutoff=motion._open()['burst'][0][-1]
    print('A2 motion cache end',cutoff)
    assert cutoff>4.5,'O2 is still developing late motion'
    if hasattr(master.MODS['o2'],'CULL'):master.MODS['o2'].CULL=False
    S.frame_set(710)
else:
    for name in master.COLLS:
        coll=bpy.data.collections.new(name);S.collection.children.link(coll)
    master.o1cam.build(S,bpy.data.collections['CAM'])
    for name,coll in [('a1','HOUSE'),('a2','LIGHTS')]:
        assert master.run_seat(name,'build.py',bpy.data.collections[coll],S)
    c=bpy.data.collections['CHANDELIER']
    p,q=hero.after(5.93)
    print('A2 hero pose',p,q)
    with bpy.data.libraries.load(str(ROOT/'seats/o3/parts.blend')) as (src,dst):
        dst.objects=['O3_hero_drop','O3_ball20']
    ob,bead=dst.objects
    ob.location=p;ob.rotation_mode='QUATERNION';ob.rotation_quaternion=q;c.objects.link(ob)
    bead.location=hero.bead(np.array([.2,-1.,.3]),1.72,np.array([1.,0,0,0]))[1];c.objects.link(bead)
    master.dress()
    S.frame_set(715)
    print('View',np.array(S.camera.location),S.camera.data.lens,S.camera.data.dof.focus_distance)
presets.apply(S,715,{'samples':int(opt.get('s',48)),'adaptive_min_samples':24})
S.render.resolution_x=960;S.render.resolution_y=540
def shot(i):
    raw=out/(i+'.exr')
    S.render.filepath=str(raw);bpy.ops.render.render(write_still=True)
    fc.save_look_png(raw,raw.with_suffix('.png'))
if 'wreck' in opt:
    primary=S.camera
    S.frame_set(715)
    shot('clearance')
    S.frame_set(710)
    # Render from just inside the teardrop, looking out toward the ghost lamp.
    cam=bpy.data.cameras.new('A2 Lenslet')
    camera=bpy.data.objects.new('A2 Lenslet',cam)
    S.collection.objects.link(camera);S.camera=camera
    cam.sensor_width=36;cam.clip_start=.081;cam.clip_end=150
    S.render.resolution_x=864;S.render.resolution_y=540
    for i,(pos,target,lens) in enumerate([
        ((.585,-7.32,.30),(1.49,.95,1.69),17.8),
        ((.585,-7.365,.72),(1.60,1.,2.31),15.4),
        ((.585,-7.32,.91),(1.56,1.4,2.64),19.2)]):
        camera.location=pos;camera.rotation_euler=lighting.aim(pos,target).to_euler();cam.lens=lens
        shot('wreck%d'%i)
    if hasattr(master.MODS['o2'],'CULL'):master.MODS['o2'].CULL=True
    S.camera=primary;S.frame_set(715)
    S.render.resolution_x=960;S.render.resolution_y=540
    plate=next(n for n in materials.get('crystal_hero').node_tree.nodes if n.type=='TEX_IMAGE' and Path(n.image.filepath).name=='wreck.exr')
    for i in range(3):
        im=bpy.data.images.load(str(out/('wreck%d.exr'%i)),check_existing=False)
        im.colorspace_settings.name='Linear Rec.709'
        plate.image=im
        shot('through%d'%i)
else:
    shot('original')
    ca=S.camera.data
    ca.animation_data_clear()
    ca.dof.focus_distance=max(.04,ca.dof.focus_distance-.0105)
    shot('near')
    ca.dof.aperture_fstop=8.1
    shot('near8')


if 'extra' in opt:
    S.render.use_motion_blur=True
    tests=master.frame_list(opt['extra'])
    if opt['o']=='W2':tests=[385,570,400,496]+[x for x in tests if x!=570]
    assert len(tests)<=33
    for fr in tests:
        presets.apply(S,fr,{'samples':int(opt.get('q',32)),'adaptive_min_samples':18})
        if hasattr(master.o1cam,'shutter'):S.render.motion_blur_shutter=master.o1cam.shutter(fr)
        S.frame_set(fr)
        shot('%04d'%fr)

