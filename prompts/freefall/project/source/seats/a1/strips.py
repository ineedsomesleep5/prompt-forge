"""A1's review utility. Never generates or rewrites film frames.
python seats/a1/strips.py b2 [--draft] [--part 1-4] [--even-ending]
"""
from pathlib import Path
import argparse,math
import cv2
import numpy as np
cv2.setNumThreads(3)
ap=argparse.ArgumentParser()
ap.add_argument('source',nargs='?',default='b2')
ap.add_argument('--part',default='1-9')
ap.add_argument('--draft',action='store_true')
ap.add_argument('--even-ending',action='store_true',help='B2 switches to even numbers at 632. Include every available ending frame.')
ap.add_argument('--width',type=int,default=352)
cfg=ap.parse_args()
root=Path(__file__).resolve().parents[2]
source=root/'review'/'o1'/cfg.source
target=root/'review'/'a1'/cfg.source
target.mkdir(parents=True,exist_ok=True)
parts=[(1,84,4),(85,110,1),(111,228,4),(229,257,1),(258,439,4),
       (440,480,1),(481,604,4),(605,630,1),(631,720,4)]
lo,hi=[int(s) for s in cfg.part.split('-')]
missing=[]
allframes=[]
index=[]
imgs=[]
stat=[]
for k,(start,end,stride) in enumerate(parts,1):
    seq=[j for j in range(start,end+1) if stride==1 or j%4==1]
    if end==720 and cfg.even_ending:
        seq=list(range(632,721,2))
    elif end==720:
        seq.append(719)
        if (source/'0720.jpg').exists():
            seq.append(720)
    if cfg.draft:seq=[j for j in seq if j%2]
    allframes+=seq
    if not lo<=k<=hi:continue
    w=cfg.width
    h=round(w*9/16)
    cols=5
    rows=4
    capacity=cols*rows
    count=max(1,math.ceil(len(seq)/capacity))
    pages=np.array_split(seq,count)
    for page,chunk in enumerate(pages,1):
        canvas=np.zeros((math.ceil(len(chunk)/cols)*(h+21),cols*(w+2),3),dtype='uint8')
        good=True
        for i,num in enumerate(chunk):
            f=source/f'{num:04d}.jpg'
            img=cv2.imread(str(f),cv2.IMREAD_COLOR) if f.is_file() else None
            if img is None:
                missing.append(int(num))
                good=False
                continue
            xy=((i%cols)*(w+2),(i//cols)*(h+21))
            x,y=xy
            a=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
            lum=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
            l50,l95,l99=np.percentile(lum,[50,95,99])
            stat.append((num,np.mean(lum),l50,l95,l99,(lum>244).mean()*100,cv2.Laplacian(lum,cv2.CV_32F).std()))
            canvas[y:y+h,x:x+w]=a
            cv2.putText(canvas,str(num),(x+2,y+h+15),cv2.FONT_HERSHEY_SIMPLEX,.46,(207,212,220),1,cv2.LINE_AA)
        name=f'p{k:02d}-{page}.jpg'
        if good:
            cv2.imwrite(str(target/name),canvas,[cv2.IMWRITE_JPEG_QUALITY,96])
            index.append(f'{name}  '+' '.join(str(x) for x in chunk))
    print('range',start,end,'frames',len(seq),flush=True)
required=set(range(1,631 if cfg.even_ending else 721,4))|set(range(85,111))|set(range(229,258))|set(range(440,481))|set(range(605,631))
if cfg.even_ending:required.update(range(632,721,4))
if not cfg.draft:
    assert required.issubset(allframes)
    assert max(np.diff(allframes))<=4
print('source',source,'proof',target,'seen',len(stat),'required total',len(required))
print('missing',len(missing),missing[:50])
print('complete strips',len(index))
print('\n'.join(index))
(target/'index.txt').write_text('\n'.join(index)+'\nmissing: '+repr(missing))
if stat:
    lines=np.asarray(stat)
    np.savetxt(target/'stats.csv',lines,fmt=['%d']+['%.4f']*6,delimiter=',',header='frame,mean,P50,P95,P99,near_white_pct,edge',comments='')
    for idx in (1,5,6):
        dif=np.abs(np.diff(lines[:,idx]))/np.diff(lines[:,0])
        print('largest transitions',idx,[(int(lines[q,0]),int(lines[q+1,0]),round(float(dif[q]),2)) for q in np.argsort(dif)[-8:][::-1]])
if missing:raise SystemExit(2)

