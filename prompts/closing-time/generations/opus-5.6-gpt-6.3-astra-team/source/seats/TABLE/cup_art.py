"""Eastlight Coffee cup wrap. Two spot inks (mauve, teal) overprinted on cream stock, misregistered.
U = around the cup (0 = seam), V = up the wall. Writes tex/cup_col.png, cup_ink.png."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, shift
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex'); os.makedirs(OUT,exist_ok=True)
MM=24.0                       # px per mm at mid height
CIRC=2*np.pi*34.0; HT=88.0    # mm
W,H=int(CIRC*MM),int(HT*MM); W-=W%4; H-=H%4
F='{{FONTS}}/'
def new():
    im=Image.new('L',(W,H),0); return im,ImageDraw.Draw(im)
def P(x,y): return (x*MM,H-y*MM)
teal,dt=new(); mauve,dm=new()
rng=np.random.default_rng(7)
CX=[CIRC*.30,CIRC*.80]
B0,B1=9.0,27.5                # teal band
# --- teal band: small overlapping triangles and dots ----------------------------------------
n=44; p=CIRC/n
for i in range(-1,n+1):       # row of teal triangles pointing up, tight, overlapping
    x=i*p
    dt.polygon([P(x-p*.12,B0+2.2),P(x+p*1.12,B0+2.2),P(x+p*.5,B0+8.4)],fill=255)
    dm.polygon([P(x+p*.38,B0+9.8),P(x+p*1.62,B0+9.8),P(x+p*1.0,B0+3.8)],fill=255)   # mauve pointing down, overprints
n2=n*2; q=CIRC/n2
for i in range(n2):
    x=(i+.5)*q
    r=.62 if i%2 else .95
    dt.ellipse([*P(x-r,B0+13.2+r),*P(x+r,B0+13.2-r)],fill=255)
    if i%4==0: dm.ellipse([*P(x-r*.75+.35,B0+13.2+r*.75),*P(x+r*.75+.35,B0+13.2-r*.75)],fill=255)
for y,h,l in ((B0,1.15,'t'),(B0+10.7,.55,'t'),(B0+16.0,1.5,'t'),(B0-1.6,.45,'m')):
    (dt if l=='t' else dm).rectangle([*P(0,y+h),*P(CIRC,y)],fill=255)
TOP=B0+17.5
# --- half sun, seven rays, on separate plates so the fan shape of the blank can be undone ---
band_t,band_m=teal,mauve; teal2,dt=new(); mauve2,dm=new()
R=11.6
for cx in CX:
    dm.pieslice([*P(cx-R,TOP+1.0+R),*P(cx+R,TOP+1.0-R)],180,360,fill=255)
    for k in range(7):
        a=np.radians(180-(12+k*26)); r0,r1=R+2.6,R+(10.6 if k%2==1 else 8.2); w0,w1=.052,.078
        pt=lambda r,t:P(cx+r*np.cos(a+t),TOP+1.0+r*np.sin(a+t))
        dm.polygon([pt(r0,-w0*1.25),pt(r0,w0*1.25),pt(r1,w1),pt(r1,-w1)],fill=255)
    for j,(yy,hh) in enumerate(((2.0,.45),(3.9,.38),(5.9,.30))): dm.rectangle([*P(cx-R-1,TOP+1+yy+hh),*P(cx+R+1,TOP+1+yy)],fill=0)
    f1=ImageFont.truetype(F+'ERASDEMI.TTF',int(10.6*MM)); f2=ImageFont.truetype(F+'ERASDEMI.TTF',int(3.4*MM))
    t='Eastlight'; w=dt.textlength(t,font=f1); y0=H-(TOP+41.5)*MM; dt.text((cx*MM-w/2,y0),t,font=f1,fill=255)
    t='COFFEE'; ls=1.55*MM; ws=[dt.textlength(c,font=f2) for c in t]; x=cx*MM-w/2+.7*MM
    for c,cw in zip(t,ws): dt.text((x,H-(TOP+28.9)*MM),c,font=f2,fill=255); x+=cw+ls
f3=ImageFont.truetype(F+'ERASMD.TTF',int(1.75*MM))
for i,q in enumerate(('8 FL OZ (237 mL)','CAUTION: CONTENTS HOT','UPPER LEVEL FOOD COURT')):
    w=dt.textlength(q,font=f3); dt.text((W-9.5*MM-w,H-(TOP+9-i*2.6)*MM),q,font=f3,fill=255)
def fan(im):
    """artwork is drawn flat; at height y the wall radius differs from the 34 mm the sheet assumes"""
    a=np.asarray(im,np.float32); out=np.zeros_like(a); xs=np.arange(W)
    for y in range(H):
        rr=(28.0+11.2*((H-y)/MM)/87.0)/34.0
        for cx in CX:
            sel=slice(int((cx-CIRC*.24)*MM),min(W,int((cx+CIRC*.2)*MM))); src=cx*MM+(xs[sel]-cx*MM)*rr
            out[y,sel]=np.interp(src,xs,a[y])
    return out
teal=np.maximum(np.asarray(band_t,np.float32),fan(teal2)); mauve=np.maximum(np.asarray(band_m,np.float32),fan(mauve2))
# the wrap was cut a hair out of square: rows climb 0.6 mm from one end to the other, so the band misses itself at the seam
def skew(a):
    ys=np.arange(H); out=np.empty_like(a)
    for x0 in range(0,W,16): out[:,x0:x0+16]=shift(a[:,x0:x0+16],((x0/W-.5)*.6*MM,0),order=1)
    return out
teal,mauve=skew(teal),skew(mauve)
def soft(im,dx,dy,rot,seed):
    a=np.asarray(im,np.float32)/255
    a=gaussian_filter(a,.9); a=shift(a,(dy*MM,dx*MM),order=1,mode='wrap')
    r=np.random.default_rng(seed); n=lambda s:(lambda z:(z-z.mean())/z.std())(gaussian_filter(r.standard_normal((H//2,W//2)).astype(np.float32),s,mode='wrap'))
    up=lambda z:np.asarray(Image.fromarray(z).resize((W,H),Image.BILINEAR))
    edge=np.clip((a-.5+.07*up(n(.8)))*4+.5,0,1)                 # ink edge feathers into the fibres
    mott=1-.022*np.clip(up(n(14)),-1.5,2.5)-.030*np.clip(up(n(1.0)),-1,3)   # mottle, pinholes
    pin=np.clip((up(n(1.4))-3.4)*2,0,1)
    return np.clip(edge*mott*(1-pin*.5),0,1)
T=soft(teal,0,0,0,1); M=soft(mauve,.42,-.30,0,2)            # mauve plate slipped 0.42 mm right, 0.3 down
srgb=lambda h:np.array([(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)],np.float32)
paper=srgb('F1EBDD'); tc=srgb('2C8A8C')/paper; mc=srgb('A9688F')/paper
col=paper[None,None]*(1-T[...,None]*(1-tc))*(1-M[...,None]*(1-mc))
r=np.random.default_rng(3)
# paper stock: faint cloudiness and a few recycled fibres
c=gaussian_filter(r.standard_normal((H//4,W//4)).astype(np.float32),(6,9),mode='wrap'); c=np.asarray(Image.fromarray(c/c.std()).resize((W,H),Image.BICUBIC))
col*=(1+.005*c)[...,None]
fib=Image.new('L',(W,H),0); df=ImageDraw.Draw(fib)
for i in range(1500):
    x,y=r.uniform(0,W),r.uniform(0,H); a=r.uniform(0,6.28); L=r.uniform(.25,1.1)*MM; b=a+r.uniform(-.7,.7)
    df.line([(x,y),(x+L/2*np.cos(a),y+L/2*np.sin(a)),(x+L/2*np.cos(a)+L/2*np.cos(b),y+L/2*np.sin(a)+L/2*np.sin(b))],fill=int(r.uniform(30,130)),width=1)
fb=gaussian_filter(np.asarray(fib,np.float32)/255,.7)*(1-.8*np.maximum(T,M)); col*=(1-.35*fb)[...,None]*np.array([1,1,1],np.float32)
def stain(col):
    """wet coffee drip: a soaked, darker halo beside the drip, darkest at its edge, plus three flecks"""
    import cupgeo as g
    yy=(H-np.arange(H))/MM; xx=np.arange(W)/MM; u0=((g.DRIP_T-g.SEAM)/(2*np.pi))%1*CIRC
    rr=(28.0+11.2*yy/87.0)/34.0; nz=np.random.default_rng(11).standard_normal(H); nz=gaussian_filter(nz,14); nz/=nz.std(); n2=gaussian_filter(np.random.default_rng(12).standard_normal(H),50); n2/=n2.std()
    d=(xx[None]-u0)*rr[:,None]-g.drip_x(yy)[:,None]
    wR=(1.30+.13*nz+.30*n2+.006*(87-yy))[:,None]; wL=(1.22-.12*nz+.26*n2[::-1]+.006*(87-yy))[:,None]
    e=np.where(d>0,d/wR,-d/wL); top=np.clip((yy-g.DRIP_END+3.2)/3.0,0,1)[:,None]
    m=np.clip((1.02-e)*5,0,1)*top; ring=np.exp(-((e-.93)/.09)**2)*top
    for dx,z,rd in ((5.2,70.5,.55),(-4.1,62.0,.34),(6.4,58.2,.27),(3.7,76.9,.22)):
        q=np.hypot((xx[None]-u0)*rr[:,None]-dx,(yy[:,None]-z)*.85)/rd; m=np.maximum(m,np.clip((1-q)*4,0,1)); ring=np.maximum(ring,np.exp(-((q-.85)/.15)**2))
    br=srgb('B98F62')
    return col*(1-m[...,None]*(1-br)*.62)*(1-ring[...,None]*(1-br)*.42)
def save(a,n): Image.fromarray((np.clip(a,0,1)**(1/2.2)*255+.5).astype(np.uint8)).save(OUT+'/'+n)
sl=np.clip(np.arange(W)/MM/.22,0,1); col*=(.62+.38*sl)[None,:,None]        # shadow line right beside the lap edge
save(col,'cup_col.png')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); yy=(H-yy)/MM; xx=xx/MM
rub=np.exp(-(((xx-(CX[1]+13.5))/6.5)**2+((yy-47.5-.25*(xx-CX[1]-13.5))/8.5)**2)**1.6)
r2=np.random.default_rng(21); sk=gaussian_filter(r2.standard_normal((H,W)).astype(np.float32),(2,14)); sk/=sk.std(); rub=np.clip(rub*(.62+.30*sk),0,.92); bare=paper[None,None]*np.array([.93,.91,.88],np.float32)
col=col*(1-rub[...,None])+(col*.35+bare*.65)*rub[...,None]; hero=stain(col); save(hero,'cup_col_hero.png')
Image.fromarray((np.clip(np.maximum(T,M),0,1)*255).astype(np.uint8)).save(OUT+'/cup_ink.png')
Image.open(OUT+'/cup_col_hero.png').resize((W//3,H//3),Image.LANCZOS).save(os.path.join(OUT,'../work/cup_art_preview.png'))
print(W,H)
