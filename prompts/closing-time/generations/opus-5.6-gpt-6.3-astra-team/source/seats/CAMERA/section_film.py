"""Resumable, per-section film. Save each seam twice in the same pass.
No scene creation here. Every GPU turn and sound mux goes through tools/bl.py.
"""
from pathlib import Path
import sys,os,time,subprocess,psutil,json,argparse,hashlib
from PIL import Image
here=Path(__file__).resolve().parent
root=here.parents[1]
os.chdir(root)
p=argparse.ArgumentParser()
sys.path.insert(0,str(root/'farm'))
from resources import Counter
p.add_argument('name');p.add_argument('--parts',default='ABCDEFGH')
p.add_argument('--publish-as',default=None)
p.add_argument('--handles',type=int,default=3,choices=(1,2,3))
p.add_argument('--pct',type=int,default=30);p.add_argument('--samples',type=int,default=16)
p.add_argument('--budget',type=int,default=44);p.add_argument('--cap-mib',type=int,default=3760)
p.add_argument('--keys',action='store_true');p.add_argument('--seams-only',action='store_true')
p.add_argument('--finish',action='store_true')
p.add_argument('--sound',default='sound/final_mix.wav');p.add_argument('--pre',default='seats/CAMERA/v1_pre.py')
p.add_argument('--limit',type=int,default=9999)
p.add_argument('--stop-eta',help='Yield the review GPU if production estimate exceeds this ISO local time.')
p.add_argument('--external-parts',default='',help='Already graded native parts, handles only in audit')
p.add_argument('--whole-section',action='store_true',help='Director reserved queue, one render launch per full section')
a=p.parse_args()
assert a.name.isalnum() and (0<a.budget<=55)
if a.whole_section:a.budget=0
base=root/'master'/a.name
pre=Path(a.pre)
preset=hashlib.sha256(pre.read_bytes()).hexdigest()[:10]
out=here/'out'/(a.name+'frames');out.mkdir(parents=True,exist_ok=True)
audit=base/'audit'/f'preview_{a.pct}pct_{a.samples}spp_{preset}';audit.mkdir(parents=True,exist_ok=True)
gpu=here/'out'/(a.name+'_gpu.log');telemetry=here/'out'/(a.name+'_runtime.ndjson')
cfg=json.loads((base/'sections.json').read_text(encoding='utf-8-sig'))
check=[1,96,97,116,190,232,276,277,310,313,382,385,391,420,421,454,457,530,536,576,577,624,668,684,744,745,793,858,864,865,894,913,970,1038,1098,1104,1105,1200,1249,1345,1416,1440]
def log(*m):print(time.strftime('%H:%M:%S'),*m,flush=True)
def overdue():
    if not a.stop_eta:return False
    from datetime import datetime
    try:
        pace=json.loads((root/'frames/pace.json').read_text(encoding='utf-8-sig'))
        if datetime.fromisoformat(pace['estimate'])>datetime.fromisoformat(a.stop_eta):
            return pace['estimate']
    except (OSError,ValueError,KeyError):pass
    return False
def run(cmd,meta):
    rotate=dest/'ROTATE'
    if a.stop_eta and rotate.exists():rotate.unlink()
    if a.stop_eta:cmd.append('rotate=1')
    start=time.time();peak=0;vpeak=0;launch=0;limited=False
    dedicated=Counter('Dedicated Usage')
    with gpu.open('a',encoding='utf8') as fp:
        proc=subprocess.Popen([sys.executable,str(root/'tools/bl.py'),'render','CAMERA',*cmd],cwd=root,stdout=fp,stderr=subprocess.STDOUT)
        pid=psutil.Process(proc.pid)
        while proc.poll() is None:
            if a.stop_eta and not rotate.exists():
                eta=overdue()
                if eta:
                    log('Production ETA beyond limit, rotating review at frame end',eta)
                    rotate.write_text(str(eta))
            try:
                for child in pid.children(recursive=True):
                    if child.name().lower()!='blender.exe':continue
                    rss=child.memory_info().rss/1048576
                    if not launch: launch=time.time()
                    peak=max(peak,rss)
                    vpeak=max(vpeak,dedicated.sample(child.pid))
                    if rss>a.cap_mib or vpeak>3810:
                        log('Memory cap, stopping our own Blender',child.pid,round(rss,1),vpeak)
                        child.terminate();proc.wait(timeout=20)
                        limited=True;break
            except psutil.NoSuchProcess:pass
            time.sleep(.16 if launch else .7)
    dedicated.close()
    if a.stop_eta and rotate.exists():
        log('Review paused at production ETA',rotate.read_text());rotate.unlink();sys.exit(0)
    elapsed=time.time()-start
    meta.update(elapsed=round(elapsed,2),render=round(time.time()-launch,2) if launch else None,peak_rss=round(peak,1),vram_mib=vpeak,code=proc.returncode)
    with telemetry.open('a') as fp:fp.write(json.dumps(meta)+'\n')
    if proc.returncode and not limited:raise RuntimeError(f'bl.py failed. See {gpu}')
    log(meta)
    return limited
def name(f):return f'f{f:04d}.png'
def checked_link(src,dst):
    if dst.exists():
        if not src.samefile(dst):raise RuntimeError('Stale frame '+str(dst))
    else:os.link(src,dst)
turn=0
for k in a.parts:
    blend=base/f'sec_{k}.blend'
    rec=json.loads(blend.with_suffix('.json').read_text(encoding='utf8'))
    assert blend.stat().st_size==rec['bytes'] and blend.stat().st_mtime_ns==rec['mtime']
    assert rec['first']==cfg[k]['first'] and rec['last']==cfg[k]['last']
    l,h=rec['first'],rec['last']
    dest=audit/(k+'_'+rec['sha256'][:12]);dest.mkdir(exist_ok=True)
    # Adopt the A test frames from the identical v1 preset. Never import other tests.
    if k=='A' and a.name=='v1' and a.pct==30 and a.samples==16 and preset=='984ddf00bc':
        for f in [*range(1,11),91,96]:
            if (out/name(f)).exists():checked_link(out/name(f),dest/name(f))
    # Keep a three-frame handle on both sides of every cut for exact comparison.
    seam=[f for f in [*range(l-a.handles,l+a.handles),*range(h+1-a.handles,h+1+a.handles)] if 1<=f<=1440]
    samples=seam if a.seams_only or k in a.external_parts else seam+[f for f in check if l<=f<=h]
    if not (a.keys or a.seams_only or k in a.external_parts):samples.extend(range(l,h+1))
    order=list(dict.fromkeys(samples))
    while True:
        done=[f for f in order if (dest/name(f)).is_file()]
        for f in done:
            if k not in a.external_parts and l<=f<=h:checked_link(dest/name(f),out/name(f))
        todo=[f for f in order if f not in done]
        if not todo:break
        if overdue():log('Review paused, production ETA',overdue());sys.exit(0)
        if turn>=a.limit:sys.exit(0)
        turn+=1
        if (here/'out'/(a.name+'_pause')).exists():log('Paused between turns');sys.exit(0)
        log('Queued',k,'next',todo[0],'left in section',len(todo),'film frames ready',len(list(out.glob('f????.png'))))
        limited=run([str(blend),'frames='+','.join(map(str,todo)),'out='+str(dest),'samples='+str(a.samples),'pct='+str(a.pct),'budget='+str(a.budget),'pre='+str(pre.resolve())],dict(section=k,first=todo[0],count=len(todo),preset=preset))
        if not (dest/name(todo[0])).exists():raise RuntimeError('No frame produced')
        if limited and not (dest/name(todo[min(3,len(todo)-1)])).exists():raise RuntimeError('Cannot make safe progress in this section')
if a.finish:
    assert all((out/name(i)).is_file() for i in range(1,1441))
    published=a.publish_as or a.name
    assert published.isalnum()
    subprocess.run([sys.executable,str(here/'preview.py'),published,'--dir',str(out),'--film','--sound',a.sound],check=True)
    subprocess.run([sys.executable,str(here/'check_preview.py'),str(root/'board/preview'/(published+'.mp4'))],check=True)
