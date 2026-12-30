"""Check angular extrema in the first visible excursion from red cone position in rendered pixels.
The posture of the chassis is fixed in world space. Only the animated shell tilts."""
import numpy as np
import csv,math
import motion_audit as m
m.SOURCE=m.HERE/'tests/rock17'
m.framing.cam=m.framing.ct.load('camera.json')['frames']
nose=(27+.81*math.cos(math.radians(-204)),4.5+.81*math.sin(math.radians(-204)),1.034)
m.strip('rock17',503,(27,4.5,1.034),480,346,24,4,.56)
m.strip('fall17',521,nose,256,274,24,6,.78)
rows={}
for f in range(503,545):
    x,y,z=m.framing.project(f,nose);x*=1920;y*=1080
    res=1920*m.framing.cam[f-1]['lens']/36/z
    left=round(x-.2*res);top=round(y-.54*res)
    image=np.asarray(m.frame(f).crop((left,top,round(x+.21*res),round(y+.54*res))),dtype=np.int16)
    red=image[:,:,0]-image[:,:,1:].max(axis=2)
    ys=np.nonzero(red>63)[0]
    if len(ys)<90:print('No clear nose at',f);continue
    pos=top+np.mean(np.quantile(ys,[.05,.95]))
    rows[f]=(round(pos-y,2),round((y-pos)*1000/res,2),len(ys))
with (m.OUT/'rock17.csv').open('w',newline='') as file:
    writer=csv.writer(file)
    writer.writerow(('frame','downward image offset in pixels','height estimate in mm incl rest offset','red samples'))
    for f,r in rows.items():writer.writerow([f,*r])
print('Apparent extremes from the colour mask',max(rows,key=lambda f:rows[f][1]),min(rows,key=lambda f:rows[f][1]))
print('Millimetres relative to rest estimate',[(f,r[1]) for f,r in rows.items()])
