"""Freeze the approved H lighting key for the regular production turn and verify the comparison."""
from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from patches import add,resolve
base=ROOT/'frames';old=ROOT/'bench/before_Hfix';queue=base/'proof_queue/00_HRelight.json'
hold=base/'hold/H_v2e.json'
def load(path):return json.loads(path.read_text('utf-8-sig'))
if sys.argv[1]=='seal':
    assert hold.is_file() and not queue.exists() and len(sys.argv[2])>=15
    for d,ext in [('raw','exr'),('air','exr'),('final','png'),('records','json'),('air_records','json')]:
        for f in [1438,1439,1440]:
            assert digest(framefile(base/d,f,ext))==digest(framefile(old/d,f,ext))
    src=ROOT/'seats/LIGHT/out/h_zero.py'
    assert digest(src).startswith(sys.argv[3]) and len(sys.argv[3])>=12
    add(src,'h_zero','H',sys.argv[2])
    assert (base/'FILM_ONLY').is_file()
    for suffix in ('','_air'):
        pre=base/'locks'/('H_v2e'+suffix)/'quality.py'
        actual,fix=resolve('H',pre)
        if suffix:assert not fix and pre==actual
        else:assert [r['key'] for r in fix]==['h_zero'] and digest(src)==fix[0]['sha256']
        print('PRE',suffix,digest(actual))
    doc=load(hold);doc.update(released=utc(),authority=sys.argv[2])
    jsonfile(hold,doc);replace(hold,old/hold.name)
    print(doc)
elif sys.argv[1]=='review':
    assert not hold.is_file()
    grades=load(base/'qa_eh.json')['rows']
    patches=[i['sha256'] for i in load(base/'patches/H.json')]
    assert patches
    for f in [1438,1439,1440]:
        for pass_,rec,k in [('raw','records','input_sha256'),('air','air_records','air_sha256')]:
            info=load(framefile(base/rec,f,'json'));qa=grades[str(f)]
            assert info['patch_ids']==(patches if pass_=='raw' else [])
            assert info['sha256']==digest(framefile(base/pass_,f,'exr'))==qa[k]
            assert digest(framefile(base/'final',f))==qa['output_sha256']
    subprocess.run([sys.executable,'seats/RENDER/last.py'],check=True,cwd=ROOT)
    dest=ROOT/'board/render_tests/last'
    png(dest/'old_new.png',np.hstack([read(old/'end.png'),read(dest/'end.png')]))
    for f in ['1438','1439','1440']:
        print(f,'before/after cup green',*[load(p/'end.json')['green'][f]['CAMERA_cup'] for p in [old,dest]])
else:
    raise ValueError(sys.argv[1])
