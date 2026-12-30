"""Apply a frozen show look and grade grain of 0.010 to all test EXRs.
Also store an ungrained variant for temporal comparisons. No dependency on live grade files.
"""
from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from recipe import load_recipe
p=argparse.ArgumentParser()
p.add_argument('--follow',action='store_true')
p.add_argument('--base',default='bench/prodtest')
p.add_argument('--recipe',default='bench/fixed/grade2324')
p.add_argument('--caps',default='48,96,144,192')
p.add_argument('--frames',default='190-192,480-482,960-962,1300-1302')
a=p.parse_args()
base=local(a.base);grade=load_recipe(local(a.recipe))
state=grade.__globals__;params=state['params']()
frames=frange(a.frames)
start=time.time()
while True:
    waiting=[]
    for n in (int(q) for q in a.caps.split(",")):
        folder=base/('s'+str(n))
        for f in frames:
            src=framefile(folder/'raw',f,'exr');dest=framefile(folder/'grade',f)
            if not src.exists():waiting.append((n,f));continue
            air=framefile(base/'volume'/'air',f,'exr')
            if (97<=f<=290 or 690<=f<=895 or 1140<=f<=1440) and not air.exists():waiting.append((n,f));continue
            if dest.exists() and framefile(folder/'clean',f).exists() and dest.stat().st_mtime_ns>max(src.stat().st_mtime_ns,air.stat().st_mtime_ns if air.exists() else 0):continue
            arr=read_main(src,grade)
            if air.exists():
                assert read(air).shape==arr.shape
                arr=state['add_air'](arr,str(air),f)
            for grain_k,name in [(0,'clean'),(.010,'grade')]:
                state['params']=lambda:{**params,'grain':grain_k}
                im=grade(arr,f)
                png(framefile(folder/name,f),im)
            if f in [190,480,960,1300]:png(framefile(folder/'thumb',f),cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA))
            print(n,f,utc(),flush=True)
    if not a.follow or not waiting or time.time()-start>7200:break
    time.sleep(6)
print('WAITING',waiting)
