"""Compare private prints with v5 at sample precision. Also works after promotion."""
from candidate import *
import collections
PULSE_DIR=ROOT/'seats'/'FOLEY'/'checks'
def meter_pair(a,b,fn):
    p,q=map(lambda x:float(fn(x)),(a,b))
    return [round(p,3),round(q,3),round(q-p,3)]
def k(x):
    return float(lufs(np.mean(weight(x)**2,axis=0,dtype=np.float64).sum()))
def bright(x):
    return band(x,2000,6800,n=3)
def cadence(x):
    # Magnitude of 24 Hz modulation of high-band energy. At each audio
    # sample histogram the energy by the phase within the picture frame.
    # The first Fourier coefficient, normalized by total energy, is in
    # [0,1]. A pure pulse train with every peak exactly on a frame tends
    # towards one. It is an index of lockstep sound, not an onset count.
    z=np.sum(bright(x).reshape(-1,SPF,2)**2,axis=(0,2),dtype=np.float64)
    return float(abs(np.fft.rfft(z)[1])/z.sum())
def physical_peaks(x):
    z=bright(x)
    series=db(rms(z[:len(z)//192*192].reshape(-1,192,2),axis=(1,2)))
    return len(signal.find_peaks(series,height=-29,prominence=7,distance=7)[0])
def presence(x):
    return db(rms(bright(x)))
def sections(meta):
    group=meta['comparison']['windows']
    events={e['id']:e['frame'] for e in ct.events()}
    start=lambda key:(events[key]-1)*SPF
    pts={key:row[:2] for key,row in group.items()}
    pts['first second of spool']=(start('MUSIC_START'),start('MUSIC_START')+FS)
    pts['arcade neon']=(start('ARCADE_SIGN_01'),start('ROCKET'))
    pts['arcade chaser']=(start('ROCKET'),pts['arcade'][1])
    pts['fronds']=(start('FROND_01'),start('MENU_01'))
    pts['menu 1 onward']=(start('MENU_01'),pts['menus'][1])
    pts['menu f950 onward']=(start('F2')-SPF,pts['menus'][1])
    pts['first strike']=(start('ESC'),start('ESC')+FS//2)
    pts['cup drip']=(start('TABLE_DRIP'),start('TABLE_DRIP')+FS//2)
    return {t:slice(*r) for t,r in pts.items()}
def verify(tag):
    meta=readjson(QC/(tag+'.json'))
    old=SOUND/'mix_v5.wav'; new=SOUND/('mix_'+tag+'.wav')
    assert sha(old)==V5 and sha(new)==meta['print_sha256']
    assert set(FIVE['stems'])==set(meta['stems'])
    assert meta['master']==FIVE['master']
    active=np.zeros(N,bool)
    for i,j,*_ in meta['comparison']['windows'].values():active[i:j]=True
    regions=sections(meta)
    a=snd(old);b=snd(new)
    assert a.shape==b.shape==(N,2)
    whole=np.any(a!=b,axis=1)
    assert not whole[~active].any()
    meter={}
    for t,r in regions.items():
        meter[t]=dict(frames=[r.start//SPF+1,r.stop//SPF],print_lk=meter_pair(a[r],b[r],k),
          print_presence=meter_pair(a[r],b[r],presence),
          print_dbfs=meter_pair(a[r],b[r],lambda x:db(rms(x))),
          changed_pcm=int(whole[r].sum()))
    onsets=readjson(QC/(tag+'_placement.json'))
    before=readjson(QC/('v5_placement.json' if (QC/'v5_placement.json').exists() else 'placement.json'))
    requested={x['id'] for x in meta['comparison']['changed_dry']}|set(meta['relay_trim'])
    unexpected=[]
    assert len(before)==len(onsets)
    for c,d in zip(before,onsets):
        if c!=d and c['id'] not in requested:unexpected.append(c['id'])
        assert (c['frame'],c['delay_ms'],c['pan_start'],c['length'])==(d['frame'],d['delay_ms'],d['pan_start'],d['length']),c
    assert not unexpected,unexpected
    paths=meta.get('stem_sha',{})
    differences={}
    if paths:
        src=STEMS
        if readjson(QC/'last_build.json')['version']!='v5':src=TESTDIR/'v5'
        cand=TESTDIR/tag
        assert (cand/'fixtures.wav').is_file()
        for name in FIVE['stems']:
            orig=src/(name+'.wav');trial=cand/(name+'.wav')
            assert sha(orig)==readjson(BASE)['sources']['stems'][name] and sha(trial)==paths[name]
            x=snd(orig);y=snd(trial)
            changed=np.any(x!=y,axis=1)
            assert not changed[~active].any(),name
            if name not in ('reverb','detail','fixtures'):assert not changed.any(),name
            if name=='detail':
                tape=regions['tape']
                assert not changed[:tape.start].any() and not changed[tape.stop:].any()
            differences[name]=int(changed.sum())
            if name=='fixtures':
                for t,r in regions.items():
                    if 'strike' in t or 'cup' in t:continue
                    meter[t].update(relay_lk=meter_pair(x[r],y[r],k),
                        relay_presence=meter_pair(x[r],y[r],presence),
                        modulation=meter_pair(x[r],y[r],cadence),
                        loud_peaks=meter_pair(x[r],y[r],physical_peaks))
            if name=='music':
                r=regions['first second of spool']
                meter['first second of spool']['music_over_other_lk']=meter_pair(a[r],b[r],lambda s:k(x[r])-k(s-x[r]))
            if name=='reverb':
                for t,r in regions.items():meter[t]['return_lk']=meter_pair(x[r],y[r],k)
    pulse_path=PULSE_DIR/('pulses_'+tag+'.csv')
    lamps={}
    if pulse_path.exists():
        comp=readjson(pulse_path.with_suffix('.json'))
        assert comp['print_sha256']==meta['print_sha256']
        paths=(PULSE_DIR/'pulses_v5.csv',pulse_path)
        f,g=[list(csv.DictReader(p.open(encoding='utf-8-sig'))) for p in paths]
        assert [(r['id'],r['frame']) for r in f]==[(r['id'],r['frame']) for r in g]
        lamps=dict(count=len(g),latest_ms=max(float(r['arrival20_ms']) for r in g),
                   latest_peak_ms=max(float(r['peak_ms']) for r in g))
        assert 0<lamps['latest_ms']<1000/ct.FPS
    out=dict(v5_sha256=V5,version=tag,print_sha256=meta['print_sha256'],
        unchanged_outside_frames=int((~active).sum()),changed_outside=int(whole[~active].sum()),
        changed_inside=int(whole[active].sum()),changed_stereo_samples_by_stem=differences,
        unrequested_placements_changed=unexpected,lamps=lamps,sections=meter,
        interpreted_as='Each triple is v5, test, test minus v5. LK is ungated integrated over the exact passage. Presence is RMS dBFS in 2.0–6.8 kHz. Modulation is the normalized 24 Hz component of the presence-band energy. Peak counts use 4 ms RMS bins, 28 ms holdoff, -29 dBFS minimum and 7 dB prominence.')
    writejson(QC/(tag+'_delta.json'),out)
    print(tag,meta['output']['lufs'],meta['output']['estimated_dbtp'],lamps,differences)
    print('stereo instants compared outside edits',out['unchanged_outside_frames'],'differing',out['changed_outside'])
    for t,r in meter.items():
        print(t,*[r.get(k) for k in ['print_lk','print_presence','relay_presence','modulation','loud_peaks']])
    return out
if __name__=='__main__':
    for name in sys.argv[1:] or ['v6']:verify(name)
