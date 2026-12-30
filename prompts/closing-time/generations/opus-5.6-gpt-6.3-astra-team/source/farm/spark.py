"""Single and short bright-patch transients in consecutive graded frames.
For inspection, independent from the relative, whole-frame join and flash checks.
"""
from imaging import *
import argparse,collections
def luma(p):
    im=read(p)
    if im.dtype!=np.uint8 or im.shape!=(1080,1920,3):raise ValueError(p)
    # 4x4 area mean followed by 20x20 box average, evaluated every 4 pixels.
    v=cv2.transform(cv2.resize(im,(480,270),interpolation=cv2.INTER_AREA),np.float32([[.2126,.7152,.0722]]))
    return cv2.blur(v,(5,5))
def measure(v,motion=0):
    def upper(i,d):
        radius=max(1+d,int(np.ceil(d*motion*.25))+1)
        return cv2.dilate(v[i],np.ones((2*radius+1,)*2,np.uint8))
    dip=np.minimum.reduce([np.maximum(upper(2-d,d),upper(2+d,d)) for d in (1,2)])
    excess=cv2.subtract(v[2],dip)
    _,mx,_,(x,y)=cv2.minMaxLoc(excess)
    center=v[2][y,x]
    return dict(x=int(x*4+2),y=int(y*4+2),peak20=int(center),lift=int(mx),area=int(np.count_nonzero(excess>35)*16),
                moon=int(np.max(v[2][204:247,30:112])))
def main():
    p=argparse.ArgumentParser()
    p.add_argument('source');p.add_argument('report');p.add_argument('--frames',default='1-1440');p.add_argument('--follow',action='store_true');p.add_argument('--idle',type=int,default=14400)
    p.add_argument('--moves',help='Also evaluate brightness spikes after allowing for estimated 90th percentile pan displacement')
    a=p.parse_args();source=local(a.source);dest=local(a.report)
    motion=json.loads(local(a.moves).read_text())['frames'] if a.moves else None
    fs=frange(a.frames);rows={};observed={};last=time.monotonic();events=event_map()
    while True:
        signatures={}
        for f in fs:
            try:st=framefile(source,f).stat();signatures[f]=[st.st_mtime_ns,st.st_size]
            except FileNotFoundError:pass
        ready={f for f in signatures if all(k in signatures for k in range(f-2,f+3))}
        modified=set(rows)-ready
        for f in modified:rows.pop(f);observed.pop(f)
        cache={}
        for f in sorted(ready):
            ids=range(f-2,f+3);sig=[signatures[k] for k in ids]
            if observed.get(f)==sig:continue
            for k in ids:
                if k not in cache:cache[k]=luma(framefile(source,k))
            rows[f]={'frame':f,**measure([cache[k] for k in ids]),'cue':events.get(f,[])}
            if motion:
                speed=max(motion.get(str(i),[0,0,0,0])[-1] for i in range(f-1,f+3))
                rows[f]['motion_allowance']=speed
                rows[f]['after_allowance']=measure([cache[k] for k in ids],speed)
            observed[f]=sig;modified.add(f)
            cache={k:v for k,v in cache.items() if k>=f-1}
        if modified:
            last=time.monotonic()
            top=sorted(rows.values(),key=lambda x:x['lift'],reverse=True)
            out=dict(time=utc(),frames=len(rows),top=top[:20],rows=dict(sorted(rows.items())))
            if motion:
                best=sorted(rows.values(),key=lambda x:x['after_allowance']['lift'],reverse=True)[:20]
                out['moving_peaks']=best
                print('WITH MOTION',[(r['frame'],r['after_allowance']['lift'],r['after_allowance']['area']) for r in best[:8]],flush=True)
            jsonfile(dest,out)
            print(utc(),len(rows),'top',[(r['frame'],r['lift'],r['area']) for r in top[:5]],flush=True)
        if not a.follow or len(rows)==len(fs)-4 or time.monotonic()-last>a.idle:break
        time.sleep(9)
if __name__=='__main__':main()
