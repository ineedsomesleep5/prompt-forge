"""Single-threaded temporal QA of real frames inventoried in review2.py.
Use motion-compensated neighbouring frames for ranking, then inspect in context.
The residual is deliberately conservative, and is unreliable at occlusions,
hard moving edges, and in very dark noisy regions. It is never applied to film.
"""
import argparse,json,csv
from pathlib import Path
from functools import lru_cache
import cv2,numpy as np
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
here=Path(__file__).resolve().parent
root=here.parents[1]
p=argparse.ArgumentParser()
p.add_argument('label')
p.add_argument('--top',type=int,default=8)
p.add_argument('--lo',type=int,default=1)
p.add_argument('--hi',type=int,default=1440)
opts=p.parse_args()
folder=here/'tests'/opts.label
assert (here/'tests') in folder.resolve().parents
src={int(f):pair for f,pair in json.loads((folder/'sources.json').read_text()).items()}
dest=folder/'temporal.json'
known={int(f):pair for f,pair in json.loads(dest.read_text()).items()} if dest.is_file() else {}
@lru_cache(maxsize=4)
def read(f):
    path=root/src[f][0]
    assert root in path.resolve().parents and path.stat().st_mtime_ns==src[f][1]
    frame=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
    if frame is None:raise IOError(path)
    return cv2.resize(frame,(288,162),interpolation=cv2.INTER_AREA)
def avg(x):
    return round(float(x.mean()),3)
def peak(diff):
    grid=cv2.blur(diff,(10,10))[6:-6,6:-6]
    _,value,_,(x,y)=cv2.minMaxLoc(grid)
    return [round(float(value),2),int((x+6)*2),int((y+6)*2)]
x,y=np.meshgrid(np.arange(288,dtype='float32'),np.arange(162,dtype='float32'))
def compare(cur,other):
    v=cv2.calcOpticalFlowFarneback(cur,other,None,.5,3,15,3,5,1.2,0)
    mapped=cv2.remap(other,v[:,:,0]+x,v[:,:,1]+y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cur.astype('float32')-mapped
def measure(f):
    a,b,c=read(f-1),read(f),read(f+1)
    u,v=compare(b,a),compare(b,c)
    flash=np.where(u*v>0,np.minimum(np.abs(u),np.abs(v)),0)
    return dict(luma=avg(b),change=avg(cv2.absdiff(b,a)),unexplained=avg(np.abs(u)),step=peak(np.abs(u)),strobe=peak(flash),flash=avg(flash),overall=round(float(b.mean()-.5*(a.mean()+c.mean())),3))
for f in sorted(src):
    if f-1 not in src or f+1 not in src:continue
    sig=[src[s] for s in range(f-1,f+2)]
    if known.get(f,{}).get('images')==sig:continue
    try:known[f]=dict(images=sig,**measure(f))
    except (IOError,AssertionError):print('partial/replaced',f)
dest.write_text(json.dumps(known))
rows=[f for f in sorted(known) if opts.lo<=f<=opts.hi and known[f]['images']==[src.get(s) for s in range(f-1,f+2)]]
with (folder/'temporal.csv').open('w',newline='') as h:
    writer=csv.writer(h)
    writer.writerow(['f','luma','change','residual','max patch','x','y','max flash','x','y','flash','overall'])
    for f in sorted(known):
        if known[f]['images']!=[src.get(s) for s in range(f-1,f+2)]:continue
        a=known[f]
        writer.writerow([f,a['luma'],a['change'],a['unexplained'],*a['step'],*a['strobe'],a['flash'],a['overall']])
print('triplets',len(rows),'identical luma', [f for f in rows if known[f]['change']==0])
for metric in ('overall','strobe','step','flash','unexplained'):
    val=lambda f:known[f][metric]
    rk=lambda f:abs(val(f)[0] if isinstance(val(f),list) else val(f))
    top=sorted(rows,key=rk,reverse=True)[:opts.top]
    print(metric,[(f,val(f)) for f in top])
