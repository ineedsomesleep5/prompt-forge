"""python work/LOOK/x264.py TAG f0 f1 "k=v,.." : preview EXRs scaled to 1080p, graded at 1080p with grain -> master (crf 14) -> X-like 1080p 10 Mbit, 1080p 5 Mbit, 720p 2.2 Mbit; crops"""
import sys,os,subprocess; sys.path.insert(0,"post"); import grade,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
t,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ex={k:float(v) for k,v in (q.split("=") for q in (sys.argv[4] if len(sys.argv)>4 else "").split(",") if q)}; o=f"tmp/LOOK/x_{t}"; os.makedirs(o,exist_ok=True)
fr=[f for f in range(a,b+1,2) if os.path.exists(f"render/preview/v1/F_{f:04d}.exr")]
def one(q):
    i,f=q; x,m=grade.read(f"render/preview/v1/F_{f:04d}.exr"); x=np.maximum(cv2.resize(x,(1920,1080),interpolation=cv2.INTER_CUBIC),0); m=np.dstack([cv2.resize(m[...,c],(1920,1080),interpolation=cv2.INTER_LINEAR) for c in range(m.shape[2])]) if m.ndim==3 else cv2.resize(m,(1920,1080))
    cv2.imwrite(f"{o}/{i:03d}.png",grade.grade(np.ascontiguousarray(x),np.ascontiguousarray(m),f,ex))
with ThreadPoolExecutor(3) as P: list(P.map(one,enumerate(fr)))
F=["ffmpeg","-y","-v","error"]; X=["-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709"]
subprocess.run(F+["-framerate","24","-i",f"{o}/%03d.png","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","slow","-crf","14","-tune","film",*X,f"{o}/master.mp4"],check=True)
J=[("1080_10","10M",1080),("1080_5","5M",1080),("720_2","2200k",720)]
def enc(j): n,br,h=j; subprocess.run(F+["-i",f"{o}/master.mp4","-vf",f"scale=-2:{h}:flags=bicubic","-c:v","libx264","-preset","medium","-b:v",br,"-maxrate",br,"-bufsize",br,*X,f"{o}/{n}.mp4"],check=True)
with ThreadPoolExecutor(3) as P: list(P.map(enc,J))
print(t,len(fr),{n:round(os.path.getsize(f"{o}/{n}.mp4")*8*24/len(fr)/1e6,1) for n in ("master","1080_10","1080_5","720_2")},"Mbit/s")
k=len(fr)//2+1; R=[]
for n in ("master","1080_10","1080_5","720_2"):
    c=cv2.VideoCapture(f"{o}/{n}.mp4")
    for _ in range(k): ok,i=c.read()
    R.append(cv2.resize(i,(1920,1080),interpolation=cv2.INTER_CUBIC)); cv2.imwrite(f"{o}/{n}.png",R[-1])
