from pathlib import Path
import numpy as np,soundfile as sf,subprocess,hashlib,json,sys,os,ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
P=Path(__file__).resolve().parent
os.chdir(P.parent)
ff=[r'{{FFMPEG}}','-hide_banner','-nostats','-threads','8','-y']
mix=P/'chess_mix.wav'
d=P.parent/'downloads/sound'
for name,h in json.loads((d/'sha256.json').read_text()).items():
 assert hashlib.sha256((d/name).read_bytes()).hexdigest()==h
info=sf.info(mix)
assert info.channels==2 and info.samplerate==48000 and info.subtype=='PCM_24' and info.frames==2880000
x,r=sf.read(mix)
s=json.loads((P/'cues.json').read_text())
def rms(x):return round(float(20*np.log10(np.mean(x*x)**.5+1e-12)),3)
z=np.concatenate([x[-2400:],x[:2400]])
diff=np.diff(z,axis=0)
check=dict(frames=len(x),rate=r,format=info.subtype,channels=2,sha256=hashlib.sha256(mix.read_bytes()).hexdigest(),seam_rms_dbfs=[rms(z[:2400]),rms(z[2400:])],seam_slope=diff[2399].tolist(),adjacent_slope_rms=np.sqrt(np.mean(diff**2,axis=0)).tolist(),seam_curvature_ratio=(np.abs(diff[2399]-(diff[2398]+diff[2400])/2)/np.std(np.diff(diff,axis=0),axis=0)).tolist())
assert max(check['seam_curvature_ratio'])<3 and min(check['seam_rms_dbfs'])>-45
check['hit_rms_400ms']={k:rms(x[round(t*r):round(t*r)+19200]) for k,t in s['anchors'].items() if k in s['hits']}
assert max(check['hit_rms_400ms'],key=check['hit_rms_400ms'].get)=='gold'
for a,dt,b,offset,depth,ramp,keep in s['dips']:
 if depth==0 and not keep:assert np.max(abs(x[round((s['anchors'][a]+dt)*r):round((s['anchors'][b]+offset)*r)]))==0
subprocess.run([*ff,'-v','error','-xerror','-i',str(mix),'-f','null','-'],check=True)
aac=P/'inspection'/'test.m4a'
subprocess.run([*ff,'-v','error','-i',str(mix),'-c:a','aac','-b:a','320k','-threads','8',str(aac)],check=True)
test=subprocess.run([*ff,'-i',str(aac),'-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,check=True).stderr
check['aac_test']={k:float(v) for k,v in json.loads(test[test.rfind(b'{'):test.rfind(b'}')+1]).items() if k.startswith('input_')}
aac.unlink()
subprocess.run([sys.executable,'audio/spectra.py','mix'],check=True)
(P/'verification.json').write_text(json.dumps(check,indent=2))
print(check)
