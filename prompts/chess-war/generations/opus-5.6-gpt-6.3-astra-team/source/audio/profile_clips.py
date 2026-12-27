import os,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np, soundfile as sf,pathlib,json
from scipy.signal import find_peaks
for p in sorted(pathlib.Path('downloads/sound').glob('*')):
 if p.suffix not in ('.ogg','.mp3','.wav'):continue
 with sf.SoundFile(p) as f:
  r=f.samplerate;x=f.read(60*r,always_2d=True,dtype='float32');b=r//100;v=(x[:len(x)//b*b].reshape(-1,b*x.shape[1])**2).mean(1)**.5
  pk=find_peaks(v,distance=28)[0];peaks=pk[np.argsort(-v[pk])[:6]]
  print(p.stem,round(f.frames/r,2),np.argmax(v>.1*v.max())/100,peaks/100,' '.join(str(int(9*u.max()/v.max()+.01)) for u in np.array_split(v,min(18,len(v)))))
