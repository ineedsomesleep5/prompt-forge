"""Use the approved F tail without changing section manifests or native frames."""
from pathlib import Path
import json,os,hashlib
root=Path(__file__).resolve().parents[2]
def load(p):return json.loads(p.read_text('utf-8-sig'))
def digest(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def effective(source,build):
    if build!='v2lock':return source
    override=root/'frames/fg_override.json'
    if not override.is_file():return source
    r=load(override)
    assert r['frames']=='865-867' and r['after']=='F_v2d' and r['before']=='G_v2f' and r['approval']
    assert len({(v['pass'],v['f'])for v in r['receipts']})==6
    assert source['F']['last']==864 and source['G']['first']==865
    return {**source,'F':dict(source['F'],last=867),'G':dict(source['G'],first=868)}
if __name__=='__main__':
    base=root/'master/v2lock'
    take=load(base/'take.json');target=effective(take['sections'],'v2lock')
    assert target['F']['last']==867
    raw=base/'audit'/take['overlap_folder']
    frame_dir=root/'seats/CAMERA/out/v2lockframes'
    override=root/'frames/fg_override.json'
    log={'override':digest(override),'approval':load(override)['approval'],
         'sections':{k:dict(first=v['first'],last=v['last'],sha256=v['sha256']) for k,v in target.items()},'replacement':[]}
    rec={(q['pass'],q['f']):q['new'] for q in load(override)['receipts']}
    for f in range(865,868):
        for layer,folder in [('raw','records'),('air','air_records')]:
            proof=load(root/'frames'/folder/f'f{f:04d}.json')
            assert proof['frame']==f and proof['sha256']==rec[layer,f]
            assert proof['blend_sha256']==target['F']['sha256']
        name=f'f{f:04d}.png'
        prev=raw/('G_'+target['G']['sha256'][:12])/name
        new=raw/('F_'+target['F']['sha256'][:12])/name
        dst=frame_dir/name
        if not dst.samefile(new):
            assert dst.samefile(prev),f'Unexpected preview source {dst}'
            tmp=dst.with_suffix('.FTAIL')
            if tmp.exists():assert tmp.samefile(new)
            else:os.link(new,tmp)
            os.replace(tmp,dst)
        assert dst.samefile(new)
        log['replacement'].append(dict(frame=f,source=str(new.relative_to(root)),sha256=digest(dst)))
    for k in 'EFGH':
        q=target[k];cache=raw/(k+'_'+q['sha256'][:12])
        for f in range(q['first'],q['last']+1):
            name=f'f{f:04d}.png'
            assert (cache/name).samefile(frame_dir/name),f
    (base/'audit/review_timeline.json').write_text(json.dumps(log,indent=2)+'\n')
    print('864 of 864 E-H source links verified. F through 867. G from 868.')
