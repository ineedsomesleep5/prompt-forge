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
def actors(folder=ROOT/"core"):
    """Follow the animated head, hands and individual spears separately.
    The figures at the lower camera height have their own action keys,
    independent of the world clock and sway of the rest of the battalion.
    """
    file=folder/"army_actors.json"
    if not file.is_file(): return {}
    meta=json.loads((folder/"army_meta.json").read_text(encoding="utf8"))
    ff=np.arange(175,310.01,.125)
    cc=[cam.at(f) for f in ff]
    lens=np.array([c["loc"] for c in cc])
    right=np.array([c["right"] for c in cc])
    point=np.array([path.tip(f) for f in ff])
    res={}
    for actor in json.loads(file.read_text(encoding="utf8")):
        keys=actor["keys"]
        u=np.interp(ff,actor["f"],np.arange(len(keys)))
        j=np.minimum(np.floor(u).astype(int),len(keys)-2)
        t=u-j
        # Clamped Catmull-Rom interpolation, as in army.actors.
        weights=np.stack((-.5*t*(t-1)**2,1-2.5*t*t+1.5*t**3,
                          .5*t+2*t*t-1.5*t**3,.5*t*t*(t-1)),axis=1)
        idx=np.clip(j[:,None]+np.arange(-1,3),0,len(keys)-1)
        def pose(name):
            v=np.array([k[name] for k in keys]).reshape(len(keys),-1)
            return np.einsum("ij,ijk->ik",weights,v[idx])
        yaw=actor["yaw"]
        c,s=np.cos(yaw),np.sin(yaw)
        rot=np.array([[c,s,0],[-s,c,0],[0,0,1]])
        def xyz(name): return pose(name)@rot+[*actor["at"],actor["z"]]
        d=pose("dir")@rot
        d/=np.linalg.norm(d,axis=1,keepdims=True)
        start=xyz("grip")-d*pose("b")
        length=meta["spears"][actor["spear"]]["len"]
        def foot(q):
            along=np.sum((q-start)*d,axis=1,keepdims=True)
            return start+d*np.clip(along,0,length)
        def closest(pos,q=lens):
            separation=np.linalg.norm(pos-q,axis=1)
            i=int(separation.argmin())
            pan=float(((pos[i]-q[i])@right[i])/max(.001,separation[i]))
            return [float(ff[i]),round(float(separation[i]),3),"right" if pan>0 else "left",
                    round(float(pos[i,0]),3),round(pan,3)]
        rec={k:closest(xyz(k)) for k in ("hat","mouth","grip")}
        rec["shaft"]=closest(foot(lens))
        rec["point"]=closest(foot(point),point)
        res[actor["name"]]=rec
    return res

def shoulders(folder=ROOT/"core"):
    """Closest approach to each side of the narrow gap, using neck cloth
    anchor points on the static-pose soldiers and the actual keyed sway.
    The moving actors, farther down the lane, are treated separately above.
    """
    meta=json.loads((folder/"army_meta.json").read_text(encoding="utf8"))
    with np.load(folder/"army_layout.npz") as lib:
        men=lib["men"].astype(float)
    ff=np.arange(199,221.01,.125)
    camera=[cam.at(f) for f in ff]
    lens=np.array([r["loc"] for r in camera])
    right=np.array([r["right"] for r in camera])
    tw=np.array([path.tw(f) for f in ff])
    result={}
    for man in men:
        x,y,yaw,scale,idx,phase,amp,freq=man[:8]
        if not (7<x<14 and abs(y)<1.65): continue
        data=meta["soldiers"][int(idx)]
        if not data.get("neck"): continue
        c,s=np.cos(yaw),np.sin(yaw)
        rot=np.array([[c,-s,0],[s,c,0],[0,0,1]])
        offset=rot@np.array(data["neck"]["p"])*scale
        sw=shift(tw*freq+phase,1,.010,.014,amp)
        rel=turn(offset,sw)+[x,y,ground.ground_z(x,y)]-lens
        dist=np.linalg.norm(rel,axis=1)
        j=dist.argmin()
        if not (0<j<len(ff)-1 and dist[j]<.9): continue
        pan=float(rel[j]@right[j]/max(.001,dist[j]))
        if abs(pan)<.6: continue
        side="right" if pan>0 else "left"
        if side not in result or dist[j]<result[side][1]:
            result[side]=[float(ff[j]),round(float(dist[j]),4),round(pan,3)]
    return result

def layout(folder=ROOT/"core"):
    meta=json.loads((folder/"army_meta.json").read_text(encoding="utf8"))
    with np.load(folder/"army_layout.npz") as lib:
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
    test="--candidate" in sys.argv
    folder=ROOT/("work/ARMY/stage" if test else "core")
    rows=layout(folder)
    out=ROOT/"work/SOUND"/("candidate.json" if test else "lens.json")
    profiles=actors(folder)
    gap=shoulders(folder)
    print("Two shoulders",gap)
    for name,info in profiles.items(): print(name,info)
    if test:
        import motion
        (out.with_name("candidate_motion.json")).write_text(json.dumps(motion.capture("dive",profiles,gap)),encoding="utf8")
    out.write_text(json.dumps(rows),encoding="utf8")
    print(len(rows),"lens minima. Nearest ten")
    print(sorted(rows,key=lambda r:r[1])[:10])
