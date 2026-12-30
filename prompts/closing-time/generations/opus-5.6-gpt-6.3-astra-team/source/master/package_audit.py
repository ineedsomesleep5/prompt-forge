"""Reopen each packed section with the CPU guard and inspect the serialized result.
Ensure metadata, camera, exposure keys and image payloads survived section export.
"""
import argparse,sys,time,json,hashlib,subprocess,os
from pathlib import Path
here=Path(__file__).resolve().parent;root=here.parent;os.chdir(root)
p=argparse.ArgumentParser();p.add_argument('build');p.add_argument('--parts',default='ABCDEFGH')
p.add_argument('--preview',action='store_true');p.add_argument('--dynamic',action='store_true')
a=p.parse_args();assert a.build.isalnum()
src=here/a.build;dest=src/'audit';dest.mkdir(exist_ok=True)
names=['sec_'+k for k in a.parts]
if a.dynamic:names=['master']+names
cfg=json.loads((src/'build.json').read_text(encoding='utf8'))
summary={};failures=[]
def digest(p):
    with p.open('rb') as fh:return hashlib.file_digest(fh,'sha256').hexdigest()
for name in names:
    file=src/(name+'.blend');assert file.is_file()
    meta=cfg['master'] if name=='master' else json.loads(file.with_suffix('.json').read_text(encoding='utf8'))
    if name!='master':assert meta['built']==cfg['built']
    mismatch=(meta['bytes']!=file.stat().st_size or meta['sha256']!=digest(file))
    if mismatch:failures.append(name+' identity');continue
    cmd=[sys.executable,str(root/'tools/bl.py'),'build','CAMERA',str(file),str(here/'check.py'),'--','--out',str(dest)]
    if not a.preview:cmd.append('--strict')
    if (src/'camera.json').exists():cmd+=['--camera',str(src/'camera.json')]
    if name=='master' and a.dynamic:cmd+=['--clearance','--dynamic']
    target=dest/(name+'.json')
    log=dest/(name+'_check.log')
    with log.open('w',encoding='utf8') as stream:
        result=subprocess.run(cmd,cwd=root,stdout=stream,stderr=subprocess.STDOUT)
    if result.returncode:failures.append(name+' validation')
    if not target.exists():
        print('FAILED',name,log,flush=True);continue
    r=json.loads(target.read_text(encoding='utf8'))
    row={k:r[k] for k in ['first','last','objects','tags','lamps','checked_images','texture_mib_4channels_8bit','errors'] if k in r}
    row['source_mib']=round(meta['bytes']/1048576,1)
    if r.get('build')!=cfg['built']:failures.append(name+' stale build')
    if 'clearance' in r:
        c=r['clearance'];row['nearest']=[c['minimum'],c['closest_frame'],c['object']]
    summary[name]=row
    print(time.strftime('%H:%M:%S'),name,row,flush=True)
report={'built':cfg['built'],'source':a.build,'sections':summary,'failures':failures}
(dest/'package_audit.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if failures:raise SystemExit(str(failures))
