"""Project sound onto O1's camera. Real field recordings, stereo IR and sample-accurate automation."""
from dsp import *
import freefall_common as fc
from scipy.spatial.transform import Rotation

FILM_FRAMES=np.arange(1,721)
def ramp(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def line(start,n,keys,smooth=False):
    xx=start+np.arange(n)/SPF
    x,y=np.array(keys,dtype=float).T
    t=np.interp(xx,x,np.arange(len(x)))
    if smooth:t=np.floor(t)+ramp(t-np.floor(t))
    return np.interp(t,np.arange(len(y)),y).astype('f')
def span(a,b):return at(b)-at(a)
def db_line(a,b,keys):return amp(line(a,span(a,b),keys,True)).astype('f')
def exp_curve(x):return np.power(10.,np.asarray(x)/20.)

class Take:
    def __init__(self,fall=ROOT,burst=ROOT,dive=None,ending=None):
        self.records={}
        self.events={}
        def read(p):
            raw=p.read_bytes()
            self.records[p.relative_to(ROOT).as_posix()]=hashlib.sha256(raw).hexdigest()
            return json.loads(raw.decode('utf-8-sig'))
        dive=burst if dive is None else dive
        ending=burst if ending is None else ending
        self.ranges=[(1,170,fall),(171,336,dive),(337,599,burst),(600,720,ending)]
        self.camera_order=[]
        cam=[]
        for lo,hi,root in self.ranges:
            path=root/'layout/camera.json'
            self.camera_order.append([lo,hi,path.relative_to(ROOT).as_posix()])
            cam.extend(read(path)['frames'][lo-1:hi])
        self.hero=read(ending/'layout/hero.json')
        assert [r['frame'] for r in cam]==list(range(1,721))
        self.world=np.array([r['matrix'] for r in cam])
        self.pos=self.world[:,:3,3]
        self.right=self.world[:,:3,0]
        self.forward=-self.world[:,:3,2]
        self.speed=np.linalg.norm(np.gradient(self.pos,axis=0),axis=1)*24
        self.turn=np.linalg.norm(np.gradient(self.forward,axis=0),axis=1)*24
        self.lens=np.array([r['lens'] for r in cam])
        self.clock=fc.phys(FILM_FRAMES)
        self.multiplier=fc.rate(FILM_FRAMES)
        self.records['common/freefall_common.py']=sha(fc.__file__)
        for folder in [burst/'layout',burst/'seats/o2',burst/'seats/o2/cache']:
            path=folder/'events.json'
            if path.exists():
                self.events=read(path)
                print('O2 event file',path,flush=True)
                break
        if self.events:
            ordered=[]
            self.inputs_by_range={}
            for lo,hi,root in self.ranges:
                doc=self.events if root==burst else read(root/'seats/o2/events.json')
                self.inputs_by_range[f'{lo}-{hi}']=doc['cache']
                ordered.extend(entry for entry in doc['events'] if lo<=entry['frame']<hi+1)
                if lo==600 and ending!=burst:
                    master=self.events['per_half_frame']
                    change=doc['per_half_frame']
                    if master['frame']!=change['frame']:raise ValueError('Impact curves do not line up')
                    pivot=int(np.searchsorted(master['frame'],lo))
                    for k in master:master[k][pivot:]=change[k][pivot:]
            self.events['events']=sorted(ordered,key=lambda e:e['frame'])
        self.lamps=[]
        self.cues=[]
        self.markers=dict(ping1=63,ping2=74,ping3=85,snap=97,breath=229,breath_end=257,chip=202,
             finial=341,reveal=385,power=418,touch=447,suspend=540,resume=612,rock=626,
             enter=650,bounce=655,skid=661,spin=672,stop=685)
        self.hits=[]
        from audio_motion import track_motion
        track_motion(self,burst,ending)
        import sync_events
        sync_events.apply(self)
        self.load_events()
        table=np.column_stack([FILM_FRAMES,self.clock,self.multiplier,self.pos,self.speed,self.turn,self.lens])
        np.savetxt(QC/'camera_audio.csv',table,delimiter=',',header='frame,physical_time,rate,x,y,z,camera_speed,turn_rate,lens_mm',
                   comments='',fmt=['%d']+['%.7f']*(table.shape[1]-1))
    def load_events(self):
        if not self.lamps:
            rng=np.random.default_rng(61)
            for high,low,qty,r,z in [(453,466,24,2.10,1.35),(468,483,16,1.5,2.20),(484,504,12,.95,3.),(502,520,8,.5,3.8)]:
                for k in range(qty):
                    u=rng.uniform(0.,2*np.pi)
                    self.lamps.append((rng.uniform(high,low),np.array([r*np.cos(u),r*np.sin(u),z])))
    def pan(self,f,pos,close=.77):
        # Positive X in camera space is the right loudspeaker.
        frame=np.asarray(f)
        def curve(a):
            return np.stack([np.interp(frame,FILM_FRAMES,row) for row in a.T],-1)
        vec=np.asarray(pos)-curve(self.pos)
        width=np.sum(curve(self.right)*vec,axis=-1)/np.maximum(np.linalg.norm(vec,axis=-1),.03)
        return close*np.tanh(width*1.6)
    def field(self,start,n,attr):
        return np.interp(start+np.arange(n)/SPF,FILM_FRAMES,getattr(self,attr)).astype('f')
    def timing(self,f,n,mult=1.,power=1.):
        # Unit exponent follows physical time exactly. An additional, higher register
        # uses a compressed pitch range to preserve the glass over very slow movement.
        fr=f+np.arange(n)/SPF
        if power==1.:
            elapsed=np.diff(fc.phys(np.r_[f-1./SPF,fr]))
            return np.maximum(elapsed*SR*mult,1.e-5)
        return mult*fc.rate(fr)**power
    def strike(self,bus,name,frame,key,offset,duration,level,speed=1.,pan=0.,lo=65,hi=12500,
               attack=.00045,release=.055,decay=0.,width=.63,trace=True):
        n=min(ns(duration),N-at(frame))
        if n<=0:raise ValueError(f'Past film end {name}')
        y=clip(key,offset,n,speed,lo,hi)
        shape=np.exp(np.linspace(0.,-decay,n,dtype='f')) if decay else 1.
        if trace:
            tmp=np.zeros((n,2),dtype='f')
            place(tmp,0,y,level,pan,width,attack,release,shape,peak=True)
            envelope=np.max(abs(tmp),axis=1)
            peak=np.argmax(envelope)
            onset=np.where(envelope>=.04*envelope[peak])[0][0]
            assert envelope[peak]>1.e-7,(name,key,frame)
            self.cues.append(dict(name=name,frame=round(float(frame),5),sample=at(frame),
                             first_sample=int(at(frame)+onset),delay_frames=round(float(onset)/SPF,4),
                             peak_frame=round(float(frame)+float(peak)/SPF,4),source=key,offset=offset))
            bus[at(frame):at(frame)+n]+=tmp
        else:place(bus,at(frame),y,level,pan,width,attack,release,shape,peak=True)

@lru_cache(8)
def hall_ir(length,cutoff,stretch):
    # Remove excitation/direct arrival at 19 ms. Retain the natural interaural phase and decay.
    ir=clip('hall',.018,ns(length),1./stretch,98,cutoff)
    ir[:ns(.005)]=0.
    fade(ir[ns(.005):],.010,.19)
    return ir/np.sqrt(np.sum(ir*ir)/2.)

def hall(y,wet=.36,length=2.6,cutoff=6900,stretch=1.,delay=.021):
    response=hall_ir(length,cutoff,stretch)
    reflections=np.zeros_like(y)
    d=ns(delay)
    for ch in range(2):
        send=y[:,ch]*.64+y[:,1-ch]*.36
        reflections[d:,ch]=signal.oaconvolve(send,response[:,ch])[:len(y)-d]
    if np.ndim(wet):wet=np.asarray(wet)[:,None]
    # The captured IR has a strong 140 Hz mode. Trim only the low mids in the return.
    bottom=band(reflections,None,270)
    reflections-=.45*bottom
    return y+wet*reflections

def duck(y,keys):
    w=db_line(1,721,keys)
    y*=w[:,None]
    return y
