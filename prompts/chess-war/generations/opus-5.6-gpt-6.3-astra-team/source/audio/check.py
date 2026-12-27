import numpy as np,json,soundfile as sf,pathlib
from scipy import signal
d=pathlib.Path('audio')
x,r=sf.read(d/'chess_mix.wav')
s=json.loads((d/'cues.json').read_text())
def rms(x):return round(float(20*np.log10(np.mean(x*x)**.5+1e-12)),2)
y=signal.sosfilt(signal.butter(3,[170,9000],fs=r,btype='bandpass',output='sos'),x.mean(1))
for a in s['hits']+['grind','rear','avalanche','roads','rook','crack']:
 i=round(s['anchors'][a]*r)
 print(a,*[rms(z[i:i+int(t*r)]) for z in [x,y] for t in [.1,.4,.9]])
print('seam slope',np.diff(np.vstack((x[-3:],x[:3])),axis=0))
for p in (d/'stems').glob('*.wav'):
 z=sf.read(p)[0];print(p.stem,rms(z),round(abs(z).max(),3))
