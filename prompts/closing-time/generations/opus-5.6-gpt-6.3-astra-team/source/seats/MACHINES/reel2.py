"""Contact sheet of arbitrary consecutive real frames in the local motion-review ledger.
All input pixel coordinates are on a nominal 576 x 324 viewport.
"""
from pathlib import Path
import sys,json,math
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent
root=here.parents[1]
folder=here/'tests'/sys.argv[1]
assert (here/'tests') in folder.resolve().parents
source=json.loads((folder/'sources.json').read_text())
start,n,cols,width=map(int,sys.argv[2:6])
x0,y0,x1,y1=map(int,sys.argv[6:10]) if len(sys.argv)>6 else (0,0,576,324)
height=round(width*(y1-y0)/(x1-x0))
page=Image.new('RGB',((width+2)*cols,(height+16)*math.ceil(n/cols)),(10,14,16))
draw=ImageDraw.Draw(page)
for i in range(n):
    f=start+i
    filename,stamp=source[str(f)]
    path=root/filename
    assert path.stat().st_mtime_ns==stamp and root in path.resolve().parents
    with Image.open(path) as im:
        box=tuple(round(x*im.width/576) for x in [x0,y0,x1,y1])
        region=im.crop(box).resize((width,height),Image.Resampling.LANCZOS).convert('RGB')
    xy=(i%cols*(width+2),i//cols*(height+16))
    page.paste(region,xy)
    draw.text((xy[0]+1,xy[1]+height+1),str(f),fill=(255,183,117) if f in [97,277,421,577,745,868,1105] else (187,209,224))
page.save(folder/('reel_%04d'%start+'.png'),compress_level=1)
