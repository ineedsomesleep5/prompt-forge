"""Make an isolated, content-addressed copy of each approved render tree.
Use host Python in the project root. Scene imports and all asset paths stay inside the copy.
"""
import argparse, datetime, json, shutil
from concurrent.futures import ThreadPoolExecutor
from a3io import HERE,ROOT,sha,save_json,local,os,sys,re,Path

BASE=ROOT/'frozen'
SEATS=('o1','o2','o3','a1','a2')
IGNORE={'__pycache__','.git','.pytest_cache','test','tests','review','frames','_logs'}
IGNORE_SUFFIX={'.pyc','.blend1','.blend2','.log','.tmp','.md','.mp4','.bat','.zip','.7z'}
def inputs(root):
    registry=root/'seats/o2/cache/current.json'
    active=set(json.loads(registry.read_text()).values()) if registry.exists() else set()
    for sub in ['common','layout',*[f'seats/{s}' for s in SEATS],*[f'downloads/{s}' for s in SEATS]]:
        for base,dirs,files in os.walk(root/sub):
            dirs[:]=[d for d in dirs if d not in IGNORE and not d.startswith(('o1_chain_','.'))]
            directory=Path(base).relative_to(root).as_posix()
            if directory=='seats/o2/cache' and active:
                dirs[:]=[d for d in dirs if d in active]
                files=[name for name in files if name in ('current.json','events.json')]
            if directory=='seats/a2':dirs[:]=[d for d in dirs if d not in ('proof','lab') and (d!='benchmark' or root!=ROOT)]
            if directory=='seats/o2':dirs[:]=[d for d in dirs if d!='look' and (root!=ROOT or not d.startswith('approved_'))]
            if directory=='seats/o3':dirs[:]=[d for d in dirs if d!='stage']
            for name in files:
                p=Path(base)/name
                if name.startswith(('.','_part_')) or p.suffix.lower() in IGNORE_SUFFIX:continue
                yield p.relative_to(root).as_posix()
def tree(name):
    if not re.fullmatch('[a-zA-Z0-9_-]{1,40}',name):raise ValueError('Bad lock name')
    return local(BASE/name)
def state(path):
    st=path.stat()
    return st.st_size,st.st_mtime_ns
def digest(value):
    import hashlib
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()
def stamp(root):
    return {k:state(root/k) for k in inputs(root)}
def verify(root):
    info=json.loads((root/'snapshot.json').read_text())
    if digest(info['files'])!=info['fingerprint']:raise ValueError('Corrupt source manifest')
    names=list(info['files'])
    if set(names)!=set(inputs(root)):raise ValueError('Input list changed '+str(set(names)^set(inputs(root))))
    def check(f):
        p=root/f
        if p.stat().st_size!=info['files'][f][0] or sha(p)!=info['files'][f][1]:
            raise ValueError('Frozen input changed '+f)
    with ThreadPoolExecutor(4) as pool:list(pool.map(check,names))
    return info
def freeze(name,source=ROOT):
    final=tree(name)
    tmp=BASE/f'.building_{name}_{os.getpid()}'
    if final.exists():raise FileExistsError(final)
    before=stamp(source)
    files=sorted(before)
    print('Freezing',source,'to',final,len(files),'files',round(sum(d[0] for d in before.values())/2**20,1),'MiB',flush=True)
    tmp.mkdir(exist_ok=False,parents=True)
    def copy(f):
        src=source/f
        dst=tmp/f
        dst.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(src,dst)
        return [dst.stat().st_size,sha(dst)]
    with ThreadPoolExecutor(4) as pool:records=dict(zip(files,pool.map(copy,files)))
    if before!=stamp(source):raise RuntimeError('Inputs changed during lock, retry after the edits finish')
    now=datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    info=dict(created=now,name=name,source=str(source),files=records,fingerprint=digest(records))
    save_json(tmp/'snapshot.json',info)
    tmp.rename(final)
    print('Locked',final,info['fingerprint'],flush=True)
    return final

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--verify',action='store_true')
    p.add_argument('--list',action='store_true')
    p.add_argument('--source',type=local,default=ROOT)
    a=p.parse_args()
    if a.list:
        for k,(size,_) in sorted(stamp(a.source).items()):print(f'{size/2**20:8.2f} MiB  {k}')
    elif a.verify:print(verify(tree(a.name))['fingerprint'])
    else:freeze(a.name,a.source)