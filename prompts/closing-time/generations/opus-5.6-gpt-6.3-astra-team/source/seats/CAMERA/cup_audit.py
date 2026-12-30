"""Read-only verification of the visible surface of the cup, projected from the camera."""
import cv2, csv, argparse
cv2.setNumThreads(1)
import numpy as np,json
from scipy.spatial.transform import Rotation
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'common'))
from ct import CUP
cam=json.load((root/'master/v2lock/camera.json').open())
def wall(f,z,a):
 row=cam['frames'][f-1];r=.028+.0112*z/.087
 pt=np.stack(np.broadcast_arrays(r*np.cos(a),r*np.sin(a),z),-1)+CUP
 v=(pt-row['pos'])@Rotation.from_quat(np.roll(row['quat'],-1)).as_matrix()
 return np.stack((239.5-480.*row['lens']/36.*v[...,0]/v[...,2],134.5+480.*row['lens']/36.*v[...,1]/v[...,2]),-1)
p=argparse.ArgumentParser()
p.add_argument('source',type=Path);p.add_argument('name')
p.add_argument('--original',action='store_true',help='compare to positive-energy curves in the original H file')
p.add_argument('--partial',action='store_true')
a=p.parse_args();assert a.name.isalnum() and root in a.source.resolve().parents
out=root/'board/preview'
active=json.loads((root/'seats/CAMERA/out/light_counts.json').read_text()) if a.original else []
grid=np.meshgrid(np.linspace(.046,.073,45),np.linspace(-.45,.33,51))
data=[]
for f in range(1345,1441):
 path=a.source/f'f{f:04d}.png'
 if not path.is_file() and a.partial:continue
 im=cv2.imread(str(path));assert im is not None
 h,w=im.shape[:2]
 xy=wall(f,*grid)
 assert np.all((xy>0)&(xy<[478,268]))
 pixels=cv2.remap(im,((xy+.5)*w/480-.5).astype('float32'),None,cv2.INTER_LINEAR)
 events=[v for v in active if v['f']<=f]
 v=events[-1] if events else {}
 g=round(float(pixels[:,:,1].mean()),3)
 prev=data[-1] if data and data[-1]['f']==f-1 else None
 data.append(dict(f=f,green=g,blue=round(float(pixels[:,:,0].mean()),3),red=round(float(pixels[:,:,2].mean()),3),
  offset=round(g-prev['green'],3) if prev else '',positive_energies=v.get('n',''),extinguished=' '.join(v.get('gone',[])) if v.get('f')==f else ''))
assert len(data)
with (out/(a.name+'_cup.csv')).open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
for r in data:
 if r['f'] in [1345,1357,1361,1369,1385,1393,1401,1409,1417,1438,1439,1440]:
  print(r['f'],r['green'],r['offset'],r['positive_energies'])
if a.original:
 stable=[r for r in data if r['f']>=1370 and not r['extinguished'] and r['offset']!='']
 steps=[r for r in data if r['f']>=1370 and r['extinguished'] and r['offset']!='']
 print('Peak abs at stable lamp counts',max(abs(r['offset'])for r in stable),'peak at reductions',max(abs(r['offset'])for r in steps))
