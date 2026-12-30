"""Compare short sequences in flat regions with motion registered using dense optical flow."""
from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('--frames',default='1-24');p.add_argument('--tag',default='greybox');p.add_argument('--crops',default='1120,235,400,200;605,10,400,200;45,620,400,200')
args=p.parse_args();src=local(args.folder);frames=frange(args.frames)
crops=[tuple(map(int,s.split(','))) for s in args.crops.split(';')];previous=None;metrics={};sheet=[]
for i,f in enumerate(frames):
    a=read(framefile(src,f));h,w=a.shape[:2]
    if i<4:sheet.append(np.vstack([a[y:y+th,x:x+tw] for x,y,tw,th in crops]))
    cur=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
    small=cv2.resize(cur,(w//3,h//3),interpolation=cv2.INTER_AREA)
    if previous is not None:
        flow=cv2.calcOpticalFlowFarneback(small,old,None,.5,4,21,3,5,1.1,0)
        m=cv2.resize(flow,(w,h))*3
        m[:,:,0]+=np.arange(w,dtype='float32')[None,:]
        m[:,:,1]+=np.arange(h,dtype='float32')[:,None]
        aligned=cv2.remap(previous,m,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        d=cv2.absdiff(cur,aligned)
        high=cv2.dilate(cur,np.ones((7,7),'uint8'));low=cv2.erode(cur,np.ones((7,7),'uint8'))
        dark=(cur>4)&(cur<64)&((high-low)<12)
        item={'mae':round(float(d.mean()),3),'dark_mae':round(float(d[dark].mean()),3) if dark.any() else None,
              'p99_dark':float(np.percentile(d[dark],99)) if dark.any() else None,
              'dark_pixels':int(dark.sum()),'outliers':int(((d>30)&dark).sum())}
        metrics[f]=item
    old=small;previous=cur
png(ROOT/'bench'/(args.tag+'_crops.png'),np.hstack(sheet))
jsonfile(ROOT/'bench'/(args.tag+'_motion.json'),metrics)
for key in ['mae','dark_mae','p99_dark','outliers']:
    vals=[v[key] for v in metrics.values() if v[key] is not None]
    if vals:print(key,'median',np.median(vals),'max',max(vals))
