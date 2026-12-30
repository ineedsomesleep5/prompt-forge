"""Inspector of finished frames. CPU only, one process, reads frames/final, writes only seats/SHOPS/inspect_out.
  framelook.py status                 which frames exist, which I have seen in this version
  framelook.py sheet A B [step] [w]   contact sheets, 12 pictures each
  framelook.py pop A B                neighbours compared after removing the camera motion; black, repeated, magenta
  framelook.py seen A B note          remember size+time of these files as seen
  framelook.py new N minutes          block until N unseen frames exist or time is over
  framelook.py wait A B minutes       block until A..B exist or time is over"""
import sys, os, json, time, numpy as np, cv2
cv2.setNumThreads(2)
R="{{FOLDER}}/"; F=R+"frames/final/f%04d.png"; O=R+"seats/SHOPS/inspect_out/"
def sig(f):
    try: s=os.stat(F%f); return [s.st_size,int(s.st_mtime)]
    except FileNotFoundError: return None
def rng(L):
    r=[];
    for f in L:
        if r and f==r[-1][1]+1: r[-1][1]=f
        else: r.append([f,f])
    return " ".join("%d-%d"%tuple(x) if x[0]!=x[1] else str(x[0]) for x in r)
def rd(f):
    for _ in range(4):
        im=cv2.imread(F%f)
        if im is not None and im.shape==(1080,1920,3): return im
        time.sleep(1)
    raise SystemExit("cannot read %d"%f)
def load():
    try: return json.load(open(O+"seen.json"))
    except FileNotFoundError: return {}
def ev():
    E={}
    for e in json.load(open(R+"master/v2d/events.json"))["events"]:
        for k in ("frame","end"): E.setdefault(int(e[k]),[]).append(e["id"]+("" if k=="frame" else ":end"))
    for l in json.load(open(R+"master/v2d/lamps.json")):
        for h in sorted({int(x) for x in (l.get("hits") or [])+[l.get("off") or -1]}): E.setdefault(h,[]).append(l["name"].replace("SHELL_","").replace("SHOPS_","").replace("MACHINES_","")+"*")
    return E
c=sys.argv[1]
if c=="status":
    have=[f for f in range(1,1441) if sig(f)]; S=load(); print("have",len(have),rng(have)); ok=[f for f in have if S.get(str(f),[None])[0]==sig(f)]
    print("seen",len(ok),rng(ok)); print("replaced since seen",rng([f for f in have if str(f) in S and S[str(f)][0]!=sig(f)])); print("open",rng([f for f in have if f not in ok])); sys.exit()
if c=="new":   # new N minutes: block until N unseen frames exist, or all 1440, or time is over
    end=time.time()+60*float(sys.argv[3])
    while True:
        S=load(); have=[f for f in range(1,1441) if sig(f)]; op=[f for f in have if S.get(str(f),[None])[0]!=sig(f)]
        if len(op)>=int(sys.argv[2]) or len(have)==1440 or time.time()>end: print(time.strftime("%H:%M:%S"),"have",len(have),"unseen",len(op),rng(op)); sys.exit()
        time.sleep(20)
a,b=int(sys.argv[2]),int(sys.argv[3])
if c=="wait":
    end=time.time()+60*float(sys.argv[4])
    while time.time()<end and not all(sig(f) for f in range(a,b+1)): time.sleep(15)
    print("have",rng([f for f in range(a,b+1) if sig(f)]),time.strftime("%H:%M:%S"))
elif c=="seen":
    S=load(); [S.__setitem__(str(f),[sig(f),time.strftime("%H:%M")," ".join(sys.argv[4:])]) for f in range(a,b+1) if sig(f)]; json.dump(S,open(O+"seen.json","w")); print("noted",a,b)
elif c=="sheet":
    st=int(sys.argv[4]) if len(sys.argv)>4 else 4; w=int(sys.argv[5]) if len(sys.argv)>5 else 640; h=w*9//16; n=1920//w; L=[f for f in range(a,b+1,st) if sig(f)]
    for i in range(0,len(L),n*4):
        P=L[i:i+n*4]; S=np.zeros((h*((len(P)+n-1)//n),w*n,3),np.uint8)
        for k,f in enumerate(P):
            t=cv2.resize(rd(f),(w,h),interpolation=cv2.INTER_AREA); cv2.putText(t,str(f),(6,16),0,.5,(0,0,0),3); cv2.putText(t,str(f),(6,16),0,.5,(255,255,255),1); S[k//n*h:k//n*h+h,k%n*w:k%n*w+w]=t
        p=O+"s%04d_%04d.jpg"%(P[0],P[-1]); cv2.imwrite(p,S,[1,90]); print(p,P)
elif c=="pop":
    E=ev(); W,H=640,360; dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); pr=None; T=[]
    for f in range(a,b+1):
        if not sig(f): pr=None; continue
        im=rd(f); s=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY); m=im.reshape(-1,3).astype(np.int16)
        mag=int(((m[:,2]>235)&(m[:,0]>235)&(m[:,1]<25)).sum()); r=dict(f=f,mean=round(float(g.mean()),1),mag=mag); fl=[]
        if g.mean()<3 or g.max()<30: fl.append("BLACK?")
        if mag>60: fl.append("MAGENTA %d"%mag)
        if pr is not None:
            ps,pg=pr; same=float(np.abs(s.astype(np.int16)-ps).mean()); r["diff"]=round(same,2)
            if same<.15: fl.append("REPEATED?")
            fw=dis.calc(g,pg,None); wa=cv2.remap(ps,gx+fw[...,0],gy+fw[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0)); ok=cv2.remap(np.ones((H,W),np.float32),gx+fw[...,0],gy+fw[...,1],cv2.INTER_LINEAR)>.99
            d=(s.astype(np.float32)-wa).mean(2); d[~ok]=0; q=cv2.blur(d,(15,15)); k=np.unravel_index(np.abs(q).argmax(),q.shape); r.update(pan=round(float(np.hypot(fw[...,0],fw[...,1]).mean())*3,1),peak=round(float(q[k]),1),at=(int(k[1]*3),int(k[0]*3)),area=int((np.abs(q)>12).sum()*9),glob=round(float(d[ok].mean()),2))
        r["flag"]=fl; r["ev"]=[x for e in (f-1,f,f+1) for x in E.get(e,[])]; T.append(r); pr=(s,g)
    json.dump(T,open(O+"pop_%04d_%04d.json"%(a,b),"w")); X=[r for r in T if "peak" in r]; print("compared",len(X),"mean",min(r["mean"] for r in T),max(r["mean"] for r in T),"flags",[(r["f"],r["flag"]) for r in T if r["flag"]])
    if X:
        md=np.median([abs(r["peak"]) for r in X]); print("typical peak",round(float(md),1),"typical area",np.median([r["area"] for r in X]))
        for r in sorted(X,key=lambda r:-abs(r["peak"]))[:14]: print(r["f"],"peak",r["peak"],"at",r["at"],"area",r["area"],"glob",r["glob"],"pan",r["pan"],r["ev"][:6])
        print("biggest global steps",[(r["f"],r["glob"],r["ev"][:3]) for r in sorted(X,key=lambda r:-abs(r["glob"]))[:8]])
