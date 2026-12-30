"""Offline edit with local CC0 recordings and the Sound plugin's saved WAVs.
Source trims are in seconds. Film frames start at 1. Panning is -1 left, +1 right.
"""
import os, sys, hashlib, json
os.environ["OPENBLAS_NUM_THREADS"]="1"
sys.dont_write_bytecode=True
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
import numpy as np
from scipy import signal, ndimage
import soundfile as sf
import pyloudnorm as pyln

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
STAGE=ROOT/"work"/"SOUND"/"v2"
STAGE.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(ROOT/"core"))
import path
EV=path.EV
RATE=48000
FPS=path.FPS
SPF=RATE//FPS
N=path.N*SPF
assert RATE%FPS==0 and N==1728000 and SPF==2000
STEMS=("flight","close","battle","weather","impacts","score")
rng=np.random.default_rng(49261)
mix={k:np.zeros((N,2)) for k in STEMS}
sends={k:np.zeros(N) for k in STEMS}
used={}
log=[]
def sample(f): return round((f-1)*SPF)
def secs(t): return round(RATE*t)
def amp(d): return 10.0**(np.array(d)/20)
def db(x): return 20*np.log10(np.maximum(x,1e-10))
def peak(x): return np.max(np.abs(x))
def rms(x): return np.sqrt(np.mean(x*x))
def trim(y,a,b):
    for xi,d in ((y,a),(y[::-1],b)):
        m=min(len(y),secs(d))
        if m:
            env=np.sin(np.linspace(0,np.pi/2,m))**2
            xi[:m]*=env if xi.ndim==1 else env[:,None]
    return y
def filterband(x,lo,hi,order=3):
    for freq,mode in ((lo,"highpass"),(hi,"lowpass")):
        if freq: x=signal.sosfilt(signal.butter(order,freq,mode,fs=RATE,output="sos"),x,axis=0)
    return x
def line(f,L,nodes):
    frames,values=zip(*nodes)
    return np.interp(np.arange(L),SPF*(np.array(frames)-f),values)

@lru_cache(None)
def source(k):
    """Decode from the start. MP3 random-access preroll can shift short attacks."""
    file=ROOT/"assets"/"SOUND"/"originals"/(k+".wav")
    if file.is_file():
        expected=json.loads((file.parent/"checksums.json").read_text())[k]
        if hashlib.sha256(file.read_bytes()).hexdigest()!=expected:
            raise ValueError("Check original Sound file "+k)
        used[k]=dict(origin="Sound",sha256=expected)
        return sf.read(file,dtype="float32",always_2d=True)
    for root in (ROOT,ROOT/"strike"):
        file=root/"assets"/"SOUND"/(k+".mp3")
        if file.is_file(): break
    data=json.loads(file.with_suffix(".json").read_text(encoding="utf-8"))
    if data["license"]!="CC0 1.0" or hashlib.sha256(file.read_bytes()).hexdigest()!=data["sha256"]:
        raise ValueError("Check licence and checksum of "+k)
    used[k]=data
    return sf.read(file,dtype="float32",always_2d=True)
def cut(k,a,b,v=1,stereo=False):
    raw,fs=source(k)
    x=raw[round(a*fs):round(b*fs)].astype(float)
    if not stereo: x=x.mean(axis=1)
    if v<0: x=x[::-1]
    frac=Fraction(RATE/(fs*abs(v))).limit_denominator(2048)
    if frac!=1: x=signal.resample_poly(x,frac.numerator,frac.denominator,axis=0)
    return x
def drift(x,speeds,L=None):
    """Variable-speed scan, with explicit duration where the end must lock."""
    if L is None: L=round(len(x)/np.mean(speeds))
    ratio=np.interp(np.linspace(0,1,L),np.linspace(0,1,len(speeds)),speeds)
    q=np.cumsum(ratio)
    return np.interp(q*(len(x)-1)/q[-1],np.arange(len(x)),x)
def cloud(x,L,window=8192,generator=rng):
    """Widen time without transposing the spectral envelope of a recorded tail."""
    hop=window//6
    y=np.zeros(L+2*window)
    data=np.pad(x,window//2,mode="reflect")
    w=np.hanning(window)
    for i in range(0,L+window,hop):
        pos=int(np.clip((i-window/2)/L,0,1)*(len(x)-1))
        spec=np.fft.rfft(w*data[pos:pos+window])
        phase=generator.uniform(-np.pi,np.pi,len(spec))
        y[i:i+window]+=w*np.fft.irfft(np.abs(spec)*np.exp(1j*phase))
    return y[window:window+L]
def place(bus,f,x,level,p=0,lo=38,hi=None,attack=.0003,tail=.022,room=.15,drive=0,
          curve=None,avg=False,width=1,tag="",shape=1,align_peak=None):
    """Peaks in dBFS for spot FX, RMS for sustained sounds. Curves are linear."""
    y=filterband(x,lo,hi)
    if drive: y=np.tanh(y*drive/peak(y))
    ref=rms(y) if avg else peak(y)
    assert ref>1.e-10,(bus,f,tag)
    y*=amp(level)/ref
    if curve:
        a=line(f,len(y),curve)
        y*=a if y.ndim==1 else a[:,None]
    trim(y,attack,tail)
    if y.ndim==1:
        y*=shape
        if isinstance(p,tuple): p=np.linspace(p[0],p[1],len(y))
        elif isinstance(p,list): p=line(f,len(y),p)
        stereo=np.column_stack([y*np.sqrt(1-p),y*np.sqrt(1+p)])
        mono=y
    else:
        mono=y.mean(axis=1)
        stereo=mono[:,None]+width*(y-mono[:,None])
    if align_peak is not None:
        # Aim the actual dry peak at closest approach. Move the whole take,
        # retaining its lead-in, envelope and channel relationship.
        peak_at=int(np.argmax(np.max(abs(stereo),axis=1)))
        f=align_peak-peak_at/SPF
    start=sample(f)
    a=max(0,-start)
    b=min(len(y),N-start)
    if b<=a: return
    mix[bus][start+a:start+b]+=stereo[a:b]
    if room: sends[bus][start+a:start+b]+=mono[a:b]*room
    # Keep isolated onsets for events such as the blink, which shares a stem
    # with a louder breath. Limiter gain changes amplitude but never shifts time.
    pk=np.maximum(abs(stereo[a:b,0]),abs(stereo[a:b,-1]))
    onset=int(np.argmax(pk>.2*pk.max()))
    log.append((round(f,4),round(f+b/SPF,4),tag,bus,level,"rms" if avg else "pk",
                round(f+(a+onset)/SPF,5),round(f+(a+int(np.argmax(pk)))/SPF,5)))
def clip(bus,k,f,a,b,v,d,p=0,**kw):
    place(bus,f,cut(k,a,b,v),d,p,tag=k,**kw)
def bed(bus,k,f,end,a,v,d,curve=None,lo=40,hi=0,width=1,attack=.06,tail=.08,drive=0):
    L=sample(end)-sample(f)
    x=cut(k,a,a+v*L/RATE+.01,v,True)[:L]
    assert len(x)==L,(k,len(x),L)
    place(bus,f,x,d,avg=True,curve=curve,width=width,room=0,lo=lo,hi=hi,
          attack=attack,tail=tail,tag=k,drive=drive)
def hold(bus,k,f,end,a,b,v,d,p=0,window=8192,warp=None,**kw):
    L=sample(end)-sample(f)
    y=cloud(cut(k,a,b,v),L,window)
    if warp: y=drift(y,warp,L)
    place(bus,f,y,d,p,avg=True,tag=k+" tail",**kw)
def reflections():
    """Short returns from bodies and ground, darker scattered returns from woods.
    The room stays with each source stem. All returns obey the picture stops.
    """
    for ch in range(2):
        t=np.arange(secs(1.76))/RATE
        ir=rng.normal(size=len(t))*np.exp(-5.1*t)*np.clip((t-.054)/.07,0,1)
        ir*=.84/np.linalg.norm(ir)
        taps=[(.012,.30),(.037,-.32),(.095,.36),(.151,.18),(.205,.14)] if ch==0 else [
              (.016,.29),(.051,-.29),(.076,.31),(.166,.26),(.193,.17)]
        for dt,weight in taps: ir[secs(dt)]+=weight
        ir=filterband(ir,105,6200)
        for k in STEMS:
            mix[k][:,ch]+=signal.oaconvolve(sends[k],ir)[:N]
    # Broad, soft returns from the treeline and far bank of the valley.
    # Delay and low pass are different on the left and right, sharing no
    # feedback. Keep clothing and glove directly against the face.
    for k,amount in [("battle",.28),("impacts",.31)]:
        for ch,sec in enumerate((.133,.188)):
            x=sends[k]
            distant=filterband(x,135,2590-350*ch,2)
            for weight,lag in ((.75,sec),(-.46,sec+.031+ch*.019),(.27,sec+.096)):
                d=secs(lag)
                mix[k][d:,ch]+=weight*amount*distant[:-d]
    stop,rt,out=(sample(EV[k]) for k in ("arrow_stopped","real_time","black"))
    for k,y in mix.items():
        # Silence is literal, at exact frame boundaries, including the reverb.
        y[:]=filterband(y,27,20200,2)
        trim(y[:stop],.011,.020)
        y[stop:rt]=0
        trim(y[rt:out],.00035,.0055)
        y[out:]=0

def true_curve(y,factor=4):
    env=np.zeros(len(y))
    for channel in y.T:
        s=signal.resample_poly(channel,factor,1,window=("kaiser",8))
        env=np.maximum(env,np.max(abs(s).reshape(-1,factor),axis=1))
    return env
def meter(y): return pyln.Meter(RATE).integrated_loudness(y)
def linked_print(buses):
    """One linked gain curve for both channels and all additive stems."""
    raw=sum(buses.values())
    pre=meter(raw)
    ceiling=amp(-1.85)
    mx=np.maximum(true_curve(raw),true_curve(raw-buses["score"]))/ceiling
    for y in buses.values():
        mx=np.maximum(mx,np.max(abs(y),axis=1)/.972)
    v=ndimage.maximum_filter1d(mx,secs(.008)+1)
    gain=-14-pre
    for i in range(6):
        clamp=1-1/np.maximum(1,amp(gain)*v)
        beta=np.exp(-1/(RATE*.054))
        after=signal.lfilter([1-beta],[1,-beta],clamp)
        att=np.maximum(clamp,after)
        for _ in range(2): att=ndimage.uniform_filter1d(att,secs(.0029)+1)
        scale=amp(gain)*(1-att)
        lu=meter(raw*scale[:,None])
        if abs(lu+14)<.008: break
        gain+=-14-lu
    print(f"Before trim {pre:.2f} LUFS, gain {gain:.2f} dB, result {lu:.3f} LUFS")
    print("Gain reduction dB p50/95/99/100",np.round(np.percentile(gain-db(scale),[50,95,99,100]),2))
    # Quantize each stem first, so the unity sum reconstructs every sample.
    printed={}
    for key,y in buses.items():
        z=np.rint((y*scale[:,None])*2**23)/2**23
        assert peak(z)<1,key
        printed[key]=z
    printed["mix"]=sum(printed.values())
    assert peak(printed["mix"])<1
    return printed
