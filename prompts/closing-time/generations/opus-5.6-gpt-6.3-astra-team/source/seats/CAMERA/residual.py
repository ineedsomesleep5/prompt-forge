"""Per-frame motion and light discontinuities at the original display resolution.
Usage: python seats/CAMERA/residual.py v2 seats/CAMERA/out/v2frames --out board/preview/v2_join
Use 8-bit DISPLAY PNG frames. No writes to frames or camera setup.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import sys,argparse,json,csv,time,math,collections
import cv2
cv2.setNumThreads(1)
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('build')
p.add_argument('frames',type=Path)
p.add_argument('--out',type=Path,required=True)
p.add_argument('--pattern',default='f{f:04d}.png')
p.add_argument('--start',type=int,default=1)
p.add_argument('--end',type=int,default=1440)
p.add_argument('--width',type=int,default=576)
p.add_argument('--prefix',type=Path,help='Existing keyed audit directory, next to the matching primary audit')
a=p.parse_args();base=ROOT/'master'/a.build
assert ROOT in a.out.resolve().parents and ROOT in a.frames.resolve().parents and base.parent==ROOT/'master'
a.out.mkdir(exist_ok=True,parents=True)
def read(filename):return json.loads((base/filename).read_text(encoding='utf-8-sig'))
cam=read('camera.json');rows=cam['frames'];events=read('events.json');lamps=read('lamps.json');sections=read('sections.json')
from cutlist import effective
sections=effective(sections,a.build)
cuts={r['first']:k for k,r in sections.items()}
visual=set('tube crt neon sign bank bank_off halogen cabinet mercury bulb pendant led chase flash arrow strip'.split())
lights=collections.defaultdict(set);edges=collections.defaultdict(set);other=collections.defaultdict(set)
for e in events['events']:
    for t,key in [('frame','+'),('end','-')]:
        (edges if e['type'] in visual else other)[e[t]].add(key+e['id'])
for l in lamps:
    for f in l['hits']:lights[f].add(l['ev'])
def load(f):
    file=a.frames/a.pattern.format(f=f)
    im=cv2.imread(str(file),cv2.IMREAD_GRAYSCALE)
    if im is None:raise FileNotFoundError(file)
    return im
def extrinsic(row,w,h):
    # Blender local forward is -Z, up is +Y, pixel up is -Y. Camera to world.
    rot=Rotation.from_quat(np.roll(row['quat'],-1)).as_matrix()@np.diag([1,-1,-1])
    f=row['lens']*w/cam['sensor']
    return np.array([[f,0,(w-1)/2],[0,f,(h-1)/2],[0,0,1.]])@rot.T
def grid(w,h):
    x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    return np.dstack((x,y))
def norm(im):
    detail=cv2.subtract(im,cv2.GaussianBlur(im,(11,11),3),dtype=cv2.CV_16S)
    return np.clip(128+2*detail,0,255).astype('uint8')
def pct(meas,p=.999):
    return int(np.searchsorted(np.cumsum(np.bincount(meas,minlength=256)),math.ceil(len(meas)*p)))
def med(x):return float(np.median(x))
def cat(keys):return ' '.join(sorted(keys))
# Reuse only an unchanged prefix. The matching primary audit retains the source
# byte length and last-write time of both images on every step. Refit the local
# thresholds across the newly extended boundary, including its old neighbours.
data=[]
resume_at=a.start
if a.prefix:
    import hashlib
    q=a.prefix.resolve()
    assert ROOT in q.parents and q.name.endswith('_join')
    primary_dir=q.with_name(q.name+'s')
    check=json.loads((primary_dir/'changes.json').read_text(encoding='utf8'))
    assert check['events_hash']==hashlib.sha256((base/'events.json').read_bytes()).hexdigest()
    cache=json.loads((primary_dir/'pairs.json').read_text(encoding='utf8'))
    assert Path(cache['source']).resolve()==a.frames.resolve() and a.width==cache['width']
    def signature(f):
        stat=(a.frames/a.pattern.format(f=f)).stat()
        return [stat.st_size,stat.st_mtime_ns]
    with (q/'intervals.csv').open(newline='',encoding='utf8') as fp:
        for r in csv.DictReader(fp):
            f=int(r['frame'])
            if f>a.end or f!=resume_at+1:break
            if cache['rows'][str(f)]['signature']!=signature(f-1)+signature(f):break
            if r['section_start']!=cuts.get(f,''):break
            for k in ('frame','p999','x','y'):r[k]=int(r[k])
            for k in ('mean','valid','raw_mean','brightness','local_max'):r[k]=float(r[k])
            data.append(r);resume_at=f
    print('Verified unchanged keyed prefix',a.start,'through',resume_at,flush=True)
prev=load(resume_at)
H,W=prev.shape
w=min(W,a.width);h=round(w*H/W)
g=grid(w,h);big=grid(W,H) if w!=W else g
flow=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
ratio=np.array((W/w,H/h),np.float32)
small=lambda x:cv2.resize(x,(w,h),interpolation=cv2.INTER_AREA) if w<W else x
prior=small(prev);tick=time.monotonic()
for f in range(resume_at+1,a.end+1):
    now=load(f);assert now.shape==(H,W)
    downs=small(now)
    # Remove known rotation, roll and lens movement before fitting residual parallax.
    hom=extrinsic(rows[f-2],w,h)@np.linalg.inv(extrinsic(rows[f-1],w,h))
    spun=cv2.warpPerspective(prior,hom,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT_101)
    move=flow.calc(norm(downs),norm(spun),None)
    field=cv2.perspectiveTransform(g+move,hom)
    if w<W:field=cv2.resize(field-g,(W,H),interpolation=cv2.INTER_LINEAR)*ratio+big
    x,y=field[:,:,0],field[:,:,1]
    ok=(x>=1)&(x<W-2)&(y>=1)&(y<H-2)
    expect=cv2.remap(prev,field,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    err=cv2.absdiff(now,expect)
    sample=err[ok];assert len(sample)>.65*H*W
    # Include all overlapping pixels. No masking of pops, flicker or occlusions.
    box=max(7,round(W/56))
    err[~ok]=0
    mx=cv2.minMaxLoc(cv2.blur(err,(box,box)))
    data.append(dict(frame=f,section_start=cuts.get(f,''),mean=round(float(sample.mean()),4),
         p999=pct(sample),valid=round(float(ok.mean()),5),raw_mean=round(float(cv2.absdiff(prev,now).mean()),4),
         brightness=round(float(now.mean()),3),local_max=mx[1],x=mx[3][0],y=mx[3][1],
         visual=cat(edges[f]),near=cat(edges[f-1]|edges[f+1]),lamps=cat(lights[f]),other=cat(other[f])))
    prior=downs;prev=now
    if f%240==0:print(f,round(time.monotonic()-tick,2),'s',flush=True)
for i,r in enumerate(data):
    peers=data[max(0,i-15):max(0,i-2)]+data[i+3:i+16]
    for key,floor in (('mean',.65),('p999',16)):
        z=np.array([d[key] for d in peers] or [r[key]])
        m=med(z);mad=med(abs(z-m))*1.4826
        r[key+'_base']=round(m,3)
        r[key+'_score']=round((r[key]-m)/max(4.5*mad,floor),3)
    r['spike']=max(r['mean_score'],r['p999_score'])>1 or bool(r['section_start'] and
        any(r[k]-r[k+'_base']>max(delta,.32*r[k+'_base']) for k,delta in [('mean',.6),('p999',15)]))
def save(name,subset):
    with (a.out/(name+'.csv')).open('w',encoding='utf-8',newline='') as fp:
        out=csv.DictWriter(fp,fieldnames=list(data[0]));out.writeheader();out.writerows(subset)
candidate=[r for r in data if r['spike'] and not r['visual']]
joins=[r for r in data if r['section_start']]
save('intervals',data);save('unmatched',candidate);save('cuts',joins)
print(len(data),'transitions,',len(candidate),'unmatched. Cuts',[(r['frame'],r['mean'],r['p999'],r['spike']) for r in joins])

# The chart distinguishes exact event edges from lamps striking late and all other hits.
im=Image.new('RGB',(1720,840),'#121b24');draw=ImageDraw.Draw(im)
def font(n):
    try:return ImageFont.truetype('arial.ttf',n)
    except OSError:return ImageFont.load_default()
def label(x,y,s,size=16,c='#dfe7e3',anchor='la'):draw.text((x,y),s,font=font(size),fill=c,anchor=anchor)
label(80,24,'CLOSING TIME    /    Frame continuity    /    '+a.build,26)
label(80,66,f'{len(data):,} intervals at {W} x {H}    |    8-bit luma after camera and parallax compensation    |    Lens and rotation from the archived track',18,'#bbcad1')
label(80,98,'Exact light cue',16,'#a8c6f4');label(262,98,'Lamp strike only',16,'#e9d47a');label(454,98,'Review',16,'#ef876e')
x=lambda f:85+round((f-a.start)*1560/(a.end-a.start))
for key,title,top in [('mean','Mean absolute difference',176),('p999','99.9th percentile',516)]:
    label(80,top-37,title,20)
    ymax=255 if key=='p999' else max(5,math.ceil(max(r[key] for r in data)))
    y=lambda n:top+230-round(230*n/ymax)
    for j in range(5):
        v=j*ymax/4;yy=y(v)
        draw.line((85,yy,1645,yy),fill='#334654');label(69,yy,f'{v:g}',14,'#99a7ad','rm')
    for f,part in cuts.items():
        if a.start<=f<=a.end:
            xx=x(f);draw.line((xx,top,xx,top+230),fill='#66808f');label(xx+4,top+241,f'{part}  {f}',15,'#b8c4cc')
    draw.line([(x(r['frame']),y(r[key])) for r in data],fill='#79c9c0',width=1)
    for r in data:
        if r['spike'] and (r[key+'_score']>1 or r['section_start']):
            xx=x(r['frame']);yy=y(r[key]);col='#a8c6f4' if r['visual'] else '#e9d47a' if r['lamps'] else '#ef876e'
            draw.ellipse((xx-3,yy-3,xx+3,yy+3),fill=col)
label(80,799,'Spikes include every join above the local threshold. Review the same-frame overlap tests separately.',16,'#b8c4cc')
im.save(a.out/'curve.png')
doc=[f'# {a.build} continuity check',f'',f'{len(data)} frame pairs at {W} by {H}. Display luma with the previous frame projected to the next using the keyed lens and rotation, followed by dense DIS optical flow for parallax at {w} by {h}. Residuals computed at source resolution over in-bounds pixels. Minimum overlap {min(r["valid"] for r in data):.1%}. No light or exposure compensation.',
'','Threshold is the local median plus 4.5 scaled median absolute deviations, with minimum rises of 0.65 mean or 16 at P99.9. Peers are three to fifteen frames away. Cuts also trigger at a 32% rise and at least 0.6 mean or 15 at P99.9.',
'','## All cuts','', '| Frame | Mean | Median | P99.9 | Median | Spike | Exact light cue |','|---|---|---|---|---|---|---|']
for r in joins:doc.append('| {frame} | {mean:.2f} | {mean_base:.2f} | {p999} | {p999_base:g} | {spike} | {visual} |'.format(**r))
doc.extend(['',f'## {len(candidate)} spikes without an exact visual event edge','','Every spike without an exact visual event edge is included, even when a lamp hit, a nearby cue or an audio event is present. Columns show context only. Coordinates refer to the largest local patch.','', '| Frame | Mean | P99.9 | X, Y | Lamp hits | Visual edge within one frame | Other exact cues |','|---|---|---|---|---|---|---|'])
for r in candidate:doc.append('| {frame} | {mean:.2f} | {p999} | {x}, {y} | {lamps} | {near} | {other} |'.format(**r))
(a.out/'CHECK.md').write_text('\n'.join(doc)+'\n',encoding='utf8')
