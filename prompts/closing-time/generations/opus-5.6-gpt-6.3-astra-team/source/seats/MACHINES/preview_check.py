"""Inventory the assembled review, without substituting any source.
Read the native corrected H separately. Do not touch the assembly.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import cv2,numpy as np,json
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
home=Path(__file__).resolve().parent
root=home.parents[1]
target=home/'tests/review_v2master'
src=root/'seats/CAMERA/out/v2lockframes'
out=Image.new('RGB',(6*210,7*130),(4,8,12))
d=ImageDraw.Draw(out)
cuts=(97,277,421,577,745,868,1105)
pairs={j-3+i:(n,i,j)for n,j in enumerate(cuts)for i in range(6)}
last=None;ident=[];empty=[];means=[];maxdim=0;deltas=[];stamps=[]
for f in range(1,1441):
    p=src/('f%04d.png'%f)
    frame=cv2.imread(str(p))
    assert frame.shape==(270,480,3), (f,frame.shape)
    stamps.append(p.stat().st_mtime_ns)
    if f in pairs:
        n,i,j=pairs[f];x,y=210*i,130*n
        out.paste(Image.fromarray(cv2.cvtColor(cv2.resize(frame,(208,117),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)),(x,y))
        d.text((x+1,y+117),str(f),fill=(255,187,95) if f==j else (196,210,226))
    grey=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    means.append(float(grey.mean()))
    if grey.max()<4:empty.append(f)
    if last is not None:
        change=cv2.absdiff(grey,last)
        if change.max()==0:ident.append(f)
        deltas.append(float(change.mean()))
    last=grey
out.save(target/'preview_cuts.png')
report=dict(stamps=stamps,input_count=len(means),black=empty,identical=ident,neighbours=len(deltas),
            peak_change_frame=int(np.argmax(deltas))+2,
            luma_range=[min(means),max(means)],cuts={k:round(deltas[k-2],3)for k in cuts})
(target/'preview.json').write_text(json.dumps(report))
del report['stamps']
print(report)
