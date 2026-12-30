"""Read the release in presentation order and compare each frame to its source and neighbours.
   No transcode or writes to the release folder. One in-process software decoder thread.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OPENCV_FOR_THREADS_NUM']='1'
import av,cv2,hashlib,json,csv,sys
import numpy as np
from pathlib import Path
from fractions import Fraction
cv2.setNumThreads(1)
root=Path(__file__).resolve().parents[2]
out=root/'board/preview'
src=root/'final/closing-time.mp4'
def digest(path):
    with path.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
identity=digest(src)
receipt=root/'master/v2lock/audit/native_frames.json'
manifest=json.loads(receipt.read_text())
test=(320,180)
def small(A):return cv2.resize(A,test,interpolation=cv2.INTER_AREA)
def native(n):
    f=root/f'frames/final/f{n:04d}.png'
    raw=f.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest[f'f{n:04d}']['sha256']
    p=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
    assert p.shape==(1080,1920,3)
    # BT.709 luma on RGB. Downsample first. This neglects chroma subsampling and rounding noise.
    return cv2.transform(small(p).astype('float32'),np.array([[.0722,.7152,.2126]],np.float32))
def mae(a,b):return round(cv2.norm(a,b,cv2.NORM_L1)/a.size,6)
def plane(v):
    p=v.planes[0]
    return np.frombuffer(p,dtype='uint8').reshape(p.height,p.line_size)[:,:p.width]
rows=[]
prev=None
first=native(1)
last_luma=None
crop_frames=[1,97,185,311,383,449,524,633,668,793,858,930,1037,1177,1318,1357,1417,1440]
shots=[]
with av.open(str(src),'r') as container:
    v=container.streams.video[0]
    v.thread_count=1
    assert len(container.streams.video)==len(container.streams.audio)==1
    assert v.average_rate==24 and v.codec_context.name=='h264'
    audio=container.streams.audio[0]
    assert audio.codec_context.sample_rate==48000 and audio.codec_context.channels==2
    assert v.duration*v.time_base==60
    for n,f in enumerate(container.decode(v),start=1):
        assert f.width==1920 and f.height==1080 and f.format.name=='yuv420p'
        assert f.pts*f.time_base==Fraction(n-1,24)
        assert int(f.colorspace)==1 and int(f.color_range)==1
        lum=plane(f)
        small_luma=(small(lum).astype('float32')-16)*(255/219.)
        nex=native(n+1) if n<1440 else None
        ref=mae(small_luma,first)
        old=mae(small_luma,prev) if prev is not None else None
        upcoming=mae(small_luma,nex) if nex is not None else None
        margin=min(v for v in (old,upcoming) if v is not None)-ref
        repeated=last_luma is not None and cv2.norm(last_luma,lum,cv2.NORM_INF)==0
        rows.append(dict(frame=n,pts=f.pts,current=ref,previous=old,following=upcoming,
            margin=round(margin,6),identical_luma=bool(repeated)))
        if n in crop_frames:
            rgb=f.to_ndarray(format='bgr24')
            tile=cv2.resize(rgb,(480,270),interpolation=cv2.INTER_AREA)
            tile=cv2.copyMakeBorder(tile,24,0,0,0,cv2.BORDER_CONSTANT,value=(28,22,14))
            cv2.putText(tile,f'{n:04d}   {(n-1)/24:06.3f} s',(8,17),cv2.FONT_HERSHEY_SIMPLEX,.48,(110,208,241),1,cv2.LINE_AA)
            shots.append(tile)
        last_luma=lum.copy()
        prev,first=first,nex
        if n%240==0:print('checked',n,flush=True)
    q=dict(sha256=identity,receipt_sha=digest(receipt),n=len(rows),fps=v.average_rate.numerator//v.average_rate.denominator,
        stream_time_base=str(v.time_base),seconds=float(v.duration*v.time_base),pixel_format=f.format.name,
        method='Per-frame 320 x 180 mean absolute difference in 0..255 BT.709 display luma. Compare with both neighbouring source frames where available.',
        mean=float(np.mean([r['current'] for r in rows])),largest=max(rows,key=lambda r:r['current']),
        weakest_match=min(rows,key=lambda r:r['margin']),wrong_or_tied=[r['frame'] for r in rows if r['margin']<=0],
        repeated=[r['frame']for r in rows if r['identical_luma']])
assert n==1440 and identity==digest(src)
(out/'release_camera.json').write_text(json.dumps(q,indent=2)+'\n',encoding='utf8')
with (out/'release_camera.csv').open('w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
assert cv2.imwrite(str(out/'release_camera.jpg'),np.vstack([np.hstack(shots[j:j+3])for j in range(0,len(shots),3)]),[cv2.IMWRITE_JPEG_QUALITY,95])
print(q)
