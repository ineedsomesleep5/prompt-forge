"""Wait for the sole production worker and signed-off grades before final verification and encode."""
from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
base=ROOT/'frames'
def complete():
    log=(base/'batch5.log').read_text('utf-8-sig')
    if 'Stopped. See' in log or (base/'PAUSE').is_file():raise RuntimeError('Production paused, check latest batch log')
    if not re.search(r'FINISH \S+ H_v2e 0',log):return False
    qa=json.loads((base/'qa_eh.json').read_text('utf8'))
    if qa['errors']:raise ValueError(qa['errors'])
    return qa['done']==864 and not qa['missing'] and len(list((base/'final').glob('f????.png')))==1440
print('WAITING for final verified grade',utc(),flush=True)
while not complete():time.sleep(2)
print('BEGIN DELIVERY',utc(),flush=True)
raise SystemExit(subprocess.run([sys.executable,'-u',str(ROOT/'seats/RENDER/finalize.py')],cwd=ROOT).returncode)
