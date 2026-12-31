"""Rebuild or rebalance FREEFALL. All sounds derive from credited field or single-note recordings."""
from foley import *
from encode_and_check import loudness
import argparse, shutil
import sources
import time,datetime
STEMS=QC/'stems'
STEMS.mkdir(exist_ok=True)
GAINS={'close':2.,'steel':1.,'snap':.1,'air':.5,'glints':-1.,'breath':-9.1,'score':3.,
       'pressure':.5,'touch':2.,'rim':-2.5,'lamps':2.5,'hold':2.5,'mass':-3.5,'rush':-9.15,
       'rain':-4.,'tail':-1.,'hero':3.,'room':2.}
BUSES=[
    (opening,['close','steel','snap']),(flight,['air','glints','breath']),(score,['score']),
    (underneath,['pressure']),(fracture,['touch','rim','lamps','hold']),
    (release,['mass','rush','rain','tail']),(last_drop,['hero','room'])]
def rel_db(x):return float(20.*np.log10(max(1.e-9,x)))
def rms(a):return np.sqrt(np.mean(a*a,dtype='d'))
def stats(audio):
    meter=pyln.Meter(SR)
    return { 'LUFS':round(float(meter.integrated_loudness(audio)),2),'peak':round(rel_db(abs(audio).max()),2),
             'rms':round(rel_db(rms(audio)),2)}
def save_buses(t):
    t0=time.monotonic()
    for fn,names in BUSES:
        print('Building',*names,flush=True)
        result=fn(t)
        for name,y in zip(names,result if isinstance(result,tuple) else [result],strict=True):
            assert y.shape==(N,2) and np.isfinite(y).all()
            sf.write(STEMS/(name+'.wav'),y,SR,subtype='FLOAT')
            st=stats(y)
            print('  ',name,st,flush=True)
    meta=dict(inputs=t.records,camera_order=t.camera_order,used=sorted(USED),events=bool(t.events),markers=t.markers,cues=t.cues,
              nearest=t.nearest,contacts=t.hits,rain=(t.cloud or t.rain),ticks=([] if t.events else t.ticks),
              routes=t.routes,event_cache=t.event_cache,evidence=t.evidence,arc_pan=t.arc_pan,code={f:sha(HERE/f) for f in ['dsp.py','acoustics.py','foley.py','audio_motion.py','sync_events.py','build_audio.py']})
    save_json(QC/'stem_info.json',meta)
    print('Buses done in %.1f s'%(time.monotonic()-t0),flush=True)
def master(y):
    y=band(y,28,17900)
    fade(y,.024,.22)
    m=pyln.Meter(SR)
    target=-15.87
    pre=m.integrated_loudness(y)
    gain=amp(target-pre)
    for _ in range(4):
        result,minimum,share,times=limiter(y*gain,-2.25)
        loud=m.integrated_loudness(result)
        if abs(loud-target)<.03:break
        gain*=amp(target-loud)
    info=dict(pre_lufs=float(pre),gain_db=rel_db(gain),fraction_limited=share,seconds_attenuated_more_than=times,max_attenuation_db=-rel_db(minimum))
    print('Master',info,flush=True)
    assert np.isfinite(result).all() and abs(result).max()<.9
    return result,info
def combine(meta):
    y=stereo()
    for name,db in GAINS.items():
        data,sr=sf.read(STEMS/(name+'.wav'),dtype='f',always_2d=True)
        assert data.shape==y.shape and sr==SR
        if name in ('mass','rain','rush'):
            duck(data,[(610,3.),(617,5.),(619,3.),(622,0.),(633,0.),(638,-2.),(640,-6.),(645,-5.),(657,-2.5),(667,-1.)])
        if name=='pressure':duck(data,[(415,0.),(418,-1.),(422,-1.5),(426,-.8),(444,0.)])
        if name=='room':duck(data,[(522,0.),(535,-6.),(609,-6.),(614,0.)])
        if name=='rim':duck(data,[(472,0.),(479,-1.6),(490,-1.2),(497,0.)])
        y+=data*amp(db)
    return master(y)
def report(audio,debug=False):
    sections=[1,50,63,97,107,130,175,229,257,307,341,385,418,447,458,490,520,540,566,600,612,624,640,650,666,685,699,721]
    levels={}
    meter=pyln.Meter(SR)
    for a,b in zip(sections,sections[1:]):
        y=audio[at(a):at(b)]
        rec=stats(y)
        rec['until']=b-1
        rec['correlation']=round(float(np.corrcoef(y.T)[0,1]),4)
        mono=y.mean(axis=1)
        rec['mono_loss_db']=round(rel_db(rms(mono)/rms(y)),3)
        freqs,power=signal.welch(y,SR,nperseg=4096,axis=0)
        energy=power.sum(axis=1)*SR/4096/2.
        cuts=[20,80,240,800,3200,8000,16000,24000]
        rec['bands_dBFS']={str(lo)+'-'+str(hi):round(rel_db(np.sqrt(energy[(freqs>=lo)&(freqs<hi)].sum())),1)
                           for lo,hi in zip(cuts,cuts[1:])}
        levels[a]=rec
        print('%3d-%3d %5.1f LUFS %5.1f peak, mono %4.1f, bands'%(a,b-1,rec['LUFS'],rec['peak'],rec['mono_loss_db']),*list(rec['bands_dBFS'].values())[:-1])
    # K-weight the entire take, then integrate over a rolling second starting at every film frame.
    weighted=audio.astype('d')
    for stage in meter._filters.values():
        for k in range(2):weighted[:,k]=stage.apply_filter(weighted[:,k])
    per_frame=np.sum(weighted.reshape(720,SPF,2)**2,axis=(1,2))/SPF
    sec=-.691+10*np.log10(np.maximum(1.e-10,np.convolve(per_frame,np.ones(24)/24.,'valid')))
    ix=int(np.argmax(sec))
    print('Strongest second f%d to %d %.2f LUFS'%(ix+1,ix+24,sec[ix]))
    return dict(sections=levels,strongest_second=dict(start=ix+1,end=ix+24,lufs=round(float(sec[ix]),2)),
                frame_lkfs=(-.691+10*np.log10(np.maximum(per_frame,1.e-10))).round(2).tolist(),
                mono_loss_db=round(rel_db(rms(audio.mean(axis=1))/rms(audio)),3),
                stereo_correlation=round(float(np.corrcoef(audio.T)[0,1]),5))
def publish(result,meta,processing,candidate,preview):
    sf.write(candidate,result,SR,subtype='PCM_24')
    sf.write(QC/'monitor.wav',signal.resample_poly(result,1,2,axis=0),24000,subtype='PCM_16')
    qc=report(result)
    aac=QC/'aac_check.m4a'
    subprocess.run([FFMPEG,'-nostdin','-y','-v','error','-threads','2','-i',str(candidate),'-c:a','aac',
                    '-b:a','320k','-ar','48000','-ac','2',str(aac)],check=True)
    wav,compressed=loudness(candidate),loudness(aac)
    print('WAV',wav,'AAC',compressed,flush=True)
    rec=dict(**meta,**qc,gains=GAINS,processing=processing,wav=wav,aac=compressed,wav_sha256=sha(candidate),
              samples=len(result),sample_rate=SR,channels=result.shape[1],created=datetime.datetime.now().astimezone().isoformat())
    save_json(QC/'candidate.json',rec)
    if preview:return
    for data in (wav,compressed):
        assert abs(data['input_i']+16)<.5 and data['input_tp']<-1.5,data
    assert result.shape==(1440000,2)
    save_json(QC/'mix_report.json',rec)
    sources.credits(list(SOURCES.values()),set(meta['used']))
    tmp=MIX.with_suffix('.tmp')
    shutil.copyfile(candidate,tmp)
    tmp.replace(MIX)
    print('Released',MIX,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--rebalance',action='store_true')
    p.add_argument('--preview',action='store_true')
    p.add_argument('--fall',type=local,default=ROOT)
    p.add_argument('--dive',type=local)
    p.add_argument('--ending',type=local)
    p.add_argument('--burst',type=local,default=ROOT)
    a=p.parse_args()
    if not a.rebalance:save_buses(Take(a.fall,a.burst,a.dive,a.ending))
    meta=json.loads((QC/'stem_info.json').read_text())
    result,processing=combine(meta)
    publish(result,meta,processing,QC/'candidate.wav',a.preview)
