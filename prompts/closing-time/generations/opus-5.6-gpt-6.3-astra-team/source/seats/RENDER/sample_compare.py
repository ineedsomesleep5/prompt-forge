"""Director's 4 x 3 comparison. Full-resolution crops are never resampled."""
from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
p=argparse.ArgumentParser()
p.add_argument('--base',default='bench/prodtest')
p.add_argument('--out',default='board/render_tests')
args=p.parse_args()
root=local(args.base)
out=local(args.out);out.mkdir(parents=True,exist_ok=True)
caps=[48,96,144,192]
locations={190:[(440,625),(550,70),(295,260)],480:[(1120,430),(960,740),(535,115)],960:[(430,215),(1090,590)],1300:[(556,630),(710,140)]}
def path(n,f,kind='clean'):
    return framefile(root/f's{n}'/kind,f,'json' if kind=='records' else 'png')
def luma(n,f):
    return cv2.cvtColor(read(path(n,f)),cv2.COLOR_RGB2GRAY)
def map_to_previous(a,b):
    small=lambda im:cv2.resize(im,(WIDTH//3,HEIGHT//3),interpolation=cv2.INTER_AREA)
    flow=cv2.calcOpticalFlowFarneback(small(b),small(a),None,.5,5,23,3,5,1.2,0)
    m=cv2.resize(flow,(WIDTH,HEIGHT))*3
    m[:,:,0]+=np.arange(WIDTH,dtype='float32')[None,:]
    m[:,:,1]+=np.arange(HEIGHT,dtype='float32')[:,None]
    return m
def warp(a,m):return cv2.remap(a,m,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def table(first,choices):
    fs=range(first,first+3);top=max(choices)
    ref=[luma(top,f) for f in fs]
    flat=[];flow=[None]
    for i,y in enumerate(ref):
        k=np.ones((5,5),'uint8')
        flat.append((y>=5)&(y<=100)&((cv2.dilate(y,k)-cv2.erode(y,k))<=16))
        if i:flow.append(map_to_previous(ref[i-1],y))
    report={}
    for n in choices:
        times=[];deltas=[];reg=[];cold=[]
        for i,f in enumerate(fs):
            meta=json.loads(path(n,f,'records').read_text())
            times.append(meta['render_sec'])
            if f==frange(meta['request'])[0]:cold.append(f)
            y=luma(n,f)
            if n!=top:deltas.append(cv2.absdiff(y,ref[i])[flat[i]])
            if i:
                d=cv2.absdiff(warp(last,flow[i]),y)
                m=flat[i]&(cv2.absdiff(warp(ref[i-1],flow[i]),ref[i])<=8)
                reg.append(d[m])
            last=y
        rg=np.concatenate(reg);ds=np.concatenate(deltas) if deltas else None
        report[n]={'seconds':times,'startup_frames':cold,'median_s':float(np.median(times)),
                  'dark_diff_avg':round(float(ds.mean()),3) if ds is not None else None,
                  'dark_diff_p95':round(float(np.percentile(ds,95)),1) if ds is not None else None,
                  'temporal_avg':round(float(rg.mean()),3),'temporal_p95':round(float(np.percentile(rg,95)),1),'valid_pixels':int(len(rg))}
    return report
def sheet(first,choices,kind,x,y,label):
    w,h=420,264
    rows=[]
    for frame in range(first,first+3):
        row=[]
        for n in choices:
            im=read(path(n,frame,kind));crop=im[y:y+h,x:x+w].copy()
            row.append(crop)
        rows.append(np.hstack(row))
    bar=np.full((34,w*len(choices),3),24,np.uint8)
    for i,n in enumerate(choices):
        cv2.putText(bar,f'{n} spp    f{first}-{first+2}    {kind}',(i*w+12,23),cv2.FONT_HERSHEY_SIMPLEX,.5,(231,231,231),1,cv2.LINE_AA)
    png(out/f'compare_{first}_{label}_{kind}.png',np.vstack([bar]+rows))
def main():
    records={}
    for first,patches in locations.items():
        choices=[n for n in caps if all(path(n,i,'grade').is_file() for i in range(first,first+3))]
        if len(choices)<2:continue
        r=table(first,choices);records[first]=r
        for j,(x,y) in enumerate(patches):
            for kind in ['clean','grade']:sheet(first,choices,kind,x,y,j+1)
        print(first,{n:(d['seconds'],d['temporal_avg'],d['dark_diff_avg']) for n,d in r.items()})
    jsonfile(out/'sample_measurements.json',records)
if __name__=='__main__':main()
