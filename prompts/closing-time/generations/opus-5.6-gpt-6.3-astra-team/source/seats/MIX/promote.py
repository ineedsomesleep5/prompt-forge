"""Director release of the one reviewed comparison. No changes without --approved-sha."""
from compare_six import *
from revision import status

def inspect():
    assert stamp()==readjson(BASE)['sources']
    meta=readjson(QC/'v6.json')
    chk=readjson(QC/'v6_checks.json')
    d=readjson(QC/'v6_delta.json')
    reprint=readjson(QC/'v6_reproduction.json')
    foley=readjson(PULSE_DIR/'checked_v6.json')
    before=status()
    h=meta['print_sha256']
    assert h==sha(SOUND/'mix_v6.wav')==sha(SOUND/'mix_v6c.wav')==d['print_sha256']==foley['sha256']==reprint['print_sha256']
    assert h=='d09a59a143b40ea56c5a6eb1bcc868d9f8bdf2eeaab953129a0d30102bae1c01'
    assert before['latest']=='v5' and before['published'] and not before['missing_ledger']
    assert before['program_current'] and before['geometry_matches'] and before['lamp_files_match']
    assert not meta['published'] and chk['inputs_current']
    assert abs(chk['master']['lufs']+16)<=.5 and chk['master']['estimated_dbtp']<=-1.5
    assert chk['master']['duration_s']==60 and chk['stem_sum_residual_db']<-135
    assert chk['compatibility']['phone']['peaks_dbfs']<0
    assert not chk['onsets']['outside_one_frame'] and chk['clicks']['isolated_count']==0
    assert not d['unrequested_placements_changed'] and not d['changed_outside']
    assert d['unchanged_outside_frames']==2230000 and d['lamps']['count']==599
    assert not reprint['differing_samples'] and foley['exact_equality_outside']
    assert len(meta['stem_sha'])==11==len(readjson(BASE)['sources']['stems'])
    assert sha(SOUND/meta['comparison']['source_manifest'])==meta['sources']['foley.json']
    assert all(sha(TESTDIR/'v6'/(k+'.wav'))==v for k,v in meta['stem_sha'].items())
    assert all(sha(SOUND/'dry'/p)==v for p,v in meta['effects']['dry_files'].items())
    assert sha(QC/'last_build.json')==sha(QC/'v5.json') and sha(QC/'placement.json')==sha(QC/'v5_placement.json')
    assert not (SOUND/'foley_v5.json').exists() or sha(SOUND/'foley_v5.json')==sha(RAW)
    print('Verified v5 remains live. v6 candidate',h)
    return meta

def atomic_copy(src,dest):
    p=dest.with_name(dest.name+'.staged')
    shutil.copyfile(src,p)
    assert sha(p)==sha(src)
    p.replace(dest)
def archive(src,dest):
    if not dest.exists():atomic_copy(src,dest)
    assert sha(src)==sha(dest)

def approve(sha256):
    meta=inspect()
    if not sha256:
        print('Check only. No files changed.');return
    if sha256.lower()!=meta['print_sha256']:raise ValueError('Incorrect release checksum')
    saved=TESTDIR/'v5'
    saved.mkdir(exist_ok=True)
    archive(RAW,SOUND/'foley_v5.json')
    archive(QC/'v6.json',QC/'v6_proposed.json')
    for f in ('mains.json','frame_levels.json','placement.json'):
        archive(QC/f,QC/('v5_'+f))
    history=[]
    for name in meta['stems']:
        path=STEMS/(name+'.wav')
        archive(path,saved/path.name)
        history.append((saved/path.name,'mix.py','Archived v5 post-master stem '+name))
    ledger(history)
    assert stamp()==readjson(BASE)['sources']
    swaps=[(SOUND/meta['comparison']['source_manifest'],RAW,SOUND/'foley_v5.json')]
    for name in meta['stems']:
        path=STEMS/(name+'.wav')
        if sha(path)!=meta['stem_sha'][name]:swaps.append((TESTDIR/'v6'/path.name,path,saved/path.name))
    for f in ('mains.json','frame_levels.json','placement.json'):
        swaps.append((QC/('v6_'+f),QC/f,QC/('v5_'+f)))
    release=dict(meta,published=True,published_at=datetime.now().isoformat(timespec='seconds'),
                   comparison=dict(meta['comparison'],private=False))
    writejson(QC/'v6_release.json',release)
    swaps.extend([(QC/'v6_release.json',QC/'v6.json',QC/'v6_proposed.json'),
                  (QC/'v6_release.json',QC/'last_build.json',QC/'v5.json')])
    active_rows=[(STEMS/(name+'.wav'),'candidate.py','v6 post-master stem '+name) for name in meta['stems']]
    active_rows+=[(SOUND/'mix_v6.wav','candidate.py','v6 master print for picture'),
                  (MASTER,'promote.py','Approved v6 master print for picture')]
    applied=[]
    backup_registry=(SOUND/'LEDGER_MIX.csv').read_bytes()
    try:
        for new,live,old in swaps:
            assert sha(live)==sha(old)
            atomic_copy(new,live)
            applied.append((old,live))
        assert inputs()==meta['sources'] and sha(MASTER)==V5
        assert all(sha(STEMS/(k+'.wav'))==v for k,v in meta['stem_sha'].items())
        ledger(active_rows)
        # Only after all supporting files are consistent, expose the final WAV.
        atomic_copy(SOUND/'mix_v6.wav',MASTER)
        applied.append((SOUND/'mix_v5.wav',MASTER))
        result=status()
        assert result['published'] and result['latest']=='v6' and result['print_matches']
        assert not any(result[k] for k in ['changed_metadata','changed_sources','missing_ledger','missing','source_disagreements'])
        writejson(QC/'revision.json',result)
    except BaseException:
        for old,live in reversed(applied):atomic_copy(old,live)
        (SOUND/'LEDGER_MIX.csv').write_bytes(backup_registry)
        ledger([])
        raise
    print('Released',MASTER,sha(MASTER),'archived v5 in',saved)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--approved-sha',help='Use only with the director’s explicit approval of v6 including f890–923')
    approve(parser.parse_args().approved_sha)
