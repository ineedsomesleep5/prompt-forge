"""Cache one eighth-size, scalar luminance signatures of full-size native PNGs.
CPU, one thread. Each entry belongs to the exact PNG hash read. A changed
or missing receipt fails at delivery, and production frames are always read-only.
"""
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
from sync_v2 import *
SIZE=(1440,135,240)
NATIVE=ROOT/'frames'/'final'
INDEX=CHECKS/'native_luma.json'
ARRAY=CHECKS/'native_luma.u8'
def thumb(blob):
    x=cv2.imdecode(np.frombuffer(blob,np.uint8),cv2.IMREAD_COLOR)
    assert x is not None and x.shape==(1080,1920,3)
    y=cv2.resize(x,(240,135),interpolation=cv2.INTER_AREA)
    y=np.rint(np.sum(y*np.array([.0722,.7152,.2126],dtype='float32'),axis=-1))
    return y.clip(0,255).astype(np.uint8)
def cache(require=False):
    if require:
        m=load(ROOT/'frames'/'final_manifest.json')
        assert int(m['frames'])==1440
    present=INDEX.is_file() and ARRAY.is_file() and ARRAY.stat().st_size==int(np.prod(SIZE))
    records=load(INDEX) if present else {}
    slots=np.memmap(ARRAY,dtype='uint8',mode='r+' if present else 'w+',shape=SIZE)
    changes=[];n=0
    for f in range(1,len(slots)+1):
        key=str(f)
        src=NATIVE/f'f{f:04d}.png'
        expected=m['rows'][key]['sha256'] if require else None
        if not src.is_file():
            if require:raise FileNotFoundError(str(src))
            continue
        st=src.stat()
        previous=records.get(key,{})
        if (previous.get('mtime')==st.st_mtime_ns and previous.get('size')==st.st_size and
            (expected is None or previous.get('sha256')==expected) and
            previous.get('luma')==hashlib.sha256(slots[f-1]).hexdigest()):
            n+=1;continue
        blob=src.read_bytes()
        digest=hashlib.sha256(blob).hexdigest()
        if expected is not None:assert digest==expected,('Changed after assembly',f,digest,expected)
        if len(blob)!=st.st_size or st.st_mtime_ns!=src.stat().st_mtime_ns:
            if require:raise RuntimeError('Frame changed during audit: '+str(f))
            continue
        slots[f-1]=thumb(blob)
        records[key]=dict(mtime=st.st_mtime_ns,size=st.st_size,sha256=digest,luma=hashlib.sha256(slots[f-1]).hexdigest())
        changes.append(f);n+=1
    slots.flush()
    tmp=INDEX.with_suffix('.tmp')
    tmp.write_text(json.dumps(records,indent=1)+'\n',encoding='utf8');tmp.replace(INDEX)
    if require:assert n==len(slots)
    print('Measured',len(changes),'new or revised PNGs.',n,'available of',len(slots),flush=True)
    return np.asarray(slots),records
if __name__=='__main__':cache('--complete' in sys.argv)
