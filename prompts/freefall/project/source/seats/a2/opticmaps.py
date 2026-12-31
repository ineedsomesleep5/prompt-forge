"""Float texture generators for close-up optics. No downloads, no file dependencies."""
import numpy as np
import bpy

def image(key,fn):
    name='A2_'+key
    im=bpy.data.images.get(name)
    if im: return im
    data=fn()
    h,w=data.shape[:2]
    im=bpy.data.images.new(name,width=w,height=h,float_buffer=True,alpha=True)
    im.colorspace_settings.name='Non-Color'
    rgba=np.ones((h,w,4),np.float32)
    rgba[:,:,:3]=data
    im.pixels.foreach_set(rgba.ravel()); im.update()
    return im

def fingerprint():
    # Millimetres. A few dry droplets, hard inclusions and a broken whorl of skin oil.
    w,h=1024,1792
    rng=np.random.default_rng(1947)
    zz,xx=np.mgrid[:h,:w].astype(np.float32)
    x,z=35*(xx/w-.5),62*(zz/h-.5)
    u=x+8.8;v=z+4.3
    X=.84*u+.54*v+.082*np.sin(v*1.27)+.126*np.sin(u*1.6+.36*v)
    Y=.54*u-.84*v+.218*np.sin(.6*v-.59*u)
    phase=np.hypot(X*1.17+.28*np.sin(Y*.63),Y+.34*np.sin(X*1.13)+.047*X**2)
    phase+=.12*np.sin(.9*X+.6*Y)+.017*np.sin(3*Y+.3*X)
    mask=np.clip((6.6-np.hypot(u*1.28,v))*.35,0,1)
    mask*=np.clip(.36+.21*np.cos(.58*X+1.64*Y)+.29*np.sin(X*.86+2*Y)+.14*np.cos(3*X-Y*2.7)+.12*rng.normal(size=x.shape),0,1)
    grease=np.maximum(0,np.sin(phase*13.5)+.14)**1.33 * mask
    # Traces of wiping with lint and crossing hairline scratches.
    dust=np.zeros_like(grease)
    for _ in range(1700):
        a,b=rng.integers(5,w-5),rng.integers(5,h-5)
        radius=.42+rng.random()**8*1.3
        spot=np.exp(-((xx[b-4:b+5,a-4:a+5]-a)**2+(zz[b-4:b+5,a-4:a+5]-b)**2)/(2*radius**2))
        dust[b-4:b+5,a-4:a+5]+=spot*rng.uniform(.15,1)
    for i in range(21):
        a,b=rng.uniform(-14,14),rng.uniform(-28,28)
        t=rng.uniform(-1.5,1.5);l=rng.uniform(.4,1.95)
        X=(x-a)*np.cos(t)+(z-b)*np.sin(t); Y=(x-a)*np.sin(t)-(z-b)*np.cos(t)
        dust+=np.maximum(0,1-np.abs(Y-.005*X**2)*27)*np.maximum(0,1-np.abs(X)/l)*.22
    return np.stack([np.minimum(1,grease),np.minimum(1,dust),.22*mask],axis=2)

def glints():
    # Equirectangular field of the narrow reflected practicals and gilded contours.
    # Keep real blacks between them. Soft penumbra prevents sparkle aliasing.
    w,h=1536,768
    rng=np.random.default_rng(994)
    rgb=np.zeros((h,w,3),np.float32)
    def spot(x,y,rx,ry,energy,c=(1,.55,.24),soft=.10):
        x=int(x*w);y=int(y*h)
        rx=max(1,rx*w);ry=max(1,ry*h)
        bounds=[max(0,int(x-rx*2.1)),min(w,int(x+rx*2.1)+1),max(0,int(y-ry*2.1)),min(h,int(y+ry*2.1)+1)]
        xa,xb,ya,yb=bounds
        if xb<=xa or yb<=ya: return
        a,b=np.ogrid[ya:yb,xa:xb]
        d=((a-y)/ry)**2+((b-x)/rx)**2
        profile=np.clip((1-d)/soft+.5,0,1)+.064*np.exp(-d*.73)
        rgb[ya:yb,xa:xb]+=profile[...,None]*np.float32(c)*energy
    for k in range(5):
        a=.29+.082*k
        for i in range(55):
            x=(i+.5)/55
            z=a+.014*np.sin(6.28*x*2+.3*k)
            spot(x,z,.005,.0038,rng.uniform(.12,1.1))
            spot(x,z+.017,.0029,.007,rng.uniform(1.6,19),c=(1,.67,.31),soft=.39)
            if k%2==0: spot(x,z-.014,.009,.0023,.68)
    for i in range(70):
        x,y=rng.uniform(.01,.99,2)
        if y<.095 or y>.93: continue
        sz=rng.uniform(.004,.018)
        spot(x,y,sz,sz*2.6,rng.uniform(.85,6.5),rng.choice([(1,.55,.19),(1,.74,.44),(1,.85,.56),(.74,.875,1.0)]),soft=.7)
    for x,y,rx,ry,p,c in [(.21,.56,.01,.25,3.2,(1,.78,.48)),(.091,.41,.017,.092,6,(.85,.93,1)),
                          (.81,.54,.014,.21,4.8,(1,.68,.31)),(.435,.37,.077,.019,2.6,(1,.64,.33)),
                          (.635,.59,.018,.109,6.4,(.94,.985,1)),(.43,.72,.083,.033,3.8,(1,.92,.74))]:
        spot(x,y,rx,ry,p,c,soft=.36)
    return rgb

def caustic():
    """Cookie photographed by the virtual projector. A narrow fold, an overlapping
    plane and a sharp cusp, dispersed by a high-index wedge."""
    n=384
    y,x=np.mgrid[:n,:n].astype(np.float32)/n-.5
    x=x+.042;y=y+.034
    c=np.zeros((n,n,3),np.float32)
    gate=lambda z:np.clip(z,0,1)
    # Six partially overlapping wavelength bands plus broad white core.
    for i,col in enumerate(((1.,.028,.015),(1.,.31,.013),(.82,.83,.025),(.087,.91,.41),(.037,.49,1.),(.211,.074,.89))):
        k=i/5-.5
        d=y-.29*x-.19*x*x+.78*x**3-(.021+.177*(x+.36))*k
        width=.010+.021*(x+.32)
        mask=gate((.335+.108*k-x)*69)*gate((x+.351-k*.034)*42)
        p=np.exp(-np.square(d/width))*mask
        p+=.22*gate((.155-x)*95)*gate((x+.24)*66)*np.exp(-((d-.046+.11*x)/.011)**2)
        p+=.42*gate((.304-x)*81)*gate((x+.183)*55)*np.exp(-((d+.036-.162*x)/.0062)**2)
        c+=p[...,None]*np.array(col)
    white=np.exp(-((y-.29*x-.19*x*x+.78*x**3)/.014)**2)*gate((.147-x)*70)*gate((x+.27)*43)
    c+=white[...,None]*np.float32([.39,.36,.297])
    return c

