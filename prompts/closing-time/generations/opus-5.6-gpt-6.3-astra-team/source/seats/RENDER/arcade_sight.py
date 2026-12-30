"""Conservative padded shop bounds. Positive distance means beyond the left edge."""
import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
from scipy.spatial.transform import Rotation
p=json.loads(local('master/v2f/camera.json').read_text())
points=np.array(list(itertools.product([21.9,29.1],[5.8,13.1],[-.2,3.3])))
mask=[];rows={}
for frame in p['frames'][420:480]:
    xyz=(points-frame['pos'])@Rotation.from_quat(np.roll(frame['quat'],-1)).as_matrix()
    x=xyz[:,0]+(-xyz[:,2])*p['sensor']/(2*frame['lens'])
    px=x*WIDTH*frame['lens']/p['sensor']/np.maximum(.01,-xyz[:,2])
    rows[frame['f']]=float(px.max())
    if np.all(x<0):mask.append(frame['f'])
print('Strict whole shop outside',spans(mask),'max x at 440-446', [round(rows[f]) for f in range(440,447)])
jsonfile(local('board/render_tests/joins/arcade_bounds.json'),{'bounds':points.tolist(),'x':rows,'outside':mask})
