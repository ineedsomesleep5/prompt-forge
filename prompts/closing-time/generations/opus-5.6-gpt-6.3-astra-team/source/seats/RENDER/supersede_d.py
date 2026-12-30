"""After director approval of replacement D, archive the D_v2b proofs in place, then import the new ones."""
from pathlib import Path
import argparse,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
p=argparse.ArgumentParser()
p.add_argument('--version',default='v2f')
p.add_argument('--approval')
args=p.parse_args()
tag='D_v2b';new='D_'+args.version
assert re.fullmatch('D_v[0-9][a-z0-9]+',new) and new!=tag
base=ROOT/'frames';archive=ROOT/'bench'/('retired_'+tag)
trial=ROOT/'bench'/'candidate'/new
def parse(p):return json.loads(p.read_text('utf8'))
approval=parse(base/'approval'/(tag+'.json'));spec=parse(base/'qa_abcd.json')
swaps=[]
for row in approval['passes']:
    assert row['proof']=='422,457,490,521,560'
    raw,records=('air','air_records') if row['air'] else ('raw','records')
    for f in frange(row['proof']):
        ref=framefile(base/records,f,'json')
        image=framefile(base/raw,f,'exr')
        record=parse(ref)
        assert record['tag']==row['tag'] and record['sha256']==digest(image)
        assert record['sha256']==spec['rows'][str(f)]['air_sha256' if row['air'] else 'input_sha256']
        swaps.extend([image,ref])
        if not row['air']:
            final=framefile(base/'final',f)
            assert digest(final)==spec['rows'][str(f)]['output_sha256']
            swaps.append(final)
print('Verified',len(swaps),'files belonging to',tag)
if not args.approval:raise SystemExit(0)
choice=parse(trial/'proof.json');qc=parse(trial/'proof_qc.json')
assert choice['zone']=='D' and choice['version']==args.version and qc['done']==1 and not (qc['missing'] or qc['errors'])
for row in choice['passes']:
    assert row['proof']=='576'
    assert digest(trial/'locks'/row['tag']/'section.blend')==choice['scene']
    for f in frange(row['proof']):
        rec=parse(framefile(trial/('air_records' if row['air'] else 'records'),f,'json'))
        img=framefile(trial/('air' if row['air'] else 'raw'),f,'exr')
        assert rec['sha256']==digest(img)==qc['rows'][str(f)]['air_sha256' if row['air'] else 'input_sha256']
        assert digest(framefile(ROOT/'board'/'lock'/choice['group'],f))==qc['rows'][str(f)]['output_sha256']
        assert rec.get('patch_ids') and rec['patch_ids'][0].startswith('a71eadeb23ac')
archive.mkdir(exist_ok=False)
destinations=[local(archive/q.relative_to(base)) for q in swaps]
for dst in destinations:dst.parent.mkdir(parents=True,exist_ok=True)
jsonfile(archive/'retirement.json',dict(time=utc(),new=new,approval=args.approval,files={str(q.relative_to(base)):digest(q) for q in swaps}))
for q,dst in zip(swaps,destinations):q.replace(dst)
subprocess.run([sys.executable,'farm/lock.py','accept','D','--version',args.version,'--group',choice['group'],'--approval',args.approval],cwd=ROOT,check=True)
