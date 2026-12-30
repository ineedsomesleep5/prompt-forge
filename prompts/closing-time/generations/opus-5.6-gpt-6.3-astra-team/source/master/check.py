"""Independent scene and camera audit on the saved file.
python tools/bl.py build CAMERA master/master.blend master/check.py -- --clearance
The frozen clearance pass evaluates all camera samples against actual dependency graph
instances at the reference frame. --dynamic also resamples animated transforms nearby.
"""
import bpy,sys,os,time,json,math,argparse
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'common'))
import ct
sys.path.insert(0,str(here))
from validate_images import inventory
p=argparse.ArgumentParser();p.add_argument('--clearance',action='store_true');p.add_argument('--dynamic',action='store_true')
p.add_argument('--out',default=str(here/'audit'));p.add_argument('--strict',action='store_true')
p.add_argument('--sample',type=int,default=1)
p.add_argument('--camera',type=Path,help='Frozen camera.json snapshot for a prior version')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
s=bpy.context.scene
cam=s.camera; assert cam and cam.type=='CAMERA'
path=Path(bpy.data.filepath);out=Path(args.out).resolve();assert here.parent in out.parents
out.mkdir(parents=True,exist_ok=True)
def log(*x):print('CHECK',*x,flush=True)
def curves(ob):
    a=ob.animation_data
    if a and a.action:
        for layer in a.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    if a.action_slot and bag.slot_handle!=a.action_slot.handle:continue
                    yield from bag.fcurves
def keys(ob):
    return {(fc.data_path,fc.array_index):fc for fc in curves(ob)}
if args.camera:
    assert here.parent in args.camera.resolve().parents
    reference=json.loads(args.camera.read_text(encoding='utf-8-sig'))
else:reference=ct.load('camera.json')
rows=reference['frames']
K={**keys(cam),**keys(cam.data)}
fields=[('pos','location',3),('quat','rotation_quaternion',4),('lens','lens',1),('focus','dof.focus_distance',1),('fstop','dof.aperture_fstop',1)]
audit=dict(file=path.name,build=s.get('ct_build'),section=s.get('ct_section'),camera=cam.name,objects=len(s.objects),
           first=s.frame_start,last=s.frame_end,engine=s.render.engine,errors=[],missing=s.get('ct_missing',''),
           tags=sum('ct_ev' in o for o in s.objects),lamps=sum(o.type=='LIGHT' for o in s.objects))
def check(b,why):
    if not b:audit['errors'].append(why)
check((s.render.resolution_x,s.render.resolution_y)==ct.RES and s.render.resolution_percentage==100,'resolution')
check(s.render.fps==ct.FPS and abs(s.render.fps_base-1)<1e-6,'fps')
check(s.render.use_motion_blur and abs(s.render.motion_blur_shutter-.5)<1e-6,'180-degree shutter')
check(s.render.engine=='CYCLES' and s.world is not None,'world/engine')
check(cam.data.dof.use_dof and abs(cam.data.sensor_width-36)<1e-6,'filmback')
check(not any(im.users and not im.packed_file and im.source in ('FILE','MOVIE','SEQUENCE','TILED') and im.filepath for im in bpy.data.images),'external image')
check(not any(block.library for block in bpy.data.user_map().keys()),'external blend')
check(not any(o.type=='VOLUME' and o.data.filepath for o in s.objects),'external VDB')
if args.strict:check(not audit['missing'] and not any(o.name.startswith('GREY_') for o in s.objects),'provisional')
raster,broken=inventory()
audit['checked_images']=len(raster)
audit['texture_mib_4channels_8bit']=round(sum(v['w']*v['h']*4 for v in raster.values())/1048576,2)
audit['images']={key:[r['w'],r['h']] for key,r in raster.items()}
check(s.get('ct_camera')==reference['version'],'camera version')
if audit['section']:
    rec=json.loads(path.with_suffix('.json').read_text(encoding='utf8'))
    check(rec['section']==audit['section'] and rec['objects']==len(s.objects),'section object count or label')
    check(rec['first']==s.frame_start and rec['last']==s.frame_end,'section range')
    for row in rec.get('limited_images',{}).values():
        if row['image'] in raster:check(audit['images'][row['image']]==row['size'],'packed image size '+row['image'])
check(not broken,'Packed image failures '+str(broken))
data={}
for name,key,n in fields:
    actual=np.array([[K[(key,i)].evaluate(r['f']) for i in range(n)] for r in rows]); expected=np.array([r[name] for r in rows]).reshape(actual.shape)
    err=float(abs(actual-expected).max());audit[name+'_max_error']=err;data[name]=actual
    check(err<6e-6,key+' keys')
ev=keys(s).get(('view_settings.exposure',0))
if ev:
    err=max(abs(ev.evaluate(r['f'])-r['exposure']) for r in rows)
    audit['exposure_difference_vs_json']=err
else:check(False,'missing exposure')
log('metadata/keys',json.dumps({k:v for k,v in audit.items() if k!='images'}))
if args.clearance or args.dynamic:
    # Local spatial index over every position, sorted X broad phase. Exact nearest-surface
    # test on uniform-scale instances. Minimum singular value gives a conservative lower
    # bound on nonuniform scale, so possible incursions are kept for review.
    pos=data['pos']; cap=.51; n=len(pos)
    D=np.full(n,cap);nearest=['']*n;conservative=[False]*n
    idx=np.argsort(pos[:,0]);X=pos[idx,0]; dyn={};status=dict(instances=0,bvh=0,queries=0,unknown=[],moving=[],dynamic_frames=0,non_solid=[])
    def candidates(lo,hi):
        b,e=np.searchsorted(X,(lo[0]-cap,hi[0]+cap))
        rr=idx[b:e]
        if not len(rr):return rr
        a=pos[rr]
        test=np.maximum(np.maximum(lo-a,a-hi),0)
        return rr[np.sum(test**2,axis=1)<D[rr]**2]
    def moving(ob):
        if ob.constraints:return True
        if ob.animation_data:
            if ob.animation_data.drivers:return True
            if any(fc.data_path.startswith(('rotation','location','scale','delta_','modifiers')) for fc in curves(ob)):return True
        if hasattr(ob.data,'shape_keys') and ob.data.shape_keys and ob.data.shape_keys.animation_data:return True
        return moving(ob.parent) if ob.parent else False
    def query(ob,M,rr,dg):
        if not len(rr):return
        if ob.type=='MESH' and not ob.data.polygons:return
        scale=np.linalg.svd(np.array(M.to_3x3()),compute_uv=False)
        if scale[-1]<1e-7:return
        inv=M.inverted_safe()
        try:tree=BVHTree.FromObject(ob,dg,deform=True,cage=False)
        except Exception as e:status['unknown'].append([ob.name,str(e)]);return
        status['bvh']+=1
        for j in rr:
            status['queries']+=1
            loc,nor,face,d=tree.find_nearest(inv@Vector(pos[j]),float(D[j]/scale[-1]))
            if loc is not None and d*scale[-1]<D[j]:
                D[j]=d*scale[-1];nearest[j]=ob.name;conservative[j]=bool(scale[0]-scale[-1]>1e-5)
    s.frame_set(args.sample)
    dg=bpy.context.evaluated_depsgraph_get()
    # Capture only static geometry in this pass. Unknown/animated surfaces remain in the report.
    for inst in dg.object_instances:
        ob=inst.object
        if ob.type not in {'MESH','CURVE','SURFACE','FONT'} or ob.hide_render or ob.name.startswith('LIGHT_haze'):continue
        if ob.name.startswith(('DECAY_motes_','TABLE_steam')):
            status['non_solid'].append(ob.name);continue
        M=inst.matrix_world.copy();status['instances']+=1
        bb=np.array([M@Vector(v) for v in ob.bound_box]);lo=bb.min(0);hi=bb.max(0)
        if not np.all(np.isfinite(bb)):
            status['unknown'].append([ob.name,'nonfinite bounding box at '+str(args.sample)])
            continue
        rr=candidates(lo,hi)
        if moving(ob.original) and not inst.is_instance:
            # Re-evaluate these from the current scene when requested. The entire escalator
            # sweep is included even for a step under the lower deck at the reference frame.
            if ob.name.startswith(('ESC_','MACHINES_ESC','MACHINES_esc','MACH_esc')): lo=np.minimum(lo,[ct.ESC_X0-2,-2,0]);hi=np.maximum(hi,[ct.ESC_X1+2,2,ct.Z1+1])
            extra=candidates(lo-.8,hi+.8)
            if len(extra):dyn[ob.name]=extra
            if args.dynamic:continue
        query(ob,M,rr,dg)
    status['moving']=list(dyn)
    if args.dynamic:
        schedule={}
        for name,rr in dyn.items():
            for j in rr:schedule.setdefault(int(j),[]).append(name)
        originals={o.name:o for o in s.objects}
        log('active clearance samples',len(schedule),'moving objects',len(dyn))
        for nframe,(j,names) in enumerate(sorted(schedule.items())):
            if nframe%60==0:log('dynamic progress',nframe,len(schedule),'at',j+1,'queries',status['queries'])
            s.frame_set(j+1);dg=bpy.context.evaluated_depsgraph_get();status['dynamic_frames']+=1
            for name in names:
                ob=originals[name].evaluated_get(dg)
                if ob.hide_render:continue
                M=ob.matrix_world;bb=np.array([M@Vector(v) for v in ob.bound_box]);lo=bb.min(0);hi=bb.max(0)
                if not np.all(np.isfinite(bb)):
                    status['unknown'].append([ob.name,'nonfinite bounding box at '+str(j+1)])
                    continue
                if np.max(np.maximum(lo-pos[j],pos[j]-hi))>D[j]:continue
                query(ob,M,[j],dg)
    j=int(D.argmin());bad=[int(i+1) for i in np.flatnonzero(D<.15)]
    status.update(minimum=float(D[j]),closest_frame=j+1,object=nearest[j],conservative=conservative[j],bad=bad,cap=cap,
                  reference_frame=args.sample,mode='static and nearby animated objects' if args.dynamic else 'reference-frame geometry')
    audit['clearance']=status
    with (out/(path.stem+'_distances.csv')).open('w',encoding='utf8') as h:
        h.write('frame,nearest_metres_capped_at_0.51,object,scale_bound\n')
        for j,d in enumerate(D):h.write(f'{j+1},{d:.6f},"{nearest[j]}",{int(conservative[j])}\n')
    log('clearance',status['minimum'],status['closest_frame'],status['object'],'bad frames',len(bad),'moving',len(dyn),'unknown',len(status['unknown']))
    if bad:check(False,'clearance')
    if status['unknown']:check(False,'unevaluated geometry')
(out/(path.stem+'.json')).write_text(json.dumps(audit,indent=1),encoding='utf8')
if audit['errors']:raise AssertionError(audit['errors'])
log('OK')
