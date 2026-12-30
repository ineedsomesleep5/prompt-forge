"""Disentangle the last strike, its room return and the remaining air.
Reads the exact printed samples and stem sum, never playback or a true-peak claim.
"""
from check import *
from verify import load,sha
def level(x):
    return round(float(db(np.sqrt(np.mean(x.astype('f8')**2)))),3)
def release():
    q=load(SOUND/'qc'/'last_build.json')
    p=SOUND/'final_mix.wav'
    assert q['published'] and sha(p)==q['print_sha256']
    table=SOUND/'foley.json'
    assert sha(table)==q['sources']['foley.json'],'Wait for matching print'
    cues=sorted([r for r in load(table)['events'] if r['id'].startswith('TICK_')],key=lambda r:r['frame'])[-3:]
    origin=round(ct.t(cues[0]['frame'])*SR)
    data,sr=sf.read(p,start=origin)
    assert sr==SR and data.ndim==2
    tracks={k:sf.read(SOUND/'stems'/(k+'.wav'),start=origin)[0] for k in q['stems']}
    residual=float(db(np.max(abs(data-sum(tracks.values())))))
    assert residual<-85,'stems do not match print'
    air=tracks['atmosphere']
    useful={'print':data,'clock':tracks['clock'],'room':tracks['reverb'],'air':air,'other_including_room':data-air}
    stamps=[]
    for e in cues:
        f=SOUND/e['file']
        assert sha(f)==q['effects']['dry_files'][f.name]
        dry=readdry(f.stem)
        pos=round(ct.t(e['frame'])*SR)-origin
        def span(a,b):
            cut=slice(pos+round(a*SR),pos+round(b*SR))
            return {k:level(y[cut]) for k,y in useful.items()}
        dry_on=int(np.flatnonzero(abs(dry)>.05*np.max(abs(dry)))[0])
        w=tracks['clock'][pos:pos+SR]
        crossing=np.flatnonzero(abs(w).max(axis=1)>.05*np.max(abs(w)))
        stamps.append(dict(id=e['id'],file=f.name,duration_ms=round(len(dry)*1000/SR,4),
            dry_onset_ms=round(dry_on*1000/SR,4),direct_ms=round(crossing[0]*1000/SR,3),
            last_above_5pct_ms=round(crossing[-1]*1000/SR,3),dry_head_9ms=level(dry[:round(SR*.009)]),
            dry_last_10ms=level(dry[-SR//100:]),start100=span(0,.1),tail900=span(.1,1.)))
    tail=data[pos+SR//10:]
    rows=[]
    assert len(tail)==round(.9*SR)
    for i in range(10,100):
        bins=span(.01*i,.01*(i+1))
        rows.append(dict(ms=i*10,**bins))
    d=dict(version=q['version'],sha256=q['print_sha256'],units='unweighted stereo RMS dBFS, dry in mono',
           max_stem_residual_dbfs=round(residual,3),ticks=stamps,tail_10ms_peak_rms=max(r['print'] for r in rows),
           tail_10ms_over_air_max_db=round(max(r['print']-r['air'] for r in rows),3),
           last_100ms=span(.9,1.),last_sample_dbfs=level(tail[-1]))
    assert sha(p)==d['sha256']
    path=CHECKS/('release_'+q['version']+'.json')
    path.write_text(json.dumps(d,indent=1))
    savecsv(path.stem+'.csv',rows)
    print(q['version'],stamps[-1])
    print('10ms peak after 100ms',d['tail_10ms_peak_rms'],'over air',d['tail_10ms_over_air_max_db'],'dB. Last 100 ms',d['last_100ms'])
if __name__=='__main__':release()
