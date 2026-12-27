import os,sys,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,soundfile as sf,json,subprocess,re
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
trial='--trial' in sys.argv
P=Path('trial' if trial else '.')
C=json.loads(Path('trial.json' if trial else 'cues.json').read_text())
A=C['anchors']
r=48000
def rms(a):return round(float(10*np.log10(np.mean(a*a)+1e-15)),2)
def stats(p):
 x,r=sf.read(p)
 def seg(t,b):return rms(x[round(t*r):round(b*r)])
 holes={a:seg(A[a]+dt,A[a]+end) for a,dt,end in C['holes']}
 holes.update(hush=seg(A['hush'],A['grind']),still=seg(A['still'],A['fall']))
 hits={a:[seg(A[a],A[a]+t) for t in [.1,.15,.25,.4]] for a in ['gold','burst','impact','stamp','e4','shatter','mate','floor','e5','hook','turn','hop5','rebuild']}
 print(p,holes,hits)
 ff=r'{{FFMPEG}}'
 s=subprocess.run([ff,'-hide_banner','-nostats','-threads','8','-i',str(p),'-af','ebur128','-f','null','-'],capture_output=True,check=True).stderr.decode(errors='ignore')
 curve=[[round(float(t),1),float(m),float(v)] for t,m,v in re.findall(r't:\s*([.\d]+).*?M:\s*([-\d.]+)\s+S:\s*([-\d.]+)',s)]
 print('3s',curve[29::30])
 return dict(gap_rms=holes,hit_rms=hits,curve=curve)
data={'units':'gaps RMS dBFS, hit RMS dBFS over 100/150/250/400 ms, curves in seconds, momentary LUFS, short-term LUFS','v1':stats(Path('chess_mix_v1.wav')),'current':stats(P/'chess_mix.wav')}
(P/'contrast.json').write_text(json.dumps(data,indent=1))
