"""Read-only, cross-department verification of actual files. Never auto-promote a mix."""
from check import *
from collections import Counter
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):return json.loads(path.read_text('utf-8-sig'))
def verify():
    live=ct.load('events.json')
    doc=live
    foley=load(SOUND/'foley.json')
    report=SOUND/'qc'/'last_build.json'
    cue_path=Path(ct.COMMON)/'events.json'
    camera_path=Path(ct.COMMON)/'camera.json'
    # During preview, CAMERA can advance the working sheet while MIX and all
    # source WAVs stay pinned to the published assembly. Never silently relabel.
    if report.exists():
        print_info=load(report)
        folder=(BASE.parents[1]/str(print_info.get('assembly',''))).resolve()
        if (folder.is_relative_to(BASE.parents[1]) and print_info.get('assembly') and
            print_info['sources']['foley.json']==sha(SOUND/'foley.json') and
            (folder/'events.json').exists() and sha(folder/'events.json')==print_info['sources']['events.json']):
            cue_path=folder/'events.json';doc=load(cue_path)
            if (folder/'camera.json').is_file():camera_path=folder/'camera.json'
    rows=foley['events']
    E={e['id']:e for e in doc['events'] if e['type']!='music'}
    I={x['id'] for x in rows}
    assert doc['version']==foley['source_version'] and foley['sr']==SR
    assert I==set(E), (I-set(E),set(E)-I)
    for x in rows:
        e=E[x['id']]
        assert x['frame']==e['frame'] and x['pos']==e['pos']
        assert not x['loop'] or x['end_frame']==e['end']
        assert x['end_frame'] in (None,e['end'])
        assert (SOUND/x['file']).is_file() and np.isfinite(x['gain_db'])
    dry=library()
    maxpeak=max(float(y['peak']) for y in dry)
    attacks=[x for x in dry if not x['loop']]
    loops=[x for x in dry if x['loop']]
    assert all(x['onset_ms']<1000/ct.FPS for x in attacks)
    assert all(x['seam_diff_sigma']<5 for x in loops)
    with (SOUND/'LEDGER.csv').open(encoding='utf-8-sig') as fp:merged={x['name']:x for x in csv.DictReader(fp)}
    with (SOUND/'LEDGER_FOLEY.csv').open(encoding='utf-8-sig') as fp:owned={x['name']:x for x in csv.DictReader(fp)}
    refs={k:v for k,v in owned.items() if k.endswith('.ogg')}
    assert all(v['licence']=='CC0 1.0' and v['link'].startswith('https://freesound.org/people/') for v in refs.values())
    assert len(refs)==len(list(REF.glob('*.ogg')))
    missing=sorted(k for k,v in owned.items() if merged.get(k)!=v)
    lamp=load(CHECKS/'lamp_hits.json')
    for k,x in lamp.items():
        assert k in E
        assert all((a-E[k]['frame'])*SR//ct.FPS==b for a,b in zip(x['hits'],x['local_samples']))
        assert not x['dead'] or not any(r['loop'] for r in rows if r['id']==k)
    dry_sha={x['file']:x['sha256'] for x in dry}
    active={Path(x['file']).name for x in rows}
    ref_sha={k:sha(SOUND/k) for k in refs}
    result=dict(events_version=doc['version'],live_events_version=live['version'],
        cue_table=cue_path.relative_to(BASE.parents[1]).as_posix(),non_music=len(E),placements=len(rows),active_wavs=len(active),
        dry_library=len(dry),dry_attacks=len(attacks),dry_loops=len(loops),max_peak_dbfs=maxpeak,
        latest_attack_to_five_percent_ms=max(x['onset_ms'] for x in attacks),
        max_wrap_difference_sigma=max(x['seam_diff_sigma'] for x in loops),
        ledger_entries=len(owned),ledger_needs_mix_merge=missing,cc0_recordings=len(refs),
        fixtures=Counter(x['source'] for x in lamp.values()),local_hits=sum(len(x['hits']) for x in lamp.values()),
        silent_failed_beds=sorted(k for k,x in lamp.items() if x['dead']))
    mixfile=SOUND/'qc'/'last_build.json'
    if mixfile.exists():
        m=load(mixfile); q=m['effects']
        log=load(SOUND/'qc'/'placement.json')
        direct=[x for x in log if x['priority'] and x['id'] in E]
        changed=sorted(x for x in active if q['dry_files'].get(x)!=dry_sha[x])
        result['mix']=dict(version=m['version'],published=m.get('published',False),
            published_file_matches=(SOUND/'final_mix.wav').exists() and sha(SOUND/'final_mix.wav')==m['print_sha256'],
            camera_matches_mix=sha(camera_path)==m['sources']['camera.json'],
            manifest_matches_mix=sha(SOUND/'foley.json')==m['sources']['foley.json'],
            source_changes_since_mix=changed,events_matches_mix=sha(cue_path)==m['sources']['events.json'],
            printed_file_matches=sha(SOUND/('mix_'+m['version']+'.wav'))==m['print_sha256'],
            measured_direct_onsets=len(direct),max_direct_ms=max(x['onset_ms'] for x in direct if x['onset_ms'] is not None),
            late=[x['id'] for x in direct if x['onset_ms'] is None or x['onset_ms']>1000/ct.FPS])
    stamp=load(CHECKS/'lamp_source.json')
    result['assembly_report']=stamp['path']
    p=BASE.parents[1]/stamp['path']
    result['assembly_report_matches']=p.exists() and sha(p)==stamp['sha256']
    base=CHECKS/'dry_v1b.csv'
    if base.exists():
        with base.open(encoding='utf-8-sig') as fp:
            lock={r['file']:r['sha256'] for r in csv.DictReader(fp) if r['file'].startswith(('bank_on_','bank_off_','contactor_'))}
        result['bank_lock']=dict(count=len(lock),changes=[k for k,v in lock.items() if dry_sha.get(k)!=v])
    print(json.dumps(result,indent=1))
    result['reference_sha256']=ref_sha
    (CHECKS/'verification.json').write_text(json.dumps(result,indent=1),encoding='utf8')
if __name__=='__main__':verify()
