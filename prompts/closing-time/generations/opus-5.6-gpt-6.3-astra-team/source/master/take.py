"""Read-only assembly of a multi-version film for preview, overlap analysis and handoff.
python master/take.py v2film AB=v2ab CD=v2b EFGH=v2c
The original packages and production paths stay intact. Existing renders are reused
only if section hash and exact preview script hash both match. Run again to pick up
frames from subsequent localized tests.
"""
from pathlib import Path
import sys,json,os,time,hashlib,shutil,collections,subprocess,argparse
here=Path(__file__).resolve().parent;root=here.parent
p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('assignments',nargs='+')
p.add_argument('--reuse-from',nargs='*',default=[])
p.add_argument('--preset',default='seats/CAMERA/v2_pre.py',type=Path)
p.add_argument('--pct',default=30,type=int);p.add_argument('--samples',default=16,type=int)
a=p.parse_args();assert a.name.isalnum()
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def digest(path):
    with path.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def put(path,d):
    tmp=path.with_suffix('.inprogress');tmp.write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
    os.replace(tmp,path)
def link(src,path):
    if path.exists():
        if not path.samefile(src):raise RuntimeError('Conflicting identity '+str(path))
        return
    os.link(src,path)
dest=here/a.name
cfg=load(here/'sections.json')
mapping={}
for assignment in a.assignments:
    letters,version=assignment.split('=')
    assert version.isalnum() and version!=a.name
    for k in letters:assert k in cfg and k not in mapping;mapping[k]=version
assert set(mapping)==set(cfg)
sources={name:load(here/name/'build.json')for name in set(mapping.values())}
latest=mapping['H'];master=sources[latest];primary=here/latest
def identities(ids):
    first=next(iter(ids))
    if any(v!=first for v in ids):raise RuntimeError(f'Inputs disagree {ids}')
from conform import conform
identities([(v['inputs']['SHOPS']['bytes'],v['inputs']['SHOPS']['mtime']) for v in sources.values()])
if dest.exists() and (dest/'take.json').exists():
    assert load(dest/'take.json')['sources']==mapping
dest.mkdir(exist_ok=True)
prefix=f'preview_{a.pct}pct_{a.samples}spp_'+digest(a.preset)[:10]
cache=dest/'audit'/prefix;cache.mkdir(exist_ok=True,parents=True)
report=dict(created=time.strftime('%Y-%m-%d %H:%M:%S'),sources=mapping,sections={},overlap_folder=prefix)
config={};record={}
for k,ver in mapping.items():
    src=here/ver;path=src/f'sec_{k}.blend';rec=load(path.with_suffix('.json'))
    assert rec['built']==sources[ver]['built']
    assert [rec[x] for x in ('first','last')]==[cfg[k][x] for x in ('first','last')]
    if (path.stat().st_mtime_ns!=rec['mtime'] or path.stat().st_size!=rec['bytes'] or digest(path)!=rec['sha256']):
        raise RuntimeError('Invalid source for '+k)
    checked=conform(src,primary,k,cfg)
    config[k]=load(src/'sections.json')[k]
    link(path,dest/path.name)
    put(dest/path.with_suffix('.json').name,dict(rec,path=str((dest/path.name).relative_to(root)),source=ver))
    section=k+'_'+rec['sha256'][:12];directory=cache/section;directory.mkdir(exist_ok=True)
    for f in (src/'audit'/prefix/section).glob('f????.png'):
        other=directory/f.name
        if not other.exists():link(f,other)
    for candidate in a.reuse_from:
        assert candidate.isalnum() and candidate!=a.name
        previous=here/candidate
        old=load(previous/'take.json')
        if old['overlap_folder']!=prefix or old['sections'][k]['sha256']!=rec['sha256']:continue
        for frame in (previous/'audit'/prefix/section).glob('f????.png'):
            dst=directory/frame.name
            if not dst.exists():link(frame,dst)
    n=len(list(directory.glob('f????.png')))
    record[k]=dict(conform=checked,version=ver,sha256=rec['sha256'],master=sources[ver]['master']['sha256'],built=rec['built'],first=rec['first'],last=rec['last'])
    report['sections'][k]=dict(record[k],cached=n)
    print(k,ver,rec['sha256'][:12],n,flush=True)
# The only map change occurs inside the ride. Keep the newest all-seat source
# for inspection and describe the independently sealed delivery files separately.
config={k:config[k] for k in cfg}
if mapping['F']=='v2d':
    config['F']['omit_prefix']=[p for p in config['F']['omit_prefix'] if p not in ('DECAY_tree_leaves','SHOPS_FASHION_mann_')]+['SHOPS_FASHION_mann_'+x for x in 'ACDEFG']
    config['F']['restored']=['DECAY_litter_UPPER','DECAY_tree_leaves','SHOPS_ARCADE_dressing','SHOPS_FASHION_mann_B']
if mapping['D']=='v2f':config['D']['restored_file']='master/v2f/audit/sec_D_diff.json'
if mapping['G']=='v2f':config['G']['restored']=['SHELL_wall_tiles']
put(dest/'sections.json',config)
for filename in ('events.json','camera.json','look.json','lamps.json'):
    if filename!='lamps.json':assert digest(primary/filename)==master['shared'][filename]
    shutil.copy2(primary/filename,dest/filename)
link(primary/'master.blend',dest/'master.blend')
for ver in sources:
    if ver==latest:continue
    hits=lambda ver:sorted((e['name'],e['ev'],tuple(f for f in e['hits'] if f<=cfg['D']['last'])) for e in load(here/ver/'lamps.json') if any(f<=cfg['D']['last'] for f in e['hits']) and not (latest in ('v2d','v2e','v2f') and e['name']=='SHELL_DIRECTORY'))
    if hits(ver)!=hits(latest):
        report.setdefault('lamp_differences_before_E',{})[ver]=[list(v) for v in set(hits(latest))^set(hits(ver))]
put(dest/'build.json',dict(master,source_directory=str(primary.relative_to(root)),section_versions=record))
put(dest/'take.json',report)
print(dest,report.get('lamp_differences_before_E',{}))
