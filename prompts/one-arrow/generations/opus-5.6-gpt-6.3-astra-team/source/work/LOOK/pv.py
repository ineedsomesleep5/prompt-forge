"""python work/LOOK/pv.py out.png frames cols "k=v,k=v" ["k=v" ...] : preview v1 EXRs with work/LOOK/haze_new.py, one column block per variant"""
import sys,os; sys.path.insert(0,"post"); import grade, haze, cv2, numpy as np, importlib.util
sp=importlib.util.spec_from_file_location("haze_new","work/LOOK/haze_new.py"); new=importlib.util.module_from_spec(sp); sys.modules["haze_new"]=new; sp.loader.exec_module(new); new.ROOT=haze.ROOT; grade.haze.add=new.add
D=os.environ.get("PV","render/preview/v1/F_%04d.exr"); out=sys.argv[1]; V=[{k:float(v) for k,v in (t.split("=") for t in q.split(",") if t)} for q in sys.argv[3:]]; R=[]
for f in map(int,sys.argv[2].split(",")):
    a,m=grade.read(D%f); r=[]
    for ex in V:
        S=grade.settings(f); i=grade.grade(a.copy(),m,f,{**{k[1:]:S[k[1:]]*v for k,v in ex.items() if k[0]=="*"},**{k:v for k,v in ex.items() if k[0]!="*"}}); r.append(i)
        print(f,ex,np.percentile(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(1,10,50,90,99)).astype(int),flush=True)
    R.append(np.hstack(r))
o=np.vstack(R); s=min(1.,1920/o.shape[1]); cv2.imwrite(out,cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
