a = open("art.py", encoding="utf8").read(); a = a.replace('if __name__=="__main__": globals()', '''def booth():
    """photo booth print: eight strips of four portraits (128 x 512 each), instruction card, wait sign, taped note, price. Strip 1 is tonight's: the empty stool, four times"""
    im=Image.new("RGB",(1024,1024),(230,224,206)); K=4; pw,ph=112,116
    def pose(r,who,empty=False):
        w,h=pw*K,ph*K; yy,xx=np.mgrid[:h,:w]; bgv=.62+.10*np.sin(xx/w*38+r.random()*6)-.16*(yy/h); p=Image.fromarray((np.clip(bgv,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(p)
        if empty: d.ellipse([w*.30,h*.80,w*.70,h*.94],fill=46); d.rectangle([w*.47,h*.88,w*.53,h],fill=70); return p.filter(ImageFilter.GaussianBlur(3))
        for q,(hair,skin_,cl,long_) in enumerate(who):
            n=len(who); cx=w*((.5,) if n==1 else (.33,.68))[q]+r.uniform(-.05,.05)*w; cy=h*(.44+.05*q+r.uniform(-.04,.04)); a_=r.uniform(-.22,.22); s=h*(.21 if n==1 else .18); rot=lambda x,y: (cx+s*(x*math.cos(a_)-y*math.sin(a_)),cy+s*(x*math.sin(a_)+y*math.cos(a_))); E=lambda x,y,u,v,c: d.polygon([rot(x+u*math.cos(t),y+v*math.sin(t)) for t in np.linspace(0,6.28,40)],fill=c)
            if long_: E(0,.35,1.12,1.65,hair)
            d.polygon([(cx-s*2.0,h),(cx-s*1.55,cy+s*2.0),(cx-s*.45,cy+s*1.45),(cx+s*.45,cy+s*1.45),(cx+s*1.55,cy+s*2.0),(cx+s*2.0,h)],fill=cl); E(0,1.15,.40,.62,int(skin_*.78)); E(0,-.18,1.02,1.18,hair); E(0,.12,.80,1.06,skin_); E(.32,.22,.44,.80,min(255,int(skin_*1.10)))
            d.polygon([rot(-.84,-.35),rot(-.6,-.95),rot(.5,-1.0),rot(.84,-.3),rot(.35,-.55),rot(-.3,-.62)],fill=hair)
            for sx in (-1,1): E(sx*.34,-.02,.17,.075+.05*r.random(),38); E(sx*.34,-.22,.21,.045,hair)
            E(0,.30,.09,.12,int(skin_*.80)); o=r.random(); E(0,.62,.30,.05+.17*o*(r.random()<.6),60)
        return p.filter(ImageFilter.GaussianBlur(3.2))
    for i in range(8):
        r=random.Random(70+i); who=[(r.choice((22,34,60,120)),r.choice((205,190,150,216)),r.choice((40,80,170,225)),r.random()<.5) for _ in range(1+(r.random()<.5))]; S=Image.new("L",(128,512),236)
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
    card(0,768,lambda d:(hand(d,(256,84),"OUT OF ORDER",62,(28,30,60)),hand(d,(256,168),"man coming Monday",42,(28,30,60)),d.line([(70,122),(440,116)],fill=(28,30,60),width=5)),.25,(236,234,226)); card(512,768,lambda d:(d.rectangle([0,0,512,256],fill=(150,36,40)),d.rectangle([12,12,500,244],outline=(240,214,140),width=6),put(d,"4 POSES","BRITANIC.TTF",(46,30,466,140),(246,232,196)),put(d,"$2.00","BRITANIC.TTF",(150,152,362,232),(240,200,100))),.5)
    safe(im,HERE+"/tex/booth.png"); im.resize((768,768)).save(HERE+"/test/booth_print.jpg"); print("booth")
if __name__=="__main__": globals()''', 1); open("art.py", "w", encoding="utf8", newline="\n").write(a)
b = open("back.py", encoding="utf8").read(); i = b.index("    # sample strips, price, coin slot, delivery slot\n", b.index("def booth(")); j = b.index("    # inside: stool, back curtain", i)
new = '''    # front panel: price, mirror, framed strips, instructions, coin slot, delivery slot, brown foot, chrome edges
    BP = mat("boothprint", img="booth", rough=.42, dust=.22, var=.08); bu = lambda x, y, w, h: ((x + 1) / 1024, 1 - (y + h - 1) / 1024, (x + w - 1) / 1024, 1 - (y + 1) / 1024); F_ = lambda x, z, off=.006, tilt=0: M @ T((x, -off, z)) @ R(0, tilt, 0) @ UPR; ch = CHR(); br_ = mat("booth_brown", LIN("452a24"), .4, 0, .7, .2, 3); mir = mat("mirror", (.62, .64, .63), .06, 1, .35, .05)
    g.box((-.46, -.004, .155), (.70, .010, .29), br_, .003, M); g.box((-.46, -.012, .055), (.69, .006, .09), ch, .002, M, R(.8, 0, 0))
    for x in (-.808, -.113, .806): g.box((x, -.004, H / 2), (.020, .022, H - .01), ch, .004, M)
    g.box((-.808, D - .02, H / 2), (.014, .03, H - .02), ch, .003, M); g.box((.33, -.004, .122), (.92, .020, .014), ch, .003, M); g.box((.33, -.004, 1.915), (.92, .020, .014), ch, .003, M)
    quad(g, .36, .18, F_(-.46, 1.715), g.k(BP), bu(512, 768, 512, 256)); quad(g, .40, .20, F_(-.46, 1.115), g.k(BP), bu(0, 512, 512, 256)); quad(g, .17, .085, F_(-.285, .955), g.k(BP), bu(512, 512, 512, 256))
    def frame_(x, z, w, h): [g.box((x + s_ * w / 2, -.012, z), (.014, .022, h + .014), ch, .003, M) for s_ in (-1, 1)]; [g.box((x, -.012, z + s_ * h / 2), (w, .022, .014), ch, .003, M) for s_ in (-1, 1)]
    frame_(-.690, 1.42, .17, .33); quad(g, .165, .325, F_(-.690, 1.42, .008), g.k(mir)); frame_(-.355, 1.42, .40, .33); g.box((-.355, -.003, 1.42), (.40, .006, .33), mat("booth_black", LIN("221c1e"), .6, 0, .5), .001, M)
    for i, k in enumerate((0, 2, 3, 4, 5)): quad(g, .068, .272, F_(-.355 + (i - 2) * .076, 1.42 - (.012 if i == 3 else 0), .0085, (0, 1.2, -.8, 5.5, .6)[i]), g.k(BP), bu(k * 128, 0, 128, 512))
    for x, z in ((-.76, 1.80), (-.16, 1.80), (-.76, 1.02), (-.16, 1.02), (-.76, .36), (-.16, .36)): g.lathe([(.0001, .003), (.006, .002), (.008, 0)], ch, F_(x, z, .001), 10)
    g.box((-.66, -.012, .74), (.10, .02, .17), ch, .004, M); g.box((-.66, -.023, .775), (.004, .004, .035), BLK(), .001, M); g.lathe([(.0001, .012), (.012, .012), (.014, 0)], rd, F_(-.66, .70, .022), 14); g.box((-.285, -.014, .76), (.13, .03, .27), ch, .008, M); g.box((-.285, -.024, .77), (.078, .02, .22), BLK(), .004, M)
    g.sheet(.24, .12, M @ T((-.640, -.030, .885)) @ R(0, -5, 0) @ UPR, BP, bu(0, 768, 512, 256), r, curl=.012, nx=6, ny=5, corners=[(0, 0)]); tp = mat("tape_old", LIN("c2ab73"), .3, 0, .3)
    for x, z, q in ((-.745, .938, 38), (-.532, .920, -32)): g.box((x, -.034, z), (.060, .0012, .020), tp, .0004, M, R(0, q, 0))
    # tonight's strip waits in the slot: the empty stool four times. An older one lies on the floor
    g.sheet(.058, .232, M @ T((-.285, -.046, .785)) @ R(9, 5, 0) @ UPR, BP, bu(128, 0, 128, 512), r, curl=.02, nx=4, ny=12, corners=[(0, 0), (1, 0)]); g.sheet(.058, .232, M @ T((-.16, -.30, .012)) @ R(0, 0, 63), BP, bu(6 * 128, 0, 128, 512), r, curl=.03, nx=4, ny=12, corners=[(0, 1)])
    # roof seen from the escalator: spare paper carton, vent, a cable that goes down the back to the shutter
    carton(g, M @ T((.42, .44, H + .262)) @ R(0, 0, 14), .38, .28, .20, r=r); g.box((-.42, .42, H + .272), (.30, .22, .022), BLK(), .004, M); [g.box((-.42, .34 + q * .032, H + .286), (.26, .012, .010), ch, .001, M, R(24, 0, 0)) for q in range(6)]
    g.tube(neon.smooth(np.array([(-.70, .55, H + .27), (-.80, .66, H + .29), (-.845, .74, H + .16), (-.85, .77, 1.2), (-.845, .80, .30), (-.90, .84, .02), (-1.02, .93, .010), (-1.30, 1.00, .010)]), .02), .0055, BLK(), M, 6)
    for x in np.linspace(-.08, .38, 12): g.tube(neon.to3(neon.circle(0, 0, .0165, None, 0)), .0018, ch, M @ T((x, .03, 1.884)) @ R(0, 90, 0) @ R(r.uniform(-14, 14), 0, 0), 4)
'''
b = b[:i] + new + b[j:]; open("back.py", "w", encoding="utf8", newline="\n").write(b)
