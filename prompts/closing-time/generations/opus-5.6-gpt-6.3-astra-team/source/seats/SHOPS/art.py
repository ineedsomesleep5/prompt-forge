"""All printed matter of the shops, drawn in code (PIL, numpy). python art.py <posters|small|carpet|signs>. Everything invented."""
import sys, os, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE=os.path.dirname(os.path.abspath(__file__)); F="{{FONTS}}/"
FT={}
def font(n,s):
    s=int(s); k=(n,s)
    if k not in FT: FT[k]=ImageFont.truetype(F+n,s)
    return FT[k]
def fit(t,n,w,h=9999):
    s=200; b=font(n,s).getbbox(t); return font(n,max(6,min(s*w/(b[2]-b[0]),s*h/(b[3]-b[1]))))
def put(d,t,n,box,fill,anchor="mm",h=None,stroke=0,sf=None):
    x0,y0,x1,y1=box; f=fit(t,n,x1-x0,h or (y1-y0)); d.text(((x0+x1)/2,(y0+y1)/2),t,fill,font=f,anchor=anchor,stroke_width=stroke,stroke_fill=sf); return f
def grad(w,h,*cs):
    y=np.linspace(0,1,h)[:,None]; xs=np.linspace(0,1,len(cs)); a=np.stack([np.interp(y,xs,[c[i] for c in cs]) for i in range(3)],-1); return Image.fromarray(np.broadcast_to(a,(h,w,3)).astype(np.uint8).copy())
def hexc(s): return tuple(int(s[i:i+2],16) for i in (0,2,4))
def rays(im,c,n,col,a0=0,r=2000):
    d=ImageDraw.Draw(im)
    for i in range(n): a=a0+2*math.pi*i/n; b=a+math.pi/n; d.polygon([c,(c[0]+r*math.cos(a),c[1]+r*math.sin(a)),(c[0]+r*math.cos(b),c[1]+r*math.sin(b))],fill=col)
def halftone(im,step=7,k=.25):
    a=np.asarray(im,float); h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; t=.5+.25*(np.cos((x+y)*2*np.pi/step/1.41)+np.cos((x-y)*2*np.pi/step/1.41)); return Image.fromarray(np.clip(a*(1-k+k*2*t[...,None]),0,255).astype(np.uint8))
def hills(d,w,h,y,amp,col,seed):
    r=random.Random(seed); ph=[r.uniform(0,6) for _ in range(4)]; d.polygon([(0,h)]+[(x,y+amp*(math.sin(x/w*5+ph[0])+.5*math.sin(x/w*11+ph[1])+.25*math.sin(x/w*23+ph[2]))) for x in range(0,w+6,6)]+[(w,h)],fill=col)
def skyline(d,w,h,y,col,seed,lit=None):
    r=random.Random(seed); x=0
    while x<w:
        b=r.randint(w//18,w//9); t=y-r.randint(h//40,h//5); d.rectangle([x,t,x+b,h],fill=col)
        if lit:
            for yy in range(int(t)+8,int(y),14):
                for xx in range(x+5,x+b-6,11):
                    if r.random()<.35: d.rectangle([xx,yy,xx+4,yy+6],fill=lit)
        x+=b
def safe(im,p):
    """write beside the target, then swap, so a running render never reads half a picture"""
    im.save(p[:-4]+".part.png"); os.replace(p[:-4]+".part.png",p)
def aged(im,bleach=.6,seed=0,paper=(.93,.90,.82),fold=False,side=None):
    """thirty years of light: magenta and yellow go first, cyan stays. side 'l'/'r' = the edge that faced the skylight"""
    r=np.random.default_rng(seed); a=np.asarray(im.convert("RGB"),float)/255; h,w=a.shape[:2]; cmy=1-a
    k=np.full((h,w),bleach) if side is None else np.broadcast_to(bleach*(.45+.55*(np.linspace(1,0,w) if side=="l" else np.linspace(0,1,w)))[None],(h,w)).copy()
    n=np.asarray(Image.fromarray((r.random((h//64+3,w//64+3))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255; k=np.clip(k+(n-.5)*.18,0,1)
    cmy[...,0]*=1-.38*k; cmy[...,1]*=1-.80*k; cmy[...,2]*=1-.93*k; a=1-cmy; a=a*np.array(paper)*(1-.05*n[...,None]); a=.06+a*.92
    if fold:
        for x in (w//2,): a[:,x-1:x+1]*=.86; a[:,x+1:x+3]*=1.05
        for y in (h//3,2*h//3): a[y-1:y+1]*=.86; a[y+1:y+3]*=1.05
    if r.random()<.6:                                      # water came down from the top or crept up from the foot
        y,x=np.mgrid[:h,:w]; cx,rx=r.uniform(0,w),r.uniform(.15,.5)*w; d=np.hypot((x-cx)/rx,(y-(0 if r.random()<.5 else h))/(r.uniform(.12,.4)*h))+(n-.5)*.5; ring=np.exp(-((d-1)/.05)**2)+.35*np.exp(-((d-.8)/.12)**2); a=a*(1-ring[...,None]*np.array([.10,.17,.27]))*(1-.09*np.clip((1-d)*6,0,1)[...,None]*np.array([.7,1,1.5]))
    a+=r.normal(0,.012,(h,w,1)); return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))

# ---------------------------------------------------------------- posters 512 x 768
W,H=512,768
def tourdates(d,y,col,fnt="ARIALNB.TTF",seed=0,n=5):
    r=random.Random(seed); C=["DAYTON","TULSA","RENO","MOBILE","BOISE","AKRON","FRESNO","TOLEDO","MACON","DULUTH","SPOKANE","PEORIA"]; r.shuffle(C); f=font(fnt,19)
    for i in range(n): d.text((W/2,y+i*22),f"JUNE {3+i*4}   {C[i]}",col,font=f,anchor="mm")
def p_static(i):
    """a theatre curtain with an armchair and a television in front of it"""
    im=Image.new("RGB",(W,H)); x=np.arange(W); c=.45+.32*np.sin(x*.105+.9*np.sin(x*.021))+.12*np.sin(x*.31); y=np.linspace(1,.55,H)[:,None]; a=np.stack([(c[None]*y)*v for v in (196,40,96)],-1); im=Image.fromarray(np.clip(a+14,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    d.rectangle([0,520,W,H],fill=hexc("20122c")); d.rounded_rectangle([150,330,362,500],22,fill=hexc("2a1c18")); d.rounded_rectangle([168,346,310,484],26,fill=hexc("cfe8ec")); r=random.Random(3)
    for _ in range(900): u,v=r.randint(174,302),r.randint(352,476); d.rectangle([u,v,u+3,v+2],fill=r.choice([(40,50,60),(240,250,250),(120,140,150)]))
    for k in range(3): d.ellipse([324,360+k*34,348,384+k*34],fill=hexc("d8b45a"))
    d.line([(230,330),(180,240)],fill=hexc("d8d0c0"),width=4); d.line([(270,330),(330,232)],fill=hexc("d8d0c0"),width=4); d.polygon([(180,500),(196,500),(176,548),(164,548)],fill=hexc("2a1c18")); d.polygon([(316,500),(332,500),(348,548),(336,548)],fill=hexc("2a1c18"))
    put(d,"VELVET STATIC","ERASBD.TTF",(40,572,472,652),(255,228,120)); put(d,"the long distance tour '96","ERASMD.TTF",(110,656,402,692),(255,140,190)); return im
def p_comet(i):
    im=grad(W,H,hexc("10204a"),hexc("6a2a78"),hexc("f0785a"),hexc("ffd08a")); d=ImageDraw.Draw(im); r=random.Random(4)
    for _ in range(120): x,y=r.randint(0,W),r.randint(0,420); s=r.choice([1,1,2,3]); d.ellipse([x,y,x+s,y+s],fill=(255,250,220))
    for k in range(16): d.line([(430-k*2,90+k*3),(60+k*14,330+k*9)],fill=(255,240-k*6,170-k*6),width=5)
    d.ellipse([400,62,460,122],fill=(255,255,235)); hills(d,W,H,560,22,hexc("2a1238"),3)
    d.rectangle([150,470,360,560],fill=hexc("180a24")); d.rectangle([140,460,370,474],fill=hexc("d94f4f"));
    for x in (165,205,245,285,325): d.rectangle([x,500,x+22,548],fill=(255,214,120))
    d.rectangle([392,360,400,560],fill=hexc("180a24")); d.rectangle([352,340,440,400],fill=hexc("4fd0c8")); put(d,"MOTEL","ARIALNB.TTF",(358,346,434,394),(20,10,40)); put(d,"MOTEL COMET","SHOWG.TTF",(40,600,472,680),(255,236,190)); put(d,"\"vacancy\"  out now on cassette and CD","GOTHICB.TTF",(90,692,422,716),(255,190,120)); return im
def p_sun(i):
    im=Image.new("RGB",(W,H),hexc("f2c14e")); rays(im,(256,420),18,hexc("e4572e"),.1); d=ImageDraw.Draw(im); d.ellipse([136,300,376,540],fill=hexc("17313e")); d.ellipse([176,340,336,500],fill=hexc("f2c14e")); d.ellipse([226,390,286,450],fill=hexc("17313e"))
    put(d,"THE NIGHT CLERKS","COOPBL.TTF",(30,40,482,130),hexc("17313e")); put(d,"summer residency","BRUSHSCI.TTF",(120,150,392,205),hexc("17313e")); tourdates(d,610,hexc("17313e"),seed=2); return im
def p_mono(i):
    im=grad(W,H,(38,38,40),(150,150,148),(222,220,214)); d=ImageDraw.Draw(im); hills(d,W,H,560,16,(24,24,26),8)
    for x,h in ((130,190),(205,235),(300,215),(375,180)):      # four people from behind, far away
        y=575; d.ellipse([x-17,y-h,x+17,y-h+42],fill=(16,16,18)); d.polygon([(x-34,y-h+52),(x+34,y-h+52),(x+26,y-h*.42),(x+20,y),(x+4,y),(x,y-h*.35),(x-6,y),(x-22,y),(x-26,y-h*.42)],fill=(16,16,18))
    im=halftone(im,6,.35); d=ImageDraw.Draw(im); put(d,"GLASS","IMPACT.TTF".lower(),(40,40,472,170),(236,232,222)); put(d,"ORCHARD","impact.ttf",(40,180,472,280),(200,46,40)); put(d,"SMALL ROOMS","ARIALNB.TTF",(180,700,332,730),(230,226,216)); return im
def p_shapes(i):
    im=Image.new("RGB",(W,H),hexc("efe6d2")); d=ImageDraw.Draw(im); r=random.Random(i*7); P=[hexc(c) for c in ("1f7a8c","e36397","f4a259","5b2a86","2f3e46","8cb369")]
    for _ in range(26):
        x,y,s=r.randint(-20,W),r.randint(60,560),r.randint(30,120); c=r.choice(P); k=r.randint(0,3)
        if k==0: d.ellipse([x,y,x+s,y+s],fill=c)
        elif k==1: d.polygon([(x,y+s),(x+s/2,y),(x+s,y+s)],fill=c)
        elif k==2: d.line([(x+j*s/6,y+(j%2)*s/4) for j in range(9)],fill=c,width=9)
        else: d.rectangle([x,y,x+s,y+s/4],fill=c)
    d.rectangle([0,590,W,H],fill=hexc("2f3e46")); put(d,"DIAL TONE KIDS","BAUHS93.TTF",(30,605,482,680),hexc("f4a259")); put(d,"please hold","BRUSHSCI.TTF",(150,690,362,745),hexc("e36397")); return im
def p_gravity(i):
    im=grad(W,H,(6,8,20),(18,26,60)); d=ImageDraw.Draw(im); r=random.Random(9)
    for _ in range(200): x,y=r.randint(0,W),r.randint(0,H); d.point((x,y),fill=(200,210,255))
    for k in range(9): s=k*24; d.ellipse([256-200+s*.5,330-200+s,256+200-s*.5,330+200-s],outline=(120+k*14,60+k*12,220-k*6),width=5)
    d.ellipse([206,280,306,380],fill=(240,236,250)); put(d,"SISTER GRAVITY","AGENCYB.TTF",(40,590,472,680),(240,236,250)); put(d,"T H E   P U L L","AGENCYR.TTF",(170,694,342,724),(170,140,240)); return im
def film(title,tag,style,seed,cols):
    im=grad(W,H,*[hexc(c) for c in cols]); d=ImageDraw.Draw(im); r=random.Random(seed)
    if style=="ferry":
        d.ellipse([300,110,420,230],fill=(255,244,214)); d.rectangle([0,430,W,H],fill=hexc(cols[0]))
        for k in range(30): y=436+k*7; x=360+r.randint(-26,26); w=70-k; d.line([(x-w/2,y),(x+w/2,y)],fill=(255,226,170),width=3)
        d.polygon([(70,430),(330,430),(300,470),(100,470)],fill=(12,10,16)); d.rectangle([120,392,280,430],fill=(12,10,16)); d.rectangle([180,360,240,392],fill=(12,10,16)); d.rectangle([200,320,214,362],fill=(12,10,16))
        for x in range(130,275,20): d.rectangle([x,402,x+10,414],fill=(255,206,110))
    elif style=="road":
        d.polygon([(0,H),(W,H),(270,400),(246,400)],fill=(30,26,34));
        for k in range(8): t=(k/8)**2; y=410+t*330; d.polygon([(256-2-t*9,y),(260+t*9,y),(260+t*12,y+8+t*34),(255-t*12,y+8+t*34)],fill=(240,210,90))
        d.rectangle([176,300,336,404],fill=(18,14,20)); d.rectangle([160,286,352,304],fill=(190,40,40)); d.rectangle([222,326,290,376],fill=(255,220,130)); d.ellipse([246,336,268,358],fill=(18,14,20)); d.rectangle([242,356,272,376],fill=(18,14,20))
    elif style=="snow":
        hills(d,W,H,470,26,(210,222,232),2); hills(d,W,H,560,18,(238,242,246),5)
        for x in range(20,W,52): y=470+r.randint(-14,24); s=r.randint(40,90); d.polygon([(x,y),(x+s*.25,y-s),(x+s*.5,y)],fill=(26,42,52))
        d.polygon([(250,560),(262,520),(274,560)],fill=(170,30,30)); d.ellipse([255,508,269,522],fill=(40,30,30))
        for _ in range(240): x,y=r.randint(0,W),r.randint(0,H); s=r.choice([2,2,3,5]); d.ellipse([x,y,x+s,y+s],fill=(250,252,255))
    elif style=="robot":
        rays(im,(256,360),14,hexc(cols[1]),.2); d.rounded_rectangle([160,220,352,400],26,fill=(196,204,204),outline=(30,40,50),width=8); d.ellipse([190,270,244,324],fill=(255,240,140),outline=(30,40,50),width=7); d.ellipse([268,270,322,324],fill=(255,240,140),outline=(30,40,50),width=7); d.rounded_rectangle([206,346,306,372],8,fill=(30,40,50)); d.line([(256,220),(256,170)],fill=(30,40,50),width=8); d.ellipse([240,146,272,178],fill=(220,60,50)); d.rounded_rectangle([130,410,382,560],20,fill=(150,166,170),outline=(30,40,50),width=8)
        for k in range(4): d.ellipse([170+k*46,440,196+k*46,466],fill=[(220,60,50),(250,200,60),(70,170,120),(60,120,200)][k])
    elif style=="heart":
        for k in range(12): s=1-k/13; d.polygon([(256+s*200*16*math.sin(t)**3/17,330-s*200*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17) for t in np.linspace(0,6.28,60)],fill=tuple(int(a+(b-a)*k/12) for a,b in zip(hexc(cols[0]),hexc(cols[-1]))))
        d.rectangle([236,300,276,420],fill=(20,14,22)); d.ellipse([222,240,290,306],fill=(20,14,22))
    elif style=="city":
        skyline(d,W,H,560,(14,12,24),seed,(255,214,120)); d.rectangle([0,556,W,H],fill=(14,12,24)); d.polygon([(256,120),(236,560),(276,560)],fill=(250,230,150)); d.ellipse([230,96,282,148],fill=(255,250,220))
    im=photo(im,seed); a=np.asarray(im,float); yy=np.arange(H)[:,None,None]; a=a*(1-np.clip((yy-520)/150,0,1)*.94); im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im)          # the picture sinks into black, title on top
    put(d,title,r.choice(["TCCEB.TTF","FRAHV.TTF","BRITANIC.TTF","ROCKEB.TTF"]),(28,612,484,678),(244,236,214)); put(d,tag,"ARIALNI.TTF",(70,684,442,706),(206,196,176)); billing(d,seed); d.text((W-18,18),"HOME VIDEO",(230,90,70),font=font("ARIALNB.TTF",15),anchor="ra"); return margin(im) if seed%2 else im
def travel(name,cols,k):
    im=grad(W,H,*[hexc(c) for c in cols[:3]]); d=ImageDraw.Draw(im)
    d.ellipse([300,120,400,220],fill=(255,246,214))
    if k==0:                                                # the beach
        d.rectangle([0,390,W,520],fill=hexc("2a9db0"));
        for y in range(396,520,10): d.line([(random.Random(y).randint(0,200),y),(random.Random(y+1).randint(260,W),y)],fill=(150,222,222),width=2)
        d.polygon([(0,H),(0,560),(180,506),(W,540),(W,H)],fill=hexc("f0d9a4")); pts=[(90+18*math.sin(t*1.3),600-t*70) for t in np.linspace(0,5,20)]; d.line(pts,fill=hexc("6b4a2c"),width=16); c=pts[-1]
        for a in range(-20,221,30): q=[(c[0]+s*150*math.cos(math.radians(a)),c[1]-s*110*math.sin(math.radians(a))+s*s*120) for s in np.linspace(0,1,9)]; d.line(q,fill=hexc("1f6b43"),width=12)
        d.polygon([(320,600),(430,640),(420,650),(310,612)],fill=hexc("d8483e")); d.polygon([(330,560),(340,556),(352,620),(342,622)],fill=hexc("d8483e"))
    else: hills(d,W,H,470,70,hexc("7d8fb0"),k); hills(d,W,H,540,34,hexc("4c6a5b"),k+3); hills(d,W,H,620,20,hexc("2f4a3c"),k+5)
    put(d,name,"HARLOWSI.TTF" if k==0 else "BERNHC.TTF",(50,30,462,110),(255,250,236)); put(d,"FROM $299 *","TCCB____.TTF",(150,690,362,740),(255,250,236)); return im
def fashion(k):
    """studio portrait: wide hat over the eyes, one side of the face in the dark"""
    BG=[("e4d6ca","b98f86"),("d5dade","7f8c99"),("ecdcbc","a8563c"),("d6cad8","7d5d7c")][k]; coat=[(58,44,52),(30,34,44),(96,40,34),(70,40,72)][k]; hat=[(34,26,30),(196,188,176),(40,26,24),(48,30,52)][k]; S=2; w,h=W*S,H*S
    im=grad(w,h,hexc(BG[0]),hexc(BG[1])); cx=w*(.50,.46,.54,.50)[k]; u=S*(1.0,1.12,.94,1.05)[k]; y0=(300,330,310,290)[k]*S; sk=(222,176,150); L=Image.new("L",(w,h),0)
    def lay(col,f,blur=0):
        m=Image.new("L",(w,h),0); f(ImageDraw.Draw(m)); m=m.filter(ImageFilter.GaussianBlur(blur)) if blur else m; im.paste(col,(0,0),m)
    P=lambda pts:[(cx+x*u,y0+y*u) for x,y in pts]
    lay(tuple(int(v*.72) for v in sk),lambda d:d.polygon(P([(-34,70),(36,70),(46,190),(90,232),(-92,232),(-44,190)]),fill=255),2)
    lay(coat,lambda d:d.polygon(P([(-250,520),(-206,300),(-150,246),(-60,206),(-8,300),(6,300),(62,206),(150,246),(208,300),(250,520)]),fill=255),2); lay(tuple(int(v*.6) for v in coat),lambda d:d.polygon(P([(-60,206),(-104,262),(-34,380),(0,300)]),fill=255),2); lay(tuple(int(v*1.35) for v in coat),lambda d:d.polygon(P([(62,206),(108,262),(30,380),(2,300)]),fill=255),3)
    lay(sk,lambda d:d.polygon(P([(74*math.cos(t)*(1-.24*max(0,math.sin(t))),100*math.sin(t)) for t in np.linspace(0,6.28,70)]),fill=255),1.5)
    lay(tuple(int(v*.50) for v in sk),lambda d:d.polygon(P([(-80,-90),(-4,-90),(2,30),(-10,44),(2,60),(-6,100),(-40,96),(-80,20)]),fill=235),9); lay((120,72,60),lambda d:d.polygon(P([(-8,34),(14,34),(4,41)]),fill=200),3)
    lay((150,26,34),lambda d:(d.polygon(P([(-24,62),(-8,55),(0,59),(8,55),(25,62),(0,65)]),fill=255),d.polygon(P([(-23,63),(0,66),(24,63),(10,76),(-9,76)]),fill=255)),1.5); lay((228,120,118),lambda d:d.ellipse([cx+2*u,y0+67*u,cx+13*u,y0+72*u],fill=190),2)
    a=math.radians((-13,9,-8,14)[k]); E=lambda rx,ry,ox,oy:[(ox+rx*math.cos(t)*math.cos(a)-ry*math.sin(t)*math.sin(a),oy+rx*math.cos(t)*math.sin(a)+ry*math.sin(t)*math.cos(a)) for t in np.linspace(0,6.28,80)]
    lay(tuple(int(v*.34) for v in sk),lambda d:d.polygon(P(E(96,38,0,-14)),fill=230),12); lay(hat,lambda d:d.polygon(P(E(92,84,-4,-92)),fill=255),2); lay(tuple(int(v*.62) for v in hat),lambda d:d.polygon(P(E(214,46,0,-52)),fill=255),2); lay(hat,lambda d:d.polygon(P(E(212,38,0,-60)),fill=255),2); lay(tuple(min(255,int(v*1.5)+14) for v in hat),lambda d:d.polygon(P(E(150,12,40,-78)),fill=120),14)
    b=np.asarray(im,float); x=np.linspace(-1,1,w)[None,:,None]; y=np.linspace(-1,1,h)[:,None,None]; b=b*(1-.20*np.clip(-x,0,1))*(1.06-.30*(x*x*.6+y*y*.7)); im=Image.fromarray(np.clip(b,0,255).astype(np.uint8)).resize((W,H),Image.LANCZOS); im=photo(im,20+k,.0); d=ImageDraw.Draw(im)
    put(d,"MARLOWE & VINE","PERTIBD.TTF",(60,30,452,78),(250,246,238)); put(d,["summer in linen","the slip dress","office hours","soft tailoring"][k],"PERI____.TTF",(130,712,382,742),(250,246,238)); return im
def photo(im,seed,cloud=.22):
    """airbrush glow round the lights, uneven air, grain, vignette: a printed photograph instead of a flat drawing"""
    a=np.asarray(im,float)/255; h,w=a.shape[:2]; g=np.random.default_rng(seed+900); lum=a.max(2); hot=Image.fromarray((np.clip((lum-.72)/.28,0,1)[...,None]*a*255).astype(np.uint8)); b=np.asarray(hot.filter(ImageFilter.GaussianBlur(26)),float)/255*.55+np.asarray(hot.filter(ImageFilter.GaussianBlur(7)),float)/255*.35; a=1-(1-a)*(1-np.clip(b,0,1))
    n=sum(np.asarray(Image.fromarray((g.random((h//q+3,w//q+3))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255*k for q,k in ((170,.5),(70,.3),(28,.2)))[...,None]; a=a*(1-cloud*.5+cloud*n); y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j]; a*=(1.03-.24*np.clip(x*x*.55+y*y*.45,0,1.2))[...,None]
    a=np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)),float)/255; a+=g.normal(0,.035,(h,w,1))*(.35+a.mean(2,keepdims=True)*(1-a.mean(2,keepdims=True))*3); return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
def billing(d,seed,y=722,col=(196,188,170)):
    """the block of tiny names nobody reads; all made up"""
    r=random.Random(seed); A=["ORLEN","TESS","WARD","IDA","CAL","MIRA","JUNE","ABEL","NORA","EZRA"]; B=["VASKERY","MARROWBY","PELLTON","QUILLER","DRESSICK","HOLLOWAIN","TARNSWORTH","BRINDLEY","OSTERLUND","CAVEROCK"]; K=["A LANTERNFISH PICTURE","WITH","MUSIC BY","EDITED BY","WRITTEN BY","PHOTOGRAPHED BY","DIRECTED BY"]
    for q in range(3): d.text((W/2,y+q*13)," ".join(f"{r.choice(K)}  {r.choice(A)} {r.choice(B)}" for _ in range(3-(q==2))),col,font=font("TCCB____.TTF",12),anchor="mm")
def margin(im,m=16,col=(236,230,216)): o=Image.new("RGB",im.size,col); o.paste(im.resize((im.width-2*m,im.height-2*m-6),Image.LANCZOS),(m,m)); return o
POST=[("static",lambda:p_static(1)),("comet",lambda:p_comet(1)),("clerks",lambda:p_sun(1)),("orchard",lambda:p_mono(1)),("dialtone",lambda:p_shapes(3)),("gravity",lambda:p_gravity(1)),("parade",lambda:p_shapes(11)),("comet2",lambda:p_comet(2)),
 ("f_ferry",lambda:film("MIDNIGHT FERRY","The last boat never left.","ferry",1,("0e1830","2e3f78","c86a7a","ffc890"))),("f_toll",lambda:film("THE LAST TOLLBOOTH","Exact change. No questions.","road",2,("20122c","84304a","f08a4a","ffd68a"))),("f_snow",lambda:film("SNOWBLIND COUNTY","Everybody knows. Nobody talks.","snow",3,("5a7890","a8bccb","dfe8ee"))),("f_robot",lambda:film("MY ROBOT SUMMER","He came with batteries.","robot",4,("4fb0a8","f4c95d","ee7b52"))),("f_heart",lambda:film("LOVE, RETURN TO SENDER","A comedy by mail.","heart",5,("f4b6c2","e0607e","8a1f4a"))),("f_city",lambda:film("THE LAMPLIGHTER'S ALIBI","One night. One witness. No bulb.","city",6,("0c1440","4a2c6c","d06a50"))),("f_road2",lambda:film("COUNTY LINE BLUES","Four friends and a hearse.","road",7,("184a5a","4fa6a0","f0c070"))),("f_city2",lambda:film("ELEVATOR TO NOVEMBER","Going down?","city",8,("3a1020","a03040","f0a050"))),
 ("t_beach",lambda:travel("Costa Perla",("4ab4d8","a8e0e4","ffe6c0"),0)),("t_alps",lambda:travel("ALPENTAL",("5a8ccc","b8d4ee","f4e8d0"),2)),("t_isle",lambda:travel("ISLE OF KERRO",("e88a5a","f4c490","fbe8cc"),4)),("fa0",lambda:fashion(0)),("fa1",lambda:fashion(1)),("fa2",lambda:fashion(2)),("fa3",lambda:fashion(3)),("shapes3",lambda:p_shapes(23))]
def pack(items,cw,ch,cols,name,bg=(40,36,32)):
    rows=math.ceil(len(items)/cols); im=Image.new("RGB",(cw*cols,ch*rows),bg); R={}
    for i,(n,p) in enumerate(items):
        x,y=i%cols*cw,i//cols*ch; im.paste(p.resize((cw,ch),Image.LANCZOS) if p.size!=(cw,ch) else p,(x,y)); e=1.0; R[n]=[(x+e)/im.width,1-(y+ch-e)/im.height,(x+cw-e)/im.width,1-(y+e)/im.height]
    safe(im,f"{HERE}/tex/{name}.png"); json.dump(R,open(f"{HERE}/tex/{name}.json","w")); print(name,im.size,len(items)); return im
def posters():
    r=random.Random(5); it=[(n,aged(photo(f(),i+40,.12) if n[0] not in "fd" and not n.startswith("fa") else f(),r.uniform(.68,1.0) if n[0]!="f" else r.uniform(.45,.85),i,fold=r.random()<.5,side=r.choice("lr"))) for i,(n,f) in enumerate(POST)]; pack(it,512,768,8,"posters").resize((1024,576)).save(HERE+"/test/posters.jpg")

# ---------------------------------------------------------------- small print
A1="COLD HARBOR PIANO CASINO MOTH TIDAL VELVET PAPER ECHO LEMON RADIO GRANITE HOLLOW SUNDAY MARBLE NEON TIN COPPER WINTER ORBITAL".split(); A2="WAGON FICTION PARADE LETTERS SIGNAL GARDEN SOCIETY MACHINE HOTEL WEATHER BROTHERS CLUB THEORY ENGINE CHOIR PILOTS".split(); FN=["impact.ttf","COOPBL.TTF","ERASBD.TTF","BAUHS93.TTF","GOTHICB.TTF","ROCKEB.TTF","BRUSHSCI.TTF","AGENCYB.TTF","BERNHC.TTF","TCCEB.TTF","FTLTLT.TTF","ELEPHNT.TTF","PERTIBD.TTF","BROADW.TTF"]
def cover(i,w,h,tape=False):
    r=random.Random(1000+i); base=[r.choice(["1f3b4d","7a1f3d","e0a030","2f6f5f","d9d0bc","18181c","b8452e","4a3a78","88a8b8","e8c8c0"]) for _ in range(3)]; im=grad(w,h,*[hexc(c) for c in base[:r.randint(1,3)]*2]); d=ImageDraw.Draw(im); k=r.randint(0,6); fg=r.choice([(245,238,220),(250,210,90),(20,20,26),(230,80,70)]); m=min(w,h)
    if k==0:
        for j in range(7,0,-1): s=j*m*.055; d.ellipse([w/2-s,h*.55-s,w/2+s,h*.55+s],fill=hexc(r.choice(base)) if j%2 else fg)
    elif k==1: hills(d,w,h,h*.6,h*.05,hexc(base[1]),i); hills(d,w,h,h*.75,h*.03,fg,i+1); d.ellipse([w*.6,h*.2,w*.8,h*.2+w*.2],fill=fg)
    elif k==2: rays(im,(w*r.random(),h*.6),r.randint(8,20),hexc(base[2]),r.random())
    elif k==3: skyline(d,w,h,int(h*.8),(16,14,20),i,(250,214,120))
    elif k==4:
        for j in range(12): d.rectangle([w*j/12,h*.3,w*(j+.55)/12,h*(.45+.45*r.random())],fill=fg)
    elif k==5: x=w*.5; d.ellipse([x-m*.13,h*.32,x+m*.13,h*.32+m*.30],fill=(24,20,26)); d.polygon([(x-m*.34,h),(x-m*.22,h*.66),(x-m*.06,h*.58),(x+m*.06,h*.58),(x+m*.22,h*.66),(x+m*.34,h)],fill=(24,20,26))
    else:
        for j in range(9): x,y,s=r.random()*w,h*.3+r.random()*h*.5,m*r.uniform(.05,.2); d.rectangle([x,y,x+s,y+s],fill=hexc(r.choice(base)),outline=fg)
    d=ImageDraw.Draw(im); t=f"{r.choice(A1)} {r.choice(A2)}"; put(d,t,r.choice(FN),(w*.06,h*.04,w*.94,h*.20),fg if k!=2 else (20,20,26));
    if tape: d.rectangle([0,h*.90,w,h],fill=(20,20,24)); put(d,r.choice(["COMEDY","DRAMA","HORROR","FAMILY","ACTION"]),"ARIALNB.TTF",(w*.2,h*.915,w*.8,h*.985),(240,220,90))
    return aged(im,r.uniform(.2,.85),i,side=r.choice(["l","r",None]))
def hand(d,xy,t,s,col=(30,34,70),n="segoeprb.ttf"):
    try: f=font(n,s)
    except OSError: f=font("comic.ttf",s)
    d.text(xy,t,col,font=f,anchor="mm")
def small():
    it=[(f"cd{i}",cover(i,256,256)) for i in range(48)]; pack(it,256,256,8,"covers"); it=[(f"vhs{i}",cover(200+i,256,448,True)) for i in range(24)]; pack(it,256,448,8,"vhs")
    S=[]
    def card(n,f,w=512,h=256,bg=(238,230,206),bl=.35,seed=None): im=Image.new("RGB",(w,h),bg); f(ImageDraw.Draw(im),w,h,im); S.append((n,aged(im,bl,seed if seed is not None else len(S)+50).resize((512,256),Image.LANCZOS)))
    for g in ("ROCK A-F","ROCK G-M","ROCK N-Z","JAZZ","SOUL","COUNTRY","IMPORTS","NEW!","USED $3","SOUNDTRACKS"): card("g_"+g,lambda d,w,h,im:(hand(d,(w/2,h*.45),g,96 if len(g)<6 else 74 if len(g)<8 else 60 if len(g)<9 else 52),d.line([(60,h*.78),(w-70,h*.74)],fill=(190,40,50),width=6)))
    for p in ("$2","$5","$9.99","50% OFF","70% OFF","LAST ONE","2 for $1","AS IS"): card("p_"+p,lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(244,206,60)),d.rectangle([10,10,w-10,h-10],outline=(200,40,36),width=10),put(d,p,"ARIBLK.TTF".lower(),(46,40,w-46,h-40),(200,40,36))),bl=.55)
    card("bekind",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(32,96,120)),put(d,"BE KIND","COOPBL.TTF",(40,24,w-40,130),(250,236,200)),put(d,"please rewind your tape","BRUSHSCI.TTF",(60,146,w-60,220),(246,200,90))),bl=.2)
    card("returns",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(20,40,70)),put(d,"RETURNS","ARIALNB.TTF",(60,40,w-60,150),(240,236,220)),put(d,"after hours drop here","ARIALN.TTF",(100,170,w-100,215),(150,200,220))),bl=.2)
    card("open",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(170,30,36)),put(d,"CLOSED","ROCKEB.TTF",(50,50,w-50,206),(246,238,220))),bl=.4)
    card("hours",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(24,26,30)),[d.text((40 if a==0 else w-40,30+i*34),x,(226,220,200),font=font("ARIALN.TTF",30),anchor="lt" if a==0 else "rt") for i,r_ in enumerate((("STORE HOURS",""),("Mon - Fri","10 - 9"),("Saturday","10 - 9"),("Sunday","12 - 6"),("Sat June 29","LAST DAY"))) for a,x in enumerate(r_)]),bl=.1)
    card("closing",lambda d,w,h,im:(hand(d,(w/2,60),"Closing for good",52),hand(d,(w/2,125),"Saturday June 29",46),hand(d,(w/2,195),"Thank you Eastlight!",44,(160,30,60))),bl=.3)
    card("staff",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(60,64,66)),put(d,"EMPLOYEES ONLY","ARIALNB.TTF",(40,80,w-40,176),(232,228,214))),bl=.1)
    card("tokens",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(38,20,80)),put(d,"4 TOKENS $1","BAUHS93.TTF",(30,30,w-30,140),(255,160,40)),put(d,"no refunds   no cash value","ARIALNB.TTF",(70,170,w-70,214),(120,240,150))),bl=.15)
    card("prizes",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(26,90,60)),put(d,"PRIZES","SHOWG.TTF",(50,30,w-50,170),(255,214,70)),put(d,"50 tickets and up","ARIALNB.TTF",(110,184,w-110,226),(240,236,220))),bl=.2)
    card("sale",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(214,54,48)),put(d,"SALE","impact.ttf",(50,26,w-50,h-26),(248,240,220))),bl=.5)
    card("listen",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(18,18,22)),put(d,"LISTEN HERE","ERASBD.TTF",(30,30,w-30,120),(230,70,160)),put(d,"1  VELVET STATIC      2  THE NIGHT CLERKS","ARIALN.TTF",(40,150,w-40,190),(220,216,204)),put(d,"3  GLASS ORCHARD","ARIALN.TTF",(160,200,w-160,232),(220,216,204))),bl=.1)
    card("strip",lambda d,w,h,im:[(d.rectangle([12+i*125,20,12+i*125+112,h-20],fill=(150+i*8,146+i*6,140)),d.polygon([(12+i*125,h-20),(12+i*125,90),(40+i*125,24),(90+i*125,24),(124+i*125,90),(124+i*125,h-20)],fill=(70,60,66)),d.ellipse([50+i*125,150,86+i*125,186],fill=(120,110,104))) for i in range(4)],bl=.4)
    card("poses",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(240,232,210)),put(d,"4 POSES","BRITANIC.TTF",(40,20,w-40,130),(190,40,50)),put(d,"$2.00","BRITANIC.TTF",(150,140,w-150,236),(20,70,110))),bl=.35)
    card("receipt",lambda d,w,h,im:([d.text((30,16+i*24),t,(70,64,110),font=font("cour.ttf",22)) for i,t in enumerate(("GROOVE ORBIT  EASTLIGHT MALL","06/29/96        8:51 PM","CASS  USED         1.00","CASS  USED         1.00","CD    CLEARANCE    2.00","TAX                 .24","TOTAL              4.24","CASH               5.00","CHANGE              .76"))]),bg=(244,240,226),bl=.1)
    card("everything",lambda d,w,h,im:(d.rectangle([0,0,w,h],fill=(250,242,216)),))
    pack(S,512,256,8,"small").save(HERE+"/test/small.jpg"); Image.open(HERE+"/tex/covers.png").resize((1024,768)).save(HERE+"/test/covers.jpg"); Image.open(HERE+"/tex/vhs.png").resize((1024,672)).save(HERE+"/test/vhs.jpg")
def signs():
    """long banner and light-box faces, each its own strip of 2048 x 256 in one atlas"""
    S=[]; w,h=2048,256
    def strip(n,f,bl=.4,seed=0): im=Image.new("RGB",(w,h),(240,232,210)); f(ImageDraw.Draw(im),im); S.append((n,aged(im,bl,seed+300)))
    strip("emg",lambda d,im:(d.rectangle([0,0,w,h],fill=(206,38,34)),put(d,"EVERYTHING MUST GO","impact.ttf",(70,22,w-70,h-22),(252,238,120))),.42)
    strip("shoes",lambda d,im:([d.rectangle([0,i*52,w,i*52+52],fill=hexc(c)) for i,c in enumerate(("6b3a2a","b4593c","e09a4a","f0cf80","f4ead0"))],put(d,"SOLE PARADE","BRITANIC.TTF",(500,34,w-500,h-34),(250,244,226),stroke=6,sf=(60,30,24))),.35,1)
    strip("travel",lambda d,im:(d.rectangle([0,0,w,h],fill=(36,96,156)),d.ellipse([60,28,260,228],fill=(130,200,220)),d.polygon([(200,60),(420,30),(400,52),(280,92)],fill=(250,246,236)),put(d,"FARAWAY TRAVEL","GILSANUB.TTF",(470,50,w-90,h-50),(250,246,236))),.5,2)
    strip("drug",lambda d,im:(d.rectangle([0,0,w,h],fill=(244,238,222)),d.ellipse([60,18,280,238],fill=(190,30,36)),put(d,"Rx","GOUDOSB.TTF",(100,60,240,200),(250,246,236)),put(d,"BRANDT DRUG","FRAHV.TTF",(380,40,w-120,h-40),(24,60,120))),.45,3)
    strip("foto",lambda d,im:(d.rectangle([0,0,w,h],fill=(250,196,40)),d.rectangle([0,190,w,h],fill=(200,40,40)),put(d,"ONE HOUR FOTO","ARIALNB.TTF",(120,18,w-120,180),(30,40,110))),.5,4)
    strip("optic",lambda d,im:(d.rectangle([0,0,w,h],fill=(228,238,232)),d.ellipse([70,60,210,200],outline=(20,90,90),width=20),d.ellipse([250,60,390,200],outline=(20,90,90),width=20),d.line([(205,110),(255,110)],fill=(20,90,90),width=18),put(d,"SECOND LOOK OPTICAL","GOTHICB.TTF",(470,60,w-70,h-60),(20,90,90))),.4,5)
    strip("books",lambda d,im:(d.rectangle([0,0,w,h],fill=(36,58,46)),put(d,"PAGE & LANTERN","GOUDOSB.TTF",(260,40,w-260,h-40),(222,186,110))),.35,6)
    strip("lost",lambda d,im:(d.rectangle([0,0,w,h],fill=(240,232,210)),put(d,"LOST AND FOUND","STENCIL.TTF",(300,40,w-300,h-40),(60,50,46))),.3,7)
    pack(S,2048,256,2,"signs").resize((1024,256)).save(HERE+"/test/signs.jpg")
def carpet():
    """ultraviolet carpet, 2.4 m repeat: planets, squiggles, stars. albedo + glow mask (same colours, what fluoresces)"""
    n=1536; r=random.Random(12); im=Image.new("RGB",(n,n),(10,9,22)); d=ImageDraw.Draw(im); C=[(255,64,170),(70,255,120),(255,130,20),(60,200,255),(240,240,70),(170,70,255)]
    def each(f,x,y,s):
        for ox in (-n,0,n):
            for oy in (-n,0,n):
                if -s<x+ox<n+s and -s<y+oy<n+s: f(x+ox,y+oy)
    pts=[]
    for _ in range(900):
        x,y=r.random()*n,r.random()*n; k=r.random(); s=r.uniform(70,120) if k<.10 else r.uniform(48,86) if k<.45 else r.uniform(16,34)
        if any(min(abs(x-a),n-abs(x-a))**2+min(abs(y-b),n-abs(y-b))**2<(s+c)**2*.86 for a,b,c in pts): continue
        pts.append((x,y,s)); c,c2=r.sample(C,2); a=r.random()*6.28
        if k<.10:
            def f(X,Y):
                R=s*.58; d.ellipse([X-R,Y-R,X+R,Y+R],fill=c)
                for q in range(3): yy=(-.45+q*.42)*R; hw=math.sqrt(max(0,R*R-yy*yy))*.86; d.line([(X-hw,Y+yy),(X+hw*.6,Y+yy)],fill=(10,9,22),width=int(s*.07))
                d.line([(X+s*1.05*math.cos(t)*math.cos(a)-s*.26*math.sin(t)*math.sin(a),Y+s*1.05*math.cos(t)*math.sin(a)+s*.26*math.sin(t)*math.cos(a)) for t in np.linspace(-.35,3.5,40)],fill=c2,width=int(s*.10))
        elif k<.45:
            m=r.randint(2,4)
            def f(X,Y): d.line([(X+(u-.5)*2*s*math.cos(a)-s*.28*math.sin(u*m*6.28)*math.sin(a),Y+(u-.5)*2*s*math.sin(a)+s*.28*math.sin(u*m*6.28)*math.cos(a)) for u in np.linspace(0,1,60)],fill=c,width=int(9+s*.06),joint="curve")
        elif k<.7:
            def f(X,Y): d.polygon([(X+(s if j%2==0 else s*.4)*math.cos(a+j*math.pi/5),Y+(s if j%2==0 else s*.4)*math.sin(a+j*math.pi/5)) for j in range(10)],fill=c)
        elif k<.85:
            def f(X,Y): d.ellipse([X-s*.6,Y-s*.6,X+s*.6,Y+s*.6],outline=c,width=max(4,int(s*.2)))
        else:
            def f(X,Y): d.polygon([(X+s*.8*math.cos(a+j*2.094),Y+s*.8*math.sin(a+j*2.094)) for j in range(3)],outline=c,width=6)
        each(f,x,y,s*1.3)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(1)),float)/255; g=np.random.default_rng(1); t=g.normal(1,.16,(n,n,1)); y,x=np.mgrid[:n,:n]; loop=(.86+.14*np.sin(x*2*np.pi/6)*np.sin(y*2*np.pi/6))[...,None]; a=np.clip(a*t*loop,0,1); safe(Image.fromarray((a*255).astype(np.uint8)),HERE+"/tex/carpet.png"); Image.fromarray((a*255).astype(np.uint8)).resize((700,700)).save(HERE+"/test/carpet.jpg"); print("carpet",len(pts))
def mural():
    """hand-painted fluorescent wall of the arcade, 6.4 x 2.8 m: ringed planet, comet with three stripes, stars, zigzag. glows weakly under black light"""
    w,h=2048,896; im=Image.new("RGB",(w,h),(34,20,74)); d=ImageDraw.Draw(im); r=random.Random(9); P=(255,70,170); C=(60,210,255); O=(255,140,40); G=(90,255,130); Y=(245,235,110); V=(150,90,255)
    for k,(c,o) in enumerate(((P,0),(O,34),(Y,68))): d.line([(x,620-300*math.sin(x/w*2.3+.1)+o+18*math.sin(x/210)) for x in range(-20,1500,12)],fill=c,width=26,joint="curve")
    d.polygon([(1500+92*math.cos(j*math.pi/5-.3)*(1 if j%2==0 else .42),398+92*math.sin(j*math.pi/5-.3)*(1 if j%2==0 else .42)) for j in range(10)],fill=Y)
    def ring(cx,cy,R,c,c2,a,front):
        ts=np.linspace(-.35,math.pi+.35,70) if front else np.linspace(math.pi,2*math.pi,60)
        for q,cc in ((1.55,c2),(1.80,c)): d.line([(cx+R*q*math.cos(t)*math.cos(a)-R*.34*q*math.sin(t)*math.sin(a),cy+R*q*math.cos(t)*math.sin(a)+R*.34*q*math.sin(t)*math.cos(a)) for t in ts],fill=cc,width=int(R*.10))
    for cx,cy,R,c,c2,a in ((560,330,170,C,P,-.32),(1780,640,96,G,O,.4)):
        ring(cx,cy,R,c2,V,a,False); d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=c)
        for q in (-.55,-.15,.3,.62): yy=q*R; hw=math.sqrt(R*R-yy*yy)*.98; d.line([(cx-hw,cy+yy),(cx+hw*(.4+.5*r.random()),cy+yy+6)],fill=tuple(int(v*.45) for v in c),width=int(R*.09))
        ring(cx,cy,R,c2,V,a,True)
    for cx,cy,R in ((1180,170,58),(150,140,40)): d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=Y); d.ellipse([cx-R+26,cy-R-8,cx+R+26,cy+R-8],fill=(34,20,74))
    for _ in range(120): x,y,q=r.random()*w,r.random()*h*.86,r.choice((3,3,4,5,9,14)); c=r.choice((P,C,O,G,Y,Y)); (d.ellipse([x-q/2,y-q/2,x+q/2,y+q/2],fill=c) if q<9 else [d.line([(x-q*1.4*u,y-q*1.4*v),(x+q*1.4*u,y+q*1.4*v)],fill=c,width=3) for u,v in ((1,0),(0,1),(.5,.5),(.5,-.5))])
    d.line([(x*52,h-70+(34 if x%2 else -34)) for x in range(0,41)],fill=G,width=16,joint="curve"); d.line([(x*52,h-30+(34 if x%2 else -34)) for x in range(0,41)],fill=P,width=10,joint="curve")
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),float)/255; g=np.random.default_rng(4)
    def ns(k,s): return np.asarray(Image.fromarray((np.random.default_rng(s).random((h//k+3,w//k+3))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),float)/255
    y=np.linspace(0,1,h)[:,None]; n=ns(150,1)*.6+ns(38,2)*.4; brush=.88+.12*ns(9,3); a=a*brush[...,None]*(1-.55*np.clip(n-.42,0,1)*2*.6)[...,None]
    chip=(ns(60,5)*.55+ns(11,6)*.45>.80-.16*np.clip(y-.72,0,1)/.28); a[chip]=np.array([.42,.40,.38])*(.8+.2*ns(9,3)[chip][:,None])
    drip=np.clip(ns(26,7).mean(0)[None]*0+np.repeat(np.random.default_rng(8).random((1,w//10+2)),10,1)[:,:w]-.90,0,1)*10*np.clip(1-y*1.3,0,1); a*=(1-.45*np.clip(drip,0,1))[...,None]
    safe(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)),HERE+"/tex/mural.png"); Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((1024,448)).save(HERE+"/test/mural.jpg"); print("mural")
def booth():
    """photo booth print: eight strips of four portraits (128 x 512 each), instruction card, wait sign, taped note, price. Strip 1 is tonight's: the empty stool, four times"""
    im=Image.new("RGB",(1024,1024),(230,224,206)); K=4; pw,ph=112,116
    def pose(r,who,empty=False):
        w,h=pw*K,ph*K; yy,xx=np.mgrid[:h,:w]; bgv=.62+.10*np.sin(xx/w*38+r.random()*6)-.16*(yy/h); p=Image.fromarray((np.clip(bgv,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(p)
        if empty: d.ellipse([w*.30,h*.80,w*.70,h*.94],fill=46); d.rectangle([w*.47,h*.88,w*.53,h],fill=70); return p.filter(ImageFilter.GaussianBlur(3))
        for q,(hair,skin_,cl,long_) in enumerate(who):
            n=len(who); cx=w*((.5,) if n==1 else (.33,.68))[q]+r.uniform(-.05,.05)*w; cy=h*(.44+.05*q+r.uniform(-.04,.04)); a_=r.uniform(-.22,.22); s=h*(.21 if n==1 else .18); rot=lambda x,y: (cx+s*(x*math.cos(a_)-y*math.sin(a_)),cy+s*(x*math.sin(a_)+y*math.cos(a_))); E=lambda x,y,u,v,c: d.polygon([rot(x+u*math.cos(t),y+v*math.sin(t)) for t in np.linspace(0,6.28,40)],fill=c)
            if long_: E(0,.35,1.12,1.65,hair)
            d.polygon([(cx-s*2.0,h),(cx-s*1.55,cy+s*2.0),(cx-s*.45,cy+s*1.45),(cx+s*.45,cy+s*1.45),(cx+s*1.55,cy+s*2.0),(cx+s*2.0,h)],fill=cl); E(0,1.15,.40,.62,int(skin_*.78)); E(0,-.18,1.02,1.18,hair); E(0,.12,.80,1.06,skin_); E(.32,.22,.44,.80,min(255,int(skin_*1.10)))
        return p.filter(ImageFilter.GaussianBlur(3.2))
    for i in range(8):
        r=random.Random(70+i); who=[(r.choice((26,34,48)),r.choice((66,74,84)),r.choice((30,44,58)),r.random()<.5) for _ in range(1+(r.random()<.5))]; S=Image.new("L",(128,512),236)
        for j in range(4): S.paste(pose(r,who,i==1).resize((pw,ph),Image.LANCZOS),(8,8+j*126))
        q=np.asarray(S,float)/255; f=r.uniform(.25,.6) if i!=1 else .05; q=q*(1-f)+f*(.45+.42*q); t=np.array([(1,.93,.80),(.93,.97,1.0),(1,.90,.74)][i%3]); im.paste(Image.fromarray((np.clip(q[...,None]*t,0,1)*255).astype(np.uint8)),(i*128,0))
    def card(x,y,f,bl,bg=(240,232,210)): c=Image.new("RGB",(512,256),bg); f(ImageDraw.Draw(c)); im.paste(aged(c,bl,x+y),(x,y))
    def how(d):
        d.rectangle([0,0,512,46],fill=(150,36,40)); put(d,"FOUR FLASHES   FOUR PHOTOS","ARIALNB.TTF",(40,8,472,38),(246,238,216))
        for i,t in enumerate(("SIT","COINS","SMILE")):
            x=86+i*170; d.ellipse([x-62,62,x+62,186],outline=(24,70,96),width=7); put(d,f"{i+1}  {t}","ARIALNB.TTF",(x-62,198,x+62,240),(24,70,96)); ink=(24,70,96)
            if i==0: d.ellipse([x-13,80,x+13,106],fill=ink); d.rectangle([x-15,110,x+15,146],fill=ink); d.rectangle([x-15,140,x+36,152],fill=ink); d.rectangle([x-24,152,x+18,160],fill=(150,36,40)); d.rectangle([x-6,160,x,176],fill=ink)
            if i==1: d.ellipse([x-30,84,x+10,124],fill=ink); d.ellipse([x-6,118,x+34,158],outline=ink,width=7)
            if i==2: d.ellipse([x-34,90,x+34,158],outline=ink,width=7); d.arc([x-20,106,x+20,146],20,160,fill=ink,width=6); [d.ellipse([x+s*13-4,112,x+s*13+4,120],fill=ink) for s in (-1,1)]
    card(0,512,how,.45); card(512,512,lambda d:(d.rectangle([8,8,504,248],outline=(150,36,40),width=8),put(d,"PHOTOS DROP HERE","ARIALNB.TTF",(36,34,476,104),(30,30,34)),put(d,"wait 4 minutes","BRITANIC.TTF",(90,124,422,190),(150,36,40)),d.polygon([(236,200),(276,200),(256,236)],fill=(150,36,40))),.4)
    card(0,768,lambda d:(hand(d,(256,84),"OUT OF ORDER",54,(28,30,60)),hand(d,(256,168),"man coming Monday",42,(28,30,60)),d.line([(70,122),(440,116)],fill=(28,30,60),width=5)),.25,(236,234,226)); card(512,768,lambda d:(d.rectangle([0,0,512,256],fill=(150,36,40)),d.rectangle([12,12,500,244],outline=(240,214,140),width=6),put(d,"4 POSES","BRITANIC.TTF",(46,30,466,140),(246,232,196)),put(d,"$2.00","BRITANIC.TTF",(150,152,362,232),(240,200,100))),.5)
    safe(im,HERE+"/tex/booth.png"); im.resize((768,768)).save(HERE+"/test/booth_print.jpg"); print("booth")
if __name__=="__main__": globals()[sys.argv[1]]()
