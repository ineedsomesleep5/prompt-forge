"""Produce and verify the release from approved native frames. Run only after all turns finish."""
import sys,subprocess,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from source_notes import MIX_V6,append_notes
def run(*args):
    print(utc(),*args,flush=True)
    subprocess.run([sys.executable,*args],cwd=ROOT,check=True)
def load(file):return json.loads(local(file).read_text('utf-8-sig'))
def finish():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only',action='store_true')
    args=parser.parse_args()
    base=ROOT/'frames';dest=ROOT/'final';mix=ROOT/'sound/final_mix.wav'
    assert digest(mix)==MIX_V6,'Mix changed. Verify sign-off.'
    for k in ['abcd','eh']:
        qa=load(base/('qa_'+k+'.json'))
        assert not (qa['missing'] or qa['errors'] or qa['exact_duplicates']),'Watcher not complete or has errors'
    for name in ('glint_A','glint_B2','glint_B_rim','trimD_tail','trimD_body','trimF_tail','trimF_body'):
        assert load(base/'adjust'/name/'committed.json')['approval']
    assert load(base/'restored_h.json')['completed']
    for f in (range(553,577),range(844,868)):
        for n in f:assert load(framefile(base/'adjustments',n,'json'))['name'].startswith('trim')
    tags=['A_v2ab','B_v2d','C_v2b','D_v2f','E_v2e','F_v2d','G_v2f','H_v2e']
    run('farm/release.py','manifest')
    run('farm/release.py','manifest','--air','--frames','97-290,690-895,1140-1440')
    run('farm/audit.py',*tags)
    run('farm/joins.py','frames/final','final/joins','--events','common/events.json','--resume')
    run('farm/native.py','--check')
    run('seats/RENDER/join_status.py','AB','BC','CD','DE','EF','FG','GH')
    record=load(base/'final_manifest.json')
    assert record['frames']==FEND
    if args.verify_only:return
    assert not (dest/'closing-time.mp4').exists(),'Existing delivery. Use farm/deliver.py --audit-only for a recheck.'
    run('farm/deliver.py')
    assert digest(mix)==MIX_V6,'Source mix changed during encode'
    film=dest/'closing-time.mp4'
    assert film.exists() and (dest/'CHECKS.md').exists()
    append_notes(MIX_V6)
    run('seats/RENDER/codec.py','final')
    qa=load(dest/'decoded.json')
    chosen=set(map(int,qa['still_frames']))
    assert len(chosen)==12 and len(list((dest/'stills').glob('*.png')))==12
    for f in chosen:
        assert digest(framefile(dest/'stills',f))==record['rows'][str(f)]['sha256']
    jsonfile(dest/'sources.json',dict(time=utc(),mix=str(mix.relative_to(ROOT)),mix_sha256=MIX_V6,film_sha256=digest(film),
            native_manifest=str((base/'final_manifest.json').relative_to(ROOT)),manifest_sha256=digest(base/'final_manifest.json'),
            stills=sorted(chosen),contact_sheet_sha256=digest(dest/'contact.png'),sections=tags))
    print('VERIFIED',film,utc())
if __name__=='__main__':finish()
