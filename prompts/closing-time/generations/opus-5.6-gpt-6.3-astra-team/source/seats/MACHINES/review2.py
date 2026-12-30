"""Review only completed sequential images; never synthesize a missing frame.
Pass CAMERADIR (e.g. v2bframes), PIN (e.g. v2b) and an optional output label.
Sheets re-generate when a source file changes on disk."""
from pathlib import Path
import sys,json,math,hashlib
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import motion_audit as m
here=Path(__file__).resolve().parent
root=here.parents[1]
source=Path(sys.argv[1]) if len(sys.argv)>1 else Path('seats/CAMERA/out/v2frames')
if not source.is_absolute():source=root/source
assert root in source.resolve().parents
pin=root/'master'/(sys.argv[2] if len(sys.argv)>2 else 'v2')
target=here/'tests'/(sys.argv[3] if len(sys.argv)>3 else 'motion2')
target.mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
events={e['id']:e for e in read(pin/'events.json')['events']}
m.ev=events;m.framing.cam=read(pin/'camera.json')['frames']
m.SOURCE=source;m.OUT=target
sources={int(p.stem[1:]):p for p in source.glob('f????.png') if p.stem[1:].isdigit()}
# The director's v2 previews use the graded real frames for C and D.
if '--lock' in sys.argv:
    sources={f:p for f,p in sources.items() if not (f<=96 or 277<=f<=576)}
    cut=read(root/'master/v2cut/take.json')['sections']
    lock=read(pin/'take.json')['sections']
    assert lock['B']['sha256']==cut['B']['sha256']
    # CAMERA screened B early in v2cut. The B section is bit-identical in v2lock.
    for p in (root/'seats/CAMERA/out/v2cutframes').glob('f????.png'):
        f=int(p.stem[1:])
        if 97<=f<=276:sources.setdefault(f,p)
    for p in (root/'frames/final').glob('f????.png'):
        if not p.stem[1:].isdigit():continue
        f=int(p.stem[1:])
        if f>1440:continue
        kind=next(s for s,r in lock.items() if r['first']<=f<=r['last'])
        if kind not in 'ABCD' and f in sources and not any(-3<=f-j<3 for j in [577,745,865,868,1105]):continue
        record=root/'frames/records'/(p.stem+'.json')
        if not record.exists():continue
        row=read(record)
        if row['blend_sha256']!=lock[kind]['sha256']:
            if not (865<=f<=867 and row['blend_sha256']==lock['F']['sha256']):continue
        if kind in 'CD' and 'a71eadeb23ac244f1d9926403442c3fd9aa8782321124779faf42940d81e043f' not in row.get('patch_ids',[]):continue
        if 421<=f<574 and 'efad862925fe10344f9f1ff3c8403eab84d8bbc9fa08cb95598f8ebc80d6ea83' not in row.get('patch_ids',[]):continue
        sources[f]=p
elif '--native-acd' in sys.argv:
    for p in (root/'frames/final').glob('f????.png'):
        if not p.stem[1:].isdigit():continue
        f=int(p.stem[1:])
        if not (1<=f<=96 or 277<=f<=576):continue
        record=root/'frames/records'/(p.stem+'.json')
        if not record.exists():continue
        row=read(record)
        if f>=277 and 'a71eadeb23ac244f1d9926403442c3fd9aa8782321124779faf42940d81e043f' not in row.get('patch_ids',[]):continue
        sources[f]=p
elif '--native-all' in sys.argv:
    for p in (root/'frames/final').glob('f????.png'):
        if p.stem[1:].isdigit() and 1<=int(p.stem[1:])<=1440:sources[int(p.stem[1:])]=p
elif '--native-cd' in sys.argv:
    sources={f:p for f,p in sources.items() if not 277<=f<=576}
    for p in (root/'frames/final').glob('f????.png'):
        if p.stem[1:].isdigit() and 277<=int(p.stem[1:])<=576:sources[int(p.stem[1:])]=p
@lru_cache(maxsize=36)
def read_proxy(f):
    with Image.open(sources[f]) as im:
        if im.size!=(576,324):return im.resize((576,324),Image.Resampling.LANCZOS).convert('RGB')
        return im.convert('RGB')
m.frame=read_proxy
manifest=target/'frames.json'
known=read(manifest) if manifest.exists() else {}
def update(name,a,b):
    fs=[sources.get(f) for f in range(a,b+1)]
    if not all(fs):return False
    sig='|'.join('%s,%s'%(f,f.stat().st_mtime_ns) for f in [pin/'events.json',pin/'camera.json',*fs])
    code=hashlib.sha256(sig.encode()).hexdigest()
    out=target/(name+'.png')
    if known.get(name,{}).get('hash')==code and out.exists():return False
    known[name]=dict(first=a,last=b,hash=code,source=sorted({str(x.parent.relative_to(root)) for x in fs}),pin=pin.name)
    return True
def sequence(key,a,n=24,w=238,h=134,cols=6):
    if not update(key,a,a+n-1):return
    dst=Image.new('RGB',(cols*(w+2),math.ceil(n/cols)*(h+15)),(7,11,14))
    ctx=ImageDraw.Draw(dst)
    for i in range(n):
        f=a+i
        pt=(i%cols*(w+2),i//cols*(h+15))
        src=m.frame(f)
        dst.paste(src.resize((w,h),Image.Resampling.LANCZOS),pt)
        ctx.text((pt[0]+1,pt[1]+h),str(f),fill=(252,174,105) if f in [97,277,421,577,745,868,1105] else (171,191,204))
    dst.save(target/(key+'.png'),compress_level=1)
    print(key,a,a+n-1)
# Keep a source ledger for paired path and timestamp verification.
(target/'sources.json').write_text(json.dumps({f:[str(p.relative_to(root)),p.stat().st_mtime_ns] for f,p in sorted(sources.items())},indent=1))
for i,(a,b) in enumerate(zip('ABCDEFG','BCDEFGH')):
    t=[97,277,421,577,745,868,1105][i]
    sequence(a+b,t-12)
    sequence(a+b+'_cut',t-3,6,435,245,3)
sequence('FG_extended',862,9,340,191,3)
for f in range(1,1441,48):sequence('all_%04d'%f,f,48,158,89,8)
for name,f,pt,w,h,*extra in m.sets+[
      ('startTV',342,[.19,.60],164,112,36,6),
      ('front',507,[.12,.6],146,106,32,8),
      ('fan_late',1012,'FAN',118,102),
      ('palm_early',882,'FROND_05',151,105,42,7),
      ('cup_close',1370,[.46,.45],131,164,36,6),
      ('directory',152,'DIRECTORY' if 'DIRECTORY' in events else (6.62,-3.26,1.26),138,164,32,8),
      ('hold_dir',183,'DIRECTORY' if 'DIRECTORY' in events else (6.62,-3.26,1.26),140,160),
      ('start_reflection',1,[.14,.82],125,86,48,8),
      ('clock_1',115,'dial',128,117),
      ('clock_2',139,'dial',94,90),
      ('clock_3',163,'dial',69,62),
      ('strike_9',95,'dial',252,182,12,4),
      ('roll_1',600,[.5,.55],290,140,16,4),
      ('roll_2',616,[.5,.55],290,140,16,4),
      ('dust_rock',526,'ROCKET',191,166,18,6),
      ('hatch',710,[.33,.54],245,144,24,4)]:
    n=extra[0] if extra else 24
    if not update(name,f,f+n-1):continue
    if pt=='spiral':pt=tuple(events['SPINNER']['pos'])
    if name=='palm':pt=tuple(events['PALM']['pos'])
    m.strip(name,f,pt,w,h,*extra)
# Every 24-frame tick window. Projection flags possible direct sightlines.
# Visibility, occlusion and the presence of CLOCK are determined by inspecting the picture.
import csv
rows=[]
for key,e in sorted(events.items(),key=lambda pair:pair[1]['frame']):
    if not key.startswith('TICK_'):continue
    f=e['frame'];a=f-4;b=f+19
    projected=[];count=0
    for j in range(a,b+1):
        if j not in sources:continue
        count+=1
        cam=m.framing.cam[j-1]
        u,v,d=m.track('dial' if cam['pos'][0]<0 else 'wide',j)
        if d<=0:continue
        extent=.75*cam['lens']*576/36/d
        if -extent/1152<u<1+extent/1152 and -extent/648<v<1+extent/648:projected.append((j,extent))
    rows.append((key,f,a,b,count,len(projected),round(max((w for _,w in projected),default=0),2)))
    if count<24 or not projected or f<180:continue
    if not update(key,a,b):continue
    width=min(90,max(34,round(rows[-1][-1]*1.3)))
    m.strip(key,a,'wide' if f>277 else 'dial',width,width)
with (target/'ticks.csv').open('w',newline='') as h:
    writer=csv.writer(h)
    writer.writerow(('id','frame','first','last','available','projected','max_diameter_on_576'))
    writer.writerows(rows)
manifest.write_text(json.dumps(known,indent=1))
print('frames',len(sources),'completed sheets',len(known))
