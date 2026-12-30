"""Optional refinement of ARMY's shaft list against the baked camera.
For a new camera run from project root with venv/Scripts/python.exe sound/passes.py.
The output can be selected with build.py --passes work/SOUND/lens.json.
"""
import sys,os
sys.dont_write_bytecode=True
os.environ["OPENBLAS_NUM_THREADS"]="1"
from pathlib import Path
import json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"core"))
import cam,path,ground

def shift(w,k,ax,ay,amp):
    # The two Euler rotations in army.tree, in world space.
    w=w*k
    slip=.3*np.sin(2.3*w+2.1)
    return amp*ax*(np.sin(w)+slip),amp*ay*(np.sin(.73*w+1.3)-slip)
def turn(p,angles):
    x,y,z=p
    a,b=angles
    y,z=np.cos(a)*y-np.sin(a)*z,np.sin(a)*y+np.cos(a)*z
    x,z=np.cos(b)*x+np.sin(b)*z,-np.sin(b)*x+np.cos(b)*z
    return np.column_stack((x,y,z))
def layout():
    meta=json.loads((ROOT/"core/army_meta.json").read_text(encoding="utf8"))
    with np.load(ROOT/"core/army_layout.npz") as lib:
        s=lib["spears"].astype(float)
        m=lib["men"].astype(float)
    extra=.012+.03*np.random.default_rng(5).random(len(s))**2
    ids=np.where((s[:,0]>2)&(s[:,0]<25.8)&(abs(s[:,1])<4))[0]
    z=ground.ground_z(s[ids,0],s[ids,1])
    ff=np.arange(140,330.01,.125)
    camera=[cam.at(f) for f in ff]
    lens=np.array([r["loc"] for r in camera])
    right=np.array([r["right"] for r in camera])
    tw=np.array([path.tw(f) for f in ff])
    rows=[]
    for i,gz in zip(ids,z):
        a=s[i]
        p=m[int(a[11])]
        w=tw*p[7]+p[5]
        whole=shift(w,1,.010,.014,p[6])
        pole=shift(w,1.31,1,.8,extra[i])
        grip=turn(a[2:5],whole)+[a[0],a[1],gz]
        direction=turn(turn(a[5:8],pole).T,whole)
        butt=grip-direction*a[8]
        L=meta["spears"][int(a[9])]["len"]
        q=np.clip(np.sum((lens-butt)*direction,axis=1),0,L)
        pos=butt+q[:,None]*direction
        distance=np.linalg.norm(pos-lens,axis=1)
        j=distance.argmin()
        if distance[j]<1.1 and 0<j<len(ff)-1:
            side="right" if (pos[j]-lens[j])@right[j]>0 else "left"
            rows.append([float(ff[j]),round(float(distance[j]),3),side,round(float(pos[j,0]),3)])
    return sorted(rows)
if __name__=="__main__":
    rows=layout()
    out=ROOT/"work/SOUND/lens.json"
    out.write_text(json.dumps(rows),encoding="utf8")
    print(len(rows),"lens minima. Nearest ten")
    print(sorted(rows,key=lambda r:r[1])[:10])
