"""Gracefully hand over production on completion of the previous Blender ticket."""
from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
base=ROOT/'frames';pause=base/'PAUSE';log=base/'batch3.log'
assert pause.read_text('utf8').startswith('01:57 director authorized handover')
while True:
    done=log.read_text('utf8',errors='replace')
    if re.search('FINISH [^ ]+ B_v2d [1-9]',done):break
    time.sleep(.32)
assert 'Release scheduling paused.' in (base/'prod_B_v2d.log').read_text('utf8')[-2200:]
for f in range(170,180):
    rec=json.loads(framefile(base/'records',f,'json').read_text('utf8'))
    assert rec['tag']=='B_v2d' and rec['sha256']==digest(framefile(base/'raw',f,'exr'))
replace(pause,base/'handover_long_turns.txt')
print('START LONG',utc(),flush=True)
cmd=[sys.executable,'farm/batch.py','B_v2d','D_v2f','F_v2d','E_v2e','G_v2f','H_v2e','--limit','60','--budget','900','--pan64','--air12','F_v2d','H_v2e']
with (base/'batch4.log').open('a',encoding='utf8') as out:
    rc=subprocess.run(cmd,cwd=ROOT,stdout=out,stderr=subprocess.STDOUT).returncode
print('END LONG',utc(),rc,flush=True)
sys.exit(rc)
