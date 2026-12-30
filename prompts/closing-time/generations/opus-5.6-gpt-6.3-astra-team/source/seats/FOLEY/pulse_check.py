"""Check the first 12 ms of every actual lamp attempt through MIX's moving direct path.
Each local clip starts at its own picture frame. Cutting the clip eliminates the
previous starter's ringing from this onset test. This is a direct-path measurement,
not the detectability of an isolated attempt under simultaneous sounds.
"""
from check import *
from verify import load,sha
sys.path.insert(0,str(BASE.parent/'MIX'))
import mix
def run(candidate=None):
    qc=SOUND/'qc'
    report=load(qc/(candidate+'.json' if candidate else 'last_build.json'))
    if candidate:
        assert candidate.isalnum() and candidate.startswith('v6') and candidate==report['version']
        manifest=SOUND/report['comparison']['source_manifest']
        target=SOUND/('mix_'+candidate+'.wav')
    else:
        assert report['published']
        manifest=SOUND/'foley.json'
        target=SOUND/'final_mix.wav'
    assert sha(target)==report['print_sha256']
    for name,digest in {**mix.inputs(),'foley.json':sha(manifest)}.items():
        assert report['sources'][name]==digest, 'Current show differs from print. Rebuild before testing.'
    hits=load(CHECKS/'lamp_hits.json')
    recorded={(r['id'],r['reference']):r for r in load(qc/(report['version']+'_placement.json'))}
    stage=mix.Stage()
    spf=mix.SPF
    rows=[];errors=[]
    for r in load(manifest)['events']:
        name=r['id']
        if name not in hits or r['role']=='bed':continue
        assert Path(r['file']).stem in {hits[name]['file']+suffix for suffix in ('','_v6','_v6f')},r
        path=SOUND/r['file']
        assert sha(path)==report['effects']['dry_files'][path.name]
        z=hits[name]
        e=stage.events[name]
        _,settings=mix.event_level(stage,r,e)
        args=mix.stores.perspective(stage,r,e,settings)
        actual=mix.snd(path)
        if report.get('foreground_pass',False):
            actual,args=mix.focus.foreground(stage,r,actual,args)
        if name in report.get('relay_trim',{}):args['level']+=report['relay_trim'][name]
        if name in report.get('fixture_tone',{}):
            lift,body,room=report['fixture_tone'][name]
            args['level']+=lift
            args['room']*=float(mix.amp(room))
            actual=mix.bell(actual,880,.86,body)
        if r.get('end_frame') is not None:
            assert not r['loop']
            actual=mix.fade(actual[:(r['end_frame']-r['frame'])*spf],0,.036)
        def route(signal,frame):
            j=(frame-1)*spf
            span=slice(j,j+len(signal)+2*spf)
            if 'isolated' in stage.direct:stage.direct['isolated'][span]=0
            stage.route(name,'isolated',signal,frame,e['pos'],**args)
            return np.linalg.norm(stage.direct['isolated'][span],axis=1)
        full=route(actual,r['frame'])
        rec=recorded[name,r['file']]
        errors.append(abs(stage.log[-1]['first_167ms_peak']-rec['first_167ms_peak']))
        assert stage.log[-1]['onset_ms']==rec['onset_ms']
        for f,offset in zip(z['hits'],z['local_samples']):
            assert offset==(f-r['frame'])*spf
            attack=route(actual[offset:offset+round(.012*SR)],f)
            peak=float(np.max(attack))
            assert peak>0
            start=int(np.flatnonzero(attack>.20*peak)[0])
            stop=int(np.argmax(attack))
            region=full[offset+start:offset+start+round(.008*SR)]
            assert region.size>0
            rows.append(dict(id=name,frame=f,active=z['active'],offset_samples=offset,
                             arrival20_ms=round(1000*start/SR,3),peak_ms=round(1000*stop/SR,3),
                             head_peak_dbfs=round(float(db(peak/np.sqrt(2))),2),
                             full_region_peak_dbfs=round(float(db(region.max()/np.sqrt(2))),2),
                             distance_m=stage.log[-1]['distance_m']))
    assert max(errors)<.05,'Source propagation changed since this print'
    assert len(rows)==sum(len(v['hits']) for v in hits.values())
    out='pulses_'+report['version']
    savecsv(out+'.csv',rows)
    summary=dict(print_sha256=report['print_sha256'],version=report['version'],groups=len(errors),pulses=len(rows),
      max_peak_error_db=max(errors),latest_ms=max(r['arrival20_ms'] for r in rows),
      latest_peak_ms=max(r['peak_ms'] for r in rows),late=[r for r in rows if r['arrival20_ms']>=1000/ct.FPS],
      arrow=[(r['frame'],r['arrival20_ms']) for r in rows if r['id']=='FOOD_ARROW'])
    print(summary)
    assert summary['late']==[]
    assert sha(target)==report['print_sha256']
    (CHECKS/(out+'.json')).write_text(json.dumps(summary,indent=1))
if __name__=='__main__':run(sys.argv[2] if len(sys.argv)==3 and sys.argv[1]=='--candidate' else None)
