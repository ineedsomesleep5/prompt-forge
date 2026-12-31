"""Point drawing (no render) of the hanging chandelier through O1's camera: python plan.py out.png f135 f150 ..."""
import numpy as np, json, sys
from PIL import Image, ImageDraw
sys.path[:0]=['../../common']
z=np.load('stage/pieces.npz'); KJ=json.load(open('stage/kinds.json')); nm={k['id']:k for k in KJ}; c=np.load('../o1/camera.npz')
metal=np.array([nm[i]['material'] in ('brass','steel','iron') for i in z['kind']]); rad=np.array([max(nm[i]['half']) for i in z['kind']])*z['scale']; isp=np.array([nm[i]['name']=='plume' for i in z['kind']]); lampk=np.array([nm[i]['name']=='bulb' for i in z['kind']])
import types; bpy=None
W,H=640,360; ims=[]
for a in sys.argv[2:]:
    f=float(a[1:]); i=int(np.argmin(abs(c['frame']-f))); R=c['rot'][i]; 
    import importlib
    try:
        import freefall_common as fc; off=float(fc.fall_z(f))
    except Exception: off=float(json.load(open('stage/fall.json'))[str(int(f))])
    cam=c['pos'][i]+[0,0,-off]; q=(z['pos']-cam)@R; d=-q[:,2]; F=c['lens'][i]/36*W; im=Image.new('RGB',(W,H),(14,10,12)); D=ImageDraw.Draw(im)
    for j in np.argsort(-d):
        if d[j]<.05 or isp[j]: continue
        x=W/2+q[j,0]/d[j]*F; y=H/2-q[j,1]/d[j]*F; r=max(.6,min(60,rad[j]*F/d[j])) 
        if metal[j]: r=min(r,2.0)
        col=(255,235,140) if lampk[j] else (190,140,50) if metal[j] else (225,232,240) if z['strand_what'][z['strand'][j]]!='crown' else (120,210,255)
        if -50<x<W+50 and -50<y<H+50: D.ellipse((x-r,y-r,x+r,y+r),fill=None if r>4 else col,outline=col)
    im.info; D.text((6,4),a,fill=(255,255,255)); ims.append(im)
n=len(ims); w=min(3,n); S=Image.new('RGB',(W*w,H*((n+w-1)//w)))
for k,im in enumerate(ims): S.paste(im,(W*(k%w),H*(k//w)))
S.save(sys.argv[1])
