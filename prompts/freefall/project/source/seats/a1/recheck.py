"""Only the revised dives, explosion, or the adjoining frames. No film edits."""
from pathlib import Path
import numpy as np,cv2,sys,argparse,math,re
cv2.setNumThreads(3)
ap=argparse.ArgumentParser()
ap.add_argument('source',help='relative to production root')
ap.add_argument('dest',help='new directory in review/a1')
ap.add_argument('section',choices=['dive','freeze','contact','ghost','seams'])
ap.add_argument('--width',type=int,default=302)
ap.add_argument('--start',type=int,default=0)
ap.add_argument('--end',type=int,default=720)
ap.add_argument('--prefix',default='')
ap.add_argument('--no-base',action='store_true')
ap.add_argument('--all',action='store_true',help='view every frame in this range supplied by the shot artist')
args=ap.parse_args()
root=Path(__file__).resolve().parents[2]
output=root/'review'/'a1'/args.dest
output.mkdir(exist_ok=True,parents=True)
active=root/args.source
seed=root/'review/o1/b2full'

def fnum(p):
    m=re.search(r'(\d+)$',p.stem)
    return int(m.group(1)) if m else 0

pool={fnum(p):p for p in active.glob(args.prefix+'*') if p.is_file() and p.suffix.lower() in ('.jpg','.png','.jpeg')}
pool={k:v for k,v in pool.items() if args.start<=k<=args.end}
if args.section=='dive':
    req=[[j for j in range(171,229) if j%4==1],list(range(229,258)),[j for j in range(258,337) if j%4==1]]
elif args.section=='freeze':
    req=[[j for j in range(500,605) if j%4==1],list(range(605,611))]
elif args.section=='contact':
    req=[list(range(440,481))]
elif args.section=='ghost':
    req=[list(range(635,661))]
else:
    req=[list(range(k-8,k+9))for k in [171,336,500,610]]
if args.all and args.section=='dive':
    req=[[j for j in range(a,b+1) if j in pool] for a,b in [(171,202),(203,228),(229,257),(258,297),(298,336)]]
if args.all and args.section=='freeze':
    req=[[j for j in range(a,b+1) if j in pool] for a,b in [(500,539),(540,579),(580,610)]]
pages=[]
missing=[]
for group in req:
    ready=[]
    for f in group:
        x=pool.get(f)
        if x is not None:
            ready.append((f,x,'new'))
        elif args.section=='seams' and not args.no_base:
            y=seed/f'{f:04d}.jpg'
            if y.is_file() and f!=631:
                ready.append((f,y,'base'))
        else:
            missing.append(f)
    if not ready: continue
    n=len(ready)
    k=math.ceil(n/20)
    for ix in range(k):
        pages.append(ready[round(ix*n/k):round((ix+1)*n/k)])
guide=[]
for idx,page in enumerate(pages,1):
    cols=5; w=args.width; h=round(w*9/16)
    canvas=np.zeros((math.ceil(len(page)/cols)*(h+20),cols*(w+2),3),dtype=np.uint8)
    name=f'{args.section}{idx:02d}.jpg'
    status=[]
    for i,(j,p,source) in enumerate(page):
        img=cv2.imread(str(p))
        if img is None:continue
        x,y=(i%cols)*(w+2),(i//cols)*(h+20)
        canvas[y:y+h,x:x+w]=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
        label=str(j)+(' old' if source=='base' else '')
        status.append(label)
        cv2.putText(canvas,label,(x+3,y+h+15),cv2.FONT_HERSHEY_SIMPLEX,.46,(196,212,214) if source=='new' else (93,177,230),1,cv2.LINE_AA)
    cv2.imwrite(str(output/name),canvas,[cv2.IMWRITE_JPEG_QUALITY,95])
    guide.append(name+'    '+' '.join(status))
text='\n'.join(guide)+'\nmissing '+str(missing)
(output/(args.section+'.txt')).write_text(text)
print(text)

