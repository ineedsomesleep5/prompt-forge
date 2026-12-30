"""One-command mix refresh after an assembled master.
Loads a subset of static objects and measures the camera pass with bl.py build.
Optional --codec uses the shared bl.py gateway. No detached workers.
"""
import argparse,subprocess,sys,os,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def execute(script,*args):
    subprocess.run([sys.executable,'-u',str(ROOT/'seats'/script),*map(str,args)],cwd=ROOT,check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('version',help='e.g. v3')
    p.add_argument('--codec',action='store_true')
    p.add_argument('--assembly',type=Path,default=ROOT/'master',help='Directory containing the specific master.blend and lamps.json')
    p.add_argument('--frames',type=Path,help='Directory of numbered PNGs, e.g. frames/final')
    a=p.parse_args()
    source=a.assembly.resolve()
    source.relative_to((ROOT/'master').resolve())
    for name in ('build.json','lamps.json'):
        if not (source/name).is_file():raise FileNotFoundError(source/name)
    build=json.loads((source/'build.json').read_text('utf-8-sig'))
    snapshot=build['shared']
    # Partial assemblies name the sealed source of unchanged static geometry.
    record=build['master']
    geom=(ROOT/record['path']).resolve()
    geom.relative_to((ROOT/'master').resolve())
    if geom.name!='master.blend' or geom.stat().st_size!=record['bytes']:raise ValueError(geom)
    with geom.open('rb') as fp:
        h=hashlib.sha256()
        while chunk:=fp.read(1024*1024):h.update(chunk)
        if h.hexdigest()!=record['sha256']:raise RuntimeError('Static reference checksum mismatch')
    os.environ['CT_MIX_STATIC']=str(geom)
    print('Static reference verified',geom,record['sha256'])
    digest=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
    for name in ('camera.json','events.json','ct.py'):
        if snapshot[name]!=digest(ROOT/'common'/name):raise RuntimeError('Shared master differs from live '+name)
    os.environ['CT_MIX_ASSEMBLY']=str(source)
    execute('FOLEY/refresh.py')
    readback=json.loads((ROOT/'seats'/'FOLEY'/'checks'/'lamp_source.json').read_text('utf-8-sig'))
    if digest(source/'lamps.json')!=readback['sha256']:raise RuntimeError('FOLEY light mapping differs from selected assembly.')
    subprocess.run([sys.executable,'tools/bl.py','build','MIX','seats/MIX/near.py'],cwd=ROOT,check=True)
    execute('MIX/mix.py',a.version,'--publish')
    execute('FOLEY/onepage.py')
    execute('MIX/check.py')
    execute('MIX/arc.py',a.version)
    execute('MIX/edit.py')
    execute('MIX/changes.py',a.version)
    if a.frames:
        execute('MIX/picture.py',a.frames,a.version)
        execute('MIX/coffee.py',a.frames,a.version)
        execute('MIX/motion.py',a.frames,a.version)
        execute('MIX/rotor.py',a.frames,a.version)
        execute('MIX/retries.py',a.version)
        execute('MIX/evidence.py',a.version)
    if a.codec:execute('MIX/codec.py',a.version)
    execute('MIX/revision.py')
    execute('FOLEY/audit_print.py',a.version)
