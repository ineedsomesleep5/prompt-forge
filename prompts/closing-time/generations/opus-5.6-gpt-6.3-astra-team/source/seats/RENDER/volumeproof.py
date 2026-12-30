"""Frozen grade, no grain, native crops to attribute noise to haze/sampling/scene."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from recipe import load_recipe
src=ROOT/'bench'/'masterbench';grade=load_recipe(src/'recipe')
g=grade.__globals__;params=g['params']()
g['params']=lambda:{**params,'grain':0}
x1,y1=400,600;rows=[]
for f,x,y in [(190,x1,y1),(191,x1,y1),(793,640,240)]:
    row=[]
    for name in ('raw','hq','nofog'):
        p=framefile(src/name,f,'exr')
        if not p.exists():continue
        im=grade(read(p),f)
        png(framefile(src/(name+'_clean'),f),im)
        crop=im[y:y+320,x:x+500];row.append(crop)
        local_crop=crop[65:175,70:170]
        err=cv2.absdiff(local_crop,cv2.GaussianBlur(local_crop,(15,15),3))
        print(f,name,'local detail',round(float(err.mean()),2))
    if len(row)==3:rows.append(np.hstack(row))
if rows:png(src/'hazeproof.png',np.vstack(rows))
