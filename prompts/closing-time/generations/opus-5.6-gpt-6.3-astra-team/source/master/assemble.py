"""CLOSING TIME master and standalone section builder. Run with tools/bl.py only.

    python tools/bl.py build CAMERA master/assemble.py
    python tools/bl.py build CAMERA master/assemble.py -- --strict --sections all
    python tools/bl.py build CAMERA master/master.blend master/assemble.py -- --from-master --sections A,B

One append of each seat, one lighting bake, then serialize sections from the same in-memory
scene. Do not make lights again from each subset: it changes energy, targeting and random fate.
Always inspect master/build.json for omissions and any provisional GREY components.
"""
import bpy,sys,os,json,hashlib,argparse,time,math,gc
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path[:0]=[str(ROOT/'common'),str(HERE)]
import ct as c,power,rig
assert Path(c.ROOT).resolve()==ROOT
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
p=argparse.ArgumentParser()
p.add_argument('--strict',action='store_true',help='Do not publish if seats, dependencies or expected tags are missing.')
p.add_argument('--from-master',action='store_true',help='Use the supplied baked master as-is.')
p.add_argument('--sections',default='',help='Comma-separated IDs or "all".')
p.add_argument('--grey',choices=['auto','never','always'],default='auto')
p.add_argument('--compress',action='store_true')
p.add_argument('--lean',action='store_true',help='Deduplicate exact images and limit distant prop maps in sections.')
p.add_argument('--skip',default='')
p.add_argument('--shops',choices=['shops','shops_names'],default='shops_names')
p.add_argument('--output',default=str(HERE))
a=p.parse_args(ARGS)
OUT=Path(a.output).resolve()
assert OUT==ROOT or ROOT in OUT.parents
OUT.mkdir(parents=True,exist_ok=True)
SEATS=[('SHELL','shell'),('SHOPS','shops'),('MACHINES','clock'),('MACHINES','esc'),
       ('MACHINES','screens'),('MACHINES','ride'),('MACHINES','small'),('DECAY','decay'),
       ('TABLE','table'),('TABLE','food'),('LIGHT','light')]
# table.blend contains the entire hero cup. Appending cup.blend doubles the surface.
SECTIONS=json.loads((HERE/'sections.json').read_text(encoding='utf-8-sig'))
assert [f for r in SECTIONS.values() for f in range(r['first'],r['last']+1)]==list(range(c.F_START,c.F_END+1))
selected=list(SECTIONS) if a.sections.lower()=='all' else [k.strip().upper() for k in a.sections.split(',') if k.strip()]
assert set(selected)<=set(SECTIONS)
skip={s.strip().upper() for s in a.skip.split(',') if s.strip()}
STAMP=time.time()
def log(*msg): print('ASSEMBLE',round(time.time()-STAMP,1),*msg,flush=True)
def atomic(path,obj):
    tmp=path.with_suffix('.tmp.json')
    tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=True,allow_nan=False)+'\n',encoding='utf8')
    os.replace(tmp,path)
def sig(path):
    st=path.stat()
    return dict(path=str(path.relative_to(ROOT)),bytes=st.st_size,mtime=st.st_mtime_ns)
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as src:
        while chunk:=src.read(4*1024**2): h.update(chunk)
    return h.hexdigest()
def shared():
    return {n:digest(ROOT/'common'/n) for n in ['camera.json','events.json','ct.py','look.json','power.py','rig.py']}
def sync_ev():
    # The exposure values belong to LIGHT. Keep the read-only metadata for sound/previz
    # current as their look evolves. This does not key scene exposure a second time.
    path=ROOT/'common/camera.json'; doc=c.load('camera.json'); values=power.exposure_curve()
    if len(doc['frames'])!=len(values): raise ValueError('exposure length')
    if max(abs(r['exposure']-v) for r,v in zip(doc['frames'],values))<1e-10:return
    for r,v in zip(doc['frames'],values): r['exposure']=float(v)
    tmp=path.with_suffix('.assembly.tmp')
    tmp.write_text(json.dumps(doc,separators=(',',':'),allow_nan=False),encoding='utf8')
    os.replace(tmp,path);log('camera exposure metadata from LIGHT')
if not a.from_master:sync_ev()
manifest=dict(built=time.strftime('%Y-%m-%d %H:%M:%S'),inputs={},missing=[],greys=[],shared=shared(),warnings=[])
frozen_inputs={}
if OUT!=HERE and not a.from_master:
    # Save exact review inputs next to the serialized scene. The shared files may move on.
    for n,d in manifest['shared'].items():
        payload=(ROOT/'common'/n).read_bytes()
        if hashlib.sha256(payload).hexdigest()!=d:raise RuntimeError('Input changed before append '+n)
        frozen_inputs[n]=payload
    frozen_inputs['sections.json']=(HERE/'sections.json').read_bytes()
    for script in ('assemble.py','detail.py','validate_images.py','check.py'):
        frozen_inputs[script]=(HERE/script).read_bytes()
    manifest['section_config']=hashlib.sha256(frozen_inputs['sections.json']).hexdigest()
    # All common scripts are imported before appending, and all common JSON reads
    # during this bake come from immutable bytes. Later live edits affect the next
    # bake. They cannot invalidate a long assembly or alter its archived inputs.
    _load_external=c.load
    def _frozen_load(name):
        if name in frozen_inputs and name.endswith('.json'):
            return json.loads(frozen_inputs[name].decode('utf-8-sig'))
        return _load_external(name)
    c.load=_frozen_load
def append(seat,key):
    source=a.shops if key=='shops' else key
    path=Path(c.out(seat,source+'.blend')); name=key.upper()
    if not path.is_file() or name in skip:
        manifest['missing'].append(name);return
    # Seats publish with atomic replacement. Pin that exact file for the duration
    # of append, even if the artist finishes another revision a moment later.
    # Preserve the original parent directory for seat-relative texture paths.
    pin=path.with_name('.CAMERA_pin_'+str(os.getpid())+'_'+path.name)
    os.link(path,pin)
    try:
        before=sig(pin); before['path']=str(path.relative_to(ROOT))
        col=c.append(str(pin),name)
    finally:pin.unlink()
    if col.name!=name:raise RuntimeError(f'Unexpected top collection {col.name}, wanted {name}')
    manifest['inputs'][name]={**before,'objects':len(col.all_objects)}
    log(name,len(col.all_objects),'objects')
    return col

def provisional(s):
    """Keep only missing parts of the contracted greybox, never two floors or two dials."""
    full=set(manifest['inputs'])
    grey=append('SHELL','grey')
    if not grey:raise RuntimeError('missing grey.blend')
    import bmesh
    have=lambda prefix:any(o.name.startswith(prefix) for o in s.objects)
    lit=any('ct_kind' in o and o['ct_kind']=='tube' and o.name.startswith('SHELL_') for o in s.objects)
    rail=have('SHELL_rail')
    objects=list(grey.all_objects)
    for o in objects:
        n=o.name.removeprefix('GREY_')
        if n.startswith(('bar_','barbody','gallery','soffit','merc')): keep=not lit
        elif n.startswith('exit_'): keep=not (have('SHELL_EXIT') or have('SHELL_exit'))
        elif n.startswith('store_'): keep='SHOPS' not in full
        elif n=='clock':keep='CLOCK' not in full
        elif n=='escalators':keep='ESC' not in full
        elif n=='small':keep='RIDE' not in full
        elif n.startswith('pendant'):keep='TABLE' not in full
        elif n=='tables':keep='FOOD' not in full
        elif n=='plants':keep='DECAY' not in full and not have('SHELL_planter')
        elif n=='furniture':keep=not (have('SHELL_bench') or have('SHELL_furniture'))
        elif n=='fountain':keep=not have('SHELL_fountain')
        elif n=='railing':keep=not rail
        elif n=='banners':keep='SHOPS' not in full
        elif n=='anchor':keep=not have('SHELL_anchor')
        elif n=='skylight':keep=not have('SHELL_sky')
        elif n.startswith('food_'):keep=not (have('SHELL_food_shell') or have('SHELL_'+n))
        elif n=='puddles':keep='SHELL' not in full
        else:keep='SHELL' not in full
        if not keep:
            bpy.data.objects.remove(o,do_unlink=True);continue
        if n=='tables' and 'TABLE' in full:
            bm=bmesh.new();bm.from_mesh(o.data)
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if math.dist(v.co[:2],c.TABLE[:2])<1.32],context='VERTS')
            bm.to_mesh(o.data);bm.free()
        if n=='plants':
            for v in o.data.vertices:
                if 32.36<v.co.x<34.67 and v.co.y>3.35:v.co.x+=c.PALMS[4][0]-33.5;v.co.y+=c.PALMS[4][1]-4.7
        if 'ct_power' in o:o['ct_power']=1.0
        if n.startswith('store_') and n[6:] in ('RECORD','TV','FASHION','ARCADE'):o['ct_ev']=n[6:]+'_SIGN_01'
        manifest['greys'].append(o.name)
    glass=bpy.data.materials.get('GREY_smoked')
    if glass:
        nt=glass.node_tree;o=next(o for o in nt.nodes if o.type=='OUTPUT_MATERIAL')
        v=nt.nodes.new('ShaderNodeBsdfTransparent');v.inputs[0].default_value=(.74,.85,.85,1)
        nt.links.new(v.outputs[0],o.inputs[0])
    log('grey components',len(manifest['greys']))

def prep():
    import rig  # fail fast on any dependency edit before the long appends
    s=c.reset();s.name='CLOSING TIME'
    for seat,key in SEATS:append(seat,key)
    if a.strict and manifest['missing']:raise RuntimeError('Incomplete seats '+str(manifest['missing']))
    if a.grey=='always' or (a.grey=='auto' and manifest['missing'] and not a.strict):provisional(s)
    if a.strict and manifest['greys']:raise RuntimeError('GREY objects requested in strict mode')
    if 'CLOCK' not in manifest['inputs'] or 'LIGHT' not in manifest['inputs']:
        raise RuntimeError('Clock and LIGHT required for a usable film')
    tags={e['id'] for e in c.events()}|set(c.BANKS)|{'ALWAYS'}
    # power.curve(kind='flash') reads the four impulse IDs as a group.
    if all('BOOTH_FLASH_'+str(i) in tags for i in range(1,5)):tags.add('BOOTH_FLASH')
    unknown=sorted({o['ct_ev'] for o in s.objects if 'ct_ev' in o}-tags)
    if unknown:raise RuntimeError('unmapped events '+str(unknown))
    cam=c.film_camera(s);cam.data.dof.aperture_blades=9;cam.data.dof.aperture_rotation=.17
    s.frame_set(c.F_START)
    log('keying lamps and exposure')
    manifest['power']=power.apply(s)
    import rig
    # common/lamps.json is also used by isolated seat tests. Keep an authoritative,
    # atomic copy with this master; regenerate only if another test won the race.
    tagged=power.tagged(s)
    try: lights=c.load('lamps.json')
    except (OSError,ValueError):lights=[]
    if not lights or {v['name'] for v in lights}!={o.name for o in tagged}:
        lights=[]
        for o in tagged:
            q=power.curve_of(o); lo,hi=rig.bounds(o)
            lights.append(dict(name=o.name,ev=o['ct_ev'],kind=o['ct_kind'],fate=q.fate,on=q.on,
                               off=q.off,hits=q.hits,pos=[round(float(v),2) for v in (lo+hi)/2]))
    manifest['_lamps']=lights
    if not s.world:raise RuntimeError('LIGHT_sky missing')
    s.render.fps=c.FPS;s.render.fps_base=1;s.render.use_motion_blur=True
    s.render.motion_blur_shutter=.5;s.render.resolution_percentage=100
    s.render.resolution_x,s.render.resolution_y=c.RES
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.render.filepath='//../frames/';s.render.film_transparent=False
    s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
    for k,v in SECTIONS.items():s.timeline_markers.new(k+'  '+v['name'],frame=v['first'])
    for cue in c.events():
        if cue['type'] in {'bank','bank_off','flash','contactor','jam','slip','snap'}:
            s.timeline_markers.new(cue['id'],frame=cue['frame'])
    s['ct_camera']=c.load('camera.json')['version'];s['ct_events']=str(c.load('events.json')['version'])
    s['ct_build']=manifest['built'];s['ct_missing']=', '.join(manifest['missing'])
    s.frame_set(1)
    bpy.ops.file.pack_all()
    external=[im.name for im in bpy.data.images if im.users and im.source in {'FILE','TILED','SEQUENCE','MOVIE'} and im.filepath and not im.packed_file]
    manifest['external']=external
    if external: raise RuntimeError('unpacked images '+str(external[:8]))
    # A newly appended Library ID temporarily has users, even when all its
    # datablocks were made local. Inspect the actual datablocks, not that counter.
    links=sorted({block.library.filepath for block in bpy.data.user_map().keys() if block.library})
    if not links:
        bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    if links:raise RuntimeError('linked libraries '+str(links))
    if a.lean:
        import detail
        manifest['image_dedup']=detail.deduplicate()
        bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    from validate_images import inventory
    raster,broken=inventory()
    manifest['images']=raster
    if broken:raise RuntimeError('Packed image failures '+str(broken))
    log('raster validation',len(raster),'decodable images')
    manifest['objects']=len(s.objects)
    manifest['tags']=sum(1 for o in s.objects if 'ct_ev' in o)
    manifest['world']=s.world.name
    manifest['camera_version']=s['ct_camera']
    manifest['event_version']=s['ct_events']
    manifest['triangles_mesh_only']=sum(max(0,len(me.loops)-2*len(me.polygons)) for me in bpy.data.meshes if me.users)
    manifest['subcollections']={k.name:len(k.all_objects) for k in s.collection.children_recursive}
    current=shared()
    changed=[n for n,v in current.items() if v!=manifest['shared'][n]]
    if changed:
        if not frozen_inputs and (a.strict or 'camera.json' in changed):raise RuntimeError('Common input changed during bake. Rebuild: '+str(changed))
        manifest['warnings'].append('Live sources superseded after input snapshot: '+str(changed))
    return s

def persist(s,path,subset=False):
    # A selected scene write follows ID dependencies from the root. Unlinked collections,
    # cached source libraries and unused materials do not enter the section.
    tmp=path.with_suffix('.writing.blend')
    if subset:
        bpy.data.libraries.write(str(tmp),{s},path_remap='RELATIVE_ALL',fake_user=False,compress=a.compress)
    else:
        bpy.context.preferences.filepaths.save_version=0
        result=bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=a.compress,copy=True,relative_remap=True)
        assert 'FINISHED' in result
    assert tmp.stat().st_size>10000
    os.replace(tmp,path)
    log('saved',path.name,round(path.stat().st_size/1e6,1),'MB')

def section(s,k):
    cfg=SECTIONS[k]; detach=[];children=list(s.collection.children_recursive)
    for parent in [s.collection]+children:
        for col in list(parent.children):
            if col.name in cfg.get('omit',[]):detach.append((parent,col))
    # Prune only detail geometry. Retain luminous surfaces when dropping non-emissive props.
    import detail
    prefixes=tuple(cfg.get('omit_prefix',[]))+(detail.invisible(k) if a.lean else ())
    loose=[(col,ob) for col in children for ob in col.objects if (ob.name.startswith(prefixes) or (a.lean and detail.tiny(k,ob))) and 'ct_ev' not in ob]
    for parent,col in detach:parent.children.unlink(col)
    for col,ob in loose:col.objects.unlink(ob)
    try:
        s.frame_start,s.frame_end=cfg['first'],cfg['last'];s.frame_set(cfg['first'])
        s['ct_section']=k
        path=OUT/f'sec_{k}.blend'
        with detail.crop_court(s,cfg) as cropped,detail.reduce_set(s,k,a.lean) as simplified,detail.resize(k,a.lean) as lod:
            persist(s,path,True)
        atomic(path.with_suffix('.json'),dict(**sig(path),built=s['ct_build'],section=k,first=cfg['first'],last=cfg['last'],
                                             detached=[co.name for _,co in detach],removed=[ob.name for _,ob in loose],objects=len(s.objects),
                                             limited_images=lod,cropped=cropped,simplified=simplified,lean=a.lean,sha256=digest(path)))
    finally:
        for col,ob in loose:col.objects.link(ob)
        for parent,col in detach:parent.children.link(col)
        s.frame_start,s.frame_end=c.F_START,c.F_END
        del s['ct_section']
if a.from_master:
    s=bpy.context.scene
    if not s.get('ct_build'):raise RuntimeError('Supply a baked master as the input blend')
    if a.strict and (s.get('ct_missing') or bpy.data.collections.get('GREY')):raise RuntimeError('Not a final master')
    if a.lean:
        import detail
        log('deduplicated images',detail.deduplicate())
else:
    s=prep()
    path=OUT/'master.blend'
    persist(s,path)
    manifest['master']={**sig(path),'sha256':digest(path)}
    lamp_data=manifest.pop('_lamps')
    atomic(OUT/'lamps.json',lamp_data)
    archive=OUT/'reports';archive.mkdir(exist_ok=True)
    atomic(archive/('lamps_'+manifest['master']['sha256'][:12]+'.json'),lamp_data)
    for n,payload in frozen_inputs.items():
        path=OUT/n if n.endswith('.json') else OUT/'inputs'/n
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix('.tmp'+path.suffix)
        tmp.write_bytes(payload);os.replace(tmp,path)
    atomic(OUT/'build.json',manifest)
    log('missing',manifest['missing'],'GREY count',len(manifest['greys']))
for k in selected:section(s,k)
log('done')
