"""Start B only once the prior driver has released Blender and the superseded D hold is confirmed."""
import sys,time,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
base=ROOT/'frames'
order=['B_v2d','D_v2f','F_v2d','E_v2e','G_v2f','H_v2e']
log=base/'batch2.log'
assert (base/'hold/D_v2b.json').is_file() and (base/'approval/B_v2d.json').is_file()
while True:
    s=log.read_text('utf8',errors='replace')
    if 'FINISH' in s.split('C_v2b\n')[-1] or 'Stopped.' in s:
        if 'Stopped.' in s:break
    if time.time()-log.stat().st_mtime>4200:raise SystemExit('Prior batch stalled')
    time.sleep(1)
assert any('FINISH' in line and 'C_v2b 0' in line for line in s.splitlines())
assert any('FINISH' in line and 'D_v2b 1' in line for line in s.splitlines())
assert 'Sealed section held for review' in (base/'prod_D_v2b.log').read_text('utf8',errors='replace')
for f in range(277,421):
    r=json.loads(framefile(base/'records',f,'json').read_text())
    assert r['tag']=='C_v2b' and r.get('patch_ids')
print('C complete. Superseded D confirmed off. Starting B.',utc(),flush=True)
cmd=[sys.executable,'farm/batch.py',*order,'--pan64','--limit','10','--budget','155','--air12','F_v2d','H_v2e']
with (base/'batch3.log').open('a',encoding='utf8') as h:
    sys.exit(subprocess.run(cmd,cwd=ROOT,stdout=h,stderr=subprocess.STDOUT).returncode)
