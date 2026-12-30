"""Reproduce the proposed or published v6 programme in memory without touching any mix files."""
from candidate import *

def reproduce():
    m=readjson(QC/'v6.json')
    active=readjson(QC/'last_build.json')
    approved=active['version']=='v6'
    assert approved or active['version']=='v5'
    oldmanifest=SOUND/'foley_v5.json' if approved else RAW
    olddir=TESTDIR/'v5' if approved else STEMS
    old=readjson(BASE)
    manifest=SOUND/m['comparison']['source_manifest']
    assert sha(oldmanifest)==FIVE['sources']['foley.json']
    assert sha(manifest)==m['sources']['foley.json']
    assert inputs()==active['sources'] and fingerprint()==m['program_input']
    assert sha(MASTER)==active['print_sha256']
    assert sha(SOUND/'mix_v5.wav')==V5 and sha(GAIN)==old['gain_sha']
    assert sha(QC/'geometry.json')==m['geometry_hash']
    stage,src,d=render(oldmanifest,{},None)
    assert src==FIVE['effects']
    dry,gain,stats=finish(stage,sum(d.values()))
    assert stats==FIVE['master'] and np.array_equal(gain,np.load(GAIN))
    for name in FIVE['stems']:
        path=olddir/(name+'.wav')
        assert sha(path)==old['sources']['stems'][name]
        assert np.array_equal(d[name]*gain[:,None],snd(path)),name
    v5=snd(SOUND/'mix_v5.wav')
    assert rms(dry-v5)<1e-7
    del d,dry,stage
    stage,src,d=render(manifest,m['relay_trim'],m['fixture_tone'])
    assert src==m['effects']
    spans=m['comparison']['windows']
    assert {k:tuple(v) for k,v in spans.items()}==approvals(stage,True)
    active_samples=np.zeros(N,bool)
    total=np.zeros_like(v5)
    for name,h in m['stem_sha'].items():
        y=snd(olddir/(name+'.wav'))
        for part,span in spans.items():
            i,j=span[:2];active_samples[i:j]=True
            if name not in ('fixtures','reverb') and not (part=='tape' and name=='detail'):continue
            target=d[name][i:j]*gain[i:j,None]
            y[i:j]+=window_gain(span)[:,None]*(target-y[i:j])
        path=(STEMS if approved else TESTDIR/'v6')/(name+'.wav')
        assert sha(path)==h and np.array_equal(y,snd(path)),name
        total+=y
    rng=np.random.default_rng(1996)
    expected=(np.round(total.astype(float)*2**23+rng.random(total.shape)-rng.random(total.shape))/2**23).astype(F)
    expected[~active_samples]=v5[~active_samples]
    printfile=SOUND/'mix_v6.wav'
    assert sha(printfile)==m['print_sha256']
    actual=snd(printfile)
    count=int(np.count_nonzero(expected!=actual))
    assert count==0
    result=dict(print_sha256=sha(printfile),v5_parent_print=V5,
        parent_float_stems_verified=len(FIVE['stems']),parent_gain_identical=True,
        v6_float_stems_verified=len(m['stems']),pcm_channels=2,pcm_samples_per_channel=N,
        differing_samples=count,published=approved)
    writejson(QC/'v6_reproduction.json',result)
    print(result)
if __name__=='__main__':reproduce()
