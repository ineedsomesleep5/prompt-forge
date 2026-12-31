"""Camera finish. Scene-linear Rec.709 in, a single shared viewing transform, dithered RGB8 out.
Host Python, CPU only. The EXR and its provenance record stay unchanged.
"""
from a3io import *
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import argparse,json,time
import freefall_common as fc

def smooth(v):
    v=np.clip(v,0.,1.)
    return v*v*(3.-2.*v)

@lru_cache(maxsize=3)
def optics(w,h):
    yy,xx=np.mgrid[0:h,0:w].astype('f')
    dx=xx-(w-1)*.5
    dy=yy-(h-1)*.5
    r2=(dx*dx+dy*dy)/(.25*(w*w+h*h))
    # About 0.19 stops only in the corners. Lateral colour never touches the hero in the centre.
    field=1.-.126*r2*r2
    shift=.00038*smooth((r2-.235)/.765)
    maps=[]
    for sign in (-1.,1.):
        maps.append(cv2.convertMaps(xx+dx*(shift*sign),yy+dy*(shift*sign),cv2.CV_16SC2))
    return field,maps

def wash(rgb,strength):
    h,w=rgb.shape[:2]
    # Scene-linear energy from the brightest facets only. A soft knee keeps glints calm.
    # Separate scales for the lens veil and the slight warm emulsion return.
    small=cv2.resize(rgb,(max(1,w//2),max(1,h//2)),interpolation=cv2.INTER_AREA)
    y=cv2.transform(small,np.array([[.287,.614,.099]],dtype='f'))
    src=small*(smooth((y-.68)/1.15)*np.minimum(1.,4.7/np.maximum(y,.1)))[...,None]
    core=cv2.GaussianBlur(src,(0,0),max(.75,h*.00145))
    half=cv2.resize(src,(max(1,w//4),max(1,h//4)),interpolation=cv2.INTER_AREA)
    halo=cv2.GaussianBlur(half,(0,0),max(.8,h*.0025))
    tail=cv2.resize(half,(max(1,w//12),max(1,h//12)),interpolation=cv2.INTER_AREA)
    tail=cv2.GaussianBlur(tail,(0,0),max(.8,h*.0037))
    colour=halo*np.array([.0082,.0051,.0042],np.float32)
    colour+=cv2.resize(tail,half.shape[1::-1])*np.array([.0033,.0023,.00195],np.float32)
    core*=np.float32(.0104)
    core+=cv2.resize(colour,src.shape[1::-1])
    rgb+=cv2.resize(core,(w,h))*np.float32(strength)

def grade(rgb,frame,exposure=0.,bloom=1.,grain=.55):
    h,w=rgb.shape[:2]
    field,maps=optics(w,h)
    x=np.maximum(rgb,0.)
    # The lighting itself does most of the work. Neutral at the opening. A smooth,
    # small difference in filtration through the progressive blackout of the four tiers.
    cool=smooth((frame-452)/86.)
    x*=np.array([1.-.022*cool,1.+.001*cool,1.+.048*cool],np.float32)
    x*=field[...,None]
    if bloom:wash(x,bloom)
    rgb=fc.tonemap(x,2.**exposure)
    for channel,(m1,m2) in zip((0,2),maps):
        rgb[...,channel]=cv2.remap(rgb[...,channel],m1,m2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    if grain:
        rng=np.random.default_rng(501312+int(frame))
        base=rng.standard_normal((h,w),dtype='f')
        # Fine neutral grain. A touch of correlation at 1 px, and less in black or white.
        green=rgb[...,1]
        noise=(base+.18*cv2.GaussianBlur(base,(3,3),.72))*(.51+1.87*(green*(1.-green)))
        rgb+=noise[...,None]*np.float32(grain/255.)
    return cv2.convertScaleAbs(np.clip(rgb,0.,1.),alpha=255.)

def save(out,rgb):
    out.parent.mkdir(exist_ok=True,parents=True)
    tmp=out.with_name('.'+out.stem+f'_{os.getpid()}.png')
    if not cv2.imwrite(str(tmp),cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,1]):
        raise OSError(f'Failed to write {tmp}')
    tmp.replace(out)
def still(path,out,n,**kwargs):
    rgb=read(path)
    validate(rgb,rgb.shape[1::-1])
    save(out,grade(rgb,n,**kwargs))
    print(out)
def revision(exposure=0.,bloom=1.,grain=.55):
    return dict(exposure=exposure,bloom=bloom,grain=grain,code=sha(__file__),
                common=sha(fc.__file__),io=sha(HERE/'a3io.py'))
def identity(p):
    st=p.stat()
    return [st.st_size,st.st_mtime_ns]
def finish_one(n,a):
    stem=f'{n:04d}'
    src=a.src/(stem+'.exr')
    record=a.src/'_stamps'/(stem+'.json')
    dst=a.out/(stem+'.png')
    cache=a.out/'_stamps'/(stem+'.json')
    before=identity(src)
    if record.exists():
        raw=json.loads(record.read_text())
        if raw['frame']!=n or raw['sha256']!=sha(src):raise ValueError(f'Stale raw stamp {n}')
    elif a.src==RAW:raise ValueError(f'Missing raw stamp {n}')
    else:raw=dict(sha256=sha(src),fingerprint='proof')
    meta=dict(frame=n,input=raw['sha256'],fingerprint=raw['fingerprint'],grade=a.grade)
    if cache.exists() and dst.exists() and not a.force:
        try:
            rec=json.loads(cache.read_text())
            if all(rec.get(k)==v for k,v in meta.items()) and sha(dst)==rec['sha256']:return 'cached'
        except (KeyError,ValueError):pass
    rgb=read(src)
    validate(rgb,a.size)
    png=grade(rgb,n,a.exposure,a.bloom,a.grain)
    if identity(src)!=before:raise ValueError(f'Raw replaced during grade {n}')
    save(dst,png)
    meta.update(sha256=sha(dst),bytes=dst.stat().st_size)
    save_json(cache,meta)
    return 'graded'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frames',default='1-720')
    p.add_argument('--src',type=local,default=RAW)
    p.add_argument('--out',type=local)
    p.add_argument('--res',default='1920x1080')
    p.add_argument('--force',action='store_true')
    p.add_argument('--watch',action='store_true')
    p.add_argument('--idle',type=int,default=3600)
    p.add_argument('--exposure',type=float,default=0.)
    p.add_argument('--bloom',type=float,default=1.)
    p.add_argument('--grain',type=float,default=.55)
    p.add_argument('--jobs',type=int,choices=range(1,9),default=3)
    a=p.parse_args()
    ids=frames(a.frames)
    if a.src.is_file():
        if a.out is None or a.out.suffix.lower()!='.png' or len(ids)!=1:
            p.error('For one EXR, pass --out NAME.png and --frames ONE_NUMBER')
        return still(a.src,a.out,ids[0],exposure=a.exposure,bloom=a.bloom,grain=a.grain)
    a.out=a.out or FINISHED
    if a.src==a.out or (a.out==FINISHED and a.src!=RAW):p.error('Use separate plate and destination folders')
    a.size=tuple(map(int,a.res.split('x')))
    a.grade=revision(a.exposure,a.bloom,a.grain)
    begin=last=time.monotonic()
    done,jobs,errors={},{},{}
    with ThreadPoolExecutor(a.jobs) as pool:
        while True:
            available={int(f.stem):identity(f) for f in a.src.glob('????.exr') if f.stem.isdigit()}
            for n in list(done):
                if available.get(n)!=done[n]:del done[n]
            if len(done)==len(ids):break
            for n in ids:
                if len(jobs)>=a.jobs*2:break
                if n in jobs or n in done or n not in available:continue
                if a.src==RAW and not (a.src/'_stamps'/f'{n:04d}.json').exists():continue
                sig=available[n]
                if a.watch and (time.time_ns()-sig[1]<200_000_000 or sig==errors.get(n)):continue
                jobs[n]=(pool.submit(finish_one,n,a),sig)
            if not jobs:
                if not a.watch or time.monotonic()-last>a.idle:
                    raise SystemExit('Missing or invalid '+ranges(set(ids)-done.keys()))
                time.sleep(.65)
                continue
            wait([j for j,sig in jobs.values()],return_when=FIRST_COMPLETED)
            for n,(job,sig) in list(jobs.items()):
                if not job.done():continue
                del jobs[n]
                try:action=job.result()
                except Exception as e:
                    if not a.watch:raise
                    print(f'Invalid f{n}: {e}, waiting for replacement.',flush=True)
                    errors[n]=sig
                    continue
                done[n]=sig
                last=time.monotonic()
                if len(done)%10==0 or len(ids)<10 or len(done)==len(ids):
                    print(time.strftime('%H:%M:%S'),action,n,f'{len(done)}/{len(ids)} {(last-begin)/len(done):.3f} s/frame incl wait',flush=True)
if __name__=='__main__':main()
