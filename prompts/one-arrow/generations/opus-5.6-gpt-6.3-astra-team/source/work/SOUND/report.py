from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
import sys
p=Path('work/SOUND/stage')
keys=['mix','flight','close','battle','weather','impacts']
raw={k:sf.read(p/('one_arrow_'+k+'.wav'))[0] for k in keys}
mono=raw['mix'].mean(1)
def rms(x):return np.mean(x*x)**.5
def db(x):return 20*np.log10(max(x,1e-7))
def filt(x,lo,hi):
    return signal.sosfilt(signal.butter(4,[lo,hi],btype='band',fs=48000,output='sos'),x)
bands=[filt(mono,*ab) for ab in [(25,110),(110,300),(300,1200),(1200,2800),(2800,8000),(8000,15000)]]
if __name__=='__main__':
    lo,hi,step=map(int,sys.argv[1:4] or (1,846,12))
    print('   f   pk  mix   fly  cls  bat  air  imp |   sub body  mid presence sibl  top  | side')
    for f in range(lo,hi+1,step):
        s=slice((f-1)*2000,(f+step-1)*2000)
        print(f'{f:4} {db(np.max(abs(raw["mix"][s]))):4.0f}',*['%4.0f'%db(rms(y[s])) for y in raw.values()],' | ',*['%4.0f'%db(rms(x[s])) for x in bands],' |','%4.0f'%db(rms(np.diff(raw['mix'][s],axis=1)*.5)))
