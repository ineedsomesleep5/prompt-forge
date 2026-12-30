"""Match the moving blue reflection, suppress isolated high samples and preserve local exposure.
Works only on frames 97 to 110, while the out-of-focus moon image is still visible.
Motion and energy estimated from the patch itself. Write scene-linear RGB with unchanged alpha.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
src=ROOT/'frames/raw'
out=local(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
patch={};Y=np.float32([.0722,.7152,.2126]);y0=897
def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def blur(q,s):
    return cv2.GaussianBlur(q,(0,0),s)
def save(f):
    im=cv2.imread(str(framefile(src,f,'exr')),-1)
    org,base=patch[f]
    h,w=base.shape
    t=f-97
    # The left rim moves faster as the camera pulls away.
    x0=143+5*t+.29*t*t
    x1=x0+234-1.15*t
    x,y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    win=smooth((x-x0+26)/30)*smooth((x1+48-x)/35)*smooth((y-28)/22)*smooth((142-y)/25)
    inner=(x>=x0+50)&(x<x1-40)&(y>=67)&(y<99)
    ref=base[33:135,int(x0):int(x1+15)]
    vals=[];shifts=[]
    for k in range(max(97,f-4),f+5):
        if k==f:continue
        q,l=patch[k]
        offset=cv2.minMaxLoc(cv2.matchTemplate(l,ref,cv2.TM_CCOEFF_NORMED))[3]
        dx=offset[0]-int(x0);dy=offset[1]-33
        if abs(dx)>80 or abs(dy)>25:continue
        a=cv2.warpAffine(q,np.float32([[1,0,-dx],[0,1,-dy]]),(w,h),borderMode=cv2.BORDER_REPLICATE)
        factor=np.median((org[inner]@Y)/(a[inner]@Y+1e-6))
        vals.append(a*np.clip(factor,.55,2.0));shifts.append((dx,dy))
    assert len(vals)>=3
    med=np.median(vals,axis=0)
    # Only reduce localized excess. Keep the base colour and outline of the reflection.
    now=blur(org@Y,3);stable=blur(med@Y,3)
    d=np.log(now+1e-4)-np.log(stable+1e-4)
    d-=blur(d,42)
    intensity=smooth((now/max(1e-5,np.percentile(now[inner],90))-.77)/.32)
    blue=smooth((org[...,0]/(org[...,2]+1e-5)-1.06)/.3)
    gate=blur(smooth((d-.055)/.17)*win*intensity*blue,3)
    correction=np.minimum(.75,1.09*d.clip(min=0))*gate
    scalar=np.exp(-correction)
    im[y0:,:w,:3]=org*scalar[...,None]
    print(f,'mask',(gate>.1).sum(),'min',round(float(scalar.min()),3),'shifts',shifts)
    p=framefile(out,f,'exr')
    assert cv2.imwrite(str(p),im,[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF,cv2.IMWRITE_EXR_COMPRESSION,cv2.IMWRITE_EXR_COMPRESSION_PIZ])
for n in range(97,115):
    im=cv2.imread(str(framefile(src,n,'exr')),-1)[y0:,:606,:3].copy()
    patch[n]=im,blur(im@Y,4)
for n in range(97,111):save(n)
