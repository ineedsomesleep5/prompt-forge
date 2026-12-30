"""Measured checks on the last PCM print. All playback tests are numerical."""
from mix import *

def stereo(x):return np.stack((x,x),axis=1) if x.ndim==1 else x
def simulate(x,device):
    if device=='mono':return x.mean(axis=1)
    if device=='phone':
        y=band(x.mean(axis=1),295,7350,n=3)
        return bell(y,2280,.82,2.4)
    if device=='phones':
        y=x.copy()
        # Near-ear headphone crossfeed test, weak delayed LF leak to other ear.
        y[19:]+=.152*filt(x[:-19,::-1],1320,n=1)
        return y/1.08
    return x
def tone_scan(x):
    """Windowed power fractions in 1-second Hann windows. Exclude DC."""
    mask=[60.,120.,180.,240.,360.,480.,720.,15734.]
    t=np.hanning(FS).astype(F)
    freq=np.fft.rfftfreq(FS,1/FS)
    out=[]
    for i in range(0,len(x)-FS+1,FS//4):
        spec=(np.abs(np.fft.rfft(x[i:i+FS].T*t,axis=1))**2).sum(axis=0)
        total=spec.sum()
        bands={}
        for f in mask:
            w=22 if f>1000 else 2
            power=spec[abs(freq-f)<=w].sum()
            bands[str(int(f))]=round(float(10*np.log10(max(power,1e-30)/max(total,1e-26))),2)
        out.append(dict(t=i/FS,band_db_rel=bands))
    return out
def discontinuities(y):
    # Compare a large one-sample jump with nearest 10 ms on both sides,
    # discounting +/- 3 samples. Distinguish sharp attacks with nearby support.
    d=np.max(np.abs(np.diff(y,axis=0)),axis=1)
    prev=ndimage.maximum_filter1d(d,480,origin=239)
    nxt=ndimage.maximum_filter1d(d,480,origin=-240)
    context=np.maximum(prev[:-8],nxt[8:])
    ratio=d[4:-4]/np.maximum(context,1.e-9)
    idx=np.flatnonzero((ratio>2.80)&(d[4:-4]>.008))
    return dict(max_jump_dbfs=round(float(db(d.max())),3),
        peak_jump_at=round(float(np.argmax(d)/FS),6),isolated_count=len(idx),
        isolated_jump_s=[round(float((i+4)/FS),6) for i in idx[:24]])
def levels(y):
    e=np.mean(weight(y).reshape(ct.F_END,SPF,-1)**2,axis=1).sum(axis=1)
    return lufs(e)
def window(x,t0,t1):return x[max(0,round(t0*FS)):round(t1*FS)]
def checks(version=None,stemdir=STEMS,manifest=None):
    meta=readjson(QC/('last_build.json' if version is None else version+'.json'))
    prefix='' if version is None else version+'_'
    source=SOUND/('mix_'+meta['version']+'.wav')
    assert sha(source)==meta['print_sha256']
    info=sf.info(source)
    assert info.frames==N and info.channels==2 and info.subtype=='PCM_24' and info.samplerate==FS
    x=snd(source)
    print('CHECK',source.name,info.frames,info.samplerate,info.channels,info.subtype)
    log=readjson(QC/(prefix+'placement.json'))
    leads=[r for r in log if r['priority']]
    onsets=[r for r in leads if r['onset_ms'] is not None]
    errors=[r['id'] for r in leads if r['onset_ms'] is None or r['onset_ms']>1000/ct.FPS]
    latest=max(onsets,key=lambda r:r['onset_ms'])
    print('isolated direct starts',len(onsets),'latest',latest['id'],latest['onset_ms'],'ms, exceptions',errors)
    onset_meta=dict(measured=len(onsets),expected=len(leads),latest_ms=latest['onset_ms'],latest_id=latest['id'],
                    outside_one_frame=errors,worst_delay_ms=max(e['delay_ms'] for e in log))
    foley=readjson(manifest if manifest is not None else SOUND/'foley.json')
    loops=set()
    for r in foley['events']:
        if r['loop'] and r['end_frame'] is not None:
            p=SOUND/r['file'];n=sf.info(p).frames
            loops.update(range((r['frame']-1)*SPF+n,(r['end_frame']-1)*SPF,n))
    # Measure all loop period boundaries on the print. The source-level validity
    # of each standalone loop is separately addressed by the FOLEY department.
    ratios=[]
    for j in sorted(loops):
        if j>=N:continue
        cut=np.max(np.abs(x[j]-x[j-1]))
        surround=np.diff(x[max(0,j-240):min(N,j+240)],axis=0)
        ratios.append((float(cut/max(rms(surround),1.e-12)),j/FS))
    click=discontinuities(x)
    click['loop_boundaries_checked']=len(ratios)
    click['largest_loop_boundary_ratio_and_time']=max(ratios) if ratios else None
    print('clicks',click)
    # Metered interchannel relationship in 500 ms blocks.
    xx=x.reshape((-1,FS//2,2))
    corr=np.array([np.corrcoef(z.T)[0,1] for z in xx])
    loss=db(rms(xx.mean(axis=2),axis=1)/rms(xx,axis=(1,2)))
    mono=dict(worst_lost_db=round(-float(loss.min()),2),worst_time=float(np.argmin(loss)*.5),
              worst_corr=round(float(corr.min()),3),overall_corr=round(float(np.corrcoef(x.T)[0,1]),3))
    print('mono',mono)
    tics=[r for r in leads if r['id'] in ('TICK_02','TICK_03','TICK_04','TICK_57','TICK_58','TICK_59')]
    tests={}
    for device in ('stereo','mono','phone','phones'):
        y=stereo(simulate(x,device))
        yk=weight(y)
        tests[device]=dict(lufs=round(measure(y),3),peaks_dbfs=round(float(db(np.max(np.abs(y)))),3))
        contrasts={}
        for e in tics:
            t0=ct.t(e['frame'])+e['onset_ms']*.001
            peak=db(rms(window(yk,t0,t0+.117)))
            prior=db(rms(window(yk,t0-.121,t0-.004)))
            contrasts[e['id']]=round(float(peak-prior),2)
        tests[device]['tick_jump_db_117ms']=contrasts
        print(device,tests[device])
    tone=tone_scan(x)
    writejson(QC/(prefix+'mains.json'),tone)
    summary={}
    for hz in tone[0]['band_db_rel']:
        top=max(tone,key=lambda r:r['band_db_rel'][hz])
        summary[hz]={'db_relative':top['band_db_rel'][hz],'at':top['t']}
    print('mains & CRT',summary)
    # Sum of exported float stems must match before dither.
    master_sum=np.zeros_like(x,dtype=float)
    frame_info=dict(mix_lufs=levels(x).round(2).tolist())
    for name in meta['stems']:
        stem=snd(stemdir/(name+'.wav'))
        frame_info[name]=np.round(levels(stem),2).tolist()
        master_sum+=stem
    sum_db=round(float(db(rms(master_sum-x))),2)
    print('stem residual RMS',sum_db)
    master=profile(x)
    master.update(duration_s=info.frames/FS,frames=info.frames,bits=24,rate=FS,channels=info.channels,
        last_10ms_db=round(float(db(rms(x[-480:]))),2),endpoints=x[[0,-1]].tolist())
    print('PCM',master)
    reference=inputs()
    if manifest is not None:reference['foley.json']=sha(manifest)
    report=dict(print=source.name,master=master,stem_sum_residual_db=sum_db,onsets=onset_meta,
        clicks=click,compatibility=tests,mono=mono,tones=summary,inputs_current=meta['sources']==reference,
        listening='This script measures signals and simulates listening devices. Separate agent auditions of v5 and v6 are recorded in sound/LISTENING.md.')
    writejson(QC/(meta['version']+'_checks.json'),report)
    writejson(QC/(prefix+'frame_levels.json'),frame_info)
    return report
if __name__=='__main__':checks()
