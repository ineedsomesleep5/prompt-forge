"""Deliver a complete peak ledger with explicit event timing, and review crops.
The farm signal is authoritative. A second registration uses the keyed rotation and lens.
"""
from pathlib import Path
import sys,argparse,csv,hashlib,os,json,collections,shutil
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser()
p.add_argument('name')
p.add_argument('--build',default='v2lock')
p.add_argument('--out',type=Path,default=Path('board/preview'))
p.add_argument('--expected',type=int,default=1439)
a=p.parse_args();assert a.name.isalnum() and a.build.isalnum()
root=Path(__file__).resolve().parents[2]
out=a.out.resolve();assert root in out.parents
def read(p):return json.loads(p.read_text('utf-8-sig'))
events=root/'master'/a.build/'events.json'
v1=out/(a.name+'_joins');v2=out/(a.name+'_join')
trace=read(v1/'changes.json')
assert trace['events_hash']==hashlib.sha256(events.read_bytes()).hexdigest()
assert not trace['missing'] and trace['pairs']==a.expected
with (v2/'intervals.csv').open(encoding='utf-8-sig',newline='') as f:cam={int(r['frame']):r for r in csv.DictReader(f)}
seq={r['frame']:r for r in trace['items']}
assert len(seq)==len(cam)==a.expected and set(seq)==set(cam)
assert all((seq[f]['join'] or '')==cam[f]['section_start'] for f in seq),'Section labels disagree'
assert sorted(seq)==list(range(min(seq),max(seq)+1))
if a.expected==1439:assert min(seq)==2 and max(seq)==1440
starts=collections.defaultdict(list);ends=collections.defaultdict(list)
for e in read(events)['events']:
    starts[e['frame']].append(e['id']);ends[e['end']].append(e['id'])
cat=lambda xs:', '.join(xs)
peakA={f for f in seq if seq[f]['spike']}
peakB={f for f in cam if cam[f]['spike']=='True'}
peaks=sorted(peakA|peakB)
no_start=[f for f in peaks if not starts[f]]
no_exact=[f for f in no_start if not ends[f]]
no_near=[f for f in no_exact if not any(starts[q] or ends[q] for q in (f-1,f+1))]
summary=[]
for f in peaks:
    d=seq[f];b=cam[f]
    summary.append(dict(frame=f,seconds=round((f-1)/24,4),join=d['join'] or b['section_start'],
        farm_flag=f in peakA,farm_mean=d['mean'],farm_p999=d['p999'],keyed_flag=f in peakB,
        keyed_mean=b['mean'],keyed_p999=b['p999'],start=cat(starts[f]),end=cat(ends[f]),
        previous=cat(starts[f-1]+['-'+n for n in ends[f-1]]),following=cat(starts[f+1]+['-'+n for n in ends[f+1]]),
        lamps=b['lamps'],x=int(b['x']),y=int(b['y'])))
tag=out/(a.name+'_spikes')
path=lambda ext:Path(str(tag)+ext)
shutil.copy2(v1/'curve.png',out/(a.name+'_curve.png'))
shutil.copy2(v2/'curve.png',out/(a.name+'_curve_keyed.png'))
path('.json').write_text(json.dumps(dict(pairs=len(seq),source=trace['source'],events_sha256=trace['events_hash'],
    without_start=no_start,without_start_or_end=no_exact,without_cue_within_one=no_near,peaks=summary),indent=2)+'\n')
with path('.csv').open('w',newline='',encoding='utf-8') as f:
    if summary:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
txt=lambda a:cat(map(str,a)) or 'None'
doc=[f'# {a.name} motion and light changes','',
    f'{len(seq):,} consecutive frame pairs. A frame number marks the later picture. Display-luma differences run from 0 to 255. Both measurements correct for movement before taking the difference. Indicators identify changes to inspect. A nearby cue alone cannot explain a peak.','',
    f'The main curve uses farm/joins.py and flags {len(peakA)} changes. Its threshold is the local median plus 4.5 scaled median absolute deviations. The second curve uses the keyed camera and lens, then dense optical flow for parallax, and flags {len(peakB)}. There are {len(peaks)} distinct changes across both checks. Each method records its local comparison values in its folder.','',
    f'## No event starts on the frame ({len(no_start)})','',txt(no_start),'',
    f'## No event starts or ends on the frame ({len(no_exact)})','',txt(no_exact),'',
    f'## No event within one frame in either direction ({len(no_near)})','',txt(no_near),'',
    '## Every peak in either measurement','',
    'Values marked with an asterisk crossed the threshold. Each pair is the mean and 99.9th percentile. Lamp hits come from the assembled fixture record. Earlier and later hits do not count as exact events.','',
    '|Frame|Cut|Main|Keyed|Exact start|Exact end|Lamp hits|','|---|---|---|---|---|---|---|']
for e in summary:
    pair=lambda key:f"{float(e[key+'_mean']):.2f} / {e[key+'_p999']}"+(' &#42;' if e[key+'_flag'] else '')
    doc.append(f"|{e['frame']}|{e['join']}|{pair('farm')}|{pair('keyed')}|{e['start']}|{e['end']}|{e['lamps']}|")
path('.md').write_text('\n'.join(doc)+'\n',encoding='utf8')
# Show four successive frames around the region of maximum residual. Use original
# source frames, omit absent images at the limits, and never write to the film.
src=Path(trace['source']);assert root in src.resolve().parents
samples=[e for e in summary if not e['start'] or e['join']]
try:font=ImageFont.truetype('arial.ttf',15)
except OSError:font=ImageFont.load_default()
for first in range(0,len(samples),10):
    cols=4;batch=samples[first:first+10];tile=222
    sheet=Image.new('RGB',(4*(tile+4),len(batch)*155),(16,20,24));draw=ImageDraw.Draw(sheet)
    for i,e in enumerate(batch):
        f=e['frame'];y=i*155
        draw.text((6,y+2),f"f{f:04d}    {e['join']}     ({e['x']}, {e['y']})    columns    -2     -1      0     +1      {e['start'] or e['lamps'] or ''}",font=font,fill='#c5d8e5')
        for j,q in enumerate(range(f-2,f+2)):
            frame=src/f'f{q:04d}.png'
            if not frame.exists():continue
            with Image.open(frame) as im:
                w,h=im.size;rw,rh=w//3,h//3
                x0=max(0,min(w-rw,e['x']-rw//2));y0=max(0,min(h-rh,e['y']-rh//2))
                crop=im.crop((x0,y0,x0+rw,y0+rh)).resize((tile,125),Image.Resampling.LANCZOS)
                sheet.paste(crop,(j*(tile+4)+2,y+24))
    sheet.save(path(f'_{first//10+1:02d}.jpg'),quality=95,subsampling=0)
print(a.name,len(seq),'pairs, flags',len(peakA),len(peakB),'without starts',len(no_start),'no exact edge',len(no_exact),'no adjacent edge',len(no_near))
