"""One contact sheet for matched overlap checks. Each row compares the same camera frame.
Last column is the most persistent displacement among the six matched frame pairs per cut.
"""
from pathlib import Path
import argparse,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import uniform_filter
root=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser()
p.add_argument('build');p.add_argument('--pairs',default='AB,BC,CD,DE,EF,FG,GH');p.add_argument('--name',default='v2')
a=p.parse_args();assert a.build.isalnum() and a.name.isalnum()
base=root/'master'/a.build
take=json.loads((base/'take.json').read_text())
cache=base/'audit'/take['overlap_folder']
out=root/'board/preview'
def read(k,f):
    path=cache/(k+'_'+take['sections'][k]['sha256'][:12])/f'f{f:04d}.png'
    with Image.open(path) as im:
        assert im.size==(480,270)
        return np.asarray(im.convert('RGB')).astype('float32')
def font(size):
    try:return ImageFont.truetype('arial.ttf',size)
    except OSError:return ImageFont.load_default()
def label(x,y,text,size=16,c='#dbe5e9'):
    d.text((x,y),text,font=font(size),fill=c)
def place(arr,x,y,w,h):
    im=Image.fromarray(np.uint8(np.clip(arr,0,255)))
    sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
pairs=a.pairs.split(',')
sheet=Image.new('RGB',(1420,63+len(pairs)*246),(15,21,27));d=ImageDraw.Draw(sheet)
label(14,10,'CLOSING TIME     /     Camera overlap review',22)
label(14,40,'Same frame from each scene at 480 x 270, 8 samples. Last column shows the worst region across six frames. No grain, grade or motion blur.',14,'#b0c1ce')
report={}
for i,pair in enumerate(pairs):
    l,r=pair
    f=take['sections'][r]['first'];assert f==1+take['sections'][l]['last']
    x=12;y=68+246*i
    frames=np.arange(f-3,f+3)
    aa=np.stack([read(l,q)for q in frames])
    bb=np.stack([read(r,q)for q in frames])
    delta=np.abs(aa-bb)
    diff=delta.mean(axis=-1)
    loc=uniform_filter(diff,size=(1,7,7))
    sustained=np.median(loc,axis=0)
    my,mx=map(int,np.unravel_index(sustained.argmax(),sustained.shape))
    # Surface noise changes with the light sampling tree. A local comparison
    # from each side lets the reviewer separate geometry from sample variation.
    ux=min(480-64,max(0,mx-32));uy=min(270-64,max(0,my-32))
    box=np.s_[uy:uy+64,ux:ux+64,:]
    val=dict(frame=f,images=list(map(int,frames)),mean=float(diff.mean()),p999=float(np.percentile(diff,99.9)),
             peak_7px=float(loc.max()),median_peak=float(sustained.max()),xy=[mx,my])
    report[pair]=val
    label(x,y,f'{l}   f{f:04d}');label(386,y,f'{r}   f{f:04d}')
    label(760,y,f'6x absolute error     mean {val["mean"]:.2f}     P99.9 {val["p999"]:.1f}')
    label(1132,y,f'{l} and {r} at  {mx}, {my}')
    for j,pixels in enumerate([aa[3],bb[3],6*delta[3]]):place(pixels,x+j*374,y+23,368,207)
    for j,pixels in enumerate([aa[3],bb[3]]):place(pixels[box],1134+136*j,y+23,132,132)
    label(1135,y+165,'Median 7 x 7 patch error',14)
    label(1135,y+186,f'{val["median_peak"]:.1f} levels over six frames',14,'#ffce91')
    print(pair,round(val['mean'],2),round(val['p999'],1),round(val['median_peak'],1),val['xy'])
sheet.save(out/(a.name+'_overlap.png'))
(out/(a.name+'_overlap.json')).write_text(json.dumps(report,indent=1)+'\n')
