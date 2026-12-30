import json, numpy as np
R="{{FOLDER}}/"; C={c["f"]:c for c in json.load(open(R+"common/camera.json"))["frames"]}
def rot(q): w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
PC=[(-6.6,4.4),(-6.8,-4.2),(6.0,5.6),(6.3,-5.4)]; g=np.linspace(0,6.283,40);
def inside(f,ps,rad=2.4):
    c=C[f]; P=np.array([(x+r*np.cos(a),y+r*np.sin(a),.02) for x,y in ps for r in (.5,1,1.5,2,rad) for a in g]); v=(P-np.array(c["pos"]))@rot(c["quat"]); k=c["lens"]/36*1920; z=-v[:,2]; px=960+v[:,0]/z*k; py=540-v[:,1]/z*k; return int(((z>.05)&(px>-60)&(px<1980)&(py>-60)&(py<1140)).sum())
for n,rng in (("B/C",range(250,300)),("D/E",range(566,630))): print(n,{f:inside(f,PC) for f in rng if inside(f,PC)} or "no floor point within 2.4 m of a court palm in frame")
