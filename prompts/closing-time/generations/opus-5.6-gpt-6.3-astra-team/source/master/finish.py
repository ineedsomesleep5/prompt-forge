"""Last, localized section fixes. Never update the source file. Run with bl.py only:
  build CAMERA master/v2d/sec_E.blend master/finish.py
  build CAMERA master/v2d/master.blend master/finish.py
"""
import os,time,sys,json,hashlib,re,shutil
from pathlib import Path
import bpy,numpy as np
here=Path(__file__).resolve().parent;root=here.parent
sys.path[:0]=[str(here),str(root/'common')]
s=bpy.context.scene
k=s.get('ct_section','master')
src=Path(bpy.data.filepath);out=here/'v2e';out.mkdir(exist_ok=True)
dest=out/src.name
assert k in ('E','G','H','D','master')
assert not dest.exists() and src.parent.name==('v2b' if k=='D' else 'v2d')
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p,x):
    temp=p.with_suffix('.writing.json')
    temp.write_text(json.dumps(x,indent=2)+'\n',encoding='utf8');os.replace(temp,p)
def log(*a):print('PATCH',*a,flush=True)
def sig(p):return dict(path=str(p.relative_to(root)),mtime=p.stat().st_mtime_ns,bytes=p.stat().st_size,sha256=digest(p))
meta=read(src.with_suffix('.json')) if k!='master' else read(src.parent/'build.json')['master']
assert digest(src)==meta['sha256']
check={'source':meta['path'],'source_sha256':meta['sha256'],'sources':{},'edits':[]}
audit=out/'audit';audit.mkdir(exist_ok=True)
inputs=out/'inputs';inputs.mkdir(exist_ok=True)
stamp=out/'timestamp.txt'
if not stamp.exists():stamp.write_text(time.strftime('%Y-%m-%d %H:%M:%S'))
s['ct_build']=stamp.read_text()
def remember(p,sha=''):
    rec=sig(p);assert rec['sha256'].startswith(sha),str(p)+' differs'
    check['sources'][rec['path']]=rec
    if p.suffix=='.py':(inputs/p.name).write_bytes(p.read_bytes())
def swap(path,sha,names,add=None):
    path=root/path;remember(path,sha)
    with bpy.data.libraries.load(str(path),link=False) as (source,dest):
        assert all(x in source.objects for x in names),names
        dest.objects=list(names)
    for n,o in zip(names,dest.objects):
        if add and n in add:
            bpy.data.collections[add[n]].objects.link(o)
            assert n==o.name
            check['edits'].append(n);continue
        old=s.objects[n]
        assert old.type==o.type
        assert np.max(abs(np.array(old.matrix_basis)-np.array(o.matrix_basis)))<1e-5,n
        log(n,len(old.data.polygons),'->',len(o.data.polygons))
        old.data=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        check['edits'].append(n)
def scan():
    # Hash evaluated base mesh coordinates, connectivity, assignments, animation curves,
    # transform and data identity. Section-specific subpixel texture caps listed separately.
    rows={};shared={}
    def curves(h,o):
        if not o or not o.animation_data or not o.animation_data.action:return
        a=o.animation_data
        for l in a.action.layers:
            for st in l.strips:
                for bag in st.channelbags:
                    if a.action_slot and a.action_slot.handle!=bag.slot_handle:continue
                    for f in bag.fcurves:
                        h.update(str((f.data_path,f.array_index)).encode())
                        for prop in ('co','handle_left','handle_right'):
                            v=np.empty(len(f.keyframe_points)*2,np.float32)
                            f.keyframe_points.foreach_get(prop,v);h.update(v)
    for o in s.objects:
        h=hashlib.sha256()
        h.update(str((o.name,o.type,o.data and o.data.name,tuple(o.location),tuple(o.rotation_euler),tuple(o.scale),o.hide_render)).encode())
        if o.type=='MESH':
            m=o.data
            if m not in shared:
                g=hashlib.sha256()
                for col,key,dim,dt in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'material_index',1,np.int32)]:
                    a=np.empty(len(col)*dim,dt);col.foreach_get(key,a);g.update(a)
                shared[m]=g.digest()
            h.update(shared[m]);h.update(str([m.name for m in o.material_slots]).encode())
        if o.type=='LIGHT':h.update(str(o.data.energy).encode())
        curves(h,o);curves(h,o.data)
        rows[o.name]=h.hexdigest()
    return rows
ref=here/'v2d'
doc=read(ref/'build.json')
if not (out/'build.json').exists():
    for n in ('events.json','camera.json','camera17.json','lamps.json','sections.json','look.json'):
        shutil.copy2(ref/n,out/n)
    for f in (ref/'inputs').glob('*.py'):shutil.copy2(f,inputs/f.name)
    info=dict(doc,built=s['ct_build'],reference_bake='master/v2d',partial=True)
    dump(out/'build.json',info)
before=scan()
allowed={'DECAY_palms_ESC','DECAY_F_only_ESC','DECAY_props_ESC'} if k in ('E','master') else set()
added={'DECAY_palms_ESC_oldfronds':'DECAY.ESC','DECAY_strips_old':'DECAY.ESC'} if k in ('E','master') else {}
if k in ('G','H','master'):allowed.add('DECAY_finds_FOOD')
if k=='D':
    assert '--restore-escalator' in sys.argv
    missing=root/'board/lock/DE_seam_missing_in_D.json';remember(missing,'9c3f78ac073e')
    names=read(missing)
    assert len(set(names))==847 and all(n.startswith('MACHINES_ESC_') and n in meta['removed'] and not s.objects.get(n) for n in names)
    added={n:'ESC.ESC' for n in names}
    # Use the exact same part meshes and animation curves as E. Reuse local
    # IDs for identical parent objects, materials and node groups in D.
    prior={c:{x.name:x for x in getattr(bpy.data,c)} for c in ('objects','materials','node_groups','images')}
    swap('master/v2d/sec_E.blend','b5b3bd008244',names,added)
    for group,old in prior.items():
        for x in list(getattr(bpy.data,group)):
            if x.name in old or (group=='objects' and x.name in added):continue
            name=re.sub(r'\.\d{3}$','',x.name)
            if old.get(name) and x.name!=name:
                x.user_remap(old[name])
    for n in names:
        meta['removed'].remove(n)
        assert s.objects[n].parent is None or s.objects.get(s.objects[n].parent.name),n
else:
    swap('seats/DECAY/out/decay.blend','26206f5a3e57',sorted(allowed)+list(added),added)
    if k in ('E','master'):
        for n in [*added,'DECAY_F_only_ESC']:
            ob=s.objects[n]
            curve=ob.animation_data.action.fcurve_ensure_for_datablock(ob,'hide_render')
            vals=[float(curve.evaluate(f)) for f in (629,630)]
            check.setdefault('crossing',{})[n]=vals
            assert vals==([0.,1.] if n in added else [1.,0.]),(n,vals)
if k=='G' and '--tile-overlap' in sys.argv:
    wall={'SHELL_wall_tiles':'SHELL.CONC'}
    swap('master/v2d/sec_F.blend','21b87dffa42b',list(wall),wall)
    added.update(wall);meta['removed'].remove('SHELL_wall_tiles')
bpy.data.orphans_purge(do_recursive=True)
after=scan()
check.update(removed=sorted(before.keys()-after.keys()),added=sorted(after.keys()-before.keys()),
             changed=sorted(n for n in before.keys()&after.keys() if before[n]!=after[n]),
             count_before=len(before),count_after=len(after))
log('object audit',check['changed'][:8],'added',len(check['added']),'removed',len(check['removed']))
dump(audit/(src.stem+'_objects.json'),dict(before=before,after=after))
dump(audit/(src.stem+'_diff.json'),check)
assert not check['removed'] and set(check['added'])==set(added) and set(check['changed'])==allowed
assert not any(o.library for o in bpy.data.user_map().keys())
from validate_images import inventory
raster,broken=inventory();assert not broken,broken
tmp=dest.with_suffix('.writing.blend')
(inputs/'finish.py').write_bytes(Path(__file__).read_bytes())
if k!='master':
    bpy.data.libraries.write(str(tmp),{s},path_remap='RELATIVE_ALL',fake_user=False,compress=False)
    os.replace(tmp,dest)
    meta.update(sig(dest));meta.update(built=s['ct_build'],objects=len(s.objects),final_edits=check)
    dump(dest.with_suffix('.json'),meta)
    log('saved',dest,meta['sha256'][:12],meta['objects'])
else:
    s.frame_set(1);bpy.context.preferences.filepaths.save_version=0
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),copy=True,compress=False,relative_remap=True)
    os.replace(tmp,dest)
    info=read(out/'build.json');info.pop('partial',None)
    info.update(master=sig(dest),final_edits=check,images=raster,objects=len(s.objects),
        triangles_mesh_only=sum(max(0,len(me.loops)-2*len(me.polygons)) for me in bpy.data.meshes if me.users),
        subcollections={col.name:len(col.all_objects) for col in s.collection.children_recursive})
    (out/'reports').mkdir(exist_ok=True)
    (out/'reports'/('lamps_'+info['master']['sha256'][:12]+'.json')).write_bytes((out/'lamps.json').read_bytes())
    dump(out/'build.json',info)
    log('master saved',info['master']['sha256'][:12],len(s.objects))
