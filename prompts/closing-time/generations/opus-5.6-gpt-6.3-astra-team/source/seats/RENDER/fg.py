"""Director-authorized F handle test. No edits to either locked section or its original receipts."""
from pathlib import Path
import sys,subprocess,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
prod=ROOT/'frames';trial=ROOT/'bench/candidate/F_handles'
def run(script,*args):subprocess.run([sys.executable,ROOT/'farm'/script,*args],cwd=ROOT,check=True)
def load(p):return json.loads(p.read_text('utf-8-sig'))
def test():
    info=load(prod/'approval/F_v2d.json')
    assert info['scene'].startswith('21b87dffa42b') and info['recipe_sha']==digest(ROOT/'bench/postD2/recipe.json')
    for air in (True,False):
        tag='F_v2d'+('_air' if air else '')
        source=prod/'locks'/tag;target=trial/'locks'/tag
        receipt=next(x for x in info['passes'] if x['tag']==tag)
        assert digest(source/'lock.json')==receipt['config'] and digest(source/'section.blend')==info['scene']
        if not (target/'lock.json').exists():
            target.mkdir(parents=True,exist_ok=True)
            for src in source.iterdir():
                if not src.is_file() or src.name=='lock.json':continue
                dst=target/src.name
                if not dst.exists():os.link(src,dst)
                assert digest(dst)==digest(src)
            row=load(source/'lock.json')
            assert row['frames']=='745-864'
            row.update(frames='865-867',overlap=dict(parent=receipt['config'],authority='01:28 director F/G test, full 3-frame handle',created=utc()))
            jsonfile(target/'lock.json',row)
        opts=['--air','--air12'] if air else []
        run('release.py','run',tag,'--base',trial,'--frames','865-867','--budget','50','--limit','3',*opts)
    run('watch.py','--recipe','bench/postD2','--source',trial/'raw','--air',trial/'air','--air-frames','865-867','--frames','865-867',
        '--out','board/render_tests/joins/F_tail','--report',trial/'proof_qc.json')
    print('F_TAIL READY',utc(),flush=True)
    run('lock.py','run','G','--version','v2f','--frames','868-870','--budget','50','--air-first','--limit','3')
    print('G_HEAD READY',utc(),flush=True)
if __name__=='__main__':test()
