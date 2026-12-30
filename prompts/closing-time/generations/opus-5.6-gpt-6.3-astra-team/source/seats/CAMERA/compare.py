"""Read-only protection check against the director's pre-reblock lighting reference.
Compare distributions rather than registered pixels. New blocking and furniture are intentional.
"""
import sys,json,os,math
import numpy as np
from PIL import Image, ImageDraw
from pathlib import Path
root=Path(__file__).resolve().parents[2]
ref=root/'board/ref_2324/key1'
src=Path(sys.argv[1]).resolve()
assert root in src.parents
label=sys.argv[2]
assert label.isalnum()
out=root/'board/preview'
rows=[];w,h=512,288
for f in (313,385,457):
    name=f'f{f:04d}.png'
    if (src/name).is_file():rows.append(f)
if not rows:sys.exit('No reference-frame matches yet')
sheet=Image.new('RGB',(2*w,(h+24)*len(rows)),(13,21,24))
d=ImageDraw.Draw(sheet)
obj={}
for j,f in enumerate(rows):
    entry={}
    for i,(source,title) in enumerate(((ref,'23:24 REFERENCE'),(src,label+'   UPDATED BLOCKING'))):
        file=source/f'f{f:04d}.png'
        with Image.open(file) as im:
            pic=im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        x=i*w;y=j*(h+24)
        sheet.paste(pic,(x,y+24));d.text((x+7,y+4),f'{title}    f{f:04d}',fill=(240,223,182))
        rgb=np.array(pic,dtype=float)
        lum=rgb @ np.array([.2126,.7152,.0722])
        mx=rgb.max(2);mn=rgb.min(2)
        pink=(rgb[:,:,0]>210)&(rgb[:,:,1]<55)&(rgb[:,:,2]>210)
        parts={}
        for n,a,b in [('ceiling',0,.26),('interior',.26,.69),('reflections',.69,1)]:
            r=slice(int(h*a),int(h*b));l=lum[r]
            parts[n]=dict(luma=round(float(l.mean()),2),contrast=round(float(l.std()),2),highlights=round(float(np.percentile(l,97)),2),chroma=round(float((mx[r]-mn[r]).mean()),2))
        entry[title]={'zones':parts,'saturated_magenta_pixels':int(pink.sum())}
        print(f,title,'luma',*[p['luma'] for p in parts.values()],'pink',int(pink.sum()))
    obj[str(f)]=entry
sheet.save(out/(label+'_reference.jpg'),quality=94,subsampling=0)
(out/(label+'_reference.json')).write_text(json.dumps(obj,indent=2),encoding='utf8')
