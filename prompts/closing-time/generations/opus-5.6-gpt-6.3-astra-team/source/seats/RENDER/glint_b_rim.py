"""Feather the two remaining denoiser rings in the approved B moon patch.
An annulus around each high outlier calibrates the robust estimate to the local strike level.
The original outside this very small band is bit-identical. Write linear EXR before grading.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
src=ROOT/'frames/raw';out=ROOT/'bench/glint_B_rim';out.mkdir(exist_ok=True)
Y=np.float32([.0722,.7152,.2126])
def raw(f):return cv2.imread(str(framefile(src,f,'exr')),-1)
def shift_to_f(a,dx,dy):
    return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(a.shape[1],a.shape[0]),borderMode=cv2.BORDER_REPLICATE)
def soften(f,pts,xy):
    a=raw(f);region=np.s_[908:1069,140:544,:3]
    ref=a[region]
    x,y=np.meshgrid(np.arange(140,544,dtype=np.float32),np.arange(908,1069,dtype=np.float32))
    d=np.sqrt(((x-xy[0])/.97)**2+(y-xy[1])**2)
    band=(d>=40)&(d<85)&(x<xy[0])&((ref@Y)>.018)
    values=[]
    for k,dx,dy in pts:
        st=shift_to_f(raw(k)[region],dx,dy)
        scale=np.median(ref[band]/np.maximum(1.e-5,st[band]),axis=0)
        values.append(st*scale)
        print(f,k,scale)
    base=np.mean(values,axis=0)
    fall=np.clip((d-24)/37,0,1);mask=1-fall*fall*(3.-2.*fall)
    cleaned=np.minimum(ref,base*1.02)
    a[region]=ref+(cleaned-ref)*mask[...,None]
    assert cv2.imwrite(str(framefile(out,f,'exr')),a,[cv2.IMWRITE_EXR_TYPE,cv2.IMWRITE_EXR_TYPE_HALF,cv2.IMWRITE_EXR_COMPRESSION,cv2.IMWRITE_EXR_COMPRESSION_PIZ])
soften(98,[(97,6,0),(99,-6,0)],(369,988))
soften(101,[(99,14,0),(102,-8,0)],(391,999))
