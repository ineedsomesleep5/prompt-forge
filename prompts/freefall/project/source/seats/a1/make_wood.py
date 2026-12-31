"""Generate original packed surface data. Run with standard Python and OpenCV.
R = rub-through of black stain, G = satin roughness, B = local relief.
The tile is 6 boards wide by 2.52m, continuous along the board direction.
The wear layer has its own frequency and orientation.
"""
from pathlib import Path
import cv2
import numpy as np
import math, time
from random import Random
cv2.setNumThreads(3)
dir=Path(__file__).resolve().parent
rng=np.random.default_rng(1887)
r=Random(4567)
def field(h,w):
    return rng.standard_normal((h,w),dtype=np.float32)

def sat(x):
    return np.clip(x,0.,1.)

def noise(n,fx,fy):
    a=field(fy,fx)
    a=np.vstack((a[-2:],a,a[:2])) if fy>1 else np.repeat(a,5,axis=0)
    step=np.arange(n,dtype='f')/n
    x=np.broadcast_to(step[None,:]*fx,(n,n))
    y=np.broadcast_to(2.+step[:,None]*fy,(n,n))
    return cv2.remap(a,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

def wood(n=4096):
    start=time.monotonic()
    # Radial cut through growth rings, different pith offset per board.
    X=np.arange(n,dtype='f')[None,:]/n
    Y=np.arange(n,dtype='f')[:,None]/n
    index=np.floor(X*6.).astype('i')
    d=X*6.-index.astype('f')-.5
    u=(d+.075*noise(n,7,5)+.018*noise(n,24,12)+.007*noise(n,65,17)+.002*noise(n,119,45))
    grain_axis=np.array([.38,-.08,-.75,.35,.39,-.55],dtype='f')[index]
    depth=np.array([.50,.28,.73,.13,.36,.76],dtype='f')[index]
    z=depth+.055*noise(n,6,5)+.006*noise(n,37,15)
    knot=np.zeros((n,n),dtype='f')
    for i in range(11):
        j=r.randrange(6)
        x=(j+r.uniform(.15,.88))/6
        y=r.uniform(.11,.89)
        qx=(X-x)/r.uniform(.006,.011)
        qy=(Y-y)/r.uniform(.003,.007)
        qx=qx+.09*qy
        dd=qx*qx+qy*qy
        f=1./(1.+dd*.29)
        u+=qx*f*.091
        knot+=np.exp(-.82*dd)
        z+=.061*f
    # Spring growth and dense latewood, saw lines and open vessels.
    pith=np.sqrt((u+grain_axis)**2+z*z)
    phase=pith*44.+.58*np.sin(pith*51.)+.08*noise(n,91,85)
    rings=np.cos(math.tau*phase)
    late=(.5+.5*rings)**4
    del z,pith,phase,rings
    dark=noise(n,223,36)*.5+noise(n,504,91)*.51+noise(n,924,362)*.3
    # Bend the anisotropic fibre field around the same knots.
    tx=((u-d)*n/6.+X*n).astype('f')
    ty=np.broadcast_to(Y*n,(n,n))
    dark=cv2.remap(dark,tx,ty,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    micro=noise(n,1780,590)
    micro=cv2.remap(micro,tx,ty,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    grain=noise(n,749,31)*.67+noise(n,1391,55)*.46
    grain=cv2.remap(grain,tx,ty,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    vessels=sat((dark+micro*.29+grain*.15-1.)*2.9)
    pits=sat((micro-1.3)*1.6)
    del tx,ty
    wash=noise(n,38,5)*.57+noise(n,184,26)*.41
    edge=sat((np.abs(d)-.442)*17.+wash*.18+noise(n,295,428)*.12)
    rub=wash*.45+noise(n,164,86)*.25+noise(n,12,23)*.48
    sand=field(n,n)
    rub=sat((rub+grain*.37+.15*micro-.88)*.99)+edge*.45
    color=.342-.143*late+.047*grain-.093*dark-.165*vessels+.071*wash+.021*sand+.341*rub-.12*knot
    rough=.38+.11*late-.038*grain+.066*dark+.26*vessels+.064*wash+.016*sand+.174*rub+.088*pits+.1*knot
    height=.554-.121*late+.059*grain-.061*dark-.239*vessels-.091*pits+.021*sand+.074*wash+.022*micro-.026*rub-.178*knot
    # Leave a little vertical structure in old splits and worm checks.
    lines=np.zeros((n,n),dtype='uint8')
    for k in range(980):
        x=r.randrange(n)
        y=r.randrange(n)
        length=int(min(840,r.expovariate(1/79.)))+1
        pts=[]
        for t in np.linspace(0,1,9):
            j=min(n-1,int(y+t*length))
            xx=x-round((u[j,x]-u[y,x])*n/6*.74+r.uniform(-1.4,1.4))
            pts.append((xx,j))
        cv2.polylines(lines,[np.array(pts,'i')],False,r.randint(44,222),r.choices([1,2,3],[54,17,1])[0],cv2.LINE_AA)
    splits=lines.astype('f')/255.
    height-=splits*.4
    color-=splits*.36
    rough+=splits*.32
    data=np.stack([(sat(a)*255).astype('uint8') for a in [height,rough,color]],axis=2)
    cv2.imwrite(str(dir/'black_maple.png'),data,[cv2.IMWRITE_PNG_COMPRESSION,1])
    print('wood',n,'tile mean',data.mean(axis=(0,1)),'time',round(time.monotonic()-start,2),flush=True)

def wear(n=3072):
    # Neutral = 0. Layer has independent 3.21m scale. Castor tracks, scythes
    # from black rubber heels, fine swept scratches and scrape clusters.
    mask=np.zeros((n,n),dtype='uint8')
    blur=np.zeros_like(mask)
    for _ in range(240):
        x,y=r.randrange(n),r.randrange(n)
        t=r.random()*math.tau
        L=min(698.,r.expovariate(.011))+26
        B=min(50.,r.expovariate(.124))+1.
        c,s=math.cos(t),math.sin(t)
        a=r.uniform(-.12,.12)*L
        for k in range(r.randint(1,42)):
            off=r.gauss(0,B*.61)
            t0,t1=sorted(r.uniform(-.5,.5) for _ in range(2))
            pts=[]
            for u in np.linspace(t0,t1,13):
                v=off+a*u*u+r.uniform(-.4,.4)
                pts.append((int(x+u*L*c-v*s),int(y+u*L*s+v*c)))
            cv2.polylines(mask,[np.array(pts,'i')],False,r.randrange(21,191),1,cv2.LINE_AA)
    for _ in range(180):
        x,y=r.randrange(n),r.randrange(n)
        alpha=r.uniform(-180,180)
        rad=r.uniform(28.,535.)
        a=r.uniform(.46,1.1)
        angle=r.uniform(14,80)
        for k in range(r.randint(5,24)):
            q=rad+r.gauss(0,7.)
            cv2.ellipse(blur,(x,y),(int(q),int(a*q)),alpha,r.uniform(-9,9),angle+r.uniform(-4,4),
                     r.randint(15,139),r.randint(1,3),cv2.LINE_AA)
    polish=noise(n,15,13)*.62+noise(n,43,28)*.48+noise(n,124,156)*.3+noise(n,512,634)*.24+field(n,n)*.16
    residue=cv2.GaussianBlur(blur,(0,0),1.8).astype('f')/255.
    powder=sat((field(n,n)-1.97)*1.23)
    chips=sat((noise(n,761,1364)+noise(n,379,384)*.59-2.05)*.99)
    score=sat(mask.astype('f')/255.+.23*chips+.71*powder)
    smear=sat(residue*1.42+polish*.155+.413)
    data=np.stack([(sat(a)*255).astype('uint8') for a in [residue,smear,score]],axis=2)
    cv2.imwrite(str(dir/'stage_wear.png'),data,[cv2.IMWRITE_PNG_COMPRESSION,1])
    print('wear',n,'mean',data.mean(axis=(0,1)),flush=True)
if __name__=='__main__':
    wood()
    wear()

