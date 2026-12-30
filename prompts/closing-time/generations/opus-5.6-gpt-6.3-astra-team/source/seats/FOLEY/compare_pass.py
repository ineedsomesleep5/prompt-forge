"""Independent checks of changes to a printed candidate, referencing actual v5.
The high-mid figures are unweighted stereo RMS per channel. The phase result is
the magnitude of the narrow Fourier term at 24 Hz in the 2–6.4 kHz energy
envelope, divided by total envelope power. It does not depend on overall trim.
"""
from relay_check import *
from edge_profile import edge
import json
def sha_audio(version):
    file=SOUND/('mix_'+version+'.wav')
    stamp=load(SOUND/'qc'/(version+'.json'))
    assert sha(file)==stamp['print_sha256']
    x,sr=sf.read(file,dtype='float32',always_2d=True)
    assert sr==SR and x.shape==(60*SR,2) and sf.info(file).subtype=='PCM_24'
    return stamp,x
def extra_checks(report,manifest,log):
    # The three-frame chaser is a bulb cam, so the standard tube/neon sweep
    # doesn't include it. Check each audible replacement through the same filter.
    s=mix.Stage()
    lamp=load(CHECKS/'lamp_hits.json')
    rows=[]
    modified=[r for r in manifest['events'] if Path(r['file']).stem.endswith(('_v6','_v6f'))]
    for r in modified:
        k=r['id']
        p=SOUND/r['file']
        assert sha(p)==report['effects']['dry_files'][p.name]
        e=s.events[k]
        assert e['frame']==r['frame']
        bus,args=mix.event_level(s,r,e)
        assert bus=='fixtures'
        args=mix.stores.perspective(s,r,e,args)
        x,args=mix.focus.foreground(s,r,mix.snd(p),args)
        args['level']+=report.get('relay_trim',{}).get(k,0.)
        if k in report.get('fixture_tone',{}):
            lift,body,room=report['fixture_tone'][k]
            args['level']+=lift;args['room']*=float(mix.amp(room))
            x=mix.bell(x,880,.86,body)
        if r.get('end_frame'):x=mix.fade(x[:(r['end_frame']-r['frame'])*SPF],0,.036)
        s.route(k,'combined',x,r['frame'],r['pos'],**args)
        recorded=log[k,r['file']]
        assert s.log[-1]['onset_ms']==recorded['onset_ms']
        assert abs(s.log[-1]['first_167ms_peak']-recorded['first_167ms_peak'])<.05
        if k=='ROCKET':keys=range(e['frame'],561,3)
        elif k.startswith('FROND_'):keys=lamp[k]['hits']
        else:
            limit=560 if k.startswith('ARCADE_') else 1090
            keys=sorted({e['frame']}|{f for f in lamp[k]['hits'] if f<=limit})
        for f in keys:
            j=(f-1)*SPF;span=slice(j,j+3*SPF)
            if 'solo' in s.direct:s.direct['solo'][span]=0.
            off=(f-e['frame'])*SPF
            s.route(k,'solo',x[off:off+round(.012*SR)],f,r['pos'],**args)
            head=np.linalg.norm(s.direct['solo'][span],axis=1)
            assert np.max(head)>0
            at=int(np.flatnonzero(head>.2*head.max())[0])
            strongest=int(np.argmax(head))
            rows.append(dict(id=k,frame=f,arrival20_ms=round(at*1000/SR,3),peak_ms=round(strongest*1000/SR,3),
                             peak_db=round(float(dbv(head.max()/np.sqrt(2))),2)))
    assert len(rows)==(195 if len(modified)==29 else 170) and len(modified) in (21,29)
    assert all(r['arrival20_ms']<1000/ct.FPS for r in rows)
    savecsv('checked_direct_'+report['version']+'.csv',rows)
    return dict(contacts=len(rows),sources=len(modified),latest20_ms=max(r['arrival20_ms'] for r in rows),
                latest_attack_peak_ms=max(r['peak_ms'] for r in rows))
def run(ver):
    assert ver.isalnum() and ver.startswith('v6')
    old,a=sha_audio('v5')
    new,b=sha_audio(ver)
    assert new['sources']['events.json']==old['sources']['events.json'] and new['sources']['camera.json']==old['sources']['camera.json']
    assert new['program_input']==old['program_input']
    sheet=next(p for p in (SOUND/'foley_v6f.json',SOUND/'foley_v6.json',SOUND/'foley.json') if p.exists() and sha(p)==new['sources']['foley.json'])
    prior=next(p for p in (SOUND/'foley_v5.json',SOUND/'foley.json') if p.exists() and sha(p)==old['sources']['foley.json'])
    manifest=load(sheet);original=load(prior)
    assert len(manifest['events'])==len(original['events'])==360
    assert all(row==dict(orig,file=row['file']) for row,orig in zip(manifest['events'],original['events']))
    log={(r['id'],r['reference']):r for r in load(SOUND/'qc'/(ver+'_placement.json'))}
    extra=extra_checks(new,manifest,log)
    mask=np.zeros(len(a),dtype=bool)
    frames={'tape':(193,233),'arcade':(479,563),'menus':(890 if extra['sources']==29 else 923,1091)}
    for region,(f,l) in frames.items():
        j,k=(f-1)*SPF,(l-1)*SPF
        mask[j:k]=True
    changed=np.any(a!=b,axis=1)
    n=int(np.sum(changed&~mask))
    assert n==0,(n,np.flatnonzero(changed&~mask)[[0,-1]])
    slices={**frames,'arcade sign':(479,511),'chaser':(512,561),'fronds':(890,924),'menu':(950,1091),
        'tape first second':(193,217),'arcade requested':(490,561)}
    rows=[]
    for area,(f,l) in slices.items():
        j,k=(f-1)*SPF,(l-1)*SPF
        for stamp,x in [('v5',a),(ver,b)]:
            segment=x[j:k]
            e=edge(segment)
            y=bandview(segment)
            hi_db=round(float(dbv(rms(y))),3)
            row=dict(region=area,version=stamp,first=f,last=l-1,high=hi_db,**e)
            rows.append(row)
    savecsv('checked_regions_'+ver+'.csv',rows)
    for r,v in zip(rows[::2],rows[1::2]):
        print(r['region'],'K',round(v['loudness']-r['loudness'],2),'HF',round(v['high']-r['high'],2),
              '24Hz',r['power24'],v['power24'],'peak',round(v['peak2ms']-r['peak2ms'],2))
    info=dict(version=ver,sha256=new['print_sha256'],v5=old['print_sha256'],exact_equality_outside=not n,
        frames_first_last_inclusive={k:[f,l-1] for k,(f,l) in frames.items()},tested_stereo_pairs_outside=int(np.sum(~mask)),
        changed_sample_pairs=int(changed.sum()),**extra,integrated_lufs=round(float(meter.measure(b)),3))
    (CHECKS/('checked_'+ver+'.json')).write_text(json.dumps(info,indent=1)+'\n')
    print(info)
if __name__=='__main__':run(sys.argv[1])
