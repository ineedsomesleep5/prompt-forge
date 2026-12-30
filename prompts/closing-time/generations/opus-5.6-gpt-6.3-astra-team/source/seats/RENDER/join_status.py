"""Verify ordered join frame identities against take.json and grade receipts before review."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
base=ROOT/'frames'
def load(p):return json.loads(p.read_text('utf-8-sig'))
take=load(ROOT/'master/v2lock/take.json');import boundaries
sections=boundaries.sections()
qa=load(base/'qa_abcd.json')['rows'];qa.update(load(base/'qa_eh.json')['rows'])
pts=load(ROOT/'final/joins/pairs.json')
def verify(f,z):
    record=framefile(base/'records',f,'json')
    if not record.exists() or str(f) not in qa:return False
    r=load(record)
    if r['blend_sha256']!=take['sections'][z]['sha256']:return False
    if z in 'BCDEF' and not r.get('patch_ids'):return False
    q=qa[str(f)]
    if q['input_sha256']!=r['sha256']:return False
    if 'air_sha256' in q:
        air=load(framefile(base/'air_records',f,'json'))
        if air['sha256']!=q['air_sha256'] or air['blend_sha256']!=r['blend_sha256']:return False
    a=framefile(base/'adjustments',f,'json')
    expected=load(a)['grade']['output_sha256'] if a.exists() else q['output_sha256']
    return digest(framefile(base/'final',f))==expected
for a,b in zip('ABCDEFG','BCDEFGH'):
    z=a+b
    if len(sys.argv)>1 and z not in sys.argv[1:]:continue
    start=sections[b]['first'];fs=range(start-3,start+3)
    missing=[f for f in fs if not verify(f,a if f<start else b)]
    if missing:print(z,'pending',spans(missing));continue
    stats=pts.get('rows',pts).get(str(start),{})
    print(z,'verified',spans(fs),'flow mean/p999',stats.get('mean'),stats.get('p999'))
    thumbs=[]
    for f in fs:
        path=framefile(base/'final',f);i=read(path)
        assert i.shape==(1080,1920,3) and i.dtype==np.uint8
        v=cv2.resize(i,(384,216),interpolation=cv2.INTER_AREA)
        cv2.putText(v,f'f{f:04d}',(8,22),cv2.FONT_HERSHEY_DUPLEX,.49,(10,10,10),3,cv2.LINE_AA)
        cv2.putText(v,f'f{f:04d}',(8,22),cv2.FONT_HERSHEY_DUPLEX,.49,(237,237,237),1,cv2.LINE_AA)
        thumbs.append(v)
    png(ROOT/'board'/'render_tests'/'joins'/(z+'.png'),np.vstack([np.hstack(thumbs[:3]),np.hstack(thumbs[3:])]))
