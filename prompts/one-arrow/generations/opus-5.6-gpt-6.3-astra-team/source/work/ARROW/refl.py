"""where does the blade look to in B1: reflection directions over the blade, frame by frame"""
import sys, math, numpy as np; sys.path.insert(0,'core'); import arrow as A, cam
def flat_normals(f):
    ro=A.roll(f); n=np.array([0,-math.sin(ro),math.cos(ro)]); w=np.array([0,math.cos(ro),math.sin(ro)])   # blade normal, width dir (+y local)
    h=2.4e-3; W=12e-3; sl=h/W; return n,w,(n+sl*w)/math.hypot(1,sl),(n-sl*w)/math.hypot(1,sl)
for f in (1,30,60,90,96):
    e=cam.at(f); (tx,ty,tz),ro=A.pose(f); T=np.array([tx,ty,tz]); C=np.array(e['loc']); n,w,n1,n2=flat_normals(f); pr=lambda p:[round(v,2) for v in cam.project(p,f)[:2]]
    for nm,nn,sg in (('+y',n1,1),('-y',n2,-1)):
        out=[]
        for s in (.01,.04,.07):
            p=T+np.array([-s,0,0])+w*sg*.005+n*.0015; I=p-C; I/=np.linalg.norm(I); fac=-(I@nn); R=I-2*(I@nn)*nn; out.append((pr(p),round(fac,2),[round(v,2) for v in R]))
        print(f,nm,'cam-tip',[round(v*100,1) for v in C-T],'lens',round(e['lens']),out)
