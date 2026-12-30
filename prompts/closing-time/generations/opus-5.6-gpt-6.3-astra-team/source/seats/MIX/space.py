"""Frame-accurate placement, air loss, travelling PA and listener-zone reverb."""
from scene import *
from room import C
import ctypes as lib, subprocess
from scipy.ndimage import gaussian_filter1d
from time import perf_counter

def load_native():
    # Limit the compiler and its temporary files to this seat.
    p=HERE/'propagate.c'
    dll=HERE/('propagate.dll' if os.name=='nt' else 'propagate.so')
    if not dll.exists() or p.stat().st_mtime_ns>dll.stat().st_mtime_ns:
        subprocess.run(['gcc','-std=c11','-O3','-fno-math-errno','-shared','-o',str(dll),str(p)],
            cwd=HERE,env=dict(os.environ,TEMP=str(HERE),TMP=str(HERE),TMPDIR=str(HERE)),check=True)
    f=lib.CDLL(str(dll)).propagate
    i=lib.c_int
    f32=lib.c_float
    p32=np.ctypeslib.ndpointer(dtype='float32',flags=('C_CONTIGUOUS',))
    p64=np.ctypeslib.ndpointer(dtype='float64',flags=('C_CONTIGUOUS',))
    f.argtypes=[p32,i,i,p64,i,p32,p32,p32,f32,f32]
    f.restype=None
    return f
propagate=load_native()
def screen(v,x,y):
    return ramp(v,x,y)
def ride(knots,t=FRAME_SEC):
    """Smooth dB automation."""
    knots=sorted(knots)
    x,y=np.asarray(knots).T
    j=np.clip(np.searchsorted(x,t,side='right')-1,0,len(x)-2)
    u=smooth((t-x[j])/np.maximum(.001,x[j+1]-x[j]))
    return y[j]+(y[j+1]-y[j])*u
def ampframes(g,n=N):
    return np.interp(np.arange(n),np.arange(len(g))*SPF,g).astype(F)
def offset(src,x):
    src=src.copy()
    src[0]=x
    return src
def direction(xyz,right,look,src):
    d=np.asarray(src)-xyz
    dist=np.maximum(np.linalg.norm(d,axis=1),.06)
    direction=d/dist[:,None]
    pan=np.sum(direction*right,axis=1)
    face=np.sum(direction*look,axis=1)
    return dist,np.clip(pan,-1,1),np.clip(face,-1,1),direction[:,2]

class Stage:
    def __init__(self):
        self.xyz,self.right,self.look=camera()
        self.cue=moments(); self.raw=ct.load('events.json')
        self.events={e['id']:e for e in self.raw['events']}
        self.direct={}; self.sends={}; self.log=[]
        self.zone=self.zones()
        self.stamp=perf_counter()
    def zones(self):
        # Camera position and orientation select the impulse responses. Panes in
        # the visual field move more energy to the short under-gallery returns.
        x,y,z=self.xyz.T
        clock=1-ramp(np.linalg.norm(self.xyz-np.array(ct.CLOCK),axis=1),1.30,3.45)
        court=1-ramp(x,ct.CONC_X[0]-1.5,ct.CONC_X[0]+2.4)
        food=ramp(x,ct.CONC_X[1]-1.6,ct.CONC_X[1]+3.0)
        cup=1-ramp(np.linalg.norm(self.xyz-np.array(ct.CUP),axis=1),.56,2.95)
        conc=(1-court)*(1-food)
        escalator=ramp(x,ct.ESC_X0-2.12,ct.ESC_X0+1.4)
        side=ramp(np.abs(self.look[:,1]),.17,.96)
        shop=(1-escalator)*(.10+.43*side)
        gallery=(1-escalator)*(.07+.11*ramp(abs(y),0,ct.VOID_Y)+.18*side)
        w=dict(clock=court*clock,court=court*(1-clock),concourse=conc*(1-escalator-shop-gallery),
            shop=conc*shop,gallery=conc*gallery,escalator=conc*escalator,
            food=food*(1-.82*cup),cup=food*.82*cup)
        w={k:gaussian_filter1d(v,ct.FPS*.14) for k,v in w.items()}
        q=np.sqrt(sum(y*y for y in w.values()))
        return {k:v/q for k,v in w.items()}
    def route(self,name,bus,source,frame,pos,level=0.,room=1., *, priority=False, air=.0,
              pa=False, radius=1.65, extra_ms=0., ceiling=False, reference='', lane='default'):
        idx=int(frame)-1
        j=idx*SPF; n=min(N-j,len(source)+2*SPF)
        if n<=0 or len(source)==0: return
        if idx<0: raise ValueError((name,frame))
        source=np.ascontiguousarray(source,dtype=F)
        if source.ndim!=1:raise ValueError(name)
        if bus not in self.direct: self.direct[bus]=np.zeros((N,2),F)
        if lane not in self.sends: self.sends[lane]=np.zeros(N,F)
        d,pan,cosine,dz=direction(self.xyz,self.right,self.look,pos)
        # Restrict the propagation offset to 28 ms for close sync on principal
        # transients. Farther beds still have up to two frames of displacement.
        natural=1000*d/C
        cap=28. if priority else 78.
        delay=np.where(natural<cap*.57,natural,cap*(.57+.43*(1-np.exp(-np.maximum(0,natural/cap-.57)/.43))))
        delay=np.minimum(delay+extra_ms,cap)
        # Distance rolloff is softened by emitter size and perspective.
        base=np.sqrt((radius*radius+1.5**2)/(radius*radius+d*d))
        direct=base**(.89 if not pa else 1.13)
        send=base**.63*(.37+.56*ramp(d,.65,8.7)+.62*ramp(d,9.,34.))
        # A source behind or above the camera loses HF and some direct gain.
        behind=ramp(-cosine,-.15,.95)
        cone=(.70+.30*ramp(dz,.04,.89)) if ceiling else 1.
        # Floor-to-floor transmission near the closed section of the upper slab.
        src=np.asarray(pos,float)
        if src.ndim==1:
            sx,sy,sz=src
            under=(sz<=ct.SOFFIT+.1 and abs(sy)>ct.VOID_Y and ct.CONC_X[0]<sx<ct.CONC_X[1])
            occlusion=ramp(self.xyz[:,2],ct.SOFFIT-.42,ct.Z1+.8) if under else 0.
        else: occlusion=0.
        direct*=cone*(1-.14*behind)*(1-.47*occlusion)
        mid=np.exp(-np.maximum(d-1.7,0)/54)*(1-.145*behind)*(1-.35*occlusion)
        high=np.exp(-np.maximum(d-1.7,0)/18)*(1-.45*behind)*(1-.67*occlusion)
        high=np.minimum(1.16,high+air)
        mid=np.minimum(1.12,mid+.35*air)
        broad=pan*(.86-.22*ramp(d,8,41))
        g=amp(level)
        control=[delay*FS/1000]
        for sign in [-1,1]:
            side=broad*sign
            control+=[g*direct*np.sqrt(1+.51*side),g*direct*mid*np.sqrt(1+.95*side),
                      g*direct*high*np.sqrt(1+side)]
        wet=g*send*room
        control.extend([wet,wet*mid*.94,wet*high*.66])
        coeff=np.stack(control,axis=1)
        # One extra row for the end of the last video frame.
        coeff=np.ascontiguousarray(np.vstack((coeff[idx:],coeff[-1])),dtype=np.float64)
        timing=np.zeros(SPF*4,F)
        propagate(source,len(source),n,coeff,SPF,self.direct[bus][j:],self.sends[lane][j:],
                  timing,1-np.exp(-TAU*824/FS),1-np.exp(-TAU*3900/FS))
        # Measure the isolated, spatialised onset from the actual direct samples.
        mx=float(timing.max())
        offset_ms=None
        if mx>1e-16:
            offset_ms=round(float(np.flatnonzero(timing>mx*.001)[0]*1000/FS),3)
        i1=min(ct.F_END,idx+(n+SPF-1)//SPF)
        gain=np.broadcast_to(level,(ct.F_END,))
        self.log.append(dict(id=name,stem=bus,frame=int(frame),length=len(source),reference=reference,
            distance_m=round(float(d[idx]),3),delay_ms=round(float(delay[idx]),3),onset_ms=offset_ms,
            first_167ms_peak=round(float(db(np.sqrt(mx*.5))),2),priority=bool(priority),
            pan_start=round(float(pan[idx]),3),pan_min=round(float(pan[idx:i1].min()),3),
            pan_max=round(float(pan[idx:i1].max()),3),gain_db_start=round(float(gain[idx]),2),
            closest_frame=int(idx+np.argmin(d[idx:i1])+1),closest_m=round(float(d[idx:i1].min()),2)))
    def convolve(self,lane='default'):
        wet=np.zeros((N,2),F)
        if lane not in self.sends:return wet
        for name,w in self.zone.items():
            ir=snd(SOUND/'ir'/(name+'.wav'))
            # Convolve sky-to-floor perspective as a receiver-side crossfade.
            nonzero=np.flatnonzero(w>1.e-5)
            if not len(nonzero):continue
            lo=max(0,nonzero[0]*SPF-len(ir))
            hi=min(N,(nonzero[-1]+2)*SPF)
            a=self.sends[lane][lo:hi]
            if a.max()==0 and a.min()==0:continue
            env=np.interp(np.arange(lo,hi),FRAMES*SPF-SPF,w).astype(F)
            for c in range(2):
                wet[lo:hi,c]+=signal.oaconvolve(a,ir[:,c])[:len(a)]*env
        return wet
    def report(self):
        writejson(SOUND/'qc'/'placement.json',self.log)
        writejson(SOUND/'qc'/'zones.json',{k:np.round(w,4).tolist() for k,w in self.zone.items()})
        print(len(self.log),'sources, %.1f s elapsed'%(perf_counter()-self.stamp))
