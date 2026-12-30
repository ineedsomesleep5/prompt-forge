"""Look only at the published camera. Normalized image coordinates, y down."""
from pathlib import Path
import json,sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'common'))
import ct
cam=ct.load("camera.json")["frames"]
def project(f,p):
    row=cam[f-1]
    a,b,c,d=row['quat']
    m=np.array([[1-2*c*c-2*d*d,2*b*c-2*d*a,2*b*d+2*c*a],[2*b*c+2*d*a,1-2*b*b-2*d*d,2*c*d-2*b*a],[2*b*d-2*c*a,2*c*d+2*b*a,1-2*b*b-2*c*c]])
    x,y,z=m.T@(np.array(p)-row['pos'])
    return np.array([.5+x*row['lens']/36/(-z),.5-y*row['lens']/36/(-z)*ct.RES[0]/ct.RES[1],-z])
if __name__=='__main__':
    import drive_chain as d
    for frame in range(d.begin,ct.f(28.8),8):
        ps=[]
        for i in range(0,10):
            x,z,a=d.track(i*.4+.193+d.motion(frame))
            u,v,l=project(frame,(x,ct.ESC_Y_UP+.24,z+.045))
            if 0<u<1 and 0<v<1 and l>0:ps.append((i,round(float(u),2),round(float(v),2),round(.09*ct.RES[0]*cam[frame-1]['lens']/36/l)))
        print(frame,ps)
