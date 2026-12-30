"""Run brightness transient tests on each complete section immediately and again after any replacement."""
from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
base=ROOT/'frames'
sections=json.loads((ROOT/'master/sections.json').read_text('utf-8-sig'))
parts={z:(r['first'],r['last']) for z,r in sections.items()}
parts.update({'B_start':(97,127),'B_fountain':(97,187)})
seen={}
def sig(fs):
    try:return [(s.st_size,s.st_mtime_ns) for s in (framefile(base/'final',f).stat() for f in fs)]
    except FileNotFoundError:return None
def run(zone,beg,end):
    dest=base/'sparks'/(zone+'.json');tmp=dest.with_suffix('.temp.json')
    cmd=[sys.executable,'farm/spark.py','frames/final',str(tmp),'--frames',f'{beg}-{end}','--moves','bench/moves_v2d.json']
    print('SPARK',zone,beg,end,utc(),flush=True)
    subprocess.run(cmd,cwd=ROOT,check=True)
    return tmp,dest
deadline=datetime.datetime.fromisoformat('2026-12-30T05:22:00-06:00').timestamp()
while time.time()<deadline:
    for z,(a,b) in parts.items():
        fs=range(a,b+1);st=sig(fs)
        if not st or st==seen.get(z):continue
        tmp,out=run(z,a,b)
        if sig(fs)!=st:continue
        replace(tmp,out);seen[z]=st
        print('READY',z,utc(),flush=True)
    if len(seen)==len(parts) and (ROOT/'final'/'closing-time.mp4').exists():break
    time.sleep(8)
