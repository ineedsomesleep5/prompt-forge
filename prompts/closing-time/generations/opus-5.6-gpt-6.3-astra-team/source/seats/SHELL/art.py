"""flat graphics for SHELL, drawn with PIL. python art.py"""
import sys,math,random; sys.path.insert(0,r"{{FOLDER}}/common")
import ct, numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
T=r"{{FOLDER}}/seats/SHELL/tex/"; F=r"{{FONTS}}/"; random.seed(5)
PE,RO,MA,TU,TE,TR,CR,OA,BR=["#E3B79B","#C98F8C","#8E6C8A","#4FA6A0","#1F5C5E","#B4593C","#D9CDB8","#9A6B3F","#A98544"]
f=lambda s,b=True,n=None: ImageFont.truetype(F+(n or ("GOTHICB.TTF" if b else "GOTHIC.TTF")),int(s))
def spaced(d,xy,t,font,fill,sp=0,anchor="m"):
    w=sum(d.textlength(c,font=font) for c in t)+sp*(len(t)-1); x,y=xy; x-=w/2 if anchor=="m" else 0
    for c in t: d.text((x,y),c,font=font,fill=fill,anchor="lm"); x+=d.textlength(c,font=font)+sp
    return w
def mark(d,cx,cy,r,c,word=None,wc=None,fs=None):
    d.pieslice((cx-r*.5,cy-r*.5,cx+r*.5,cy+r*.5),180,360,fill=c)
    for i in range(7):
        a=math.pi*(1+(i+.5)/7); w=.085
        d.polygon([(cx+r*.62*math.cos(a-w),cy+r*.62*math.sin(a-w)),(cx+r*math.cos(a-w*.55),cy+r*math.sin(a-w*.55)),(cx+r*math.cos(a+w*.55),cy+r*math.sin(a+w*.55)),(cx+r*.62*math.cos(a+w),cy+r*.62*math.sin(a+w))],fill=c)
    if word: spaced(d,(cx,cy+r*.36),word,f(fs or r*.42),wc or c,r*.10)
def save(im,n): im.save(T+n); print(n,im.size)
def exit_():
    im=Image.new("RGB",(680,400),"#160202"); d=ImageDraw.Draw(im); spaced(d,(340,200),"EXIT",f(250,n="arialbd.ttf"),"#ff2a14",16); save(im.filter(ImageFilter.GaussianBlur(1)),"exit.png")
def directory():
    W,H=1100,2000; im=Image.new("RGB",(W,H),CR); d=ImageDraw.Draw(im); d.rectangle((0,0,W,330),fill=TE); mark(d,W/2,215,150,"#EBD9B4","EASTLIGHT","#EBD9B4",54); d.rectangle((0,330,W,342),fill=BR); spaced(d,(W/2,392),"MALL DIRECTORY",f(44),TE,8)
    def plan(oy,title,lo):
        k=10.6; X=lambda x:120+(x+20.5)*k; Y=lambda y:oy-y*k; spaced(d,(120,oy-170),title,f(30),TE,3,"l")
        oct_=[(-1.5+9.0/math.cos(math.radians(22.5))*math.cos(math.radians(22.5+45*i)),9.0/math.cos(math.radians(22.5))*math.sin(math.radians(22.5+45*i))) for i in range(8)]
        d.polygon([(X(a),Y(b)) for a,b in oct_],fill="#EFE6D2",outline=TE,width=3); d.rectangle((X(-20.5),Y(3.7),X(-10.5),Y(-3.7)),fill="#EFE6D2",outline=TE,width=3); d.rectangle((X(7),Y(6),X(41.5),Y(-6)),fill="#EFE6D2",outline=TE,width=3); d.rectangle((X(-31+1),Y(8),X(-20.5),Y(-8)),fill=MA) if lo else None
        cs=[TR,TU,MA,RO,PE,TE,BR,"#7D8F63"]; S=ct.STORES if lo else ct.UPPER_STORES; n=1 if lo else 9
        for i,(key,(nm,s,a,b)) in enumerate(S.items()):
            y0,y1=(6,13) if lo else (7,14); r=(X(a),min(Y(s*y0),Y(s*y1)),X(b),max(Y(s*y0),Y(s*y1))); d.rectangle(r,fill=cs[i%8],outline=CR,width=3); d.text(((r[0]+r[2])/2,(r[1]+r[3])/2),str(n+i),font=f(24),fill="#FFF7E6",anchor="mm")
        if not lo: d.rectangle((X(41.5),Y(15),X(68.5),Y(-15)),fill=TR,outline=CR,width=3); d.text((X(55),Y(0)),"17",font=f(40),fill="#FFF7E6",anchor="mm")
        d.rectangle((X(29.5),Y(1.6),X(39.8),Y(-1.6)),fill="#B9AE98");
        if lo: x,y=X(ct.DIRECTORY[0]),Y(ct.DIRECTORY[1]); d.ellipse((x-13,y-13,x+13,y+13),fill="#D22B1F",outline="#FFF",width=3); d.text((x-22,y+1),"YOU ARE HERE",font=f(20),fill="#B3261C",anchor="rm"); d.text((X(-25.5),Y(0)),"18",font=f(34),fill="#FFF7E6",anchor="mm")
    plan(680,"LOWER LEVEL",True); plan(1120,"UPPER LEVEL",False); y=1370; names=[v[0] for v in ct.STORES.values()]+[v[0] for v in ct.UPPER_STORES.values()]+["FOOD COURT",ct.ANCHOR]
    for i,n in enumerate(names): c,r=divmod(i,9); d.text((110+c*510,y+r*52),f"{i+1:>2}   {n}",font=f(27,False),fill="#2c4a4a")
    d.rectangle((0,1900,W,H),fill=RO); spaced(d,(W/2,1950),"Always something on.",f(38,False),"#FFF3E0",4)
    for x0,y0,w,h in ((610,1510,430,46),(110,1630,440,44)): d.rectangle((x0,y0,x0+w,y0+h),fill="#EDE5D2"); d.text((x0+10,y0+8),"C L O S E D",font=f(26,n="arialbd.ttf"),fill="#7a7468")
    save(im,"directory.png")
def dirlit():
    """the same print seen with its own tubes behind it: bars, yellowed plastic, a tide line, dead flies in the bottom"""
    import numpy as np
    from scipy.ndimage import gaussian_filter as gf
    a=np.asarray(Image.open("tex/directory.png").convert("RGB")).astype("float32")/255; H,W=a.shape[:2]; r=np.random.default_rng(11); y,x=np.mgrid[0:H,0:W]; u=x/W; v=y/H
    n=gf(r.normal(size=(H//4+1,W//4+1)),22); n=(n/n.std()); n=np.kron(n,np.ones((4,4)))[:H,:W]; n=gf(n,3); f=gf(r.normal(size=(H,W)),2.2); f/=f.std()
    a=a*.86+a.mean(2,keepdims=True)*.14                                                   # thirty years of daylight took some colour
    bar=lambda c,w,k: k*np.exp(-((u-c)/w)**2); end=np.clip(np.minimum(v-.015,1-.015-v)/.10,0,1)**.6
    L=.34+(bar(.27,.13,.80)*(.92+.08*np.cos(v*9))+bar(.73,.13,.42)*np.clip(1.25-abs(v-.62)*1.3,.25,1))*(.35+.65*end)   # right tube is nearly gone
    L*=1+.05*n; yel=np.stack([np.ones_like(u),.945-.03*n.clip(-1,1),.80-.06*n.clip(-1,1)],2); a=a*yel*L[...,None]
    t=1700+18*n[1000]+10*np.sin(np.arange(W)/60); st=np.exp(-((y-t[None,:])/7)**2)*.35+(y>t[None,:])*.16*(1+.4*n); a*=1-np.clip(st,0,.6)[...,None]*np.array([.6,.8,1.])
    for _ in range(9): cx=int(r.uniform(.04,.98)*W); w=r.uniform(3,9); q=r.uniform(.05,.16); l=r.uniform(.2,.9); a*=1-(q*np.exp(-((x-cx-5*n[:, [cx]])/w)**2)*np.clip(1-v/l,0,1))[...,None]*np.array([.6,.8,1.])
    im=Image.fromarray((np.clip(a*(1+.012*f[...,None]),0,1)*255).astype("uint8")); d=ImageDraw.Draw(im)
    for _ in range(70):
        X=r.uniform(8,W-8); Y=H-4-abs(r.normal(0,16)); s_=r.uniform(2.5,6.5); an=r.uniform(0,3.14); c,k=math.cos(an)*s_,math.sin(an)*s_; d.line((X-c,Y-k,X+c,Y+k),fill=(34,24,16),width=int(s_*.9)+1); d.line((X-k*1.2,Y+c*.7,X+k*1.2,Y-c*.7),fill=(60,46,34),width=1)
    save(im,"directory_lit.png")
def banners():
    """cloth banners of the last weeks, printed in 1996, hung under a leaking roof since. 1.30 x 2.45 m each"""
    import numpy as np
    from scipy.ndimage import gaussian_filter as gf
    W,H=960,1810; r=np.random.default_rng(29)
    def fit(t,w,n=None):
        s=400
        while f(s,n=n).getlength(t)>w: s-=4
        return f(s,n=n)
    def base(bg,fr): im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im); d.rectangle((46,120,W-46,H-60),outline=fr,width=12); d.rectangle((70,144,W-70,H-84),outline=fr,width=4); return im,d
    out=[]
    im,d=base("#E4D6BE",TE); mark(d,W/2,560,300,TR); d.text((W/2,730),"THANK YOU",font=fit("THANK YOU",700),fill=TE,anchor="mm"); d.text((W/2,905),"EASTLIGHT",font=fit("EASTLIGHT",740),fill=TR,anchor="mm"); d.rectangle((160,1010,W-160,1022),fill=BR); d.text((W/2,1190),"1983",font=f(230),fill=TE,anchor="mm"); d.text((W/2,1330),"to",font=f(70,False),fill=TE,anchor="mm"); d.text((W/2,1480),"1996",font=f(230),fill=TE,anchor="mm"); out.append(im)
    im,d=base("#A8483A","#EBD9B4"); d.text((W/2,470),"FINAL",font=fit("FINAL",740),fill="#F1E3C6",anchor="mm"); d.text((W/2,800),"DAYS",font=fit("DAYS",740),fill="#F1E3C6",anchor="mm"); d.rectangle((160,1000,W-160,1012),fill="#EBD9B4"); d.text((W/2,1110),"THE DOORS CLOSE",font=fit("THE DOORS CLOSE",660),fill="#EBD9B4",anchor="mm"); d.text((W/2,1240),"SATURDAY",font=fit("SATURDAY",600),fill="#F1E3C6",anchor="mm"); d.text((W/2,1410),"JUNE 29",font=fit("JUNE 29",640),fill="#F1E3C6",anchor="mm"); mark(d,W/2,1690,150,"#EBD9B4"); out.append(im)
    im,d=base(TE,"#EBD9B4"); mark(d,W/2,620,330,"#EBD9B4"); d.text((W/2,860),"Always",font=fit("Always",560),fill="#F1E3C6",anchor="mm"); d.text((W/2,1080),"something",font=fit("something",740),fill="#F1E3C6",anchor="mm"); d.text((W/2,1300),"on.",font=f(200),fill="#F1E3C6",anchor="mm"); out.append(im)
    y,x=np.mgrid[0:H,0:W]; v=y/H; u=x/W
    for k,im in enumerate(out):
        a=np.asarray(im).astype("float32")/255; a=a**2.2; g=a.mean(2,keepdims=True); fade=.30+.25*np.clip(1-v*1.4,0,1); a=a*(1-fade[...,None]*.55)+(g*.55+.16)*fade[...,None]*.55      # skylight took the colour from the top down
        n1=gf(r.normal(size=(H,W)),60); n1/=n1.std(); n2=gf(r.normal(size=(H,W)),9); n2/=n2.std(); a*=(1+.05*n1+.035*n2)[...,None]
        for _ in range(7):                                             # tea-coloured runs from the sleeve, each with a darker rim
            c=r.uniform(.04,.96)*W; l=r.uniform(.25,1.0); w=r.uniform(14,60); e=np.abs(x-c-14*n1[:,[int(c)]]*v); b=np.clip(1-e/w,0,1)**.5*np.clip((l-v)/.12,0,1); rim=np.exp(-((e-w)/4)**2)*np.clip((l-v)/.1,0,1)
            t=np.clip(b*.22+rim*.34,0,.6)[...,None]; a=a*(1-t)+a*np.array([.50,.33,.17])*t
        spots=gf((r.random((H,W))>.99955).astype("float32"),2.4); spots=np.clip(spots/spots.max()*2.2,0,1)*np.clip(n1*.6+.4,0,1); a*=1-.6*spots[...,None]                                    # mildew
        a*=(1-.35*np.clip((v-.80)/.2,0,1)*np.clip(.6+n2*.4,0,1))[...,None]; weave=1+.05*np.sin(x*2.1)*np.sin(y*2.1); a*=weave[...,None]
        for q in (22,W-22): a*=(1-.35*np.exp(-((x-q)/2.0)**2))[...,None]
        for q in (96,H-26): a*=(1-.35*np.exp(-((y-q)/2.0)**2))[...,None]
        save(Image.fromarray((np.clip(a,0,1)**(1/2.2)*255).astype("uint8")),f"banner{k}.jpg")
def mural():
    """food court wall, 5 m x 4.5 m"""
    W,H=1600,1440; im=Image.new("RGB",(W,H),PE); d=ImageDraw.Draw(im)
    d.polygon([(0,H),(0,860),(420,520),(980,980),(980,H)],fill=MA); d.polygon([(620,H),(1160,640),(W,1010),(W,H)],fill=TU); d.ellipse((880,140,1380,640),fill=TR); d.pieslice((880,140,1380,640),20,200,fill="#D98B5F")
    for i in range(7): d.rectangle((0,1130+i*34,W,1130+i*34+14),fill=[TE,CR][i%2])
    for i in range(9): x=60+i*84; d.polygon([(x,360),(x+56,360),(x+28,290)],fill=[TE,TR,MA][i%3])
    x=np.linspace(0,W,220); pts=[(a,215+52*math.sin(a/74)) for a in x]; d.line(pts,fill=TE,width=26,joint="curve"); pts=[(a,265+52*math.sin(a/74)) for a in x]; d.line(pts,fill="#F0E3C8",width=9,joint="curve")
    for _ in range(60): a,b=random.random()*W,random.random()*1050; r=random.uniform(5,13); d.ellipse((a-r,b-r,a+r,b+r),fill=random.choice([TE,TR,CR,MA]))
    o=-288; d.rectangle((110,730+o,1200,960+o),fill="#F2E6CC"); d.rectangle((110,946+o,1200,960+o),fill=TR); spaced(d,(655,838+o),"FOOD COURT",f(138),TE,14); d.polygon([(1250,790+o),(1380,790+o),(1380,730+o),(1510,845+o),(1380,960+o),(1380,900+o),(1250,900+o)],fill="#E9D7B4",outline=TE,width=8); save(im,"mural.png")
def small():
    """atlas 4x2 of small signs, 512 each"""
    A=Image.new("RGB",(2048,1024),CR); S=512
    def cell(i,bg): im=Image.new("RGB",(S,S),bg); return im,ImageDraw.Draw(im)
    def put(i,im): A.paste(im,((i%4)*S,(i//4)*S))
    im,d=cell(0,TE); d.ellipse((40,40,472,472),fill=CR); d.text((256,215),"1/4",font=f(150),fill=TE,anchor="mm"); d.text((256,330),"MILE",font=f(64),fill=TR,anchor="mm"); spaced(d,(256,400),"EASTLIGHT WALKERS",f(24),TE,3); put(0,im)
    im,d=cell(1,"#EFE9DA"); spaced(d,(256,90),"RESTROOMS",f(56),TE,4); spaced(d,(256,170),"MALL OFFICE",f(48),TE,4); spaced(d,(256,250),"TELEPHONES",f(48),TE,4); d.polygon([(120,360),(120,440),(300,440),(300,490),(420,400),(300,310),(300,360)],fill=TR); put(1,im)
    im,d=cell(2,"#A3231A"); d.text((256,150),"FIRE",font=f(150,n="arialbd.ttf"),fill="#F3E9DA",anchor="mm"); d.text((256,300),"HOSE",font=f(150,n="arialbd.ttf"),fill="#F3E9DA",anchor="mm"); d.text((256,430),"BREAK GLASS",font=f(48,n="arialbd.ttf"),fill="#F3E9DA",anchor="mm"); put(2,im)
    im,d=cell(3,"#F3EFE2"); d.text((256,90),"NOTICE",font=f(80,n="arialbd.ttf"),fill="#1b3c8c",anchor="mm"); [d.text((256,190+i*52),t,font=f(34,n="arial.ttf"),fill="#222",anchor="mm") for i,t in enumerate(("Eastlight Mall will close","for good on Saturday,","June 29, 1996, at 9 p.m.","Thank you for 13 years.","The Management"))]; put(3,im)
    im,d=cell(4,"#E8E0CE"); mark(d,256,250,180,TE,"EASTLIGHT",TE,50); spaced(d,(256,400),"THANK YOU",f(40),TR,8); put(4,im)
    im,d=cell(5,"#EFE9DA"); d.text((256,150),"EMPLOYEES",font=f(72),fill=TR,anchor="mm"); d.text((256,250),"ONLY",font=f(90),fill=TR,anchor="mm"); d.rectangle((40,40,472,340),outline=TR,width=10); d.text((256,420),"Keep this door closed",font=f(34,False),fill="#444",anchor="mm"); put(5,im)
    im,d=cell(6,"#F6F0DC"); d.text((256,100),"COMING",font=f(92),fill=MA,anchor="mm"); d.text((256,210),"FALL '96",font=f(92),fill=TU,anchor="mm"); d.text((256,320),"A new store for",font=f(38,False),fill="#444",anchor="mm"); d.text((256,370),"a new Eastlight",font=f(38,False),fill="#444",anchor="mm"); mark(d,256,455,60,TR); put(6,im)
    im,d=cell(7,"#F1D24A"); d.text((256,130),"PUSH",font=f(120,n="arialbd.ttf"),fill="#222",anchor="mm"); d.text((256,300),"FIRE DOOR",font=f(64,n="arialbd.ttf"),fill="#222",anchor="mm"); d.text((256,390),"KEEP CLEAR",font=f(64,n="arialbd.ttf"),fill="#222",anchor="mm"); put(7,im); save(A,"signs.png")
def arrow():
    W,H=1400,392; im=Image.new("RGB",(W,H),"#EADBB8"); d=ImageDraw.Draw(im); d.rectangle((0,0,W,26),fill=TE); d.rectangle((0,H-26,W,H),fill=TE); d.rectangle((0,36,W,44),fill=TR); d.rectangle((0,H-44,W,H-36),fill=TR); spaced(d,(560,H/2),"FOOD COURT",f(138),TE,8)
    d.polygon([(1120,150),(1230,150),(1230,92),(1345,196),(1230,300),(1230,242),(1120,242)],fill=TR); save(im,"arrow.png")
def vend():
    """two invented soft drink fronts: no brand, only what they sell"""
    for n,bg,c2,word,sub in (("vend1.png","#7d5a80","#e3c9a6","GRAPE","SODA"),("vend2.png","#3f8f8b","#f0e2c4","LEMON","FIZZ")):
        W,H=620,1040; im=Image.new("RGB",(W,H),bg); d=ImageDraw.Draw(im); r=random.Random(n)
        for i in range(7): d.ellipse((-160-i*30,500-i*55,560+i*30,1220+i*55),outline=c2,width=9) if i%2 else None
        d.ellipse((40,470,420,850),fill=c2); d.ellipse((66,496,394,824),fill="#a8472f" if n[4]=="1" else "#d9a52e")
        for _ in range(46): x,y,q=r.uniform(70,400),r.uniform(500,820),r.uniform(5,17); d.ellipse((x-q,y-q,x+q,y+q),outline=c2,width=3)
        d.text((W*.40,150),word,font=f(124),fill=c2,anchor="mm"); d.text((W*.40,280),sub,font=f(124),fill=c2,anchor="mm"); d.text((W*.40,390),"ICE COLD",font=f(48),fill=c2,anchor="mm"); d.rectangle((470,40,600,1010),fill="#d8d2c2"); d.text((535,90),"50¢",font=f(50),fill="#8a2f22",anchor="mm")
        for k in range(9): y=H-(.5+k*.062)/1.4*H-30; d.rectangle((474,y-14,596,y+14),fill=["#a8472f","#d9a52e","#3f8f8b","#7d5a80"][k%4])
        save(im.filter(ImageFilter.GaussianBlur(.8)),n)
def phones():
    """TELEPHONES light box, white on blue, handset at both ends"""
    W,H=1880,190; im=Image.new("RGB",(W,H),"#2b5f8f"); d=ImageDraw.Draw(im); spaced(d,(W/2,H/2-2),"TELEPHONES",f(112),"#EAF0EA",26)
    for x in (130,W-130):
        d.arc((x-58,38,x+58,150),200,340,fill="#EAF0EA",width=24); d.rounded_rectangle((x-66,74,x-24,112),9,fill="#EAF0EA"); d.rounded_rectangle((x+24,74,x+66,112),9,fill="#EAF0EA")
    r=random.Random(9)
    for _ in range(130): x=r.uniform(0,W); y=H-abs(r.gauss(0,16)); q=r.uniform(1,3.4); d.ellipse((x-q,y-q,x+q,y+q*.7),fill="#1a2a30")                     # flies lie along the bottom
    save(im.filter(ImageFilter.GaussianBlur(.7)),"phones.png")
def notes():
    """2x2 atlas: OUT OF ORDER note, phone rate card, taxi sticker, lost cat"""
    S=512; im=Image.new("RGB",(S*2,S*2),"#d8cfae"); d=ImageDraw.Draw(im); r=random.Random(4); H="segoepr.ttf"
    fh=lambda s: ImageFont.truetype(F+(H if __import__("os").path.exists(F+H) else "comic.ttf"),s)
    d.rectangle((0,0,S,S),fill="#e2d7ae"); [d.text((S/2+r.uniform(-8,8),y),t,font=fh(q),fill="#22315f",anchor="mm") for t,y,q in (("OUT OF",130,112),("ORDER",262,118),("use the next one",390,46))]
    d.rectangle((S,0,2*S,S),fill="#eef0ea"); d.rectangle((S,0,2*S,110),fill="#2b5f8f"); d.text((S*1.5,56),"LOCAL CALLS 25¢",font=f(50),fill="#fff",anchor="mm"); [d.text((S+34,150+i*48),t,font=f(30,False),fill="#333",anchor="lm") for i,t in enumerate(("1  lift receiver","2  listen for tone","3  deposit coins","4  dial number","","no change given"))]
    d.rectangle((0,S,S,2*S),fill="#d9a821"); d.text((S/2,S+170),"TAXI",font=f(170),fill="#1c1a18",anchor="mm"); d.text((S/2,S+350),"555 0142",font=f(92),fill="#1c1a18",anchor="mm"); [d.rectangle((i*64,S+(j%2)*0+440+(j*36),i*64+32,S+476+(j*36)),fill="#1c1a18") for j in range(2) for i in range(8)]
    d.rectangle((S,S,2*S,2*S),fill="#cfc8b4"); d.text((S*1.5,S+70),"LOST CAT",font=f(78),fill="#3a332c",anchor="mm"); d.ellipse((S+150,S+150,S+360,S+350),fill="#5a5048"); d.polygon([(S+165,S+200),(S+180,S+110),(S+240,S+160)],fill="#5a5048"); d.polygon([(S+345,S+200),(S+330,S+110),(S+270,S+160)],fill="#5a5048"); d.text((S*1.5,S+400),"answers to BISCUIT",font=f(40,False),fill="#3a332c",anchor="mm"); [d.line((S+20+i*60,S+440,S+20+i*60,2*S),fill="#8a8272",width=3) for i in range(9)]
    save(im.filter(ImageFilter.GaussianBlur(.6)),"notes.png")
for g in ((exit_,directory,mural,small,arrow) if len(sys.argv)<2 else [globals()[n] for n in sys.argv[1:]]): g()
