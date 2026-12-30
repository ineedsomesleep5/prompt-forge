"""New tabletop texture seen through the real film camera, laid over the last finished frame. numpy only, no GPU, no Blender. python film_view.py out.jpg"""
import numpy as np, cv2, sys, os
from scipy.ndimage import gaussian_filter as G
H=os.path.dirname(os.path.abspath(__file__)); L=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); SR=lambda x:np.where(x<=.0031308,12.92*x,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055)
CAM={1300:((51.8788,-1.1475,5.7573),28.81,.3771,4.57,-11.06,-179.36),1440:((51.7143,-1.1617,5.7066),28.87,.2176,5.63,-16.02,-176.05)}
C=cv2.imread(H+'/tex/hero_col.png').astype(np.float32)/255; C=L(C[::-1]).astype(np.float32); RS=cv2.imread(H+'/tex/hero_rs.png')[::-1].astype(np.float32)/255; N=C.shape[0]; out=[]
lum=lambda a:a@np.array([.0722,.7152,.2126],np.float32)
for f,(P,lens,foc,fs,pit,yaw) in CAM.items():
    P=np.array(P)-np.array((51.5,-1.2,5.54)); p,y=np.radians([pit,yaw]); F=np.array([np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)]); R=np.cross(F,(0,0,1)); R/=np.linalg.norm(R); U=np.cross(R,F); k=lens/36*1920
    u,v=np.meshgrid(np.arange(1920)+.5,np.arange(1080)+.5); D=F+((u-960)/k)[...,None]*R-((v-540)/k)[...,None]*U; t=np.where(D[...,2]<-1e-4,-P[2]/np.minimum(D[...,2],-1e-4),np.inf); hx,hy=[np.where(np.isfinite(t),P[i]+np.where(np.isfinite(t),t,0)*D[...,i],9) for i in (0,1)]
    on=(np.maximum(np.abs(hx),np.abs(hy))<.38)&np.isfinite(t)
    def pr(q): d=np.asarray(q)-P; z=d@F; return np.stack([960+k*(d@R)/z,540-k*(d@U)/z],-1)
    a=np.linspace(0,6.283,90); hull=np.concatenate([np.stack([r*np.cos(a),r*np.sin(a),0*a+z],1) for r,z in ((.0305,0),(.0445,.108),(.0455,.113))]); hull=hull[(hull-P)@F>.02]; m=np.zeros((1080,1920),np.uint8); cv2.fillConvexPoly(m,cv2.convexHull(pr(hull).astype(np.float32)).astype(np.int32),1)
    old=cv2.imread(H+f'/work/fin/film_{f}.png'); old=old[...,:3].astype(np.float32)/255; ol=L(old).astype(np.float32); ok=on&(cv2.dilate(m,np.ones((9,9)))==0); w=ok.astype(np.float32); s=26
    light=np.stack([G(ol[...,i]*w,s)/(G(w,s)+1e-4) for i in range(3)],-1); mx,my=((hx*1000/760+.5)*N).astype(np.float32),((hy*1000/760+.5)*N).astype(np.float32)
    ss=[cv2.remap(cv2.resize(C,(N>>l,N>>l),interpolation=cv2.INTER_AREA) if l else C,mx/2**l,my/2**l,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for l in range(4)]
    foot=np.where(on,np.minimum(t,9)/k*N/.76/np.maximum(-D[...,2],.05)**.5,1); lv=np.clip(np.log2(np.maximum(foot,1)),0,3); a0=np.zeros_like(ss[0])
    for l in range(4): a0+=ss[l]*np.clip(1-np.abs(lv-l),0,1)[...,None]
    z=np.where(on,t,9); coc=np.abs(z-foc)/z*(lens*1e-3)**2/fs/(foc-lens*1e-3)/.036*1920/2; bl=[a0]+[np.stack([cv2.GaussianBlur(a0[...,i],(0,0),b) for i in range(3)],-1) for b in (1.5,4,10)]; lc=np.interp(coc/1.8,[0,1.5,4,10],[0,1,2,3]); a1=sum(bl[l]*np.clip(1-np.abs(lc-l),0,1)[...,None] for l in range(4))
    ref=np.array([.303,.322,.335])*.72      # mean base colour of the old top, about .24 linear
    new=light*(a1/ref); e=cv2.GaussianBlur(w,(0,0),1.2)[...,None]*w[...,None]; q=ol*(1-e)+new*e; im=(np.clip(SR(q),0,1)*255).astype(np.uint8)
    print(f,'mean level table old %.3f new %.3f'%(lum(ol)[ok].mean(),lum(new)[ok].mean()),'ring px',pr(np.array([(-.086+.0273*np.cos(b),.098+.0273*np.sin(b),0) for b in a])).min(0).round(),pr(np.array([(-.086+.0273*np.cos(b),.098+.0273*np.sin(b),0) for b in a])).max(0).round(),'table px share %.2f'%ok.mean(),'cover mean %.2f'%cv2.remap(RS[...,1],mx,my,cv2.INTER_LINEAR)[ok].mean()); out+=[im,(old*255).astype(np.uint8)]
o=np.vstack([np.hstack(out[:2]),np.hstack(out[2:])]); cv2.imwrite(sys.argv[1],cv2.resize(o,(2000,1125),interpolation=cv2.INTER_AREA),[1,92]); cv2.imwrite(sys.argv[1].replace('.jpg','_1440.jpg'),out[2],[1,93])
