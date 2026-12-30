"""Meter and excerpt the raw sound library. Examples: bow nock, +bow +fly/5/2."""
import sys
import numpy as np
from scipy import signal
from pathlib import Path
import soundfile as sf
from fractions import Fraction
import base64
import io
def find(k):
    if k=="client":return Path("work/SOUND/client_mix/one_arrow_mix.wav")
    if k.startswith("v2_"):return Path("work/SOUND/v2")/(k[3:]+".wav")
    if k.startswith("v1_"):return Path("work/SOUND/next")/(k[3:]+".wav")
    for d in ('work/SOUND/originals','assets/SOUND','strike/assets/SOUND','work/SOUND/stage','sound','work/SOUND'):
        for ext in ['.mp3','.wav']:
            p=Path(d)/(k+ext)
            if p.exists(): return p
    raise KeyError(k)
def read(a):
    name,begin,duration,g=(a.split('/')+['','','',''])[0:4]
    with sf.SoundFile(find(name)) as f:
        fs=f.samplerate
        first=round(float(begin or 0)*fs)
        last=first+round(float(duration)*fs) if duration else -1
        x=f.read(last,always_2d=True)[first:]
    return x,fs,float(g or 0)
def bar(a):
    x,f,_=read(a)
    x=x.mean(axis=1)
    p=np.abs(x)
    fc=max(1,int(f/1000))
    p=p[:len(p)//fc*fc].reshape(-1,fc).max(axis=1)
    ii,attacks=signal.find_peaks(p,distance=.24*f/fc,height=p.max()*.1)
    positions=sorted(ii[np.argsort(-attacks['peak_heights'])[:12]])
    print(a,f'{len(x)/f:.2f}s peak {p.argmax()*fc/f:.4f} s | maxima:',' '.join(f'{i*fc/f:.3f}' for i in positions))
    step=.025 if len(x)/f<3 else .05 if len(x)/f<7 else .1 if len(x)/f<14 else .2 if len(x)/f<35 else .5
    size=round(step*f)
    sig=np.pad(x,(0,size-len(x)%size)).reshape(-1,size)
    r=np.mean(sig**2,axis=1)**.5
    sym=' .:-~=+*%#AE'
    b=''.join(sym[max(0,min(len(sym)-1,int(11+5*np.log10(v/r.max()+1e-9))))] for v in r[:240])
    print(' ',step, ' '.join([b[i:i+10] for i in range(0,len(b),10)]))
def play(args):
    s=[]
    for a in args:
        x,fs,g=read(a[1:])
        if '--stereo' not in sys.argv:
            x=x.mean(1,keepdims=True)
        elif x.shape[1]==1:
            x=np.repeat(x,2,axis=1)
        frac=Fraction(24000,fs)
        x=signal.resample_poly(x,frac.numerator,frac.denominator,axis=0)
        x*=10**(g/20) if g else .90/np.max(abs(x))
        s.extend([x,np.zeros((4300,x.shape[1]))])
    stream=io.BytesIO()
    sf.write(stream,np.vstack(s),24000,format="WAV",subtype='PCM_16')
    print(base64.b64encode(stream.getvalue()).decode())
if __name__=='__main__':
    playlist=[]
    for a in sys.argv[1:]:
        if a.startswith('+'): playlist.append(a)
        elif a=='*': 
            for p in sorted(Path('assets/SOUND').glob("*.mp3")): bar(p.stem)
        elif not a.startswith('--'): bar(a)
    if playlist: play(playlist)
