"""Run repeatable grain comparisons from a sealed EXR test without editing any live recipe."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from recipe import load_recipe
src=local(sys.argv[1]);grade=load_recipe(src/'recipe')
g=grade.__globals__;params=g['params']()
print('params',params)
crops=[]
for f,x,y in [(1,1100,212),(190,380,660),(793,760,230)]:
    image=read(framefile(src/'raw',f,'exr'));row=[];clean=None
    for k in [0,.007,.011,params['grain']]:
        g['params']=lambda:{**params,'grain':k}
        result=grade(image,f)
        crop=result[y:y+245,x:x+392]
        if clean is None:clean=crop.astype('float32')
        print(f,k,round(float((crop-clean).std()),3))
        row.append(crop)
    crops.append(np.hstack(row))
png(src/'grainproof.png',np.vstack(crops))
