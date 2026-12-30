"""Export new sections from a verified, immutable master into a separate directory.
Example: python master/variant.py v2b v2ab AB
Never touches the source folder. All lighting and camera keys stay baked.
"""
from pathlib import Path
import json,os,sys,subprocess,hashlib,shutil,argparse
here=Path(__file__).resolve().parent;root=here.parent
p=argparse.ArgumentParser()
p.add_argument('source');p.add_argument('name');p.add_argument('parts')
a=p.parse_args()
assert all(s.isalnum() for s in (a.source,a.name,a.parts))
src=here/a.source;dst=here/a.name
load=lambda f:json.loads(f.read_text(encoding='utf-8-sig'))
doc=load(src/'build.json'); cfg=load(here/'sections.json')
assert set(a.parts)<=set(cfg) and a.parts
assert not doc['missing'] and not doc['greys']
def digest(path):
    with path.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
assert digest(src/'master.blend')==doc['master']['sha256']
for name,sha in doc['shared'].items():
    file=src/name if name.endswith('.json') else src/'inputs'/name
    assert digest(file)==sha,name
dst.mkdir();(dst/'audit').mkdir();(dst/'inputs').mkdir()
for name in ['events.json','lamps.json','look.json','camera.json']:
    shutil.copy2(src/name,dst/name)
for item in (src/'inputs').glob('*.py'):shutil.copy2(item,dst/'inputs'/item.name)
for script in ['detail.py','assemble.py','check.py','validate_images.py']:shutil.copy2(here/script,dst/'inputs'/script)
shutil.copy2(here/'sections.json',dst/'sections.json')
os.link(src/'master.blend',dst/'master.blend')
doc['master']['path']=str((dst/'master.blend').relative_to(root))
doc['resectioned_from']=a.source;doc['section_config']=digest(dst/'sections.json')
doc['section_code']={k:digest(dst/'inputs'/k) for k in ['detail.py','assemble.py']}
(dst/'build.json').write_text(json.dumps(doc,indent=2),encoding='utf8')
if (src/'reports').is_dir():shutil.copytree(src/'reports',dst/'reports')
for name in ['master.json','master_distances.csv']:
    f=src/'audit'/name
    if f.exists():shutil.copy2(f,dst/'audit'/name)
cmd=[sys.executable,str(root/'tools/bl.py'),'build','CAMERA',str(dst/'master.blend'),str(here/'assemble.py'),'--','--from-master','--strict','--lean','--sections',','.join(a.parts),'--output',str(dst)]
subprocess.run(cmd,check=True,cwd=root)
for k,r in doc['section_code'].items():assert digest(here/k)==r,k
assert digest(here/'sections.json')==doc['section_config']
for k in a.parts:
    record=load(dst/f'sec_{k}.json')
    assert record['built']==doc['built']
    print(k,record['sha256'],record['objects'],flush=True)
