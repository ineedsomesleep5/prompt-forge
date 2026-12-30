"""Emit an in-memory mono audition through the tool audio channel. No loudspeaker output."""
import sys,io,base64
from pathlib import Path
import soundfile as sf, numpy as np
from scipy.signal import resample_poly
from scipy.signal import butter,sosfilt
ROOT=Path(__file__).resolve().parents[2]
def preview(src,start,stop,gain=0,rate=16000,channel='mid',filt=None):
    path=(ROOT/'sound'/src).resolve()
    assert path.is_relative_to(ROOT)
    with sf.SoundFile(path,'r') as media:
        sr=media.samplerate
        media.seek(round(start*sr))
        y=media.read(round((stop-start)*sr),dtype='f4',always_2d=True)
    x=y.mean(axis=1) if channel=='mid' else y[:,int(channel)]
    if filt:x=sosfilt(butter(3,filt,'highpass',fs=sr,output='sos'),x)
    x=resample_poly(x,rate,sr)*10**(gain/20)
    x/=max(np.max(abs(x))/.98,1)
    return x
def send(y,rate=16000):
    b=io.BytesIO()
    sf.write(b,y,rate,format='WAV',subtype='PCM_16')
    sys.stdout.write(base64.b64encode(b.getvalue()).decode())
if __name__=='__main__':
    file,start,stop,gain,rate,channel,filt=sys.argv[1:]
    send(preview(file,float(start),float(stop),float(gain),int(rate),channel,float(filt)),int(rate))
