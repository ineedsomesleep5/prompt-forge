"""hzcmp.py out.png exr... : live haze vs work/LOOK/haze_new.py: difference per frame, sheet old | new | diff x8"""
import sys,re; sys.path[:0]=["post","work/LOOK"]; import numpy as np,cv2,grade,importlib.util as iu; from lg import load
from concurrent.futures import ThreadPoolExecutor
sp=iu.spec_from_file_location("haze_new","work/LOOK/haze_new.py"); hn=iu.module_from_spec(sp); sys.modules[sp.name]=hn; sp.loader.exec_module(hn); hn.ROOT=grade.haze.ROOT; sp=iu.spec_from_file_location("haze_old","work/LOOK/haze_2245.py"); ho=iu.module_from_spec(sp); sys.modules[sp.name]=ho; sp.loader.exec_module(ho); ho.ROOT=grade.haze.ROOT; T=[]
for p in sys.argv[2:]:
    f=int(re.findall(r"(\d{4})\.exr",p)[0]); G,m=load(p); r=[]
    for h in (ho,hn): grade.haze=h; r.append(grade.grade(np.ascontiguousarray(G[""]),m,f,{}))
    d=np.abs(r[0].astype(np.float32)-r[1]).max(-1); b=cv2.blur(d,(9,9)); print(f"f{f} mean {d.mean():.3f}  >4: {(b>4).mean()*100:.2f} %  max block {b.max():.0f}",flush=True)
    v=cv2.cvtColor(np.uint8(np.clip(b*8,0,255)),cv2.COLOR_GRAY2BGR); w=640; T.append(np.hstack([cv2.putText(cv2.resize(i,(w,360),interpolation=cv2.INTER_AREA),str(f),(8,20),0,.5,(255,255,255),1,cv2.LINE_AA) for i in (*r,v)]))
cv2.imwrite(sys.argv[1],np.vstack(T))
