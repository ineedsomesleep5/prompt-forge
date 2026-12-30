"""One-time director-requested reorder. Bring join finals forward, then resume C and follow the approved order."""
from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
base=ROOT/'frames'
sets={'B':'97-99,274-276','C':'418-420','D':'421-423,574-576','E':'577-579,742-744',
      'F':'745-747,862-864','G':'865-867,1000,1040,1102-1104','H':'1105-1107,1300,1440'}
take=json.loads(local('master/v2lock/take.json').read_text('utf-8-sig'))
def tag(z):return z+'_'+take['sources'][z]
for z in sets:
    data=json.loads((base/'approval'/(tag(z)+'.json')).read_text())
    assert data['scene']==take['sections'][z]['sha256'] and data['approval']
if '--switch' in sys.argv:
    hold=base/'PAUSE';why='01:02 director moves final join frames forward'
    prior=base/'batch2.log'
    assert not hold.exists() and 'Stopped.' not in prior.read_text()
    with hold.open('x') as h:h.write(why)
    end=time.monotonic()+300
    while 'Stopped.' not in prior.read_text('utf8',errors='ignore'):
        if time.monotonic()>end:raise SystemExit('Previous renderer not stopped')
        time.sleep(.4)
    assert 'C_v2b 1' in prior.read_text() and hold.read_text()==why
    assert 'Release scheduling paused' in (base/'prod_C_v2b.log').read_text()[-1600:]
    hold.unlink();print('SWITCH',utc(),flush=True)
for z,fs in sets.items():
    opts=['--air12'] if z in 'FH' else []
    cmd=[sys.executable,'farm/lock.py','run',z,'--version',take['sources'][z],'--frames',fs,'--limit','10','--budget','155','--air-first',*opts]
    with (base/('prod_'+tag(z)+'.log')).open('a',encoding='utf8') as out:
        print('JOINS',z,fs,utc(),flush=True)
        subprocess.run(cmd,cwd=ROOT,check=True,stdout=out,stderr=subprocess.STDOUT)
    print('JOIN DONE',z,utc(),flush=True)
cmd=[sys.executable,'farm/batch.py',*[tag(z) for z in 'CBDFEGH'],'--pan64','--limit','10','--budget','155','--air12',tag('F'),tag('H')]
with (base/'batch3.log').open('a',encoding='utf8') as out:
    sys.exit(subprocess.run(cmd,cwd=ROOT,stdout=out,stderr=subprocess.STDOUT).returncode)
