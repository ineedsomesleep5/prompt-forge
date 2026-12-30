"""Chart actual proof frames and measured luma around the relight, without requiring a GPU."""
from pathlib import Path
import sys,json,argparse,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('build');p.add_argument('frames',type=Path)
p.add_argument('--name',default='v2')
p.add_argument('--parts',default='EFGH')
a=p.parse_args();base=root/'master'/a.build
assert root in a.frames.resolve().parents and a.name.isalnum()
out=root/'board/preview'
cfg=json.loads((base/'sections.json').read_text('utf-8-sig'))
from cutlist import effective
cfg=effective(cfg,a.build)
events=json.loads((base/'events.json').read_text('utf-8-sig'))['events']
def path(f):return a.frames/f'f{f:04d}.png'
def font(n):
    try:return ImageFont.truetype('arial.ttf',n)
    except OSError:return ImageFont.load_default()
N=['A','B','C','D','E','F','G','H']
def sheet(k,frames):
    here=out/(a.name+'_'+k+'_range.jpg')
    h=270;w=480;pad=30
    frames=[f for f in frames if path(f).exists()]
    if not frames:return
    rows=math.ceil(len(frames)/3)
    dst=Image.new('RGB',(3*w,rows*(h+pad)),(17,24,30));d=ImageDraw.Draw(dst)
    for i,f in enumerate(frames):
        with Image.open(path(f)) as im: pic=im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        x=i%3*w;y=i//3*(h+pad)
        d.text((x+10,y+6),f'{k}    /    f{f:04d}    /    {(f-1)/24:05.2f} s',font=font(16),fill='#e6d4a3')
        dst.paste(pic,(x,y+pad))
    dst.save(here,quality=94,subsampling=0)
for k in a.parts:
    v=cfg[k]
    times=np.linspace(v['first'],v['last'],15,dtype=int)
    sheet(k,times)
ff=range(870,923)
if all(path(f).exists() for f in ff):
    data=[]
    for f in ff:
        with Image.open(path(f)) as im: arr=np.array(im.convert('L'))
        data.append(dict(frame=f,mean=round(float(arr.mean()),3),p95=int(np.percentile(arr,95)),
              dark_fraction=round(float(np.mean(arr<10)),4),hits=[x['id'] for x in events if x['frame']==f]))
    lo=min(data,key=lambda r:r['mean'])
    core=min((r for r in data if 878<=r['frame']<=915),key=lambda r:r['mean'])
    print('Relight',lo,core)
    (out/(a.name+'_relight.json')).write_text(json.dumps(dict(minimum=lo,target_minimum=core,samples=data),indent=1),encoding='utf8')
    keys=sorted(set([878,880,884,885,887,890,894,898,900,905,910,915,core['frame']]))
    sheet('relight',keys)
