"""FREEFALL resumable render and verification driver. Run with host Python, outside the queue.
python seats/a3/render_final.py --snapshot part1a --frames 1-170 --final --samples 32
python seats/a3/render_final.py --frames 1-720 --check-only
"""
import argparse, ast, collections, datetime, json, runpy, subprocess, threading, time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from a3io import *
import snapshot, picture_qc
from a3io import save_json as atomic_json

def save_json(path, content):
    # Windows readers can briefly deny replacement of an open status file.
    # Retry a transient sharing violation. The live estimate is disposable,
    # but the render stamp and all other provenance must still succeed.
    for attempt in range(10):
        try:
            return atomic_json(path, content)
        except PermissionError:
            if attempt==9:
                if path.name!='_progress.json':raise
                status("Progress file in use, skipping this estimate")
                return
            time.sleep(min(.25,.015*2**attempt))

def status(*words):
    print(time.strftime('%H:%M:%S'),*words,flush=True)

def stampfile(root,n):
    return root/'_stamps'/f'{n:04d}.json'
def rawfile(root,n):
    return root/f'{n:04d}.exr'
def load_json(p):
    return json.loads(p.read_text(encoding='utf8'))
@lru_cache(8)
def source_record(name):
    folder=snapshot.tree(name)
    return snapshot.verify(folder)['fingerprint']

@lru_cache(8)
def profile_table(folder):
    profile=runpy.run_path(str(folder/'seats/a2/presets.py'))['profile']
    return {n:list(profile(n)[-4:]) for n in range(1,721)}

def parse_profile(line):
    if '[master] --final from frame ' not in line:return
    n=int(line.partition('from frame ')[2].partition(':')[0])
    samples,noise,minimum,bounces=ast.literal_eval(line.rpartition(' = ')[2])
    return n,[int(samples),float(noise),int(minimum),int(bounces)]

def profile_at(folder,n,published):
    start=max((k for k in published if k<=n),default=None)
    expected=profile_table(folder)[n]
    def as_blender(values):
        if not values or len(values)!=4:return None
        # Adaptive threshold is Blender RNA float32. Keep the three integer fields exact.
        return values[0],float(np.float32(values[1])),values[2],values[3]
    if start is None or as_blender(published[start])!=as_blender(expected):
        raise ValueError(f'Preset mismatch f{n} expected {expected}, logged {published.get(start)}')
    return published[start]

def check_existing(root,n,size,fingerprint=None,fast=False):
    p=rawfile(root,n)
    rec=load_json(stampfile(root,n))
    if fingerprint and fingerprint!=rec['fingerprint']:
        raise RuntimeError(f'f{n} belongs to a different batch. Render alternatives in a separate directory.')
    if rec['frame']!=n or list(size)!=rec['settings']['res']:raise ValueError('Stale metadata')
    if rec['settings']['source']!=source_record(rec['snapshot']) or snapshot.digest(rec['settings'])!=rec['fingerprint']:
        raise ValueError('Input SHA-256 mismatch')
    if rec['settings'].get('mode')=='--final':
        profile_at(snapshot.tree(rec['snapshot']),n,{n:rec.get('cycles')})
    if fast and p.stat().st_size==rec['bytes'] and sha(p)==rec['sha256']:
        thumb=cv2.imread(str(root/'_thumbs'/f'{n:04d}.png'),cv2.IMREAD_GRAYSCALE)
        if thumb is not None and thumb.shape==(180,320):return rec,thumb
    info,img=picture_qc.measure(p,size)
    if info['sha256']!=rec['sha256'] or info['rgb']!=rec['rgb']:raise ValueError('EXR SHA-256 mismatch')
    return rec,img

def quarantine(root,n,message):
    folder=root/'_rejected'/str(time.time_ns())
    folder.mkdir(parents=True)
    for p in (rawfile(root,n),stampfile(root,n)):
        if p.exists():p.replace(folder/p.name)
    status('REJECT',n,message,'saved to',folder)
    (folder/'reason.txt').write_text(str(message))

def preflight(a,q):
    existing=[n for n in a.ids if rawfile(a.out,n).exists()]
    pending=set(a.ids)
    def test(n):
        try:return check_existing(a.out,n,a.size,a.key,not a.check_only)
        except (ValueError,KeyError,OSError,IndexError) as e:return str(e)
        except RuntimeError as e:
            if 'belongs to' in str(e):raise
            return str(e)
    with ThreadPoolExecutor(4) as pool:
        for n,data in zip(existing,pool.map(test,existing)):
            if not isinstance(data,str):
                try:
                    q.add(n,*data)
                    pending.remove(n)
                    continue
                except ValueError as e:data=str(e)
            if a.check_only:status('BAD',n,data)
            else:quarantine(a.out,n,data)
    # Include the boundary with a different snapshot when continuing the take.
    neighbours={j for n in a.ids for j in (n-1,n+1)}-set(a.ids)
    for n in sorted(neighbours):
        if n>0 and n<=720 and rawfile(a.out,n).exists() and stampfile(a.out,n).exists():
            q.add(n,*check_existing(a.out,n,a.size,fast=True))
    status(f'{len(a.ids)-len(pending)}/{len(a.ids)} valid. Missing or invalid {ranges(pending) or "none"}.')
    return pending

def command(a,batch):
    cmd=TURN+[sys.executable,'-u',str(a.tree/'seats/o1/chain.py'),'--chunk',str(a.chunk),
             '--budget',str(a.minutes),'--','--frames',ranges(batch),'--res',a.res,'--samples',str(a.samples),
             '--fmt','exr','--out',str(a.out),'--minutes',str(a.minutes),'--noise',str(a.noise)]
    if getattr(a,'final',False):cmd+=['--final']
    if a.test:cmd+=['--seats','none']
    return cmd

def run_turn(a,q,batch,pending,pool):
    if snapshot.stamp(a.tree)!=a.before:raise RuntimeError('Sources changed after freeze')
    code=0
    cmd=command(a,batch)
    logname=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+f'_{batch[0]:04d}-{batch[-1]:04d}'
    log=a.out/'_logs'/(logname+'.log')
    metadata=dict(snapshot=a.snapshot,settings=a.settings,fingerprint=a.key,command=cmd,range=ranges(batch),
                  driver=sha(__file__),created=datetime.datetime.now().astimezone().isoformat())
    save_json(log.with_suffix('.json'),metadata)
    status('QUEUE',ranges(batch),a.samples,'samples',a.key[:12],log)
    started,device,invalid,timeout=[],[],[],[]
    tail=collections.deque(maxlen=8)
    requested=time.monotonic()
    available=set(batch)
    jobs={}
    completed=set()
    current=0.
    published={}
    with log.open('w',encoding='utf8',buffering=1) as f,subprocess.Popen(cmd,cwd=a.tree,stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,encoding='utf8',errors='replace',bufsize=1) as proc:
        def pump():
            for line in proc.stdout:
                f.write(line)
                line=line.strip()
                tail.append(line)
                if '[turn]' in line and 'your turn' in line:started.append(time.monotonic())
                if 'RENDER DEVICE:' in line:
                    if '5090' not in line:invalid.append(line)
                    else:device.append(line)
                if any(x in line for x in ('CUDA error','Out of memory','OptiX error','Failed to allocate','Illegal address','Python: Traceback','Error in bpy.app.handlers')):invalid.append(line)
                if '[master]' in line:
                    if a.final and '--final from frame' in line:
                        try:
                            k,v=parse_profile(line)
                            published[k]=v
                        except (ValueError,TypeError,SyntaxError) as e:invalid.append(str(e))
                    if 'FAILED' in line or (not a.test and any(k in line for k in ('stand-in:', 'False', 'yet, skipped','no A2 materials'))):invalid.append(line)
                    if 'out of time' in line:timeout.append(line)
                if any(key in line for key in ('[turn]','[chain]','RENDER DEVICE','[master] scene ready','[master] !!!','Error:','out of time')):
                    status(line)
        thread=threading.Thread(target=pump,daemon=True)
        thread.start()
        last=None
        while True:
            done=proc.poll() is not None
            if done:thread.join()
            # master only atomically publishes numbered EXRs. Ignore its _part temporary files.
            for n in sorted(available):
                p=rawfile(a.out,n)
                if not p.is_file():continue
                jobs[n]=(pool.submit(picture_qc.measure,p,a.size),time.monotonic())
                available.remove(n)
            for n,(job,arrived) in list(jobs.items()):
                if not done and not job.done():continue
                del jobs[n]
                try:
                    rec,tiny=job.result()
                    if invalid or not device:raise ValueError(f'Invalid build or device {invalid}')
                    start=(started or [requested])[0]
                    current=arrived-(last or start)
                    last=arrived
                    rec.update(frame=n,snapshot=a.snapshot,settings=a.settings,fingerprint=a.key,log=log.name,
                               seconds=round(current,3),checked=datetime.datetime.now().astimezone().isoformat())
                    if a.final:rec["cycles"]=profile_at(a.tree,n,dict(published))
                    q.add(n,rec,tiny)
                    save_json(stampfile(a.out,n),rec)
                except (OSError,RuntimeError,KeyError,IndexError,ValueError) as e:
                    quarantine(a.out,n,e)
                    continue
                completed.add(n)
                pending.remove(n)
                elapsed=time.monotonic()-start
                avg=(elapsed+a.spent)/(len(completed)+a.total)
                recent=(elapsed+min(10,a.total)*a.estimate)/(len(completed)+min(10,a.total))
                trend=.7*recent+.3*avg
                eta=time.time()+trend*len(pending)
                pair=q.pairs.get(n,{})
                count=len(a.ids)-len(pending)
                progress=dict(last=n,range=a.frames,valid=count,remaining=len(pending),mean=round(avg,3),
                    current=round(current,3),eta=time.strftime('%H:%M:%S',time.localtime(eta)),alerts=q.alerts)
                if a.final:progress["cycles"]=rec["cycles"]
                if a.out==RAW:
                    progress['film_frames']=a.outside+count
                    progress['film_remaining']=720-a.outside-count
                    progress['film_eta']=time.strftime('%H:%M:%S',time.localtime(time.time()+progress['film_remaining']*trend))
                save_json(a.out/'_progress.json',progress)
                status(f"f{n:04d} {count}/{len(a.ids)} | {current:.2f} s | mean {avg:.2f}s | ETA {progress['eta']} plus queue",
                       f"| black {rec['zero']} | residual {pair.get('residual','-')} | luma {rec['mean']}")
            if done:break
            time.sleep(.15)
        code=proc.returncode
        sec=time.monotonic()-(started or [requested])[0]
        status(f'Turn {code}, {len(completed)}/{len(batch)} verified in {sec:.1f}s, missing {ranges(set(batch)-completed) or "none"}')
        if code:status('\n'.join(tail))
        if snapshot.stamp(a.tree)!=a.before:invalid.append('Source tree was modified during render')
        if invalid:
            for n in completed:quarantine(a.out,n,'Invalid input, build or device')
            raise SystemExit('Unusable Blender session '+str(invalid))
        if code in (125,130):raise SystemExit(code)
        if timeout:code=124
    return completed,sec,code

def parse(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot')
    p.add_argument('--frames',default='1-720')
    p.add_argument('--res',default='1920x1080')
    p.add_argument('--samples',type=int)
    p.add_argument('--noise',type=float,default=0.)
    p.add_argument('--out',type=local,default=RAW)
    p.add_argument('--chunk',type=int,choices=range(1,41),default=40)
    p.add_argument('--batch',type=int,default=160)
    p.add_argument('--estimate',type=float,default=5.)
    p.add_argument('--minutes',type=float,default=13)
    p.add_argument('--retries',type=int,default=2)
    p.add_argument('--check-only',action='store_true')
    p.add_argument('--final',action='store_true',help='Ask master to use A2 production settings')
    p.add_argument('--test',action='store_true',help='Explicit stand-in proof in a separate small directory')
    p.add_argument('--report',type=local)
    a=p.parse_args(argv)
    a.size=tuple(map(int,a.res.split('x')))
    a.ids=frames(a.frames)
    if len(a.size)!=2 or min(a.size)<10 or a.estimate<=0 or a.batch<1 or not .2<=a.minutes<=14:p.error('Bad size, duration or estimate')
    if a.out==RAW and (a.size!=(1920,1080) or a.test):p.error('Production folder requires full resolution, assembled build')
    if a.test and max(a.size)>960:p.error('Stand-in proofs must be small')
    a.key=None
    if not a.check_only:
        if not a.snapshot or not a.samples or a.samples<1:p.error('--snapshot and --samples required to render')
        a.tree=snapshot.tree(a.snapshot)
        if a.final:
            if a.test:p.error('--test cannot use the production preset')
            profile=a.tree/'seats/a2/presets.py'
            if not profile.is_file() or '--final' not in (a.tree/'seats/o1/master.py').read_text(encoding='utf8'):
                p.error('This snapshot does not support the production preset')
        a.settings=dict(res=list(a.size),samples=a.samples,noise=a.noise,format='exr',test=a.test,
                        blender=sha(BLENDER),source=source_record(a.snapshot))
        if a.final:
            profile_table(a.tree)
            a.settings.update(preset=sha(profile),mode="--final")
        a.key=snapshot.digest(a.settings)
        a.before=snapshot.stamp(a.tree)
        for fn in ('master.py','chain.py'):
            path=a.tree/'seats/o1'/fn
            if not path.exists():p.error(f'Missing {path}')
        a.out.mkdir(exist_ok=True,parents=True)
    return a

def run(a):
    q=picture_qc.Tracker(a.out,a.size,status,not a.check_only)
    pending=preflight(a,q)
    if a.report:save_json(a.report,q.save())
    if a.check_only:
        status('Review flags',q.alerts)
        return int(bool(pending))
    a.outside=sum(stampfile(a.out,n).exists() and rawfile(a.out,n).exists()
                  for n in set(range(1,721))-set(a.ids))
    attempts=collections.Counter()
    a.total=a.spent=0
    with ThreadPoolExecutor(3) as pool:
        while pending:
            if (a.out/'_pause_after_turn').exists():return 2
            first=min(pending)
            if attempts[first]>a.retries:raise SystemExit(f'Retry limit reached for {first}. Review {a.out}/_logs')
            limit=min(a.batch,max(1,int((60*a.minutes-10)/a.estimate)))
            # Round down to whole runs if another turn follows.
            if len(pending)>limit and limit>a.chunk:limit=limit//a.chunk*a.chunk
            batch=sorted(pending)[:limit]
            completed,seconds,code=run_turn(a,q,batch,pending,pool)
            if completed:
                a.total+=len(completed)
                a.spent+=seconds
                a.estimate=seconds/len(completed)
            if not completed and code==124:a.estimate*=2
            for n in batch:
                if n not in pending:continue
                if completed and n>max(completed)+1 and code!=0:continue
                attempts[n]+=1
            q.save(a.snapshot)
    status('Complete',a.frames,'review',q.alerts)
    return 0

if __name__=='__main__':raise SystemExit(run(parse()))
