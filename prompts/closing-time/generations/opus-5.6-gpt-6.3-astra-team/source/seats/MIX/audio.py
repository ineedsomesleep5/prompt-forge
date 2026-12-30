"""I/O and signal helpers shared by the score, acoustics, mix and QC passes."""
from pathlib import Path
import os, csv, io, json
for k in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[k] = '1'
import numpy as np
from scipy import signal
import soundfile as sf

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOUND=ROOT/'sound'
COMMON=ROOT/'common'
FS=48000
TAU=2*np.pi
F=np.float32
def readjson(path):
    return json.loads(path.read_text('utf-8-sig'))
def write(path,s):
    p=path.with_name(path.name+'.writing')
    p.write_text(s, 'utf-8')
    p.replace(path)
def writejson(path,obj):
    write(path,json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def wav(path,x,fmt='PCM_24',fs=FS):
    if not np.isfinite(x).all(): raise ValueError(path)
    if fmt!='FLOAT' and np.max(np.abs(x))>1: raise ValueError(f'{path} clips')
    tmp=path.with_name(path.stem+'.new.wav')
    sf.write(tmp,x,fs,subtype=fmt)
    tmp.replace(path)
def snd(path,mono=False):
    a,fs=sf.read(path,dtype='float32')
    assert fs==FS
    return a.mean(axis=1) if mono and a.ndim==2 else a
def db(x):
    return 20*np.log10(np.maximum(np.abs(x),1e-11))
def amp(d):
    return np.power(10.,np.asarray(d)/20)
def rms(x,axis=None):
    return np.sqrt(np.mean(np.square(x),axis=axis,dtype=np.float64))
def norm(x,d):
    return x*(amp(d)/max(1.e-12,rms(x)))
def filt(x,c,kind='lowpass',n=2):
    return signal.sosfilt(signal.butter(n,c,btype=kind,fs=FS,output='sos'),x,axis=0).astype(F)
def band(x,a,b,n=2):
    return filt(x,[a,b],'bandpass',n)
def bell(x,f,q,gain):
    a=10**(gain/40); w=TAU*f/FS; b=np.sin(w)/(2*q); c=-2*np.cos(w)
    return signal.lfilter([1+b*a,c,1-b*a],[1+b/a,c,1-b/a],x,axis=0).astype(F)
def smooth(x):
    a=np.clip(x,0.,1.)
    return a*a*(3-2*a)
def ramp(t,a,b):
    return smooth((t-a)/(b-a))
def fade(x,attack=.008,release=.025):
    i=min(round(FS*attack),len(x)//2)
    j=min(round(FS*release),len(x)//2)
    if i: x[:i].T[:]*=smooth(np.linspace(0,1,i))
    if j: x[-j:].T[:]*=smooth(np.linspace(1,0,j))
    return x
def length(seconds):
    return np.arange(round(seconds*FS))/FS
def add(dst,at,x,gain=1.):
    i=round(at*FS); a=max(0,-i); b=min(len(x),len(dst)-i)
    if b>a: dst[i+a:i+b]+=x[a:b]*gain
def ledger(rows):
    """Merge without editing the other department's registry."""
    header=['name','link','author','licence','where_used']
    owned=SOUND/'LEDGER_MIX.csv'
    def send(p,records):
        s=io.StringIO(newline='')
        w=csv.writer(s,lineterminator='\n')
        w.writerow(header); w.writerows(records[k] for k in sorted(records))
        write(p,s.getvalue())
    def parse(p):
        if not p.exists(): return {}
        data=list(csv.reader(io.StringIO(p.read_text('utf-8-sig'))))
        if data and data[0][0].lower() in ('name','file','filename'): data=data[1:]
        return {r[0]:r for r in data if r and len(r)>=5}
    d=parse(owned)
    for path,src,descr in rows:
        label=path.relative_to(SOUND).as_posix()
        d[label]=[label,'../seats/MIX/'+src,'Astra MIX','made by Astra',descr]
    send(owned,d)
    send(SOUND/'LEDGER.csv',{**parse(SOUND/'LEDGER_FOLEY.csv'),**d})
