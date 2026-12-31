"""Review 12-frame runs through the common tone curve. No image processing on the film.
Run with python seats/a2/qc.py <benchmark id>. Canonical inputs are the EXR-derived
PNG proofs created in bench.py, one per delivered frame.
"""
import sys, csv, os, json
from pathlib import Path
import itertools
import numpy as np
import cv2
cv2.setNumThreads(3)
if sys.platform=='win32':
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
D=Path(__file__).resolve().parent

def contact(imgs,ids,dst,detail=False,cols=4,centroid=(.50,.50),w=320,h=180):
    rows=(len(ids)+cols-1)//cols
    sheet=np.zeros((rows*(h+25),cols*w,3),np.uint8)
    for i,(img,n) in enumerate(zip(imgs,ids)):
        a,b=divmod(i,cols);y=a*(h+25);x=b*w
        if detail:
            H,W=img.shape[:2]
            cx=max(0,min(W-w,int(W*centroid[0]-w*.5)))
            cy=max(0,min(H-h,int(H*centroid[1]-h*.5)))
            cropped=img[cy:cy+h,cx:cx+w]
        else:cropped=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
        sheet[y:y+h,x:x+w]=cropped
        cv2.putText(sheet,str(n),(x+7,y+h+18),cv2.FONT_HERSHEY_DUPLEX,.47,(196,191,178),1,cv2.LINE_AA)
    return cv2.imwrite(str(dst),sheet)

def analyze(path,rows):
    ids=[int(row['frame']) for row in rows]; prefix='%s_%d'%(path.name,ids[0])
    report=D.parents[1]/'review'/'a2'
    report.mkdir(parents=True,exist_ok=True)
    imgs=[cv2.imread(str(path/('%04d.png'%n))) for n in ids]
    if any(x is None for x in imgs):raise RuntimeError('Missing proofs: run bench.py from the queue first')
    speed=np.array([float(r['total']) for r in rows])
    H,W=imgs[0].shape[:2]
    contact(imgs,ids,report/(prefix+'.png'))
    contact(imgs,ids,report/(prefix+'_cut.png'),True,centroid=(.51,.51) if ids[0]<445 else (.52,.59))
    lum=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in imgs]
    yy,xx=np.indices((H,W),np.float32); grid=np.dstack((xx,yy))
    cy=slice(H//5,H*4//5);cx=slice(W//5,W*4//5)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    stats=[]
    def flow(i,j):
        a,b=[cv2.resize(lum[k],(W//2,H//2),interpolation=cv2.INTER_AREA) for k in (i,j)]
        return 2*cv2.resize(dis.calc(a,b,None),(W,H),interpolation=cv2.INTER_LINEAR)
    def warp(img,uv):
        return cv2.remap(img,uv,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    fw=[flow(i,i+1) for i in range(len(ids)-1)]
    bw=[flow(i+1,i) for i in range(len(ids)-1)]
    for i,(n,y) in enumerate(zip(ids,lum)):
        l=y.astype(np.float32)
        lap=np.abs(cv2.Laplacian(l,cv2.CV_32F))
        grad=cv2.magnitude(cv2.Sobel(l,cv2.CV_32F,1,0),cv2.Sobel(l,cv2.CV_32F,0,1))*.125
        r=dict(frame=n,speed=float(speed[i]),Y_mean=l.mean(),Y_p99=np.percentile(l,99),Y_hot_pct=(l>235).mean()*100,
               grad95=np.percentile(grad[cy,cx],95),lap95=np.percentile(lap[cy,cx],95))
        if i>0:r['dY']=abs(float(l.mean())-float(lum[i-1].mean()))
        if 0<i<len(ids)-1:
            # Reject occlusions and ambiguous motion by checking both round trips.
            right=grid+fw[i];left=grid+bw[i-1]
            a=fw[i]+warp(bw[i],right)
            b=bw[i-1]+warp(fw[i-1],left)
            good=(np.sum(a*a,2)<1.5**2)&(np.sum(b*b,2)<1.5**2)
            good[:4]=False;good[-4:]=False;good[:,:4]=False;good[:,-4:]=False
            y1=warp(lum[i+1].astype(np.float32),right);y0=warp(lum[i-1].astype(np.float32),left)
            residual=np.abs(l-.5*(y1+y0))
            # Very bright one-frame excursions with no bright neighbour within two
            # pixels on either side. A rotating mirror may do this legitimately.
            peers=cv2.dilate(np.maximum(y1,y0),np.ones((5,5),np.uint8))
            isolated=good&(l>229)&(peers<98)
            singleton=int(isolated.sum())
            r['isolated_per_mp']=singleton*1.e6/(H*W)
            r['isolated_hot_pct']=100*singleton/max(1,(good&(l>229)).sum())
            flat=good&(cv2.dilate(grad,np.ones((5,5),np.uint8))<4.)
            edge=good&(grad>9.)
            re=lambda m: np.percentile(residual[m],95) if m.any() else np.nan
            r.update(valid=good.mean(),flat=flat.mean(),edge=edge.mean(),flat95=re(flat),edge95=re(edge),all95=re(good))
        stats.append({k:round(float(v),4) for k,v in r.items()})
    with (report/(prefix+'_stats.csv')).open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=sorted(set().union(*(set(r.keys()) for r in stats))))
        w.writeheader();w.writerows(stats)
    print(prefix,ids[-1],'n',len(ids),'spp',rows[0]['samples'],'avg',round(speed.mean(),3),'max',speed.max(),'steady',round(speed[1:].mean(),3) if len(ids)>1 else 0)
    for k in ('Y_mean','Y_p99','Y_hot_pct','dY','grad95','lap95','valid','flat','edge','flat95','edge95','all95','isolated_per_mp','isolated_hot_pct'):
        values=[r[k] for r in stats if k in r]
        if values:print(' ',k,'mean',round(np.mean(values),3),'range',min(values),max(values))
    return stats

if __name__=='__main__':
    p=D/'benchmark'/sys.argv[1]
    with (p/'timings.csv').open() as f:rows=list(csv.DictReader(f))
    for _,rs in itertools.groupby(enumerate(rows),key=lambda i:int(i[1]['frame'])-i[0]):
        run=[r for _,r in rs]
        if len(run)>1:analyze(p,run)
