"""fchk.py psnr FILE | odd | meta FILES...     checks of the finished film against render/graded"""
import sys, subprocess, json, re, time, numpy as np, cv2, collections
from concurrent.futures import ThreadPoolExecutor
G="render/graded/%04d.png"; W,H,N=1920,1080,864; t0=time.time(); cv2.setNumThreads(1)
def src(f): i=cv2.imread(G%f,-1)[...,:3]; return i
def psnr(p):
    P=subprocess.Popen(["ffmpeg","-v","error","-threads","6","-i",p,"-map","0:v","-vf","scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=bicubic+accurate_rnd+full_chroma_int","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    K=np.array([.0722,.7152,.2126],np.float32); sm=lambda i: cv2.resize(cv2.cvtColor(i,cv2.COLOR_BGR2GRAY),(480,270),interpolation=cv2.INTER_AREA).astype(np.float32)
    def one(f,b):
        d=np.frombuffer(b,np.uint8).reshape(H,W,3)
        if f>846: return f,None,None,int(d.max()),sm(d),None,None
        s16=src(f).astype(np.float32)/257; e=d.astype(np.float32)-s16; y=e@K; bl=cv2.resize(y*y,(60,34),interpolation=cv2.INTER_AREA); s=np.clip(s16+.5,0,255).astype(np.uint8)
        return f,10*np.log10(65025/float((e*e).mean())),10*np.log10(65025/float((y*y).mean())),int(d.max()),sm(d),sm(s),10*np.log10(65025/float(bl.max()))
    R=[]
    with ThreadPoolExecutor(8) as ex:
        Q=collections.deque(); f=0
        while True:
            while len(Q)<16 and (b:=P.stdout.read(W*H*3)) and len(b)==W*H*3: f+=1; Q.append(ex.submit(one,f,b))
            if not Q: break
            R.append(Q.popleft().result())
    print(p,"decoded",len(R)); A=[r for r in R if r[1] is not None]
    for k,n in ((1,"RGB"),(2,"luma"),(6,"worst 32-px block, luma")): v=np.array([r[k] for r in A]); o=np.argsort(v)[:5]; print(f"  PSNR {n}: lowest {v.min():.2f} dB, mean {v.mean():.2f};",[(A[i][0],round(float(v[i]),2)) for i in o])
    D=[r[4] for r in R]; S={r[0]:r[5] for r in A}; m=lambda a,b: float(((a-b)**2).mean()); bad=[]
    for f in range(1,847):
        c={g:m(D[f-1],S[g]) for g in range(max(1,f-2),min(846,f+2)+1)}
        if min(c,key=c.get)!=f: bad.append((f,min(c,key=c.get)))
    dup=[f+1 for f in range(1,846) if m(D[f],D[f-1])<.02]; print("  not nearest to their own picture:",bad[:10],"| same as the frame before:",dup[:10]); print("  first frame mean",round(float(D[0].mean()),1),"| black at the end, brightest value",max(r[3] for r in R[846:]) if len(R)>846 else None,"count",len(R)-846,"| darkest picture frame",min((round(float(D[f-1].mean()),1),f) for f in range(1,847)),round(time.time()-t0),"s")
def odd():
    def rd(f): i=cv2.resize(src(f),(480,270),interpolation=cv2.INTER_AREA).astype(np.float32)/257; return i
    with ThreadPoolExecutor(10) as ex: I=list(ex.map(rd,range(1,847)))
    ad=lambda a,b: np.abs(a-b).mean(); d1=np.array([ad(I[k],I[k-1]) for k in range(1,846)]); d2=np.array([ad(I[k+1],I[k-1]) for k in range(1,845)]); r=(d1[:-1]+d1[1:])/2/np.maximum(d2,.3); o=np.argsort(-r)[:10]; print("ODD single frame (over 1 = neighbours are more alike than the frame between):",[(int(i)+2,round(float(r[i]),2)) for i in o],"median",round(float(np.median(r)),2))
    M=np.array([i.mean() for i in I]); B=np.array([cv2.resize(i,(16,9),interpolation=cv2.INTER_AREA).mean(-1) for i in I]); s=(M[1:-1]-(M[:-2]+M[2:])/2)/M[1:-1]*100; o=np.argsort(-abs(s))[:10]; print("FLASH whole frame %:",[(int(i)+2,round(float(s[i]),2)) for i in o])
    b=B[1:-1]-(B[:-2]+B[2:])/2; k=np.abs(b).max((1,2)); o=np.argsort(-k)[:14]; print("FLASH worst of 144 blocks (levels):",[(int(i)+2,round(float(k[i]),1)) for i in o]); med=np.array([np.median(d1[max(0,i-6):i+7]) for i in range(845)]); q=d1/np.maximum(med,.3); o=np.argsort(-q)[:14]; print("STEP to this frame, times the usual:",[(int(i)+2,round(float(q[i]),2)) for i in o]); print("smallest step",[(int(i)+2,round(float(d1[i]),2)) for i in np.argsort(d1)[:5]],round(time.time()-t0),"s")
def meta(ps):
    for p in ps:
        j=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",p])); F=j["format"]; b=open(p,"rb").read(); full=len(b); i=0; q=b""; order=[]
        while i<full:
            n=int.from_bytes(b[i:i+4],"big"); k=b[i+4:i+8]; n=int.from_bytes(b[i+8:i+16],"big") if n==1 else n or full-i; order.append(k.decode("latin1")); q+=b[i:i+(4000 if k==b"mdat" else n)]; i+=n
        b=q; low=b.lower(); hit=[w for w in ("PRIVATE WORDS",) if low.count(w.encode())]
        for w in list(hit): i=low.find(w.encode()); print("   text?",w,low.count(w.encode()),b[max(0,i-12):i+24])
        print(p,round(full/1e6,2),"MB",order,round(int(F["bit_rate"])/1e6,2),"Mbit/s",F["duration"],"s faststart",order.index("moov")<order.index("mdat"),"tags",F.get("tags"))
        for s in j["streams"]: print("  ",{k:s.get(k) for k in ("codec_name","profile","level","width","height","pix_fmt","color_range","color_space","color_transfer","color_primaries","avg_frame_rate","nb_frames","duration","start_time","bit_rate","channels","sample_rate") if s.get(k) not in (None,"0/0")},s.get("tags"))
{"psnr":lambda: psnr(sys.argv[2]),"odd":odd,"meta":lambda: meta(sys.argv[2:])}[sys.argv[1]]()
