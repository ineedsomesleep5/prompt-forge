"""Generate one-off fired enamel, hair cracks and glass deposits in dial coordinates."""
from pathlib import Path
import numpy as np
import cv2 as cv
import math, random
cv.setNumThreads(2)
out=Path(__file__).resolve().parent/'art'
out.mkdir(exist_ok=True)
R=random.Random(70423)
g=np.random.default_rng(5568)
N=4096
def grain(n,m=None):
    a=g.standard_normal((n,m or n),dtype=np.float32)
    return cv.resize(a,(N,N),interpolation=cv.INTER_CUBIC)
def save(n,mat):
    cv.imwrite(str(out/(n+'.png')),np.clip(mat,0,255).astype(np.uint8),[cv.IMWRITE_PNG_COMPRESSION,2])
def point(u,v):
    return round(N*(.5+u/.76)),round(N*(.5-v/.76))
def aa(arr,x,y,k,j,w,d):
    cv.ellipse(arr,point(x,y),(max(1,int(N*k/.76)),max(1,int(N*j/.76))),R.uniform(-40,40),0,360,d,w,cv.LINE_AA)
def vein(arr,x,y,a,n,w,d,l,branch):
    pts=[]
    for j in range(n):
        pts.append(point(x,y))
        if branch and j>5 and R.random()<.09:
            vein(arr,x,y,a+R.choice([-1,1])*R.uniform(.4,1.45),R.randint(4,22),1,d*.64,l*.63,branch-1)
        a+=R.gauss(0,.24)
        b=a+R.gauss(0,.13)
        x+=math.cos(b)*l*R.uniform(.3,1.7)
        y+=math.sin(b)*l*R.uniform(.3,1.7)
    cv.polylines(arr,[np.int32(pts)],False,int(d),w,cv.LINE_AA)
v=np.linspace(-.38,.38,N,dtype='f')
rad=np.sqrt(v[None,:]**2+v[:,None]**2)
edge=np.clip((rad-.29)/.082,0,1)
cloud=grain(9)*.46+grain(21)*.36+grain(58)*.24+grain(156)*.25+grain(314)*.12+grain(914)*.085
micro=grain(1300)*.56+grain(N)*.44
# stains underneath the crimped joints in the lip, and an old water line at six
stain=np.zeros((N,N),np.uint8)
for x,y,h,w in [(-.214,.30,.116,.006),(-.186,.316,.077,.002),(-.288,.223,.21,.004),(-.299,.214,.176,.002),(.056,.369,.16,.003),(.071,.368,.088,.004),(.182,.32,.122,.004),(.33,.18,.135,.006),(-.05,.011,.079,.0015)]:
    for _ in range(13):
        j=R.gauss(x,w*.9)
        f=h*R.uniform(.09,1.4)
        k=R.uniform(.0002,w*.45)
        cv.ellipse(stain,point(j,y-f*.37),(max(int(k*N/.76),1),int(f*N/.76*.64)),R.uniform(-2,2),0,360,R.randint(10,96),-1,cv.LINE_AA)
wash=cv.GaussianBlur(stain,(0,0),5).astype('f')*.55+stain*.11
tide=np.maximum(0.,(v[:,None]-.301)+.006*cloud)
wash+=np.minimum(tide*470.,27.)+np.where((tide>0)&(tide<.002),19,0)
# fine crazing concentrated near old mounting points and damaged outer edge
crack=stain*0
chips=crack.copy()
for x,y in [(-.198,.288),(-.15,.219),(-.062,.331),(-.242,.074),(-.261,-.151),(.252,-.213),(.224,.194),(.12,-.275),(.046,-.216),(.019,-.011)]:
    for i in range(R.randint(3,6)):
        vein(crack,x,y,i*1.49+R.random(),R.randint(14,68),R.choice([1,1,1,2]),R.uniform(65,200),.0014,2)
    r=R.uniform(.001,.0038)
    for i in range(35):
        k=R.uniform(.18,.79)*r
        aa(chips,R.gauss(x,r*.75),R.gauss(y,r*.71),k,k*.68,-1,233)
for i in range(400):
    a=R.random()*math.tau
    r=.37-R.expovariate(160)
    x,y=math.cos(a)*r,math.sin(a)*r
    if i%6==0:vein(crack,x,y,a+math.pi,R.randint(5,32),1,R.uniform(70,175),.0021,1)
    k=R.expovariate(590)+.0002
    aa(chips,x,y,k,k*.67,-1,R.uniform(110,230))
for i in range(4850):
    aa(chips,R.uniform(-.38,.38),R.uniform(-.38,.38),R.expovariate(3333),R.expovariate(4200),-1,R.uniform(45,217))
chips=cv.GaussianBlur(chips,(3,3),.56).astype('f')+micro*27+cloud*11
etch=crack.astype('f')
rust=cv.GaussianBlur(np.maximum(chips-100,0),(0,0),6)*.39+cv.GaussianBlur(etch,(0,0),4)*.36
base=224+cloud*11+micro*7+grain(15,840)*1.67+grain(N)*2.8-wash-etch*.51-(36+cloud*16)*edge**3.3
pits=np.clip((chips-113)*.035,0,1)
m=np.zeros((N,N,3),np.uint8)
for j,(k,t,b) in enumerate(((-32,1.48,36),(-10,.98,53),(1,.67,82))):
    m[:,:,j]=np.clip((base+k-rust*t)*(1-pits)+(b+16*micro+13*cloud)*pits,0,255)
save('enamel',m)
save('relief',cv.resize(163+cloud*7.3+micro*10-129*pits-etch*.53,(2048,2048),interpolation=cv.INTER_AREA))
del m,base,pits,rust,etch,chips,stain,crack
# hazy crescent of dried condensation, drops leaving tide outlines, stray grit
glass=np.zeros((N,N),np.uint8)
for _ in range(950):
    a=R.uniform(-3.142,3.142)
    r=.37-R.expovariate(15 if R.random()<.8 else 4)
    x,y=r*math.cos(a),r*math.sin(a)
    k=min(.012,R.expovariate(412))
    n=R.randint(17,40)
    phi=R.uniform(-3.14,3.14); theta=R.uniform(2.51,6.28)
    pts=[]
    for i in range(n):
        a=phi+i*theta/n
        scale=k*(1.0+.14*math.sin(a*3+phi)+R.gauss(0,.055))
        pts.append(point(x+scale*math.cos(a),y+scale*math.sin(a)*(1+.18*math.sin(a))))
    cv.polylines(glass,[np.int32(pts)],False,R.uniform(13,76),R.choice([1,2,3]),cv.LINE_AA)
    if R.random()<.16:
        p=point(x,y)
        cv.line(glass,p,(p[0]+R.randint(-3,3),p[1]-R.randint(16,240)),R.randint(17,64),max(int(k*7000),1),cv.LINE_AA)
for _ in range(12950):
    x,y=R.uniform(-.38,.38),R.uniform(-.38,.38)
    k=R.expovariate(2999)+.00009
    aa(glass,x,y,k,k*.73,-1,R.uniform(65,230))
deposits=4+7*cloud+5*micro+glass*.78+edge**3.7*(77+cloud*36+micro*26)+wash*.34
save('fox',cv.resize(deposits,(2048,2048),interpolation=cv.INTER_AREA))
print('MACHINES generated fired-enamel and glass maps',flush=True)
