from pathlib import Path
import csv,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[2]
out=root/'board/preview'
r=json.loads((out/'final_joins/pairs.json').read_text())['rows']
clearance={int(p[0]):(float(p[1]),p[2])for p in list(csv.reader((root/'master/v2e/audit/master_distances.csv').open()))[1:]}
w,h=328,185
for first,last in [(1010,1029),(1030,1049),(1050,1069),(1070,1090),(1102,1107)]:
    count=last-first+1
    cols=3 if count in (21,6) else 4
    rows=(count+cols-1)//cols
    canvas=Image.new('RGB',(cols*w,rows*(h+20)+34),'#121921')
    draw=ImageDraw.Draw(canvas);font=ImageFont.truetype('arial.ttf',14)
    draw.text((8,5),f'CLOSING TIME     /     Production camera     /     f{first}–{last}      ·      mean change after optical flow      ·      distance to nearest surface, capped at 51 cm',font=font,fill='#b1cbd6')
    valid=True
    for i,f in enumerate(range(first,last+1)):
        src=root/f'frames/final/f{f:04d}.png'
        if not src.is_file() or str(f) not in r:valid=False;break
        x=i%cols*w;y=34+i//cols*(h+20)
        z,name=clearance[f]
        name=name.replace('TABLE_','').replace('DECAY_','')
        draw.text((x+4,y),f'f{f}     mean {r[str(f)]["mean"]:.2f}     {100*z:.1f} cm   {name}',font=font,fill='#e5bf84')
        with Image.open(src) as im:
            assert im.size==(1920,1080)
            canvas.paste(im.resize((w-2,h-1),Image.Resampling.LANCZOS),(x,y+19))
    if valid:
        canvas.save(out/f'chairs_{first}.jpg',quality=94,subsampling=0)
        print(first,last,'nearest',min((v[0],k,v[1])for k,v in clearance.items() if first<=k<=last),
            'largest mean',max((r[str(k)]['mean'],k)for k in range(first,last+1)))
