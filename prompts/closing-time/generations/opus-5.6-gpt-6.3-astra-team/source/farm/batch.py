"""Sequential production from already approved packages. One bl.py worker, hash-check all locks on every restart."""
import argparse,sys,subprocess
from pathlib import Path
from imaging import ROOT,utc
p=argparse.ArgumentParser()
p.add_argument('tags',nargs='+')
p.add_argument('--limit',type=int,default=60)
p.add_argument('--budget',type=int,default=900)
p.add_argument('--air12',nargs='*',default=[])
p.add_argument('--pan64',action='store_true')
a=p.parse_args()
import json
order=ROOT/'frames'/'next_order.json'
if order.exists():
    data=json.loads(order.read_text('utf8'))
    if a.tags==data['expected']:
        a.tags=data['order']
        order.replace(order.with_name('order_accepted.json'))
for tag in a.tags:
    zone,version=tag.split('_',1)
    if not (ROOT/'frames'/'approval'/(tag+'.json')).exists():raise SystemExit('No director approval for '+tag)
    cmd=[sys.executable,str(ROOT/'farm/lock.py'),'run',zone,'--version',version,'--budget',str(a.budget),
         '--limit',str(a.limit),'--air-first','--air-limit','160','--air-budget','600']
    if a.pan64:cmd.append('--pan64')
    if tag in a.air12:cmd.append('--air12')
    path=ROOT/'frames'/('prod_'+tag+'.log')
    print('BEGIN',utc(),tag,flush=True)
    with path.open('a',encoding='utf8') as h:
        rc=subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT,cwd=ROOT).returncode
    print('FINISH',utc(),tag,rc,flush=True)
    if rc:raise SystemExit('Stopped. See '+str(path))
