"""Finish pre-approved main-pass exposure ramps once section interiors arrive."""
import sys,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
zones={'D':(576,'0.977','553-573','574-576','frames/qa_abcd.json'),'F':(867,'1.01341','844-861','862-867','frames/qa_eh.json')}
z=sys.argv[1];last,target,fs,tail,watch=zones[z]
def readj(p):return json.loads(local(p).read_text())
name='trim'+z+'_body';start=ROOT/'bench'/name;work=ROOT/'frames/adjust'/name
cfg=readj('bench/trim'+z+'_tail/ramp.json')
assert cfg['last']==last and cfg['target']==float(target)
assert (ROOT/'frames/adjust'/('trim'+z+'_tail')/'committed.json').exists()
report=readj(watch)
for f in frange(fs):
    r=readj(framefile(ROOT/'frames/records',f,'json'))
    assert report['rows'][str(f)]['input_sha256']==r['sha256'] and r['tag'].startswith(z+'_')
    if z=='F':
        q=readj(framefile(ROOT/'frames/air_records',f,'json'))
        assert report['rows'][str(f)]['air_sha256']==q['sha256'] and 'samples=12' in q['settings']
def run(*args):subprocess.run([sys.executable,*args],cwd=ROOT,check=True)
if not start.exists():run('farm/ramp.py',start,str(last),target)
assert readj(start/'ramp.json')['levels']==cfg['levels']
for f in frange(tail):
    assert digest(framefile(start,f,'exr'))==digest(framefile(ROOT/'bench'/('trim'+z+'_tail'),f,'exr'))
if not work.exists():run('farm/adjust.py','stage',name,'--frames',fs,'--src',start,'--script','farm/ramp.py','--box','0,0,1920,1080')
if not (work/'committed.json').exists():
    run('farm/adjust.py','commit',name,'--approval',f'01:28 director approved {z} 24-frame smoothstep before grade, gain 1 to {target} through f{last}. Already verified on {tail}.')
run('seats/SHOPS/joinstep.py',f'{last-5}-{last+3}')
