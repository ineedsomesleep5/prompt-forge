"""software picture of ash_near through the film camera, no Blender"""
import sys, json, math, re, numpy as np, cv2, types
sys.path.insert(0,"core"); import ground, firetable
src=open("work/FIRE/fire_new.py",encoding="utf8").read(); fn=src[src.index("def ash_near"):src.index("    ma = bpy.data.materials.get(\"FIRE_ASH_NEAR\")")]+"    return me\n"
class Me:
    def __init__(s,n): s.a={}
    def from_pydata(s,V,E,F): s.V=np.array(V); s.F=F
    class polygons:
        @staticmethod
        def foreach_set(*a): pass
bp=types.SimpleNamespace(data=types.SimpleNamespace(meshes=types.SimpleNamespace(new=Me))); ns=dict(math=math,bpy=bp,_attr=lambda me,n,k,d,x: me.a.__setitem__(n,np.asarray(x)))
exec(fn,ns); S=types.SimpleNamespace(ground_z=ground.ground_z); FC={int(e["n"]):e for e in json.load(open("core/cams/FILM.json"))["f"]}
def R(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
me={n:ns["ash_near"](S,n,firetable.FIRES[n]["at"],1.35) for n in ("CART","STAKES")}
for n,m in me.items(): print(n,len(m.V),len(m.F),"z",m.V[:,2].min().round(3),m.V[:,2].max().round(3),"nan",np.isnan(m.V).sum(),"edge",m.a["edge"].min().round(2),m.a["edge"].max().round(2),{k:len(v) for k,v in m.a.items()}, "border edge", m.a["edge"][1+57*210:1+58*210].min().round(2))
ims=[]
for f in (421,427):
    im=cv2.resize(cv2.imread(f"work/FIRE/pv/{f:04d}.png"),(1920,1080)); W,H=1920,1080; e=FC[f]; M=R(e["quat"]); k=e["lens"]/36
    for n,m in me.items():
        c=(m.V-np.array(e["loc"]))@M; d=-c[:,2]; u=np.stack((W*(.5+c[:,0]/np.maximum(d,.05)*k),H*.5-W*c[:,1]/np.maximum(d,.05)*k),1); L=np.array(firetable.FIRES[n]["at"],float)+(0,0,.9); T=[]
        for i,F in enumerate(m.F):
            if min(d[j] for j in F)<.15: continue
            p=m.V[list(F)]; q=np.cross(p[1]-p[0],p[2]-p[0]); l=np.linalg.norm(q)+1e-9; q/=l; q=q if i>58*210 else q*np.sign(q[2]); v=L-p.mean(0); r=np.linalg.norm(v); s=max(0,q@v/r)/r**2; ed=m.a["edge"][list(F)].mean()
            if ed>1.0: continue
            T.append((-d[list(F)].mean(),u[list(F)],s,m.a["top"][list(F)].mean()))
        for z,p,s,t in sorted(T,key=lambda t:t[0]): g=min(255,(10+90*s*(.25+.75*max(0,t-.4)))); cv2.fillPoly(im,[p.astype(np.int32)],(g*.45,g*.7,g))
    ims.append(im[560:])
cv2.imwrite("tmp/fire_shade.jpg",np.vstack(ims))
