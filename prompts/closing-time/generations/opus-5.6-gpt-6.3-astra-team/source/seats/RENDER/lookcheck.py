"""In-memory comparison against the immutable director reference. Never alters the reference."""
from pathlib import Path
import argparse,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
p=argparse.ArgumentParser()
p.add_argument('source');p.add_argument('--frames',default='313,385,457')
p.add_argument('--dest',default='bench/prodtest/look')
p.add_argument('--ref',default='board/ref_2324/key1')
a=p.parse_args()
imgs=[];rows={}
for f in frange(a.frames):
    src=framefile(local(a.source),f)
    if not src.exists():continue
    ref=read(framefile(local(a.ref),f));cur=read(src)
    assert ref.dtype==cur.dtype==np.uint8
    h,w=ref.shape[:2]
    assert abs(cur.shape[1]/cur.shape[0]-w/h)<.005
    if cur.shape[1]<w:ref=cv2.resize(ref,(cur.shape[1],cur.shape[0]),interpolation=cv2.INTER_AREA)
    elif cur.shape!=ref.shape:cur=cv2.resize(cur,(w,h),interpolation=cv2.INTER_AREA)
    sy0,g0=summary(ref);sy1,g1=summary(cur)
    sm=np.mean(cv2.absdiff(cv2.blur(ref,(11,11)),cv2.blur(cur,(11,11))),axis=2)
    rows[f]=dict(ref=sy0,now=sy1,mae_coarse=round(float(sm.mean()),3),
        p95_coarse=round(float(np.percentile(sm,95)),3),changed_areas=round(float((sm>15).mean()),4))
    imgs.append(np.hstack([cv2.resize(v,(480,270),interpolation=cv2.INTER_AREA) for v in [ref,cur]]))
    print(f,ref.shape,rows[f])
if imgs:
    dest=local(a.dest);png(dest/'comparison.png',np.vstack(imgs));jsonfile(dest/'comparison.json',rows)
