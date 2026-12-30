"""Dry-run the alternate registry or refresh only the FOLEY-owned release registry."""
from verify import *
import refs
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as file:return {row['name']:row for row in csv.DictReader(file)}
def validate(version,release=False):
    path=CHECKS/('credits_ledger_'+version+'.csv')
    active=SOUND/'foley.json'
    original=read(SOUND/'LEDGER_FOLEY.csv')
    q=load(SOUND/'qc'/(version+'.json'))
    choices=[active,SOUND/'foley_v6f.json',SOUND/'foley_v5.json']
    manifest=next(m for m in choices if m.is_file() and sha(m)==q['sources']['foley.json'])
    refs.ledger(manifest=manifest,destination=path)
    test=read(path)
    assert set(original)==set(test)
    changes=[k for k in test if original[k]!=test[k]]
    print('Rows',len(test),'changed active status',len(changes))
    for k in changes:
        assert dict(test[k],where_used=original[k]['where_used'])==original[k],k
    live={r['file'] for r in load(manifest)['events']}
    assert live=={k for k,r in test.items() if 'see sound/foley.json' in r['where_used']}
    assert live=={'dry/'+k for k in q['effects']['dry_files']}
    assert all((SOUND/k).is_file() and (SOUND/r['link']).is_file() for k,r in test.items() if k.startswith('dry/'))
    if release:
        assert q['published'] and manifest==active
        assert sha(SOUND/'final_mix.wav')==q['print_sha256']
        assert load(SOUND/'qc'/'last_build.json')['version']==version
        if changes:
            refs.ledger()
            assert read(SOUND/'LEDGER_FOLEY.csv')==test
        print('FOLEY release ledger verified',version)
if __name__=='__main__':validate(sys.argv[1],'--approved' in sys.argv)
