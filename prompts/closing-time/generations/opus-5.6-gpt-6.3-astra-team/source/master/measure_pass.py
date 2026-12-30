"""Centre pixel movement using intersections with the assembled geometry.
Freeze set geometry at a representative frame and evaluate the film camera ray for each
sample. The reported displacement is that stationary 3D point's position one frame later.
Uses world surfaces, not hand-entered distances, and ignores invisible volume boxes.
"""
from pathlib import Path
import sys,os,json,math
import bpy
import numpy as np
from mathutils import Vector, Quaternion
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'common'))
import ct
s=bpy.context.scene; r=ct.load('camera.json')
assert s.get('ct_camera')==r['version']
rows=r['frames']
T=[Vector(v['pos']) for v in rows];Q=[Quaternion(v['quat']) for v in rows]
def group(sec):
    s.frame_set(ct.f(sec));dg=bpy.context.evaluated_depsgraph_get()
    out=[];valid=[]
    for i in range(ct.f(sec-.88)-1,ct.f(sec+.88)-1):
        D=Q[i]@Vector((0,0,-1));P=T[i]
        for _ in range(16):
            hit,p,n,f,o,m=s.ray_cast(dg,P,D,distance=100)
            if not hit or (o.visible_camera and not o.hide_render and not o.name.startswith('LIGHT_haze')):break
            P=p+D*.003
        if hit:
            v=Q[i+1].inverted()@(p-T[i+1])
            px=math.hypot(v.x,v.y)*rows[i+1]['lens']*ct.RES[0]/36/(-v.z)
            out.append(dict(f=i+1,pixels=round(px,5),surface=o.name,depth=round(float((p-T[i]).length),4)))
            valid.append(px<6)
        else:out.append(dict(f=i+1,pixels=None));valid.append(False)
    pair=np.flatnonzero(np.diff(np.r_[False,valid,False].astype(int)))
    a,b=max(zip(pair[::2],pair[1::2]),key=lambda t:t[1]-t[0],default=(0,0))
    return dict(f0=int(out[0]['f']+a),f1=int(out[0]['f']+b),seconds=(b-a)/ct.FPS,measurements=out)
result=dict(master=s['ct_build'],camera=r['version'],method='1920x1080 centre ray into set at each store hold, projected at next actual film camera. Stationary geometry. Frame intervals include both endpoints.')
for k,t in [('record',12.9),('tv',15.9),('fashion',18.9),('arcade',21.9)]:
    z=group(t);result[k]=z;print('FLOW',k,z['f0'],z['f1'],round(z['seconds'],3),flush=True)
(root/'board/preview/store_ray_motion.json').write_text(json.dumps(result,indent=1),encoding='utf8')
