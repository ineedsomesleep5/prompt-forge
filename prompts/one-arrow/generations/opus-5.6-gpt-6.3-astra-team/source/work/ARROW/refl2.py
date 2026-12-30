"""what every flat of the blade mirrors (world direction azimuth from +X toward +Y, elevation) and how big the head is on screen"""
import sys, math; sys.path.insert(0,'core')
import numpy as np, cam, arrow as A, path
def rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
for f in (150,180,215,260,306,345,520,561,577,590,665,690,715,726,737,745,753,762,776,801,829):
    e=cam.at(f); T,ro=A.pose(f); p=A._rot(f); T=np.array(T); C=np.array(e['loc']); c,s=math.cos(p),math.sin(p); Ry=np.array([[c,0,-s],[0,1,0],[s,0,c]]); M=Ry@rx(ro)
    mid=T+M@np.array([-.045,0,0]); I=mid-C; d=np.linalg.norm(I); I/=d
    a=cam.project(tuple(T),f); b=cam.project(tuple(T+M@np.array([-.08,0,0])),f); w0=cam.project(tuple(T+M@np.array([-.07,.013,0])),f); w1=cam.project(tuple(T+M@np.array([-.07,-.013,0])),f)
    out=[]
    for up in (1,-1):
        for sd in (1,-1):
            n=np.array([.0+ .02,sd*.2,up]); n/=np.linalg.norm(n); N=M@n; g=-(I@N)
            if g<=0: continue
            R=I-2*(I@N)*N; out.append(f"{'+' if up>0 else '-'}z{'+' if sd>0 else '-'}y cos {g:.2f} az {math.degrees(math.atan2(R[1],R[0])):4.0f} el {math.degrees(math.asin(R[2])):4.0f}")
    px=lambda u,v: math.hypot((u[0]-v[0])*1920,(u[1]-v[1])*1080)
    print(f, f"dist {d:.2f} len {px(a,b):4.0f}px wid {px(w0,w1):4.0f}px at {a[0]:.2f},{a[1]:.2f} view az {math.degrees(math.atan2(I[1],I[0])):4.0f} el {math.degrees(math.asin(I[2])):3.0f} |", ' | '.join(out))
