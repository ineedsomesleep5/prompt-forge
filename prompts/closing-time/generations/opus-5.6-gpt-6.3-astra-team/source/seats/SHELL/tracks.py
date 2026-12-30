"""floor beside the escalators, x 29..42, y -6.5..6.5: R footprints, G walked-in dirt and wall grime, B scrapes and dried water rims. Row 0 = +y"""
import sys,math,random,numpy as np
sys.path.insert(0,r"{{FOLDER}}/common"); import ct
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
N=2048; S=N/13.0; X=lambda x,y:((x-29)*S,(6.5-y)*S); r=random.Random(31); R=np.random.default_rng(31)
def noise(sc,o=4):
    a=np.zeros((N,N));k=1.
    for i in range(o): b=gf(R.normal(size=(N,N)).astype(np.float32),sc/2**i,mode="wrap"); a+=b/b.std()*k; k*=.55
    return a/a.std()
nb,nm,nf=noise(S*.8),noise(S*.16),noise(S*.025,2)
def bez(P,n=400):
    P=np.array(P,float); t=np.linspace(0,len(P)-1,n); i=np.clip(t.astype(int),0,len(P)-2); f=(t-i)[:,None]; q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); a,b,c,d=q[i],q[i+1],q[i+2],q[i+3]
    return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
# footprints: somebody came from the water, went to the doors and later came back
foot=np.zeros((N,N),np.float32)
def sole(x,y,a,left,st):
    im=Image.new("L",(96,96),0); d=ImageDraw.Draw(im); k=96/.42; c=48; f=lambda u,v:(c+v*k,c-u*k)                 # u forward, v to the right
    m=1 if left else -1
    d.polygon([f(.145,-.01*m),f(.125,.036*m),f(.075,.050*m),f(.015,.036*m),f(-.03,.028*m),f(-.03,-.030*m),f(.02,-.044*m),f(.08,-.048*m),f(.125,-.036*m)],fill=255); d.ellipse((*f(-.055,-.034),*f(-.135,.034)),fill=235)
    for q in np.arange(-.13,.14,.017): d.line([f(q,-.06),f(q+.006,.06)],fill=70,width=1)                                         # tread
    im=im.filter(ImageFilter.GaussianBlur(.8)).rotate(math.degrees(a)-90,resample=Image.BICUBIC); s=int(96*S/k); im=im.resize((s,s),Image.LANCZOS); px,py=X(x,y); i,j=int(px-s/2),int(py-s/2)
    if i<0 or j<0 or i+s>N or j+s>N: return
    foot[j:j+s,i:i+s]=np.maximum(foot[j:j+s,i:i+s],np.asarray(im,np.float32)/255*st)
def walk(P,s0,s1,step=.70):
    q=bez(P); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; n=int(L[-1]/step)
    for i in range(n):
        l=(i+.5)*step+r.gauss(0,.03); x,y=np.interp(l,L,q[:,0]),np.interp(l,L,q[:,1]); x2,y2=np.interp(l+.1,L,q[:,0]),np.interp(l+.1,L,q[:,1]); a=math.atan2(y2-y,x2-x); sd=1 if i%2 else -1
        sole(x-math.sin(a)*.085*sd,y+math.cos(a)*.085*sd,a-sd*.10+r.gauss(0,.05),sd>0,(s0+(s1-s0)*i/max(n-1,1))*r.uniform(.8,1.1))
walk([(29.0,-2.5),(31.0,-2.75),(33.6,-2.55),(36.6,-3.0),(39.2,-3.6),(41.2,-3.6)],1.0,.45); walk([(41.1,-4.0),(38.6,-3.9),(36.6,-3.45),(33.2,-3.35),(30.6,-3.9),(29.0,-4.6)],.55,.40)
walk([(29.0,2.6),(31.0,2.9),(33.0,3.5),(33.3,4.0)],.8,.5)
foot*=np.clip(.80+nm*.22+nf*.16,.15,1)
# grime: wall foot, planters, escalator skirt; a trodden lane to the doors
free=np.ones((N,N),bool); im=Image.new("L",(N,N),0); d=ImageDraw.Draw(im); d.rectangle((*X(29,5.95),*X(41.45,-5.95)),fill=255)
for x,y in ct.PALMS[4:]: d.ellipse((*X(x-.52,y+.52),*X(x+.52,y-.52)),fill=0)
d.rectangle((*X(29.6,1.66),*X(42,-1.66)),fill=0); d.rectangle((*X(ct.PHOTOBOOTH[0]-.8,6),*X(ct.PHOTOBOOTH[0]+.8,4.5)),fill=0)
D=np.pad(np.asarray(im)>0,((0,0),(1,0)),constant_values=True); D=edt(D)[:,1:]/S; D=np.maximum(D+nb*.05+nm*.03,0); edge=np.exp(-D/.10)*.75+np.exp(-D/.45)*.45
lane=np.zeros((N,N))
for P,w in (([(29,-2.8),(33,-3.0),(37,-3.3),(41.4,-3.9)],.55),([(29,2.7),(32,3.1),(36,3.0),(41.2,3.9)],.50)):
    q=Image.new("L",(N,N),255); ImageDraw.Draw(q).line([X(*p) for p in bez(P,80)],fill=0); dl=edt(np.asarray(q)>0)/S+nb*.16+nm*.07; lane=np.maximum(lane,1/(1+np.exp((dl-w)/.14)))
grime=np.clip(edge*(.85+nm*.25)+lane*np.clip(.50+nm*.28+nf*.14,0,1)*.75+np.clip(nb*.5-.35,0,1)*.35,0,1)
# scrapes of a dragged cabinet and dried rims
q=Image.new("L",(N,N),0); d=ImageDraw.Draw(q)
for o in (0,.52): p=bez([(41.2,-4.3+o*.6),(39,-4.9+o),(37.3,-5.35+o),(33.6,-5.0+o),(31.2,-4.75+o)],200); d.line([X(*v) for v in p],fill=210,width=2)
scr=np.asarray(q.filter(ImageFilter.GaussianBlur(.7)),np.float32)/255*np.clip(.6+nm*.5,0,1)
rim=np.zeros((N,N))
for x,y,ra in ((34.2,-3.9,.75),(37.9,-2.5,.5),(31.6,-4.4,.42),(38.8,3.3,.7),(31.0,4.2,.45)):
    g=np.hypot((np.arange(N)[None,:]/S+29-x),(6.5-np.arange(N)[:,None]/S-y)*1.25)+nb*.11+nm*.035; rim=np.maximum(rim,np.exp(-((g-ra)/.012)**2)*.8+.30/(1+np.exp((g-ra)/.02)))
out=np.stack([foot,grime,np.clip(np.maximum(scr,rim),0,1)],-1); ok=(np.asarray(im)>0)[...,None]; Image.fromarray((np.clip(out,0,1)*ok*255).astype("uint8")).save("tex/tracks.png"); print("tracks",out.mean((0,1)).round(3))
