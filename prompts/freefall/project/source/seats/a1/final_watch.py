"""A1 manual picture review. Read A3's completed, graded PNGs and make contact
sheets. Identical names are rechecked if A3 produces newer replacement frames.
Run on demand, not a continuous process.
"""
import sys,os,math,json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:
    os.environ[key]='1'
sys.path[:0]=[str(root/'common')]
import freefall_common as fc
fc.low_priority()
import numpy as np,cv2
cv2.ocl.setUseOpenCL(False)
cv2.setNumThreads(1)
src=root/'frames/finished'
target=root/'review/a1/final'
target.mkdir(exist_ok=True,parents=True)
groups=[(1,170),(337,440),(171,336),(441,720)]
def scan():
    paths={int(p.stem):p for p in src.glob('*.png') if p.stem.isdecimal()}
    print('Published pictures',len(paths))
    for start,end in groups:
        got=[j for j in range(start,end+1) if j in paths]
        if got:print(start,end,len(got),'last',got[-1])
    return paths

def sheet(paths,ids,key,width=256,cols=6):
    H=round(width*9/16)
    rows=math.ceil(len(ids)/cols)
    out=target/(key+'.jpg')
    if out.exists() and out.stat().st_mtime_ns>=max(paths[i].stat().st_mtime_ns for i in ids):return
    canvas=np.full((rows*(H+18),cols*(width+2),3),10,np.uint8)
    index=[]
    for n,i in enumerate(ids):
        im=cv2.imread(str(paths[i]),cv2.IMREAD_COLOR)
        if im is None:raise ValueError(paths[i])
        pic=cv2.resize(im,(width,H),interpolation=cv2.INTER_AREA)
        y=n//cols*(H+18)
        x=n%cols*(width+2)
        canvas[y:y+H,x:x+width]=pic
        cv2.putText(canvas,f'{i:04}',(x+2,y+H+14),cv2.FONT_HERSHEY_SIMPLEX,.42,(213,214,217),1,cv2.LINE_AA)
        gray=cv2.cvtColor(pic,cv2.COLOR_BGR2GRAY)
        q=np.percentile(gray,[10.,50.,90.,98.])
        edge=cv2.Laplacian(gray,cv2.CV_32F).std()
        white=np.mean(gray>=244)*100.
        index.append([i,*q,gray.mean(),white,edge])
    cv2.imwrite(str(out),canvas,[cv2.IMWRITE_JPEG_QUALITY,96])
    a=np.array(index)
    np.savetxt(target/(key+'.csv'),a,fmt=['%d']+['%.3f']*7,delimiter=',',header='frame,p10,p50,p90,p98,mean,white_pct,edge',comments='')
    print('Ready',out.name,ids[0],ids[-1])
    if len(ids)<3:return
    # Candidate isolated fluctuations for manual verification. The before
    # and after pictures must agree in direction for a peak to be relevant.
    for name,col,sensitivity in [('luma',5,10.),('hot',6,3.5),('focus',7,5.)]:
        diff=a[1:-1,col,None]-np.stack([a[:-2,col],a[2:,col]],1)
        outliers=(abs(diff).min(1)>sensitivity)&(diff[:,0]*diff[:,1]>0)
        if np.any(outliers):
            print(name,'candidates',a[1:-1,0][outliers].astype(int).tolist())

def main():
    paths=scan()
    for a,b in groups:
        for first in range(a,b+1,40):
            last=min(first+39,b)
            ids=list(range(first,last+1))
            if all(i in paths for i in ids):
                sheet(paths,ids,f'f{first:04d}-{last:04d}',cols=6,width=244)
    for a in (170,336,440):
        ids=list(range(a-4,a+6))
        if all(i in paths for i in ids):sheet(paths,ids,f'join{a}',cols=5,width=321)
    alerts=root/'frames/raw/_alerts.json'
    if alerts.is_file():
        print('A3 alert exists',str(alerts))
    progress=root/'frames/raw/_progress.json'
    if progress.is_file():
        data=json.loads(progress.read_bytes())
        print('Progress',{k:data.get(k) for k in ['last','film_remaining','mean','eta','film_eta','alerts']})
if __name__=='__main__':main()

