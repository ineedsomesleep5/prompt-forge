"""Review strips only, no labels in the film itself."""
from a3io import *
from PIL import Image, ImageDraw
import argparse
def grid(src,ids,out,cols=4,width=320):
    idx=index(src)
    ids=[i for i in ids if i in idx]
    if not ids:return
    height=round(width*9/16)
    sheet=Image.new('RGB',(width*cols,((len(ids)+cols-1)//cols)*(height+18)),(18,17,15))
    for j,i in enumerate(ids):
        x=j%cols*width
        y=j//cols*(height+18)
        im=Image.open(idx[i]).convert('RGB').resize((width,height),Image.Resampling.LANCZOS)
        sheet.paste(im,(x,y))
        ImageDraw.Draw(sheet).text((x+3,y+height+1),f'{i:04d}    {(i-1)/24:06.3f}',fill=(245,240,230),font_size=13)
    sheet.save(out,quality=95)
    print(out,len(ids))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=local)
    p.add_argument('frames')
    p.add_argument('output',type=local)
    p.add_argument('--cols',default=4,type=int)
    p.add_argument('--width',default=320,type=int)
    a=p.parse_args()
    grid(a.source,frames(a.frames),a.output,a.cols,a.width)
