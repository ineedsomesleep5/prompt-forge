"""Painted ceiling data generated from analytic cloud banks and cracked lime.
Standard Python, numpy and OpenCV only. No source photographs."""
import cv2
import math
import numpy as np
from random import Random
from pathlib import Path
cv2.setNumThreads(3)
folder=Path(__file__).resolve().parent
seed=1876
rand=Random(seed)
rng=np.random.default_rng(seed)
N=2560

def field(k,m=None):
    a=rng.standard_normal((k,m or k),dtype='f')
    return cv2.resize(a,(N,N),interpolation=cv2.INTER_CUBIC)

def sat(a):return np.clip(a,0.,1.)
def smooth(a):
    t=sat(a)
    return t*t*(3.-2.*t)

def patina():
    scale=N/2048.
    cracks=np.zeros((N,N),dtype='uint8')
    def vein(x,y,theta,length,width,lev):
        bends=rand.randrange(9,30)
        th=theta
        for j in range(bends):
            th=theta*.14+th*.86+rand.uniform(-.635,.635)
            h=rand.uniform(.4,1.66)*length/bends
            u=x+h*math.cos(th)
            v=y+h*math.sin(th)
            cv2.line(cracks,(int(x),int(y)),(int(u),int(v)),rand.randrange(94,234),max(1,int(width*(1-j/bends))),cv2.LINE_AA)
            if lev>0 and rand.random()<.086:
                vein(x,y,th+rand.choice([-1.,1.])*rand.uniform(.68,1.37),length*rand.uniform(.17,.52),1,lev-1)
            x,y=u,v
    for i in range(172):
        vein(rand.randrange(N),rand.randrange(N),rand.random()*math.tau,scale*(31+rand.expovariate(.008)),rand.uniform(.7,3.35),2)
    c=cracks.astype('f')/255.
    crazing=1.-.62*c+.37*np.roll(c,1,axis=0)
    pores=field(1298)+.53*field(540)+.31*field(32)
    stains=field(17)*.046+field(41)*.035+field(138)*.022+pores*.022
    salt=sat((pores-2.2)*2.3)
    return (1.+stains)*crazing*(1.-.27*salt)

def paint():
    y,x=np.mgrid[-1:1:complex(N),-1:1:complex(N)].astype('f')
    r=np.hypot(x,y)
    theta=np.arctan2(y,x)
    # Generous hand modelled lobes, darker smoke from the seats at the outer edge.
    sky=sat(.136+.69*r+.142*np.cos(theta-.9)+field(5)*.056+field(18)*.018)
    img=np.empty((N,N,3),dtype='f')
    for k,(a,b) in enumerate(zip((41,78,98),(132,165,166))):
        img[:,:,k]=a+sky*(b-a)
    def warp():
        return .019*field(17)+.009*field(43)+.0043*field(93)+.0026*field(181)+.0013*field(377)
    tx,ty=x+warp(),y+warp()
    puffs=field(69)*.046+field(188)*.032+field(442)*.017
    brush=field(621,272)*.043+field(1123,578)*.025
    for layer in range(3):
        mass=np.full((N,N),-.6,dtype='f')
        brightness=np.zeros_like(mass)
        # Aerial perspective. Each cumulus is the envelope of a broad bank
        # and smaller lobes along the lit edge, in mirrored radial groups.
        for center, span, depth in (
                 ((.72,.86,.79)[layer],.47,.178),
                 ((.65,.722,.88)[layer],.331,.163),
                 ((.61,.685,.797)[layer],.344,.132),
                 ((.55,.89,.97)[layer],.253,.167),
                 ((.747,.767,.848)[layer],.417,.201)):
            ang=rand.random()*math.tau
            sign=rand.choice([-1,1])
            for lobe in range(14):
                t=(lobe/13-.5)*2
                a=ang+t*span
                dist=center+.052*math.sin(t*5)+sign*t*.129+rand.uniform(-.059,.059)
                u=dist*math.cos(a)
                v=dist*math.sin(a)
                wid=rand.uniform(.057,.163)*math.sqrt(1.-.64*t*t)
                ht=wid*rand.uniform(.57,1.46)
                clip=1.45*max(wid,ht)+.047
                x0=max(0,int(N*(u+1-clip)*.5))
                y0=max(0,int(N*(v+1-clip)*.5))
                x1=min(N,int(N*(u+1+clip)*.5))
                y1=min(N,int(N*(v+1+clip)*.5))
                if x0>=x1 or y0>=y1:continue
                idx=np.s_[y0:y1,x0:x1]
                dx=(tx[idx]-u)/wid
                dy=(ty[idx]-v)/ht
                w=1.-dx*dx-dy*dy
                val=mass[idx]
                # Blend neighbouring lobes while preserving a curved, light-facing rim.
                win=smooth((w-val+.2)/.4)
                light=.524-.37*(dx*math.cos(a+.46)+dy*math.sin(a+.46))+.243*np.sqrt(sat(w))
                brightness[idx]+=(light-brightness[idx])*win
                val[:]=np.maximum(val,w)+.2*win*(1.-win)
        ed=smooth((mass+puffs+.25)/.66)
        light=sat(brightness+puffs+brush+field(26)*.062-.058*layer)
        glint=smooth((light-.56)/.35)
        for k,(shadow,base,sun) in enumerate(zip((87,89,98),(198,163,127),(255,241,206))):
            tint=(shadow*(1-light)+base*light)*(1-glint)+sun*glint
            opacity=ed*(.70+layer*.093)
            img[:,:,k]+=(tint-img[:,:,k])*opacity
    f=patina()
    f*=1.-.32*smooth((r-.72)/.23)-.174*smooth((.269-r)/.19)
    img*=f[:,:,None]
    cv2.imwrite(str(folder/'vault.png'),np.clip(img[:,:,::-1],0,255).astype('uint8'),[cv2.IMWRITE_PNG_COMPRESSION,2])
if __name__=='__main__': paint()
