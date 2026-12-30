"""Track store neck silhouette across the native C section frames, no changes to proofs."""
import json,sys
from PIL import Image,ImageDraw
from pathlib import Path
import framing
here=Path(__file__).resolve().parent
root=here.parents[1]
framing.cam=json.loads((root/'master/v2b/camera.json').read_text())['frames']
tag=sys.argv[1]
frames=list(range(277,304))+[313,345,385,419,422,457,490,521,560]
sheet=Image.new('RGB',(108*9,158*4),(4,8,12))
draw=ImageDraw.Draw(sheet)
for i,f in enumerate(frames):
    p=root/'frames/final'/('f%04d.png'%f)
    if not p.exists():continue
    a,b,z=framing.project(f,(23.354,-7.007,1.88))
    x,y=round(a*1920),round(b*1080)
    if z<=0 or x<0 or x>1920 or y<0 or y>1080:continue
    with Image.open(p) as im:
        r=im.convert('RGB').crop((x-53,y-48,x+53,y+93))
    if 'gain' in tag:r=r.point(lambda v:min(255,v*4))
    pt=(i%9*108,i//9*158)
    sheet.paste(r,pt)
    draw.text((pt[0],pt[1]+141),str(f),fill=(208,226,245))
    if f in [277,303,313,345]:print(f,x,y)
sheet.save(here/'tests'/('mann_'+tag+'.png'))
