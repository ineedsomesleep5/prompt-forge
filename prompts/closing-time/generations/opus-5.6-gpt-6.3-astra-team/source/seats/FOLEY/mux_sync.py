"""Check that the actual encoded preview preserves sample alignment with a named print.
Decode only through the project wrapper. No rendered samples are written to disk.
"""
from check import *
import subprocess,struct
def load(path):return json.loads(path.read_bytes())
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def decode(movie,version):
    root=BASE.parents[1]
    movie=Path(movie).resolve()
    assert movie.is_relative_to(root)
    qc=SOUND/'qc'
    report=load(qc/(version+'.json'))
    full=SOUND/('mix_'+version+'.wav')
    assert digest(full)==report['print_sha256']
    master=root/report['assembly']
    assert digest(master/'events.json')==report['sources']['events.json']
    v=load(master/'events.json')
    command=[sys.executable,str(root/'tools'/'bl.py'),'ff','FOLEY','-nostdin','-loglevel','error',
        '-i',str(movie),'-map','0:a:0','-vn','-ac','2','-ar','48000','-af','aresample=async=0:first_pts=0',
        '-c:a','pcm_f32le','-f','wav','pipe:1']
    result=subprocess.run(command,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
    if result.returncode:
        raise RuntimeError(result.stderr[-1200:].decode('utf8','replace'))
    raw=result.stdout
    head=raw.find(b'RIFF');start=raw.find(b'data',head+12,head+2048)
    if head<0 or start<0 or raw[head+8:head+12]!=b'WAVE':
        raise RuntimeError('Missing WAVE header. Check if the wrapper delivers stdout on this machine.')
    origin=sf.read(full,dtype='f4',always_2d=True)[0]
    need=origin.size*4
    used=raw[start+8:start+8+need]
    if len(used)!=need:raise RuntimeError('Decoded sample count is short by '+str((need-len(used))//8)+' frames')
    test=np.frombuffer(used,dtype='<f4').reshape(-1,2)
    assert np.isfinite(test).all() and np.max(abs(test))<2
    return origin,test,v,report,movie

def estimate(origin,test,i,n):
    # Sum squared amplitudes across channels for normalization. Cross-correlate
    # on each channel before the sum in order to preserve stereo polarity.
    a,b=origin[i:i+n],test[i:i+n]
    corr=sum(sig.correlate(b[:,k],a[:,k],method='fft') for k in range(2))
    j=np.argmax(corr)
    scale=np.sqrt((a*a).sum(dtype='f8')*(b*b).sum(dtype='f8'))
    return int(j-len(a)+1),round(float(corr[j]/scale),6)

def main(movie,version):
    root=BASE.parents[1]
    origin,test,v,report,movie=decode(movie,version)
    rows=[]
    for e in v['events']:
        if e['type'] not in ('bank','bank_off','flash','motor','slip','jam','vinyl','ribbon','cabinet','chair','arrow','charge') and e['id'] not in ('CONTACTOR','CONTACTOR2','TICK_02','TICK_03','TICK_04','TICK_57','TICK_58','TICK_59','CUP_PAPER','PALM'):continue
        off=(e['frame']-1)*SR//v['fps']
        sample_lag,similarity=estimate(origin,test,max(0,off-SR//12),SR//3)
        rows.append(dict(id=e['id'],frame=e['frame'],decoded_offset_samples=sample_lag,normalized_correlation=similarity))
    savecsv('encoded_'+version+'.csv',rows)
    stamp=dict(movie=str(movie.relative_to(root)),sha256=digest(movie),mix=version,pcm_sha256=report['print_sha256'],
        samples_compared_per_channel=len(test),channels=test.shape[1],sr=SR,windows=len(rows),
        max_abs_offset_samples=max(abs(z['decoded_offset_samples']) for z in rows),
        min_correlation=min(z['normalized_correlation'] for z in rows),
        first=rows[0],last=rows[-1])
    print(stamp)
    (CHECKS/('encoded_'+version+'.json')).write_text(json.dumps(stamp,indent=1))
if __name__=='__main__':main(*sys.argv[1:])
