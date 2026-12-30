import numpy as np, random, math; from PIL import Image, ImageDraw, ImageFilter
T="tex/"; n=512; r=random.Random(4); g=np.random.default_rng(2); y,x=np.mgrid[:n,:n]; weave=(.9+.1*np.sin(x*np.pi/2)*np.sin(y*np.pi/2))[...,None]*g.normal(1,.05,(n,n,1))
def save(a,name): Image.fromarray(np.clip(np.asarray(a,float)*weave,0,255).astype(np.uint8)).save(T+name)
im=Image.new("RGB",(n,n),(44,52,84)); d=ImageDraw.Draw(im); P=[]
while len(P)<34:
    a,b=r.random()*n,r.random()*n
    if all(min(abs(a-u),n-abs(a-u))**2+min(abs(b-v),n-abs(b-v))**2>62**2 for u,v in P): P.append((a,b))
for a,b in P:
    s=r.uniform(13,21); c=r.choice([(226,208,176),(206,120,110),(214,170,96)]); q=r.random()*6
    for ox in(-n,0,n):
        for oy in(-n,0,n):
            X,Y=a+ox,b+oy
            for k in range(2): t=q+1.5+k*2.4; d.ellipse([X+math.cos(t)*s*1.7-7,Y+math.sin(t)*s*1.7-7,X+math.cos(t)*s*1.7+7,Y+math.sin(t)*s*1.7+7],fill=(92,120,92))
            for k in range(5): t=q+k*1.2566; d.ellipse([X+math.cos(t)*s*.62-s*.5,Y+math.sin(t)*s*.62-s*.5,X+math.cos(t)*s*.62+s*.5,Y+math.sin(t)*s*.62+s*.5],fill=c)
            d.ellipse([X-s*.3,Y-s*.3,X+s*.3,Y+s*.3],fill=(90,60,40))
save(im.filter(ImageFilter.GaussianBlur(.8)),"fab_floral.png")
def band(u): u=u%n/n; return np.where(u<.30,1.,0.)+np.where((u>.40)&(u<.44),.8,0)+np.where((u>.66)&(u<.70),.8,0)
A,B=band(x),band(y); base=np.array([150,58,48.]); dk=np.array([30,34,42.]); li=np.array([196,176,140.]); a=base*(1-.42*(np.minimum(A,1)+np.minimum(B,1))[...,None])+dk*(.42*(np.minimum(A,1)+np.minimum(B,1)))[...,None]; th=((np.abs((x%n)-n*.55)<5)|(np.abs((y%n)-n*.55)<5))[...,None]; save(np.where(th,li*.8,a),"fab_plaid.png")
s=n//8; u,v=(x%s)/s,(y%s)/s; hs=((u<.5)&(v<.5))|((u<.5)&(v>=.5)&(((u-v)*4%1)<.5))|((u>=.5)&(v<.5)&(((u-v)*4%1)<.5)); save(np.where(hs[...,None],np.array([52,44,40.]),np.array([190,172,140.])),"fab_hounds.png"); print("ok")
