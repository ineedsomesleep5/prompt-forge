"""Detect usable transients in source recordings, and make a short audition reel of named excerpts."""
import sys
from dsp import *
def analyze(key,sep):
    path=DIR/SOURCES[key]['file']
    x,sr=sf.read(path,dtype='f',always_2d=True)
    hp=signal.sosfilt(signal.butter(2,370,fs=sr,btype='highpass',output='sos'),x,axis=0)
    v=abs(hp).max(axis=1)
    rms=np.sqrt(np.mean(hp**2))
    n=round(sr*.001)
    amp=v[:len(v)//n*n].reshape(-1,n).max(axis=1)
    peaks=signal.find_peaks(amp,distance=int(1000*sep),prominence=max(rms*1.4,amp.max()*.027))[0]
    rows=[]
    for j in sorted(peaks[np.argsort(amp[peaks])[-24:]]):
        i=max(0,j-26)
        values=amp[i:j+1]
        above=np.where(values>=amp[j]*.155)[0]
        shift=i+int(above[0])
        a=max(0,n*shift)
        b=min(len(x),a+round(.10*sr))
        spec,hz=np.abs(np.fft.rfft(hp[a:b,0]*np.hanning(b-a),n=sr)),np.fft.rfftfreq(sr,1./sr)
        rows.append([round(a/sr,5),round(n*j/sr,5),round(float(20*np.log10(amp[j]/amp.max())),1),int(hz[spec.argmax()])])
    return rows
def audition(specs,name='listen',sr=24000):
    mono=[]
    for key,offset,dur in specs:
        v=clip(key,offset,ns(dur),1.,50,10000)
        fade(v,.003,.03)
        v/=max(1.e-8,np.max(abs(v))*1.3)
        mono.extend([v,np.zeros((ns(.18),2),'f')])
    sf.write(QC/(name+'.wav'),signal.resample_poly(np.concatenate(mono),sr,SR,axis=0),sr,subtype='PCM_16')
if __name__=='__main__':
    sources='lamp rattle low_crystal crystal tinkles stem shatter glass chandelier bottles snap drop wire arc wood wood_creak clang roll debris metal timber clunk'.split()
    memo={}
    for k in sources:
        memo[k]=analyze(k,.22 if k not in ['lamp','rattle','glass'] else .075)
        print(k,' '.join(f'{z[0]:.4f}/{z[3]}Hz' for z in sorted(memo[k],key=lambda r:r[2],reverse=True)[:10]),flush=True)
    save_json(QC/'hits.json',memo)
    audition([('snap',9.9,.95),('snap',20.35,1.),('drop',1.8,1.95),('drop',28.,2.6),('metal',81.5,1.8),('timber',14.9,2.1),('debris',14.,3.1),('tinkles',35.4,1.45),('bottles',11.9,1.5),('clunk',.20,1.1),('marble',4.,2.)])
