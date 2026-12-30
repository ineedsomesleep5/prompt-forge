"""duo.py OUT.png FRAME names.. : each setting side by side (seed 1, graded curve) and, below, |seed1-seed2| x 12 = what will flicker"""
import sys, cv2, numpy as np; A=sys.argv[1:]; sys.argv=sys.argv[:1]; exec(open("work/ASM/flicker.py").read().split("for a in sys.argv")[0]); out,f,N=A[0],int(A[1]),A[2:]
L=lambda n: np.clip(load(f"work/ASM/fin/{n}_{f:04d}.exr"),0,1)**.45
top=[];bot=[]
for n in N:
    a=L(f"{n}a{f}"); b=L(f"{n}b{f}"); h,w=a.shape[:2]; y,x=h//2-150,w//2-190; c=lambda i:cv2.resize(i[y:y+300,x:x+380],None,fx=1.0,fy=1.0); t=(c(a)*255).clip(0,255).astype(np.uint8).copy(); cv2.putText(t,n,(8,24),0,.7,(255,255,255),2); top.append(t); bot.append((c(np.abs(a-b))*12*255).clip(0,255).astype(np.uint8))
im=np.vstack([np.hstack(top),np.hstack(bot)]); cv2.imwrite(out, im if 'IMREAD' in open("work/ASM/flicker.py").read() else im[...,::-1])
