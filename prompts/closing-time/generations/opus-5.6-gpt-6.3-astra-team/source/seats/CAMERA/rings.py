"""Diagnostic crops at native scale, centred on the projected coffee surface."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'common'),str(root/'seats/TABLE')]
from ct import CUP
from cupgeo import LEVEL,rinner
base=root/'master/v2lock'
out=root/'board/preview'
camera=json.loads((base/'camera.json').read_text('utf8'))
events=json.loads((base/'events.json').read_text('utf8'))['events']
rings=sorted(e['frame'] for e in events if e['type']=='ring')
assert len(rings)==10 and rings==sorted({e['frame']for e in events if e['type']=='bank_off'})
def project(f):
    row=camera['frames'][f-1]
    r=Rotation.from_quat(np.roll(row['quat'],-1)).as_matrix()
    a=np.arange(128)*np.pi/64
    xr=np.r_[0,rinner(LEVEL)*np.cos(a)]+.0045*LEVEL
    yr=np.r_[0,rinner(LEVEL)*np.sin(a)]-.003*LEVEL
    v=(np.column_stack((xr,yr,np.full_like(xr,LEVEL)))*.001+CUP-row['pos'])@r
    c=1920.*row['lens']/camera['sensor']
    px=959.5-c*v[:,0]/v[:,2]
    py=539.5+c*v[:,1]/v[:,2]
    return round(px[0]), round(py[0]), round(np.ptp(px)),round(np.ptp(py))
def sheet(title,frames,filename):
    W,H=558,216
    im=Image.new('RGB',(4*(W+6),52+len(frames)*(H+28)),'#101920')
    draw=ImageDraw.Draw(im)
    try:font=ImageFont.truetype('arial.ttf',18)
    except OSError:font=ImageFont.load_default()
    draw.text((8,8),title,fill='#c4e2ee',font=font)
    for i,row in enumerate(frames):
        for j,f in enumerate(row):
            x,y,w,h=project(f)
            src=root/'frames/final'/f'f{f:04d}.png'
            x0,y0=x-W//2,y-H//2
            assert 0<=x0<=1920-W and 0<=y0<=1080-H
            xx,yy=j*(W+6)+3,i*(H+28)+48
            draw.text((xx+3,yy),f'f{f:04d}    {(f-1)/24:.3f} s     {w} x {h} px',font=font,fill='#f2ca93' if j==0 else '#c4e2ee')
            with Image.open(src) as p:
                assert p.size==(1920,1080)
                im.paste(p.crop((x0,y0,x0+W,y0+H)),(xx,yy+23))
        print(row[0],project(row[0]))
    im.save(out/filename,quality=97,subsampling=0)
if __name__=='__main__':
    sheet('The ten rings   /   At the cue, then three, six and nine frames later. Native crops. Pixel sizes give the projected coffee surface before rim occlusion.',
          [[f+k for k in (0,3,6,9)] for f in rings],'final_rings.jpg')
