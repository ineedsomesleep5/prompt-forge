"""CPU-only helpers shared by the watcher, release runner and delivery verification."""
import os,sys,re,hashlib,datetime,json,time
from pathlib import Path
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[name]='1'
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np
cv2.setNumThreads(1)
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'common'))
import ct
FSTART,FEND=ct.F_START,ct.F_END
FPS=ct.FPS
WIDTH,HEIGHT=ct.RES
def local(p):
    path=(ROOT/p).resolve()
    if not path.is_relative_to(ROOT):raise ValueError(f'Outside project: {p}')
    return path
def framefile(folder,f,ext='png'):
    return folder/f'f{f:04d}.{ext}'
def replace(tmp,path):
    for i in range(10):
        try:os.replace(tmp,path);return
        except PermissionError:
            if i==9:raise
            time.sleep(.12)
def write(path,data):
    path=local(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+f'.{os.getpid()}.part')
    if isinstance(data,bytes):tmp.write_bytes(data)
    else:tmp.write_text(data,encoding='utf8')
    replace(tmp,path)
def png(path,rgb,compression=1):
    ok,buf=cv2.imencode('.png',cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,compression])
    if not ok:raise IOError(str(path))
    write(path,buf.tobytes())
def jsonfile(path,row):write(path,json.dumps(row,indent=2)+'\n')
def read(path,*,require_alpha=False):
    arr=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
    valid=(4,) if require_alpha else (3,4) if Path(path).suffix.lower()=='.exr' else (3,)
    if arr is None or arr.ndim!=3 or arr.shape[-1] not in valid:raise ValueError(f'Unreadable image or incorrect channels: {path}')
    if arr.dtype.kind=='f' and not np.isfinite(arr).all():raise ValueError(f'NaN/inf: {path}')
    if require_alpha and (arr[...,3].min() < -.001 or arr[...,3].max() > 1.001):
        raise ValueError(f'Invalid depth channel: {path}')
    return cv2.cvtColor(arr[...,:3],cv2.COLOR_BGR2RGB)
def read_main(path,grade):
    # LIGHT's scene-linear subclass carries the separate mist depth through add_air.
    im=grade.__globals__['read'](str(path))
    if im.ndim!=3 or im.shape[-1]!=3 or im.dtype!=np.float32 or not np.isfinite(im).all():
        raise ValueError(f'Invalid main RGB: {path}')
    dist=getattr(im,'mist',None)
    if dist is not None and (dist.shape!=im.shape[:2] or not np.isfinite(dist).all()):
        raise ValueError(f'Invalid distance pass: {path}')
    return im
def digest(p):
    with open(p,'rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def frange(spec):
    result=[]
    for part in spec.split(','):
        lo,sep,tail=part.partition('-');hi,_,step=tail.partition('x')
        result.extend(range(int(lo),int(hi or lo)+1,int(step or 1)))
    if not result or len(set(result))!=len(result) or min(result)<FSTART or max(result)>FEND:raise ValueError(spec)
    return result
def spans(seq):
    blocks=[]
    for f in sorted(set(seq)):
        if blocks and f==blocks[-1][1]+1:blocks[-1][1]=f
        else:blocks.append([f,f])
    return ','.join(str(a) if a==b else f'{a}-{b}' for a,b in blocks)
def utc():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def summary(image):
    """8-bit display luma, plus a grid for measuring area of inter-frame changes."""
    if image.dtype!=np.uint8:raise ValueError(image.dtype)
    grid=cv2.resize(image,(160,90),interpolation=cv2.INTER_AREA)
    y=cv2.transform(grid,np.array([[.2126,.7152,.0722]],np.float32))
    return dict(mean=round(float(y.mean()),3),peak=int(y.max()),crush=round(float(np.mean(y<4)),4),hot=round(float(np.mean(y>=248)),5)),y
def event_map():
    allowed={'tube','crt','neon','sign','bank','bank_off','halogen','cabinet','mercury','bulb','pendant','led','chase','flash'}
    ev={}
    for row in ct.events():
        if row['type'] in allowed:
            for f in range(int(row['frame'])-1,int(row['frame'])+4):ev.setdefault(f,[]).append(row['id'])
    return ev
def transition(prev,cur):
    delta=cur.astype(np.int16)-prev
    change=abs(delta)
    return dict(jump=round(float(delta.mean()),3),mae=round(float(change.mean()),3),
                up=round(float((delta>=25).mean()),5),down=round(float((delta<=-25).mean()),5))
def flashes(rows):
    """Count fast, opposing, frame-wide luminance changes in rolling one-second windows.
    Also record 25% spatial events and the greatest mean step. Descriptive QC, not certification."""
    spans={}
    for fraction in (.25,.75):
        events=[];last=(0,0);pairs=[]
        for f,t in sorted(rows.items()):
            sign=int(t.get('up',0)>=fraction)-int(t.get('down',0)>=fraction)
            if not sign: continue
            events.append(f)
            if last[1]==-sign and f-last[0]<FPS:
                pairs.append([last[0],f]);last=(0,0)
            else:last=(f,sign)
        maximum=max((sum(f<=a and b<f+FPS for a,b in pairs) for f,_ in pairs),default=0)
        spans[str(fraction)]={'changes':events,'pairs':pairs,'max_pairs_in_one_second':maximum}
    return spans
def grain(rgb,f,sigma):
    """Fine, positively correlated luma grain seeded independently for each film frame.
    Varies by density. A toe avoids turning isolated blacks into luminous specks."""
    if sigma<=0:return rgb
    if rgb.dtype!=np.uint8:raise ValueError('expected 8-bit RGB')
    y=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    falloff=np.interp(np.arange(256),[0,8,25,66,135,205,255],[.1,.5,.88,1,.88,.54,.12]).astype('float32')
    rng=np.random.default_rng(107*int(f)+948732)
    n=rng.standard_normal(y.shape,dtype='float32')
    n=.87*n+.39*cv2.GaussianBlur(n,(3,3),.72)
    n*=sigma*falloff[y]
    delta=np.rint(n).astype(np.int16)
    return np.clip(rgb.astype(np.int16)+delta[:,:,None],0,255).astype(np.uint8)
