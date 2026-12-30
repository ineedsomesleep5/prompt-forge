"""Measure scene-linear luminance and deciles of tile exposure error relative to the named reference."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
base=local(sys.argv[1]);frames=frange(sys.argv[2]);names=sys.argv[3:]
def lum(n,f):
    a=read(framefile(base/n,f,'exr'));return cv2.transform(a,np.float32([[.2126,.7152,.0722]]))
def tiles(y):
    return cv2.resize(y,(80,45),interpolation=cv2.INTER_AREA)
rows={}
for f in frames:
    try:ref=lum(names[0],f)
    except ValueError:continue
    med=tiles(ref);keep=med>.002
    for tag in names:
        try:im=lum(tag,f)
        except ValueError:continue
        ratio=im.mean()/ref.mean();ev=np.log2(np.maximum(tiles(im)[keep],1e-6)/med[keep])
        r={'mean_ratio':round(float(ratio),4),'percentiles_EV':np.percentile(ev,[10,50,90]).round(3).tolist(),'tile_count':int(keep.sum())}
        print(f,tag,r);rows.setdefault(f,{})[tag]=r
jsonfile(base/'levels.json',rows)
