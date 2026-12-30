"""python work/LOOK/lg.py out.png TAG frames "rake=.5,head=0" ["rake=1,.." ..] [exp k=v via @k=v] : pictures from one render with light groups; factor per group (1 = as rendered)"""
import sys; sys.path.insert(0,"post"); import grade,cv2,numpy as np,OpenEXR
def load(p):
    with OpenEXR.File(p,separate_channels=True) as f: ch={k:np.asarray(c.pixels) for q in f.parts for k,c in q.channels.items()}
    G={}
    for k in ch:
        if "Combined" in k and k.endswith(".R"): G[k.split("Combined")[1][:-2].strip("_.")]=np.nan_to_num(np.stack([ch[k[:-1]+c] for c in "RGB"],-1).astype(np.float32),posinf=60,neginf=0)
    m=next(ch[k] for k in ch if "mist" in k.lower()); d=next(ch[k] for k in ch if "depth" in k.lower()); return G,np.stack([m.astype(np.float32),np.nan_to_num(d.astype(np.float32),nan=1e10,posinf=1e10)],-1)
def dn(a): s=1/(1+a.max(-1,keepdims=True)); b=cv2.bilateralFilter(cv2.medianBlur((a*s).astype(np.float32),3),7,.06,2.5); return b/np.maximum(1-b.max(-1,keepdims=True),.03)     # group passes are not denoised
if __name__=="__main__":
    out,tag=sys.argv[1:3]; R=[]
    for f in map(int,sys.argv[3].split(",")):
        G,m=load(f"stills/LOOK/F_{tag}_{f:04d}.exr"); r=[]; C=G.pop(""); print(f,{k:round(float(v.mean()),4) for k,v in G.items()},"all",round(float(C.mean()),4)); G={k:dn(v) for k,v in G.items()}
        for q in sys.argv[4:]:
            kv=[t.split("=") for t in q.split(",") if t]; a=C.copy(); ex={k[1:]:float(v) for k,v in kv if k[0]=="@"}
            for k,v in kv:
                if k in G: a=a+(float(v)-1)*G[k]
            r.append(cv2.putText(grade.grade(np.ascontiguousarray(np.maximum(a,0)),m,f,ex),f"{f} {q}",(8,20),0,.5,(255,255,255),1,cv2.LINE_AA))
        R.append(np.hstack(r))
    o=np.vstack(R); s=min(1.,1920/o.shape[1]); cv2.imwrite(out,cv2.resize(o,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
