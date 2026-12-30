"""Inspect the last ten lamp shutoffs and the held cup on existing frames only."""
from pathlib import Path
import sys,csv,json
from PIL import Image,ImageDraw,ImageFont
import numpy as np
base=Path(__file__).resolve().parents[2]
folder=Path(sys.argv[1]).resolve();tag=sys.argv[2]
assert base in folder.parents and tag.isalnum()
out=base/'board/preview'
cues=json.loads((base/'master/v2lock/events.json').read_text(encoding='utf-8-sig'))['events']
g={}
for cue in cues:
    if cue['type']=='bank_off':g.setdefault(cue['frame'],[]).append(cue['bank'])
assert sorted(g)==sorted(c['frame'] for c in cues if c['type']=='ring') and len(g)==10
rows=[(f,' + '.join(g[f]))for f in sorted(g)] + [(1369,'Music ends, tick 1'),(1393,'Tick 2'),(1417,'Tick 3')]
W,H=300,169
im=Image.new('RGB',(W*3+240,56+len(rows)*(H+5)),(16,23,29))
draw=ImageDraw.Draw(im)
def text(x,y,s,c='#ccdfe6',size=15):
    try:font=ImageFont.truetype('arial.ttf',size)
    except OSError:font=ImageFont.load_default()
    draw.text((x,y),s,font=font,fill=c)
text(8,6,'CLOSING TIME    /    The last ten circuits and three ticks',size=20)
for j,t in enumerate(['One frame before','One frame after','Six frames after']):text(241+W*j,33,t)
def picture(f):
    with Image.open(folder/f'f{f:04d}.png') as src:
        return src.convert('RGB')
def measure(p):
    a=np.asarray(p.convert('L'))
    n=len(a)
    return np.array([a.mean(),a[:n*2//5,:].mean(),a[n*3//5:,:].mean()])
r=[]
for i,(f,what) in enumerate(rows):
    top=54+(H+5)*i
    text(9,top+8,f'f{f:04d}   {(f-1)/24:06.3f} s','#94cfc5',18)
    text(9,top+40,what,'#ffcd8c',17)
    levels={}
    for j,t in enumerate((-1,1,6)):
        p=picture(f+t);levels[t]=measure(p)
        im.paste(p.resize((W-2,H),Image.Resampling.LANCZOS),(240+W*j,top))
    for j,title in enumerate(('Whole image','Upper 40%','Lower 40%')):
        b,a=levels[-1][j],levels[1][j]
        text(9,top+75+j*24,f'{title}   {b:.1f} to {a:.1f}')
    for t in (-1,0,1,2,6):
        lv=levels[t] if t in levels else measure(picture(f+t))
        r.append([f,what,t,f+t,*map(lambda x:round(float(x),3),lv)])
    print(f,what,' '.join(f'{v:+.1f}' for v in levels[1]-levels[-1]))
im.save(out/(tag+'_shutdown.jpg'),quality=94,subsampling=0)
with (out/(tag+'_shutdown.csv')).open('w',newline='') as fp:
    w=csv.writer(fp);w.writerow(['frame','cue','offset','sample','mean','upper_40','lower_40']);w.writerows(r)
