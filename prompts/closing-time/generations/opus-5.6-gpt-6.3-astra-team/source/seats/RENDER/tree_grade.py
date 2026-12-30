"""Fixed-sample A/B, identical frame and seed, no grain. Viewer-sized thumbnails and native detail."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from recipe import load_recipe
base=local(sys.argv[1])
grade=load_recipe(sys.argv[2]);state=grade.__globals__
params=state['params']();params['grain']=0
state['params']=lambda:params
images=[]
for f in frange(sys.argv[3]):
    rgbs=[]
    for tree in [0,1]:
        p=framefile(base/f'tree{tree}'/'raw',f,'exr')
        im=grade(read_main(p,grade),f)
        rgbs.append(im)
    for img in rgbs:assert img.shape==(1080,1920,3)
    images.append(np.hstack([cv2.resize(img,(480,270),interpolation=cv2.INTER_AREA) for img in rgbs]))
    print(f,'off/on mean luma',*[summary(img)[0]['mean'] for img in rgbs],flush=True)
    x,y=620,500
    if f>=1300:x,y=595,710
    png(base/f'treecrop_{f}.png',np.hstack([img[y:y+316,x:x+545] for img in rgbs]))
png(base/'treeAB.png',np.vstack(images))
