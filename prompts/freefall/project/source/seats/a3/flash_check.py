"""Secondary screen of decoded video for recurring flashes in one screen area.
Only an engineering review of this picture. Not a medical or broadcast certification.
"""
from a3io import *
import subprocess, argparse
from collections import deque

class Screen:
    def __init__(self):
        self.previous=deque(maxlen=3)
        self.directions=[deque(),deque()]
        self.all_frames=[]
        self.fail=[]
        self.maximum=[0.,0.]
        self.fluctuation=0.
        self.prior=None

    def add(self,n,luma,red):
        row={'frame':n}
        # Preserve both positive and negative changes separately. Sweeping across a
        # bright facet often darkens the old area while brightening a new one.
        for k,(name,value) in enumerate((('luma',luma),('red',red))):
            if not self.previous:continue
            signs=self.directions[k]
            while signs and signs[0][0]<=n-24:signs.popleft()
            hi=np.zeros(value.shape,dtype=bool)
            lo=np.zeros_like(hi)
            for old in self.previous:
                a=old[k]
                hi|=((value-a>.10)&(a<.8))
                lo|=((a-value>.10)&(value<.8))
            plus=float(hi.mean())
            minus=float(lo.mean())
            # A paired flash needs a preceding opposite transition on the same
            # pixels. Do not double-count a ramp by pairing overlapping ramps.
            ups,downs=0.,0.
            for delta,old in enumerate(reversed(self.previous),1):
                a=old[k]
                up=((value-a>.10)&(a<.8))
                dn=((a-value>.10)&(value<.8))
                # n-delta is the middle sample. Compare against the actual
                # earlier area captured by each retained transition.
                for num,before,after in reversed(signs):
                    if num>n-delta:continue
                    if n-num>6:break
                    ups=max(ups,float((up&after).mean()))
                    downs=max(downs,float((dn&before).mean()))
            common=max(ups,downs)
            self.maximum[k]=max(self.maximum[k],common)
            row[name]={'up':round(plus,5),'down':round(minus,5),'return_up':round(ups,5),'return_down':round(downs,5)}
            signs.append((n,hi,lo))
        m=float(luma.mean())
        row['mean']=round(m,6)
        if self.prior is not None:self.fluctuation=max(self.fluctuation,abs(m-self.prior))
        self.prior=m
        self.previous.append((luma,red))
        self.all_frames.append(row)

    def summary(self):
        result={}
        for k,label in enumerate(('luma','red')):
            events=[]
            for row in self.all_frames[1:]:
                measures=row[label]
                if max(measures['return_up'],measures['return_down'])<.25:continue
                sign=1 if measures['return_up']>measures['return_down'] else -1
                if not events or events[-1][1]!=sign:events.append([row['frame'],sign])
            # First completed reversal already implies two transitions. Seven
            # alternating returns in 24 frames would allow four flashes.
            windows=[n for n,sgn in events if sum(n<=m<n+24 for m,_ in events)>=7]
            result[label]=dict(max_same_area_reversal=round(self.maximum[k],6),
                             returns_over_25pct=events,suspect_windows=windows)
            self.fail+=windows
        result['flagged']=sorted(set(self.fail))
        result['max_delta_display_linear_mean']=round(self.fluctuation,6)
        result['frames']=len(self.all_frames)
        return result

def test():
    uniform=np.ones((50,80),'f')
    for pulse in (0,1,2):
        s=Screen()
        for n in range(1,49):
            value=uniform*(.1 if n%6<3 else .55)
            s.add(n,value if pulse==1 else uniform*.1,value if pulse==2 else uniform*0)
        ans=s.summary()
        assert bool(ans['flagged'])==bool(pulse),ans
    print('PASS static field, four luminance flashes and four red flashes per second')

def run(path,out):
    test()
    cmd=[FFMPEG,'-nostdin','-v','error','-xerror','-threads','5','-i',str(path),'-an','-filter_threads','2',
         '-vf','scale=480:270:in_range=tv:out_range=full:in_color_matrix=bt709:flags=area+accurate_rnd+full_chroma_int,format=rgb24',
         '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    scan=Screen()
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=4000000) as p:
        for n in range(1,721):
            frame=np.frombuffer(p.stdout.read(480*270*3),'u1').reshape(270,480,3)
            linear=(frame.astype('f')/255.)**2.2
            y=cv2.transform(linear,np.array([[.2126,.7152,.0722]],'f'))
            red=np.maximum(0.,linear[...,0]-linear[...,1]-linear[...,2])
            scan.add(n,y,red)
        assert not p.stdout.read() and not p.wait()
    result=scan.summary()
    result.update(sha256=sha(path),size=[480,270])
    print(str(result)[:1000])
    save_json(out,dict(summary=result,details=scan.all_frames))
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=local)
    p.add_argument('report',type=local)
    a=p.parse_args()
    run(a.video,a.report)