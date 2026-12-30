"""Render both frames around a cut from both neighbouring packages and compare RGB.
    python master/seams.py --pairs AB,GH --pct 50 --samples 16
Use --reuse to compare previously produced frames with identical hashes and settings.
Always uses tools/bl.py; one GPU job at a time. Stores source identities to prevent stale
reports from surviving rebuilds. This script never modifies a section or production frame.
"""
import os,sys,argparse,subprocess,json,time,hashlib,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import uniform_filter
import psutil
here=Path(__file__).resolve().parent
root=here.parent
os.chdir(root)
P=argparse.ArgumentParser()
P.add_argument('--pairs',default='all');P.add_argument('--pct',type=int,default=33);P.add_argument('--samples',type=int,default=12)
P.add_argument('--reuse',action='store_true',help='analysis only, no local GPU')
P.add_argument('--folder',type=Path,default=here)
P.add_argument('--handles',type=int,default=3,choices=(1,2,3))
P.add_argument('--preview',type=Path,help='Reuse frames made with this pre script by section_film.py')
a=P.parse_args()
folder=a.folder.resolve(); assert root in folder.parents
cfg=json.loads(((folder if (folder/'sections.json').is_file() else here)/'sections.json').read_text(encoding='utf-8-sig'))
parts=list(cfg);valid=[i+j for i,j in zip(parts,parts[1:])]
pairs=valid if a.pairs=='all' else [v.strip().upper() for v in a.pairs.split(',')]
assert set(pairs)<=set(valid)
prefix='seams' if not a.preview else 'preview'
suffix='' if not a.preview else '_'+hashlib.sha256(a.preview.read_bytes()).hexdigest()[:10]
if a.preview:assert a.reuse
dest=folder/'audit'/f'{prefix}_{a.pct}pct_{a.samples}spp{suffix}';dest.mkdir(parents=True,exist_ok=True)
frames={};signature={}; meta={}
for l,r in pairs:
    x,y=cfg[l]['last'],cfg[r]['first'];assert y==x+1
    for k in (l,r):
        frames.setdefault(k,set()).update(range(y-a.handles,y+a.handles))
        base=folder/f'sec_{k}.blend'
        if not base.is_file():raise FileNotFoundError(base)
        record=json.loads(base.with_suffix('.json').read_text(encoding='utf8'))
        if base.stat().st_size!=record['bytes'] or base.stat().st_mtime_ns!=record['mtime']:raise RuntimeError(f'{k}: stale manifest')
        signature[k]=record['sha256'];meta[k]=record['built']
def path(k):return dest/(k+'_'+signature[k][:12])
def frame(k,f):return path(k)/f'f{f:04d}.png'
def guarded(cmd,cwd,check,stdout,stderr):
    sys.path.insert(0,str(root/'farm'))
    from resources import Counter
    pdh=Counter('Dedicated Usage')
    peak=0;gpu=0;limited=False;start=time.monotonic();launch=None
    job=subprocess.Popen(cmd,cwd=cwd,stdout=stdout,stderr=stderr)
    proc=psutil.Process(job.pid)
    while job.poll() is None:
        try:
            for p in proc.children(recursive=True):
                if p.name().lower()!='blender.exe':continue
                if launch is None:launch=time.monotonic()
                peak=max(peak,p.memory_info().rss/1048576)
                gpu=max(gpu,pdh.sample(p.pid))
                if peak>3760 or gpu>3810:
                    p.terminate();job.wait(timeout=20);limited=True;break
        except psutil.NoSuchProcess:pass
        time.sleep(.12 if launch else .6)
    pdh.close()
    rec=dict(section=k,peak_rss=round(peak,1),dedicated=gpu,returncode=job.returncode,limit=limited,
             elapsed=round(time.monotonic()-start,1),running=round(time.monotonic()-launch,1) if launch else 0)
    print('RESOURCES',rec,flush=True)
    with (dest/'memory.ndjson').open('a') as h:h.write(json.dumps(rec)+'\n')
    if job.returncode and check and not limited:raise RuntimeError('render error '+str(rec))

for k,ff in frames.items():
    if a.reuse:continue
    while True:
        todo=[f for f in sorted(ff) if not frame(k,f).exists()]
        if not todo:break
        print('Rendering',k,todo,flush=True)
        base=folder/f'sec_{k}.blend'
        with (dest/'render.log').open('a',encoding='utf8') as log:
            guarded([sys.executable,str(root/'tools/bl.py'),'render','CAMERA',str(base),
                            'frames='+','.join(map(str,todo)),'out='+str(path(k)),f'pct={a.pct}',
                            f'samples={a.samples}','budget=40'],cwd=root,check=True,stdout=log,stderr=subprocess.STDOUT)
        if not frame(k,todo[0]).exists():raise RuntimeError('render failed')
        assert json.loads(base.with_suffix('.json').read_text(encoding='utf8'))['sha256']==signature[k]
report=dict(handles=a.handles,created=time.strftime('%Y-%m-%d %H:%M:%S'),pct=a.pct,samples=a.samples,identities=signature,builds=meta,comparisons={})
for l,r in pairs:
    strip=Image.new('RGB',(3*448,2*a.handles*(252+23)),(16,22,26));d=ImageDraw.Draw(strip)
    for i,f in enumerate(range(cfg[r]['first']-a.handles,cfg[r]['first']+a.handles)):
        A=np.array(Image.open(frame(l,f)).convert('RGB'),dtype='float32')
        B=np.array(Image.open(frame(r,f)).convert('RGB'),dtype='float32')
        assert A.shape==B.shape
        error=abs(A-B);E=error.mean(axis=2);local=uniform_filter(E,size=max(6,int(A.shape[1]/70)))
        rec=dict(identical=bool((A==B).all()),mean_abs=float(E.mean()),rms=float(np.sqrt(np.mean(error**2))),
                 p99=float(np.percentile(E,99)),max_abs=float(error.max()),max_local_mean=float(local.max()),
                 pct_over_8=float((E>8).mean()*100),peak_yx=[int(k) for k in np.unravel_index(local.argmax(),E.shape)])
        # Numerical triage only. A human still inspects the sheet and the motion.
        rec['inspect']=rec['mean_abs']>.5 or rec['max_local_mean']>4 or rec['pct_over_8']>.15
        key=l+r+'_'+str(f);report['comparisons'][key]=rec
        print(key,json.dumps(rec),flush=True)
        for j,(title,data) in enumerate([(l,A),(r,B),('absolute difference x6',np.minimum(255,error*6))]):
            x=j*448;y=i*(252+23)
            d.text((x+6,y+5),f'{title}     f{f:04d}',fill=(237,216,163))
            strip.paste(Image.fromarray(data.astype('uint8')).resize((448,252),Image.Resampling.LANCZOS),(x,y+23))
    strip.save(dest/f'{l}{r}.png')
tmp=dest/'report.tmp';tmp.write_text(json.dumps(report,indent=1),encoding='utf8')
os.replace(tmp,dest/('report_'+'-'.join(pairs)+'.json'))
print('Report',dest)
