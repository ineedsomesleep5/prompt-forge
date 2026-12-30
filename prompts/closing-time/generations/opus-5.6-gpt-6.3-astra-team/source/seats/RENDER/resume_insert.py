"""One-time hot handover strictly between native production turns."""
import sys,time,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[2];f=root/'frames'
flag=f/'PAUSE';reason='handover to permit D2 inserts'
assert not flag.exists()
log=f/'prod_C_v2b.log'
with log.open('r',encoding='utf8',errors='ignore') as h:
    h.seek(0,2);flag.write_text(reason)
    start=time.time()
    while time.time()-start<300:
        if 'Release scheduling paused.' in h.read():break
        time.sleep(.3)
    else:raise SystemExit('handover timeout')
assert flag.read_text()==reason
flag.unlink()
print('prior renderer stopped after a complete ticket',flush=True)
cmd=[sys.executable,str(root/'farm'/'batch.py'),'C_v2b','D_v2b','A_v2ab','--pan64','--limit','10','--budget','155']
with (f/'batch2.log').open('a',encoding='utf8') as h:
    sys.exit(subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT,cwd=root).returncode)
