"""which parts of the court are inside the film frame, per frame (no occlusion)"""
import json, numpy as np
c = json.load(open("{{FOLDER}}/common/camera.json"))["frames"]
def R(q):
    w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
P = dict(court_floor=[(3,-1.5,0),(5,-3.8,0),(-2,0,0)], west_front=[(-12,-2,2),(-12,-2,6),(-15,2,3)], skylight=[(2,0,9)], food_far=[(62,0,6),(55,-8,4)], food_floor=[(48,0,5.0),(55,0,5.0)])
S={k:[] for k in P}
for r in c:
    m=R(r["quat"]); p=np.array(r["pos"])
    for k,v in P.items():
        ok=False
        for q in v:
            d=m.T@(np.array(q,float)-p)
            if d[2]<0:
                f=r["lens"]/36*2; u,w=-d[0]/d[2]*f,-d[1]/d[2]*f*16/9; ok|=abs(u)<1.02 and abs(w)<1.02
        if ok:S[k].append(r["f"])
for k,v in S.items():
    if not v: print(k,"never"); continue
    g=np.split(np.array(v),np.where(np.diff(v)>1)[0]+1); print(k,[(int(a[0]),int(a[-1])) for a in g])
