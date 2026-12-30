"""Publish a validated build and all eight matching section files to the common entry points.
A local hardlink per blend keeps a complete versioned source alongside the active version.
"""
from pathlib import Path
import argparse,os,json,hashlib,time
here=Path(__file__).resolve().parent
root=here.parent
p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--verify-only',action='store_true');a=p.parse_args()
assert a.name.isalnum()
src=here/a.name
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
doc=load(src/'build.json')
versions=doc.get('section_versions',{})
# Multiple approved sources may share one camera and sound track. Keep each
# original package sealed and verify it against its own inspection record.
base=(root/doc['source_directory']).resolve() if versions else src
assert base.parent==here
audit=load(base/'audit/master.json')
if versions:
    take=load(src/'take.json')
    assert not take.get('lamp_differences_before_E')
    assert (src/'master.blend').samefile(base/'master.blend')
    assert set(versions)==set(load(src/'sections.json'))
assert not audit['errors'] and audit['build']==doc['built'] and audit['checked_images']==len(doc['images'])
assert abs(audit['clearance']['minimum'])>.15 and not audit['clearance']['bad']
cfg=load(here/'sections.json')
jobs=[]
for name in ['master']+['sec_'+k for k in cfg]:
    path=src/(name+'.blend'); data=doc['master'].copy() if name=='master' else load(path.with_suffix('.json'))
    assert path.stat().st_size==data['bytes'] and path.stat().st_mtime_ns==data['mtime']
    if name!='master':
        k=name[-1];v=versions.get(k)
        expected=v['built'] if v else doc['built']
        assert data['built']==expected and data['section']==k
        if v:
            owner=(here/v['version']).resolve()
            assert owner.parent==here and path.samefile(owner/path.name)
            info=load(owner/'build.json');check=load(owner/'audit'/(name+'.json'))
            assert not check['errors'] and check['build']==expected
            assert info['master']['sha256']==v['master']
            assert (data['sha256']==v['sha256']==take['sections'][k]['sha256'])
            from conform import conform
            checked=conform(owner,base,k,cfg)
            assert 'conform' not in v or checked==v['conform']
            assert [check[q] for q in ['first','last']]==[cfg[k][q] for q in ['first','last']]
    with path.open('rb') as h:
        assert hashlib.file_digest(h,'sha256').hexdigest()==data['sha256'],name
    jobs.append((path,data))
if a.verify_only:
    print('Verified',len(jobs),'files in',src);raise SystemExit(0)
def commit(path,dst,text=None):
    tmp=dst.with_suffix('.publish.tmp')
    if tmp.exists():tmp.unlink()
    if text is None:os.link(path,tmp)
    else:tmp.write_text(json.dumps(text,indent=2)+'\n',encoding='utf8')
    if dst.exists() and tmp.samefile(dst):tmp.unlink();return
    for n in range(12):
        try: os.replace(tmp,dst);return
        except PermissionError:time.sleep(.35)
    raise RuntimeError(f'Busy destination {dst}')
for srcfile,data in jobs:
    dst=here/srcfile.name
    commit(srcfile,dst)
    data['path']=str(dst.relative_to(root))
    if srcfile.stem=='master':doc['master']=data
    else:commit(None,dst.with_suffix('.json'),data)
report='lamps_'+doc['master']['sha256'][:12]+'.json'
commit(base/'reports'/report,here/'reports'/report)
commit(src/'lamps.json',here/'lamps.json')
if versions:doc['take_directory']=str(src.relative_to(root))
else:doc['source_directory']=str(src.relative_to(root))
commit(None,here/'build.json',doc)
print('Published',a.name,doc['built'],doc['master']['sha256'],doc['missing'])
