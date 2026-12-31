from a3io import *
from encode_and_check import loudness
from freefall_common import S as T, phys, rate, F
import argparse, subprocess, json, math, collections
import soundfile as sf
import pyloudnorm as pyln
from scipy import signal, ndimage
from functools import lru_cache
from sources import DIR
SOURCES={r["key"]:r for r in json.loads((DIR/"sources.json").read_text())}

SR=48000
SPF=SR//FPS
N=SR*30
QC=HERE/"audio_qc"
QC.mkdir(exist_ok=True)
def amp(d):return 10**(np.asarray(d)/20.)
def ns(t):return round(t*SR)
def at(f):return round((f-1)*SPF)
def stereo():return np.zeros((N,2),np.float32)
def env(n,points):
    return np.interp(np.arange(n)/n,*zip(*points)).astype(np.float32)
def fade(y,attack,release):
    for cut,rev in ((attack,False),(release,True)):
        m=min(ns(cut),len(y))
        if not m:continue
        ramp=np.linspace(0.,1.,m,dtype=np.float32)
        ramp=ramp*ramp*(3.-2.*ramp)
        v=y[::-1] if rev else y
        v[:m]*=ramp[:,None]
    return y

@lru_cache(256)
def filt(kind,freq,order):
    return signal.butter(order,freq,kind,fs=SR,output="sos").astype('f')
def band(y,lo=None,hi=None):
    if lo:y=signal.sosfilt(filt("highpass",lo,2),y,axis=0)
    if hi:y=signal.sosfilt(filt("lowpass",hi,3),y,axis=0)
    return y
USED=set()
@lru_cache(18)
def sample(k):
    path=DIR/SOURCES[k]["file"]
    if sha(path)!=SOURCES[k]['sha256']:raise ValueError(f'Changed field recording {k}')
    x,sr=sf.read(path,always_2d=True,dtype='f')
    if sr!=SR:x=signal.resample_poly(x,SR,sr,axis=0).astype('f')
    if x.shape[1]==1:x=np.repeat(x,2,axis=1)
    if not np.isfinite(x).all():raise ValueError(f'Bad sample {k}')
    return x

def recorded(k,offset,count):
    USED.add(k)
    x=sample(k)
    start=ns(offset)
    y=x[start:start+count]
    if start<0 or len(y)<1:raise ValueError(f'No source material for {k} at {offset}')
    return y

def clip(k,off,n,speed=1.,lo=25,hi=15000,reverse=False):
    """Varispeed playback, antialiasing before acceleration. No cyclic seams."""
    scalar=np.ndim(speed)==0
    if scalar:
        cursor=np.arange(n)*speed
        top=speed
    else:
        cursor=np.cumsum(speed,dtype=np.float64)
        cursor-=cursor[0]
        top=float(np.max(speed))
    count=int(cursor[-1])+3
    if len(cursor)!=n:raise ValueError(f'Bad speed track {k}')
    # Quantize cache sizes for varied short tinks.
    chunk=24000 if count<24000 else count
    x=recorded(k,off,chunk)
    if count>len(x):
        # Taper to silence at the source boundary before padding.
        x=fade(x.copy(),0.,.014)
    if top>1.04:x=band(x,None,min(18900,round(18500/top)))
    if reverse:x=x[:count][::-1]
    anchor=np.arange(len(x))
    v=np.column_stack([np.interp(cursor,anchor,row,right=0.) for row in x.T]).astype('f')
    return band(v,lo,hi)

def place(bus,start,y,level,pan=0.,width=1.,attack=.002,release=.03,shape=1.,peak=False):
    """Use pre-envelope RMS for beds and peak calibration for short transients."""
    n=min(len(y),len(bus)-start)
    if n<=0 or start<0:return
    y=y[:n].copy()
    gain=amp(level)/max(1e-8,np.max(abs(y)) if peak else np.sqrt(np.mean(y*y)))
    if not np.isscalar(shape):shape=np.asarray(shape)[:n,None]
    y*=gain*shape
    y=fade(y,attack,release)
    m=(y[:,0]+y[:,1])*.5
    side=(y[:,0]-y[:,1])*(.5*width)
    p=np.clip(pan,-.97,.97)
    if np.ndim(p):p=p[:n]
    bus[start:start+n,0]+=(m+side)*np.sqrt(1.-p)
    bus[start:start+n,1]+=(m-side)*np.sqrt(1.+p)

def hit(bus,t,k,off,d,db,speed=1.,pan=0.,lo=70,hi=12000,attack=.0006,release=.04,decay=0.,width=.65):
    n=ns(d)
    y=clip(k,off,n,speed,lo,hi)
    shape=np.exp(np.linspace(0.,-decay,n,dtype='f')) if decay else 1.
    place(bus,ns(t),y,db,pan,width,attack,release,shape,peak=True)

def bed(bus,t,k,off,d,db,speed=1.,pan=0.,lo=40,hi=14000,attack=.02,release=.07,shape=1.,width=.88):
    y=clip(k,off,ns(d),speed,lo,hi)
    place(bus,ns(t),y,db,pan,width,attack,release,shape)

def limiter(y,cap=-2.85):
    """Link both channels to the oversampled peak, look ahead 3 ms. Preserve transient shape."""
    peak=np.zeros(len(y),dtype='f')
    for x in y.T:
        v=signal.resample_poly(x,4,1,window=('kaiser',8))
        peak=np.maximum(peak,np.max(abs(v.reshape(-1,4)),axis=1))
    # Smooth the minimum gain within a wider safety hold. A decaying tail keeps gain recovery gentle.
    required=np.minimum(1.,amp(cap)/np.maximum(1e-8,peak))
    hold=ndimage.minimum_filter1d(required,size=447,origin=0)
    decay=np.exp(-1./(SR*.041))
    tail=signal.lfilter([1-decay],[1.,-decay],1.-hold)
    for offset,weight in ((.013,.80),(.033,.47),(.065,.17)):
        delay=ns(offset)
        past=ndimage.minimum_filter1d(required,size=delay,origin=(delay-1)//2)
        hold=np.minimum(hold,1.-(1.-past)*weight)
    g=ndimage.uniform_filter1d(np.minimum(hold,1.-tail),size=245)
    return (y*g[:,None]).astype('f'),float(np.min(g)),float(np.mean(g<.998)),{str(i)+'dB':round(float(np.sum(g<amp(-i))/SR),5) for i in (1.,2.,3.,4.)}

