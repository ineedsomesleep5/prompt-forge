"""Accept only after DECAY chooses the F overlap in the director-authorized test."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
def load(p):return json.loads(p.read_text('utf-8-sig'))
base=ROOT/'frames';src=ROOT/'bench/candidate/F_handles';review=ROOT/'board/render_tests/joins/F_tail'
proof=load(src/'proof_qc.json');original=load(base/'qa_eh.json');spec=load(base/'approval/F_v2d.json')
assert proof['done']==3 and not proof['errors'] and proof['recipe']==original['recipe']==spec['recipe_sha']
moves=[];meta=[]
for f in range(865,868):
    assert digest(framefile(review,f))==proof['rows'][str(f)]['output_sha256']
    assert digest(framefile(base/'final',f))==original['rows'][str(f)]['output_sha256']
    for air in (True,False):
        kind='air' if air else 'raw';folder='air_records' if air else 'records'
        tag='F_v2d_air' if air else 'F_v2d';ext='air_sha256' if air else 'input_sha256'
        prior=load(framefile(base/folder,f,'json'))
        assert prior['tag']==('G_v2f_air' if air else 'G_v2f')
        assert prior['sha256']==original['rows'][str(f)][ext]==digest(framefile(base/kind,f,'exr'))
        item=load(framefile(src/folder,f,'json'))
        assert item['sha256']==proof['rows'][str(f)][ext]==digest(framefile(src/kind,f,'exr'))
        assert item['tag']==tag and item['blend_sha256']==spec['scene']
        assert ('samples=12' if air else 'samples=96') in item['settings'] and item['patch_ids'][0].startswith('a71eadeb23ac')
        cfg=load(src/'locks'/tag/'lock.json')
        assert cfg['overlap']['parent']==digest(base/'locks'/tag/'lock.json')
        moves.extend([framefile(Path(kind),f,'exr'),framefile(Path(folder),f,'json')])
        meta.append({'pass':kind,'f':f,'old':prior['sha256'],'new':item['sha256'],'test_config':digest(src/'locks'/tag/'lock.json')})
print('VERIFIED F 865-867, G 865-867, both passes')
if len(sys.argv)==1:raise SystemExit(0)
assert sys.argv[1].strip() and 'DECAY' in sys.argv[1]
archive=ROOT/'bench/retired_G_865_867';archive.mkdir(parents=True,exist_ok=False)
for item in moves:write(archive/item,(base/item).read_bytes())
for f in range(865,868):write(framefile(archive/'final',f),framefile(base/'final',f).read_bytes())
jsonfile(base/'fg_override.json',dict(frames='865-867',before='G_v2f',after='F_v2d',time=utc(),approval=sys.argv[1],receipts=meta))
for item in moves:write(base/item,(src/item).read_bytes())
print('F THROUGH 867. G FROM 868. Await regrade.')
