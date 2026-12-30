"""Projection check for the hidden interval of SHOPS_ARCADE_dressing.
A reflected bounding box only tests possible visibility. It does not establish
that the piece is reflected in a particular pane or survives other occlusions.
"""
import itertools,json,csv,numpy as np
from pathlib import Path
import framing
here=Path(__file__).resolve().parent
root=here.parents[1]
framing.cam=json.loads((root/'master/v2lock/camera.json').read_text())['frames']
item=next(o for o in json.loads((here/'tests/v2b_D.json').read_text())['objects'] if o['name']=='SHOPS_ARCADE_dressing')
lo=np.floor(100*np.array(item['lo']))/100
hi=np.ceil(100*np.array(item['hi']))/100
lo[2]=-hi[2]
with (here/'tests/arcade_visibility.csv').open('w',newline='') as h:
    w=csv.writer(h);w.writerow(['frame','direct_plus_floor_rightmost_px','opposite_glass_leftmost_px','min_depth','clearance_px'])
    for f in range(421,491):
        vals=[]
        for refl in [False,True]:
            p=np.array([framing.project(f,(x,-12.4-y if refl else y,z)) for x,y,z in itertools.product(*zip(lo,hi))])
            vals.append(p)
        d=min(row[:,2].min() for row in vals)
        a,b=vals[0][:,0].max()*1920,vals[1][:,0].min()*1920
        clear=min(-a,b-1920) if d>0 else None
        row=(f,round(float(a),2),round(float(b),2),round(float(d),3),round(float(clear),2) if clear is not None else None)
        w.writerow(row)
        if clear is not None and clear>0:print(row)
