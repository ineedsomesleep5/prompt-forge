"""fband.py f0 f1 mbit x y w h : encodes graded frames as X gets them (x264 High, yuv420p, mbit, then again at 5 = X's own pass), decodes, measures steps in a sky window:
share of 'flat' pixels (same value as 8 neighbours) and biggest empty jump in the row means; writes tmp/LOOK/fband_f0.png : source | after, contrast x5"""
import sys,subprocess,numpy as np,cv2,glob
f0,f1,mb,x,y,w,h=[int(float(v)) for v in sys.argv[1:8]]; ff="ffmpeg"; t=f"tmp/LOOK/fband_{f0}"
q=lambda a:subprocess.run(a,capture_output=True,text=True)
r=q([ff,"-y","-v","error","-framerate","24","-start_number",str(f0),"-i","render/graded/%04d.png","-frames:v",str(f1-f0+1),"-vf","format=gbrp16le,scale=out_color_matrix=bt709:out_range=tv:sws_dither=ed,format=yuv420p","-c:v","libx264","-preset","medium","-threads","4","-b:v",f"{mb}M","-maxrate",f"{mb*1.5}M","-bufsize",f"{mb*2}M","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",t+"_a.mp4"]); print(r.stderr[:300])
r=q([ff,"-y","-v","error","-i",t+"_a.mp4","-c:v","libx264","-preset","fast","-threads","4","-b:v","5M","-maxrate","7M","-bufsize","10M",t+"_b.mp4"]); print(r.stderr[:300])
def last(p):
    c=cv2.VideoCapture(p); L=[]
    while 1:
        k,i=c.read()
        if not k: return L
        L.append(i)
S=cv2.imread(f"render/graded/{(f0+f1)//2:04d}.png"); A=last(t+"_a.mp4"); B=last(t+"_b.mp4"); n=(f0+f1)//2-f0; O=[]
for nm,i in (("source",S),("upload",A[n]),("X pass",B[n])):
    c=i[y:y+h,x:x+w].astype(np.float32); g=c@np.float32([.07,.72,.21]); flat=(cv2.dilate(g,np.ones((3,3)))-cv2.erode(g,np.ones((3,3)))<.5).mean()*100
    s=cv2.GaussianBlur(g,(0,0),6); gx=np.hypot(cv2.Sobel(s,cv2.CV_32F,1,0)/8,cv2.Sobel(s,cv2.CV_32F,0,1)/8); print(f"{nm:7s} flat {flat:5.1f} %  noise {np.std(g-cv2.GaussianBlur(g,(0,0),1.6)):.2f}  steepest edge after smoothing {np.percentile(gx,99.5):.3f} (median {np.median(gx):.3f})")
    O.append(np.clip((c-c.mean((0,1)))*5+128,0,255).astype(np.uint8))
cv2.imwrite(t+".png",np.hstack(O))
