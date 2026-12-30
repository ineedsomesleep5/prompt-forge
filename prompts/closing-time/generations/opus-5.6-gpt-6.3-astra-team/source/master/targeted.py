"""CLOSING TIME. Apply only the director's localized revisions to approved baked scenes.
Run via tools/bl.py build CAMERA master/v2c/sec_H.blend master/targeted.py
"""
import os,time,sys,json,hashlib,re
from pathlib import Path
import bpy,numpy as np
here=Path(__file__).resolve().parent;root=here.parent
sys.path[:0]=[str(here),str(root/'common')]
import detail
s=bpy.context.scene
k=s.get('ct_section','master')
src=Path(bpy.data.filepath);out=here/'v2d';out.mkdir(exist_ok=True)
dest=out/src.name
assert not dest.exists() and src.parent.name==('v2ab' if k=='B' else 'v2c')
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
def script(rel):
    path=root/rel;remember(path);g={'__file__':str(path),'__name__':'__main__'}
    exec(compile(path.read_text(encoding='utf-8-sig'),str(path),'exec'),g)
    return g
def clean():
    bpy.data.orphans_purge(do_recursive=True)
    detail.deduplicate()
    bpy.data.orphans_purge(do_recursive=True)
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
before=scan()
if k in ('F','G','H','master'):
    swap('seats/SHOPS/out/shops.blend','7d8fb52fe013',['SHOPS_CASE_'+str(i) for i in range(3)])
if k in ('G','H','master'):
    swap('seats/TABLE/out/table.blend','c5b98dd19492',['TABLE_hero_top','TABLE_hero_edge','TABLE_flakes']+([] if k=='G' else ['TABLE_lint']))
if k in ('E','master'):
    swap('seats/SHELL/out/shell_side2.blend','50b07ab9d289',['SHELL_floor_ground'])
if k=='G':
    im=bpy.data.images
    nodes=detail.images()[im['steam_near.png']]
    assert nodes
    for n in nodes:n.image=im['steam_wide.png']
    meta['simplified']['steam_near.png']='steam_wide.png, blend weight of the near atlas is zero in G'
    detail.cap=lambda im,k:1024 if im.name in ('cup_col_hero.png','cup_ink.png','hero_col.png','hero_rs.png') else None
if k=='F':
    restore={'DECAY_litter_UPPER':'DECAY.UPPER','DECAY_tree_leaves':'DECAY.COURT',
             'SHOPS_FASHION_mann_B':'SHOPS.CONC.FASHION','SHOPS_ARCADE_dressing':'SHOPS.CONC.ARCADE'}
    original={c:{x.name:x for x in getattr(bpy.data,c)} for c in ('materials','images','node_groups')}
    swap('master/v2c/master.blend',read(here/'v2c/build.json')['master']['sha256'],list(restore),restore)
    for n in restore:
        meta['removed'].remove(n)
        log('restored',n,len(s.objects[n].data.polygons))
    # Restore only the new mesh users. Reuse the matching material where possible.
    for cat,old in original.items():
        for x in list(getattr(bpy.data,cat)):
            if x.name in old:continue
            b=re.sub(r'\.\d{3}$','',x.name)
            lookup=old.get(b) or old.get('LOD_'+b)
            if lookup and b!=x.name and cat!='images':x.user_remap(lookup)
if k in ('F','master'):
    script('seats/LIGHT/out/v2d_F.py')
if k in ('F','master'):
    remember(root/'seats/DECAY/decay_near.py')
    script('seats/DECAY/water_near.py')
    m=next(m for m in bpy.data.materials if m.node_tree and m.node_tree.nodes.get('DK_Near'))
    t=m.node_tree; mask=t.nodes['DK_Near'].inputs[0]
    assert mask.links[0].from_node.name=='DK_Swap'
    t.links.remove(mask.links[0])
    for fr,value in [(741,0.),(747,0.),(770,1.),(819,1.),(850,0.),(870,0.)]:
        mask.default_value=value;mask.keyframe_insert('default_value',frame=fr)
    s.frame_set(s.frame_start);check['edits'].append('SHELL_terrazzo.DK_Near')
if k in ('B','master'):
    swap('seats/DECAY/out/decay.blend','26206f5a3e57',['DECAY_palms_COURT'])
    remember(root/'seats/LIGHT/out/fountain_third.py')
    remember(root/'seats/SHELL/tex/directory.png')
    assert script('seats/SHELL/dir_print.py')['apply']()
    script('seats/LIGHT/out/v2d_B.py')
    s.objects['SHELL_DIRECTORY']['ct_ev']='DIRECTORY'
    cam=s.camera
    doc=read(out/'camera.json')
    approved=read(out/'camera17.json')
    assert doc['version']=='1.8'
    s['ct_camera']=doc['version'];s['ct_events']=str(read(out/'events.json')['version'])
    for r,q in zip(doc['frames'],approved['frames']):
        assert all(r[j]==q[j] for j in ('pos','focus','lens','fstop','exposure'))
        if r['quat']==q['quat']:continue
        assert 125<=r['f']<=241
        cam.rotation_quaternion=r['quat']
        cam.keyframe_insert(data_path='rotation_quaternion',frame=r['f'])
    s.frame_set(s.frame_start)
    check['edits'].extend(['SHELL_DIRECTORY','CAM_film'])
if k=='B':
    import bmesh
    from mathutils import Quaternion
    def marginal(o):
        me=o.data
        if me.users!=1 or o.modifiers or me.shape_keys or o.animation_data:return
        xyz=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',xyz)
        m=np.array(o.matrix_world,np.float32);xyz=(xyz.reshape(-1,3)@m[:3,:3].T)+m[:3,3]
        # Test whole 12 cm voxels against 48 poses with conservative borders, including
        # vertical reflections for dressing in the concourse. Leave unbroken shade geometry.
        grid=np.floor(xyz/.12).astype(np.int32)
        labels,idx=np.unique(grid[:,0]*1000000+grid[:,1]*1000+grid[:,2],return_inverse=True)
        a=np.stack(((labels+500500)//1000000,(labels+500)%1000000//1000,(labels+500)%1000-500),axis=-1)
        a[:,1]=np.where(a[:,1]>500,a[:,1]-1000,a[:,1]);a=(a+.5)*.12
        assert np.abs(a[idx]-xyz).max()<.061
        keep=np.zeros(len(a),dtype=bool)
        for row in doc['frames'][92:282:4]:
            R=np.array(Quaternion(row['quat']).to_matrix());P=np.array(row['pos'])
            for sign in (1,-1):
                pts=(a*(1,1,sign)-P)@R
                d=-pts[:,2];w=d*18/row['lens']
                keep|=(d>-.24)&(abs(pts[:,0])<1.115*w+.34)&(abs(pts[:,1])<.645*w+.34)
        keep=keep[idx]
        if keep.mean()>.975:return
        old=len(me.polygons)
        bm=bmesh.new()
        try:
            bm.from_mesh(me)
            dead=[v for v in bm.verts if not keep[v.index]]
            bmesh.ops.delete(bm,geom=dead,context='VERTS')
            bm.to_mesh(me);me.update()
        finally:bm.free()
        meta['cropped'][o.name]=[old,len(me.polygons)]
        log('guarded crop',o.name,old,len(me.polygons))
    for n in ('DECAY_litter_COURT','DECAY_green_COURT','DECAY_webs_COURT','DECAY_tree_leaves','DECAY_ivy_leaves',
              'SHELL_wall_tiles','SHELL_ceiling_grid','SHELL_lamp_bodies','SHELL_planters','SHELL_railing','SHELL_fountain'):
        if s.objects.get(n):marginal(s.objects[n])
    for o in list(s.objects):
        if o.name.startswith(('SHOPS_SHOES_dressing','SHOPS_TRAVEL_dressing','SHOPS_BACK_traces','DECAY_webs_COURT',
                              'DECAY_litter_ESC','SHOPS_UP_LUGGAGE_store','SHOPS_UP_PHOTO_store','SHOPS_UP_OPTIC_store')) and 'ct_ev' not in o:
            meta['removed'].append(o.name)
            bpy.data.objects.remove(o,do_unlink=True)
    def limit(im,k):
        name=im.name.removeprefix('LOD_')
        if name.startswith(('ladder_sectioned','wheelchair','cardboard_box','trashbag','WetFloorSign')):return 256
        if name.startswith(('Diffuse.jpg','walls.png','stains.png','peel.png','paper.jpg','carpet.png')):return 512
        if name.startswith(('MACHINES_CLOCK_fox','MACHINES_CLOCK_relief')):return 1536
        if name=='MACHINES_CLOCK_enamel':return 3072
    detail.cap=limit
# ADDITIONS
if k in ('B','E','F','master'):
    p=root/'seats/SHOPS/out/headless.blend';remember(p)
    check['headless']=script('seats/SHOPS/headless.py')['HEADLESS_LOG']
clean()
after=scan()
check.update(removed=sorted(before.keys()-after.keys()),added=sorted(after.keys()-before.keys()),
             changed=sorted(n for n in before.keys()&after.keys() if before[n]!=after[n]),
             count_before=len(before),count_after=len(after))
log('changes',check['changed'],'add',check['added'],'removed',len(check['removed']))
dump(audit/(src.stem+'_objects.json'),dict(before=before,after=after))
dump(audit/(src.stem+'_diff.json'),check)
# SAVE
if k!='master':
    tmp=dest.with_suffix('.writing.blend')
    with detail.resize(k,k in 'BG') as lod:
        bpy.data.libraries.write(str(tmp),{s},path_remap='RELATIVE_ALL',fake_user=False,compress=False)
    meta['limited_images'].update(lod)
    os.replace(tmp,dest)
    meta.update(sig(dest));meta.update(built=s['ct_build'],objects=len(s.objects),revision=check)
    dump(dest.with_suffix('.json'),meta)
    log('saved',dest,meta['sha256'][:12],meta['objects'])

else:
    # Full-size inspection scene. Rendering uses the sealed, locally reduced sections.
    from validate_images import inventory
    raster,broken=inventory();assert not broken,broken
    assert not any(o.library for o in bpy.data.user_map().keys())
    s.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    tmp=dest.with_suffix('.writing.blend')
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),copy=True,compress=False,relative_remap=True)
    os.replace(tmp,dest)
    info=read(out/'build.json');info.pop('partial',None)
    info.update(master=sig(dest),inspection_lineage=check,images=raster,objects=len(s.objects),
                triangles_mesh_only=sum(max(0,len(me.loops)-2*len(me.polygons)) for me in bpy.data.meshes if me.users),
                event_version=s['ct_events'],camera_version=s['ct_camera'])
    info['shared']['camera.json']=digest(out/'camera.json')
    info['shared']['events.json']=digest(out/'events.json')
    info['revision_notes']='Full resolution inspection bake from v2c. Authoritative picture and light corrections by section are in each sec_*.json. See audit/*_diff.json and *_objects.json.'
    (out/'reports').mkdir(exist_ok=True)
    (out/'reports'/('lamps_'+info['master']['sha256'][:12]+'.json')).write_bytes((out/'lamps.json').read_bytes())
    (inputs/'targeted.py').write_bytes(Path(__file__).read_bytes())
    dump(out/'build.json',info)
    log('master saved',info['master']['sha256'][:12],len(s.objects))
