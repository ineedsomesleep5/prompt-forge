"""Dry physical sound primitives. All times here local to the gesture, in seconds."""
from pathlib import Path
from functools import lru_cache
from math import ceil, pi
import hashlib, os
for v in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[v]='1'
import numpy as np
import scipy.signal as sig
import soundfile as sf
from refs import BASE, SOUND, REF
SR=48000
TAU=2*pi
LIB=SOUND/'dry'
LIB.mkdir(exist_ok=True)
def ar(n): return np.arange(n,dtype='f8')/SR
def t_(dur): return ar(round(SR*dur))
def amp(db):return 10.**(.05*db)
def rms(v):return np.sqrt((v*v).mean()+1e-25)
def unity(v):return v/(abs(v).max()+1e-12)
def scale(v):return v/rms(v)
def seed(id):return np.random.default_rng(int.from_bytes(hashlib.sha256(('eastlight-v3-'+id).encode()).digest()[:8],'little'))
def tone(freq,t,phase=0):
    if np.ndim(freq)==0:return np.sin(TAU*freq*t+phase)
    return np.sin(TAU*np.cumsum(freq)/SR+phase)
def shift(t,f0,f1,decay,phase=0):
    return np.sin(TAU*(t*f1+(f0-f1)*decay*(-np.expm1(-t/decay)))+phase)
def curve(t,points):
    return np.interp(t,*np.array(points).T)
def smooth(t,a,b):
    u=np.clip((t-a)/(b-a),0,1)
    return u*u*(3-2*u)
def decay(t,s,atk=.00025):
    return -np.expm1(-t/atk)*np.exp(-t/s)
def fade(x,attack=.0003,release=.012):
    a,d=min(round(attack*SR),len(x)//2),min(round(release*SR),len(x)//2)
    if a:x[:a]*=.5-.5*np.cos(pi*np.arange(a)/a)
    if d:x[-d:]*=.5-.5*np.cos(pi*np.arange(d-1,-1,-1)/d)
    return x
def band(x,low=None,high=None,order=2):
    if low and high: mode,cut='bandpass',[low,high]
    elif low: mode,cut='highpass',low
    else: mode,cut='lowpass',high
    return sig.sosfilt(sig.butter(order,cut,mode,fs=SR,output='sos'),x)
def air(r,t,lo,hi,n=2):
    return scale(band(r.standard_normal(len(t)+1200),lo,hi,n)[1200:])
def drift(r,t,hz):
    m=round(hz*len(t)/SR)+2
    return np.interp(t,np.linspace(0,len(t)/SR,m),r.uniform(-1,1,m))
def put(dst,at,src,gain=1):
    i=round(SR*at)
    k=max(0,-i)
    j=max(i,0)
    n=min(len(dst)-j,len(src)-k)
    if n>0:dst[j:j+n]+=src[k:k+n]*gain
def blank(d):return np.zeros(round(SR*d))
def modes(r,t,fs,life=.025,speed=1,tilt=.6,scatter=.025):
    """Inharmonic ring from an impulsively excited body with frequency-dependent losses."""
    v=np.zeros_like(t)
    for f in fs:
        f*=speed*r.uniform(1-scatter,1+scatter)
        a=(fs[0]*speed/f)**tilt*r.uniform(.65,1.15)
        tau=life*r.uniform(.72,1.28)*(fs[0]*speed/f)**.38
        n=min(len(t),int(tau*SR*10))
        v[:n]+=a*tone(f,t[:n],r.uniform(-.7,.7))*np.exp(-t[:n]/tau)
    return unity(v)
def whack(r,fs,life=.04,speed=1,rough=.32,lo=200,hi=6500,contact=.003):
    """Contact force excites both narrow modes and broadband material friction."""
    t=t_(min(life*8,.94))
    y=modes(r,t,fs,life,speed)
    n=min(len(t),round(SR*contact*8))
    y[:n]+=rough*air(r,t[:n],lo,hi)*decay(t[:n],contact,.00013)
    return fade(unity(y),.00017,.006)
def grains(r,y,at,span,count,lo,hi,base=.003,gain=.1,skew=1.):
    for u in r.uniform(0,1,count):
        dur=base*r.uniform(.3,1.6)
        t=t_(dur*6)
        z=air(r,t,lo,hi)*decay(t,dur,.0001)
        put(y,at+span*u**skew,fade(z,.00012,.0008),r.uniform(.15,1)*gain)
def seamless(x,overlap=.45):
    """Write one period with a wrapped overlap at the head and contiguous seam at the tail."""
    n=round(overlap*SR)
    assert len(x)>2*n
    y=x[n:].copy()
    a=.5-.5*np.cos(pi*np.arange(n)/n)
    y[-n:]=y[-n:]*(1-a)+x[:n]*a
    return y
def out(name,x,loop=0,body=False,peak=-3):
    assert np.isfinite(x).all() and rms(x)>.0000001,name
    x=band(x,29,None,2)
    if loop:x=seamless(x,loop)
    else:x=fade(x,.00022,min(.022,len(x)/SR*.08))
    level=amp(peak)/abs(x).max()
    if loop or body:level=min(level,amp(-18)/rms(x))
    x*=level
    # Dither before nearest-even quantization. Keep authored zeros on isolated boundaries.
    r=seed('dither'+name)
    x=np.rint(x*8388608+r.random(len(x))-r.random(len(x)))/8388608
    if not loop:x[[0,-1]]=0
    path=LIB/(name+'.wav')
    temp=LIB/(name+'.part')
    sf.write(temp,x,SR,subtype='PCM_24',format='WAV')
    temp.replace(path)
@lru_cache(maxsize=12)
def reference(name):
    x,sr=sf.read(REF/(name+'.ogg'),always_2d=True)
    return x.mean(axis=1),sr
def grain(name,center,pre,post,speed=1,highpass=220,lowpass=14000):
    """CC0 texture. Clip to a specific previously inspected mechanical impulse."""
    x,sr=reference(name)
    t=t_((pre+post)/speed)
    off=(center-pre)*sr
    y=np.interp(t*speed*sr+off,np.arange(len(x)),x)
    return unity(fade(band(y,highpass,lowpass,3),.001,.005))
