"""FOLEY delivery check. Sequential CPU analysis only. No writes to sound/ or master/.
Use after MIX rebuild.py has finished publishing the named version and before
further edits to the camera, cue sheet or source files.
"""
from verify import *
import shutil
import check_lamps,pulse_check,release
def main(version):
    qc=SOUND/'qc'
    p=qc/'last_build.json'
    digest=sha(p)
    q=load(p)
    assert q['published'] and q['version']==version,'Wrong mix selected'
    assert all(c.isalnum() or c in '-_.' for c in version)
    assert q['sources']['events.json']==sha(Path(ct.COMMON)/'events.json'),'Event revision after print'
    assert q['sources']['camera.json']==sha(Path(ct.COMMON)/'camera.json'),'Camera revision after print'
    assert q['print_sha256'] in (qc/'onepage.md').read_text('utf8'),'Map belongs to different version'
    verify()
    info=load(CHECKS/'verification.json')
    mx=info['mix']
    for key in ('published','published_file_matches','camera_matches_mix','manifest_matches_mix',
                'events_matches_mix','printed_file_matches'):
        assert mx[key],key
    assert mx['version']==version and not mx['late'] and not mx['source_changes_since_mix']
    assert not info['ledger_needs_mix_merge'] and info['assembly_report_matches']
    assert info['bank_lock']['count']==36 and not info['bank_lock']['changes']
    assert info['assembly_report']==(Path(q['assembly'])/'lamps.json').as_posix()
    assert q['effects']['layers']==info['placements']
    assert not set(info['fixtures'])-{'event','early sign'}
    check_lamps.run()
    pulse_check.run()
    release.release()
    pulse=load(CHECKS/('pulses_'+version+'.json'))
    tail=load(CHECKS/('release_'+version+'.json'))
    assert q['print_sha256']==pulse['print_sha256']==tail['sha256']
    assert pulse['pulses']==info['local_hits'] and not pulse['late']
    assert sha(p)==digest,'Print changed during verification'
    shutil.copyfile(CHECKS/'verification.json',CHECKS/('verified_'+version+'.json'))
    shutil.copyfile(CHECKS/'stutter_sync.csv',CHECKS/('stutter_'+version+'.csv'))
    print('Verified',version,q['print_sha256'],'placements',info['placements'],'max direct ms',mx['max_direct_ms'],
          'lamp starts',pulse['pulses'],'latest 20% ms',pulse['latest_ms'],'tail print minus air dBFS',
          tail['ticks'][-1]['tail900']['other_including_room'])
if __name__=='__main__':main(sys.argv[1])
