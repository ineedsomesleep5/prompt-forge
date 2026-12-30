"""Serial local sweep on per-view test packages. Never used for production.
Run with selected sections/caps when prioritising a subset. Each turn is a single bl.py call.
"""
from pathlib import Path
import subprocess,sys,argparse,json,re
root=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--zones',default='BDGH');p.add_argument('--caps',default='48,96,144,192')
p.add_argument('--air',action='store_true');p.add_argument('--tree',action='store_true')
p.add_argument('--version',default='v1')
p.add_argument('--base',default='bench/prodtest')
p.add_argument('--budget',type=int,default=38)
p.add_argument('--limit',type=int,default=4)
p.add_argument('--one',action='store_true')
p.add_argument('--single',action='store_true',help='only one diagnostic frame per section')
p.add_argument('--tree-frames',default='1105,1215,1300,1400')
p.add_argument('--override',help='custom frames on a single-zone trial only')
a=p.parse_args()
assert (root/a.base).resolve().is_relative_to(root/'bench')
assert (root/'master'/a.version).resolve().is_relative_to(root/'master')
frames={'A':'1','B':'190-192','C':'385','D':'480-482','E':'672','F':'793','G':'960-962','H':'1300-1302'}
if a.override:
    assert len(a.zones)==1
    frames[a.zones]=a.override
def job(zone,cap,kind='beauty',tree=None):
    base=a.base+'/'+('s'+str(cap) if kind=='beauty' else kind)
    tag=zone+str(cap)+(kind if kind!='beauty' else '')
    def run(verb,*args):
        subprocess.run([sys.executable,str(root/'farm'/'release.py'),verb,tag,'--base',base,*args]+(['--air'] if kind=='volume' else []),cwd=root,check=True)
    changes=(root/'board'/'CHANGES.md').read_text('utf8',errors='replace')
    notice=re.search(r'(?im)^.{0,40}CAMERA[. :*]+PREVIEW (START|DONE)\b',changes)
    if notice and notice.group(1).upper()=='START':raise SystemExit('preview held')
    scene='master/'+a.version+'/sec_'+zone+'.blend'
    cfg=root/base/'locks'/tag/'lock.json'
    for prev in (root/a.base).glob('*/logs/'+zone+'*.memory.jsonl'):
        if '"limit": "memory"' in prev.read_text('utf8'):raise SystemExit('previously stopped for memory: use reduced scene')
    if cfg.exists():
        row=json.loads(cfg.read_text())
        if (root/row['source'])!=(root/scene):raise SystemExit('sealed scene mismatch: use a new --base')
    else:
        extra=[] if tree is None else ['--extra','tree='+str(tree)]
        run('seal','--blend',scene,'--frames',frames[zone] if tree is None else a.tree_frames,'--samples',str(cap),*extra)
    chosen=['--frames',frames[zone].split('-')[0]] if a.single and tree is None else []
    run('run','--rotate','--budget',str(a.budget),'--limit',str(a.limit),*chosen,*(['--once'] if a.one else []))
if a.tree:
    for tree in [0,1]:job('H',48,'tree'+str(tree),tree)
if a.air:
    for zone in a.zones:
        if zone in 'BFH':job(zone,24,'volume')
for cap in [int(i) for i in a.caps.split(',') if i]:
    for zone in a.zones:
        if (root/a.base/'PAUSE').exists():raise SystemExit('held')
        try:job(zone,cap)
        except subprocess.CalledProcessError:
            print('REVIEW',zone,cap,flush=True)
            if len(a.zones)==1:raise
    if a.zones=='ABCDEFGH' and not a.single:subprocess.run([sys.executable,str(root/'farm'/'release.py'),'manifest','--base',a.base+'/s'+str(cap),'--frames',','.join(frames.values())],cwd=root,check=True)
