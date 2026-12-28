import os,ctypes
if os.name=='nt':ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
os.environ['OPENBLAS_NUM_THREADS']='1'
import json,pathlib,subprocess,numpy as np,soundfile as sf
from scipy import signal,ndimage
P=pathlib.Path
os.chdir(P(__file__).resolve().parent)
d=P('../downloads/sound')
ff=r'C:\ffmpeg\ffmpeg-8.1-essentials_build\bin\ffmpeg.exe'
import sys
trial='--trial' in sys.argv
C=json.loads(P('trial.json' if trial else 'cues.json').read_text());A=C['anchors']
R=48000;N=60*R
M={};src={}
def db(x):return 20*np.log10(np.maximum(x,1e-10))
def gain(x):return 10**(x/20)
def add(m,y,t):
 a=round(t*R)%N;b=min(N-a,len(y));m[a:a+b]+=y[:b];m[:len(y)-b]+=y[b:]
def event(anchor,offset,stem,k,o,dur,g,s,p,q,h,l,i,f,r,bend=0):
 if k not in src:
  with sf.SoundFile(next(d.glob(k+'.*'))) as file:
   rate=file.samplerate
   x=file.read(60*rate,always_2d=True,dtype='float32')
   if x.shape[1]==1:x=x.repeat(2,axis=1)
   src[k]=x[:,:2],rate
 x,rate=src[k]
 start=round(rate*o); x=x[start:start+round(dur*abs(s)*rate)]
 if s<0:x=x[::-1]
 assert len(x)>20,k
 n=round(len(x)*R/(abs(s)*rate))
 # A short guard interval avoids circular ringing at an excerpt boundary.
 from scipy.fft import next_fast_len
 length=next_fast_len(n+960)
 y=signal.resample(np.pad(x,((0,round((length-n)*abs(s)*rate/R)),(0,0))),length,axis=0)[:n]
 if bend:
  # Varispeed around the nominal pitch, preserving the duration and both ends.
  idx=np.arange(n,dtype=float)
  pos=idx+bend*idx*(1-idx/(n-1))
  y=np.column_stack([np.interp(pos,idx,ch) for ch in y.T])
 y=signal.sosfilt(signal.butter(3,[h,l],fs=R,btype='bandpass',output='sos'),y,axis=0)
 v=np.arange(n)/R
 y*=np.minimum(1,np.minimum(v/i,v[::-1]/f))[:,None]
 b=min(2880,n)
 level=np.sqrt(ndimage.uniform_filter1d((y**2).mean(1),b,mode='constant').max())
 assert level>1e-7,k
 y*=gain(g)/level
 pan=np.linspace(p,q,n)
 y*=np.sqrt(1+pan[:,None]*np.array([-1,1]))
 if stem not in M:M[stem]=np.zeros((N,2),np.float32)
 m=M[stem];t=A[anchor]+offset
 add(m,y,t)
 if r:
  for j,dt in enumerate([.069,.113,.189,.272,.365,.483,.641,.798,1.039,1.314]):
   add(m,y[:,::-1]*r*(.75**(j*.72))*([1,.35] if j%2 else [.35,1]),t+dt)
for row in C['events']:event(*row)
assert set(src)==set(json.loads((d/'sources.json').read_text())),set(json.loads((d/'sources.json').read_text()))^set(src)
# Feed the recorded hits into a diffuse, time-spread reflection field.
# Use the decay of the orchestral drum recording as the room response.
ir,irrate=sf.read(d/'drum.wav',always_2d=True)
ir=signal.resample(ir,round(len(ir)*R/irrate),axis=0)
start=np.argmax(abs(ir[:,0]))+int(.085*R)
ir=ir[start:start+R*3,:]
ir=signal.sosfilt(signal.butter(2,[240,7900],fs=R,btype='bandpass',output='sos'),ir,axis=0)
ir/=np.sqrt((ir**2).sum(0))
room=np.zeros((N,2),np.float32)
for ch in range(2):
 feed=sum(M[k][:,ch]*v for k,v in C['sends'].items())
 wet=signal.oaconvolve(feed,ir[:,ch%ir.shape[1]])
 add(room[:,ch],wet[:N],.039);add(room[:,ch],wet[N:],.039)
room*=gain(-30)/np.max(ndimage.uniform_filter1d((room**2).mean(1),4800,mode='wrap'))**.5
# Change the wet field at the picture plane. Keep the room continuous across zero.
wetride=sorted((A[key]+dt,v) for key,dt,v in C['space'])
room*=gain(np.interp(np.arange(N)/R,*zip(*wetride),period=60))[:,None]
M['hall']=room
if trial:
 P('trial').mkdir(exist_ok=True)
 os.chdir('trial')
for key,m in M.items():
 for a,dt,b,offset,depth,ramp,keep in C['dips']:
  if key in keep:continue
  u=round((A[a]+dt)*R);v=round((A[b]+offset)*R);w=round(ramp*R)
  m[u-w:u]*=np.linspace(1,depth,w)[:,None];m[u:v]*=depth
  m[v:v+w]*=np.linspace(depth,1,w)[:,None]
def meter(y):
 p=subprocess.run([ff,'-threads','8','-hide_banner','-nostats','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],input=y.astype('<f4').tobytes(),stderr=subprocess.PIPE,check=True)
 return {k:float(v) for k,v in json.loads(p.stderr[p.stderr.rfind(b'{'):p.stderr.rfind(b'}')+1]).items() if k.startswith('input')}
mix=sum(M.values())
def smooth(x,w):return ndimage.uniform_filter1d(x,w,mode='wrap')
env=np.sqrt(np.maximum(0,smooth(np.mean(mix**2,axis=1),10080)))
ride=sorted((A[key]+dt,v) for key,dt,v in C['ride'])
automation=np.interp(np.arange(N)/R,*zip(*ride),period=60)
for key in C['crossings']:
 t=round(A[key]*R)
 offset=np.arange(-R//2,R//2)
 automation[(t+offset)%N]+=np.interp(offset/R,*zip(*C.get('gate_ducks',{}).get(key,C['duck'])))
master=gain(automation-.25*np.maximum(0,db(env)+20))
# Preserve attack and shape the density of the featured impacts.
for key,duration,target in C.get('focus',[]):
 start=round(A[key]*R);length=round(duration*R)
 y=mix[start:start+length]*master[start:start+length,None]
 delta=target-db(np.sqrt(np.mean(y*y)))
 ramp=int(.023*R);tail=int(.072*R)
 master[start-ramp:start+length+tail]*=gain(delta*np.r_[np.linspace(0,1,ramp),np.ones(length),np.linspace(1,0,tail)])
# Calibrate the perceived weight of each impact over the same 400 ms.
# Reserve space for the recorded attack, then relax into the original ride.
for step in range(5):
 for key,target in C['shape'].items():
  start=round(A[key]*R);n=round(.4*R)
  segment=mix[start:start+n]*master[start:start+n,None]
  adjustment=np.clip(target-db(np.sqrt(np.mean(segment**2))),-6,3)
  pre=round(.012*R);post=round(.043*R)
  master[start-pre:start+n+post]*=gain(adjustment*np.r_[np.linspace(0,1,pre),np.ones(n),np.linspace(1,0,post)])
 pk=np.max(abs(mix),axis=1)*master
 hold=ndimage.maximum_filter1d(pk,337,mode='wrap')
 master*=smooth(np.minimum(1,gain(-2.65)/np.maximum(hold,1e-8)),157)
for _ in range(7):
 y=mix*master[:,None]
 stats=meter(y);print(stats,flush=True)
 if abs(stats['input_i']+16)<.06 and stats['input_tp']<=-1.8:break
 # Make the integrated correction outside the featured attacks.
 balance=np.ones(N)
 for key in C['shape']:
  start=round(A[key]*R);n=round(.4*R)
  balance[start-960:start+n+1920]=np.minimum(balance[start-960:start+n+1920],np.r_[np.linspace(1,0,960),np.zeros(n),np.linspace(0,1,1920)])
 master*=gain((-16-stats['input_i'])*balance*1.32)
 pk=np.max(abs(mix),axis=1)*master
 hold=ndimage.maximum_filter1d(pk,337,mode='wrap')
 master*=smooth(np.minimum(1,gain(-2.65)/np.maximum(hold,1e-8)),157)
P('stems').mkdir(exist_ok=True)
for k,m in M.items():sf.write('stems/'+k+'.wav',m*master[:,None],R,'FLOAT')
sf.write('museum_mix.wav',sum(m*master[:,None] for m in M.values()),R,'PCM_24')
z,rate=sf.read('museum_mix.wav')
assert len(z)==N and rate==R
stats=meter(z)
stats['seam_delta']=abs(z[0]-z[-1]).tolist()
stats['per_second_rms']=db(np.sqrt(np.mean(z.reshape(60,R,2)**2,axis=(1,2)))).round(1).tolist()
stats['mono_loss_db']=float(db(np.std(z.mean(1))/np.std(z)))
stats['sum_error']=float(abs(sum(sf.read('stems/'+k+'.wav')[0] for k in M)-z).max())
band=signal.sosfilt(signal.butter(4,[150,400],fs=R,btype='bandpass',output='sos'),z.mean(1))
stats['phone_band_rms']={a:round(float(db(np.std(band[int(A[a]*R)%N:int(A[a]*R)%N+12000]))),1) for a in C['hits']}
stats['crossings_250ms_dBFS']={}
for key in C['crossings']:
 t=round(A[key]*R)
 v=db(np.sqrt(np.mean(z[(t+np.arange(-12000,12000))%N].reshape(2,-1)**2,axis=1)))
 stats['crossings_250ms_dBFS'][key]=[round(float(x),1) for x in [*v,v[1]-v[0]]]
print(stats['crossings_250ms_dBFS'])
P('measurements.json').write_text(json.dumps(stats,indent=2))
assert stats['input_tp']<=-1.5 and abs(stats['input_i']+16)<.3
