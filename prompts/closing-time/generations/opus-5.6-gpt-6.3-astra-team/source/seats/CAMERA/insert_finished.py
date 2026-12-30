"""Insert downscaled graded production frames into the review film.
Validate source identity for every frame against the sealed manifests. No writes to
production. Can be rerun as frames arrive. No gap fill, optical flow or duplication.
"""
from pathlib import Path
import os,sys,time,hashlib,json,argparse
from PIL import Image
root=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('build',default='v2film',nargs='?')
p.add_argument('--parts',default='CD')
p.add_argument('--pct',type=int,default=25)
p.add_argument('--complete',action='store_true')
p.add_argument('--native-only',action='store_true',help='verify finished frame receipts without writing review frames')
p.add_argument('--boundaries',action='store_true',help='native check limited to the six handles on each join')
a=p.parse_args();assert a.build.isalnum()
assert not a.boundaries or a.native_only
load=lambda path:json.loads(path.read_text(encoding='utf-8-sig'))
base=root/'master'/a.build
take=load(base/'take.json')
from cutlist import effective
take['sections']=effective(take['sections'],a.build)
assert take['overlap_folder'].startswith('preview_'+str(a.pct)+'pct_')
d=root/'seats/CAMERA/out'/(a.build+'frames');d.mkdir(exist_ok=True)
receipt=base/'audit'/'production_inserts.json'
if a.native_only:
    receipt=base/'audit'/('native_joins.json' if a.boundaries else 'native_frames.json')
report=load(receipt) if receipt.is_file() and not a.native_only else {}
handles={f for v in take['sections'].values() if v['first']>1 for f in range(v['first']-3,v['first']+3)}
size=(1920*a.pct//100,1080*a.pct//100)
missing=[];fresh=0;total=0
quality={}
for name in ('qa_abcd','qa_eh'):
    src=root/f'frames/{name}.json'
    if src.is_file():quality.update(load(src).get('rows',{}))
def graded(f,proof):
    edit=root/f'frames/adjustments/f{f:04d}.json'
    if edit.exists():
        entry=load(edit)
        if entry.get('approval') and entry['original']==proof['sha256']:return entry['grade']['output_sha256']
        return None
    record=quality.get(str(f),{})
    if proof['sha256']!=record.get('input_sha256'):return None
    return record.get('output_sha256')
def digest(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
for k in a.parts:
    r=take['sections'][k]
    if a.native_only:
        tag=k+'_'+take['sources'][k]
        approval=load(root/f'frames/approval/{tag}.json')
        assert approval['scene']==r['sha256'] and approval['approval']
    for f in range(r['first'],r['last']+1):
        if a.boundaries and f not in handles:continue
        total+=1
        stem=f'f{f:04d}';source=root/'frames/final'/(stem+'.png')
        meta=root/'frames/records'/(stem+'.json')
        dst=d/source.name
        if not source.exists() or not meta.exists():
            missing.append(f);continue
        proof=load(meta)
        assert proof['frame']==f
        if proof['blend_sha256']!=r['sha256']:
            missing.append(f);continue
        if take['sources']['B']=='v2d' and k in ('C','D'):
            required='a71eadeb23ac244f1d9926403442c3fd9aa8782321124779faf42940d81e043f'
            library='66141dd71bdd799e90e1c1344c2dbd4abde255c7809d9116c328442d1e28194f'
            if required not in proof.get('patch_ids',[]) or library not in proof.get('patch_libraries',[]):
                missing.append(f);continue
        if a.build=='v2lock' and k=='D' and f<=573:
            # 01:28. New D receives a visibility key. The last three shots use
            # the same visible setup at 574-576 and retain their early records.
            patch='efad862925fe10344f9f1ff3c8403eab84d8bbc9fa08cb95598f8ebc80d6ea83'
            if patch not in proof.get('patch_ids',[]):
                missing.append(f);continue
        if a.build=='v2lock' and k=='H':
            patch='148d17a0132e0a1786351ec8b77728a6993a66d18b97be86162f51960e001ee2'
            if patch not in proof.get('patch_ids',[]):
                missing.append(f);continue
        expected=graded(f,proof)
        if not expected:
            missing.append(f);continue
        if a.native_only:
            assert proof['tag']==tag
            if digest(source)!=expected:
                missing.append(f);continue
            with Image.open(source) as im:assert im.size==(1920,1080) and im.mode=='RGB'
            report[stem]=dict(section=k,frame=f,tag=tag,sha256=expected,blend_sha256=proof['blend_sha256'],
                receipt=proof['sha256'],samples=proof['cycles_audit']['samples'],patches=proof.get('patch_ids',[]))
            continue
        info=source.stat();prev=report.get(stem)
        if dst.exists() and not prev:
            cache=base/'audit'/take['overlap_folder']/(k+'_'+r['sha256'][:12])/dst.name
            if not cache.exists() or not cache.samefile(dst):
                raise RuntimeError('Unidentified preview frame. Refusing to overwrite '+str(dst))
            # Replace only the review link. Its raw overlap image stays in the audit cache.
        if dst.exists() and prev and prev['source_sha256']==expected and prev['mtime']==info.st_mtime_ns and prev['source_bytes']==info.st_size:
            if a.complete:
                assert prev['source_sha256']==digest(source) and prev['preview_sha256']==digest(dst)
            continue
        if digest(source)!=expected:
            missing.append(f);continue
        with Image.open(source) as im:
            assert im.size==(1920,1080) and im.mode=='RGB'
            im.load();out=im.resize(size,Image.Resampling.LANCZOS)
        tmp=dst.with_suffix('.tmp.png');out.save(tmp,compress_level=1)
        item=dict(section=k,source=str(source.relative_to(root)),mtime=info.st_mtime_ns,
                  source_bytes=info.st_size,source_sha256=digest(source),preview_sha256=digest(tmp),
                  samples=proof['cycles_audit']['samples'],blend_sha256=r['sha256'],patches=proof.get('patch_ids',[]))
        assert info.st_mtime_ns==source.stat().st_mtime_ns
        report[stem]=item
        fresh+=1
        t=receipt.with_suffix('.tmp');t.write_text(json.dumps(report,indent=1),encoding='utf8');os.replace(t,receipt)
        os.replace(tmp,dst)
if not (a.native_only and missing):
    t=receipt.with_suffix('.tmp');t.write_text(json.dumps(report,indent=1),encoding='utf8');os.replace(t,receipt)
print(time.strftime('%H:%M:%S'),a.parts,'updated',fresh,'ready',total-len(missing),'of',total,'missing',len(missing),missing[:4])
if a.complete and missing:raise SystemExit(2)
