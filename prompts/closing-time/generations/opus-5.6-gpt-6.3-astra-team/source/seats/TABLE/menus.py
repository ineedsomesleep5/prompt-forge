"""Eight backlit menu boards, 7 panels each, faded film. One atlas 2240 x 2560 (board k from the top). Also name signs atlas."""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
H=os.path.dirname(os.path.abspath(__file__)); F='{{FONTS}}/'; P=320; ft=lambda n,s:ImageFont.truetype(F+n,s); r=np.random.default_rng(12)
B=[("NOODLE TERRACE",(148,44,34),(247,226,178),'GOUDYSTO.TTF',"noodles",[("LO MEIN COMBO",'3.89',"noodles"),("PEPPER BEEF",'4.29',"noodles"),("ICED TEA",'.99',"smoothie")],["Lo Mein","Fried Rice","Pepper Beef","Sweet & Sour","Egg Roll","Wonton Soup","Steamed Rice","Hot Tea"]),
("SLICE HARBOR",(30,92,66),(246,232,196),'COOPBL.TTF',"pizza",[("PEPPERONI SLICE",'1.79',"pizza"),("SLICE + SODA",'2.59',"soda"),("WHOLE PIE",'9.99',"pizza")],["Cheese Slice","Pepperoni","Veggie Boat","Garlic Knots","Garden Salad","Lemonade","Large Soda","Extra Cheese"]),
("BURGER ORCHARD",(172,54,30),(250,232,190),'BAUHS93.TTF',"burger",[("ORCHARD DOUBLE",'2.99',"burger"),("GOLDEN FRIES",'1.19',"fries"),("NO. 4 COMBO",'4.49',"burger")],["Orchard Single","Orchard Double","Bacon Cheddar","Crispy Chicken","Golden Fries","Onion Rings","Milk Shake","Cola"]),
("SWEET DRIFT",(176,84,122),(253,238,226),'ERASBD.TTF',"softserve",[("TWIST CONE",'1.29',"softserve"),("GLAZED TRIO",'1.99',"donuts"),("SUNRISE FREEZE",'2.19',"smoothie")],["Small Cone","Large Cone","Waffle Cone","Hot Fudge Cup","Glazed Donut","Sprinkles","Fruit Freeze","Root Beer Float"]),
("EASTLIGHT COFFEE",(38,112,114),(248,238,218),'ERASDEMI.TTF',"coffee",[("HOUSE BLEND",'.95',"coffee"),("COFFEE + DONUT",'1.69',"donuts"),("FRESH ALL DAY",'',"coffee")],["House Blend","Dark Roast","Decaf","Cappuccino","Hot Chocolate","Cinnamon Roll","Donut","Refill  .50"]),
("FRANKLY YOURS",(186,38,38),(252,226,120),'BERNHC.TTF',"hotdog",[("THE FRANK",'1.49',"hotdog"),("FRANK COMBO",'3.29',"hotdog"),("BIG COLA",'1.09',"soda")],["The Frank","Chili Frank","Corn Dog","Kraut Frank","Curly Fries","Nachos","Pickle","Lemonade"]),
("TACO MIRADERA",(198,92,30),(250,230,170),'SHOWG.TTF',"taco",[("TACO TRIO",'2.79',"taco"),("LAGUNA PLATE",'4.59',"taco"),("COOL LIME",'1.09',"smoothie")],["Crispy Taco","Soft Taco","Bean Burrito","Nachos","Rice & Beans","Churro","Horchata","Hot Sauce Free"]),
("SPUD JUNCTION",(84,96,48),(246,230,186),'COOPBL.TTF',"potato",[("LOADED SPUD",'2.89',"potato"),("BASKET O FRIES",'1.59',"fries"),("SPUD + SODA",'3.59',"soda")],["Plain Baked","Cheddar Spud","Chili Spud","Broccoli Spud","Curly Fries","Potato Skins","Sour Cream .30","Soda"])]
def photo(n,w,h):
    im=Image.open(f'{H}/work/food/{n}.png').convert('RGB'); k=max(w/im.width,h/im.height); im=im.resize((int(im.width*k+1),int(im.height*k+1)),Image.LANCZOS); x,y=(im.width-w)//2,(im.height-h)//2; return im.crop((x,y,x+w,y+h))
def fit(d,t,fn,s,w):
    while s>8 and d.textlength(t,font=ft(fn,s))>w: s-=1
    return ft(fn,s)
A=Image.new('RGB',(P*7,P*8)); S=Image.new('L',(2048,8*200),0); sd=ImageDraw.Draw(S)
for b,(name,dk,lt,fn,hero,ph,li) in enumerate(B):
    order=[0,3,1,4,2,5,6] if b%2 else [3,0,4,1,5,2,6]; row=Image.new('RGB',(P*7,P),lt)
    for slot,kind in enumerate(order):
        im=Image.new('RGB',(P,P),lt); d=ImageDraw.Draw(im)
        if kind<3:
            t,pr,f=ph[kind]; im.paste(photo(f,P,P-62),(0,0)); d.rectangle([0,P-62,P,P],fill=dk); q=fit(d,t,'ERASDEMI.TTF',34,P-(108 if pr else 20)); d.text((10,P-50),t,font=q,fill=lt)
            if pr: d.rounded_rectangle([P-92,P-56,P-6,P-6],8,fill=(250,240,214)); d.text((P-84,P-52),pr,font=ft('ARIALNB.TTF',38),fill=(30,28,26))
        elif kind in (3,4):
            d.rectangle([0,0,P,40],fill=dk); q=fit(d,name if kind==3 else 'EXTRAS & DRINKS',fn if kind==3 else 'ERASDEMI.TTF',30,P-20); d.text((10,5),name if kind==3 else 'EXTRAS & DRINKS',font=q,fill=lt)
            for i,t in enumerate(li[:4] if kind==3 else li[4:]):
                y=54+i*64; d.rectangle([0,y+50,P,y+52],fill=tuple(int(c*.8) for c in lt)); d.text((12,y+6),t,font=fit(d,t,'ARIALNB.TTF',36,212),fill=(40,34,30))
                if r.random()<.86:
                    p=f"{r.integers(0,4)}.{r.choice(['19','29','49','59','79','89','99'])}".replace('0.','.'); x0=P-86+r.integers(-3,4);
                    for j,c in enumerate(p[:4]):
                        if r.random()<.07: continue
                        d.rectangle([x0+j*20,y+4,x0+j*20+19,y+46],fill=(252,246,228)); d.text((x0+j*20+2,y+5+r.integers(-2,3)),c,font=ft('ARIALNB.TTF',36),fill=(20,20,20))
        elif kind==5:
            im.paste(Image.new('RGB',(P,P),dk),(0,0)); q=fit(d,name.split()[0],fn,86,P-30); d.text((P/2,P*.34),name.split()[0],font=q,fill=lt,anchor='mm'); q=fit(d,name.split()[-1],fn,86,P-30); d.text((P/2,P*.62),name.split()[-1],font=q,fill=lt,anchor='mm'); d.text((P/2,P*.86),'ALWAYS SOMETHING ON.',font=fit(d,'ALWAYS SOMETHING ON.','ERASMD.TTF',24,P-30),fill=lt,anchor='mm')
        else:
            t=['FINAL DAY','THANK YOU','ASK ABOUT','CLOSING SALE'][b%4]; u=['SAT JUNE 29','EASTLIGHT 1983-1996','OUR SPECIALS','EVERYTHING HALF OFF'][b%4]; d.rectangle([10,10,P-10,P-10],outline=dk,width=6); d.text((P/2,P*.38),t,font=fit(d,t,'ERASBD.TTF',60,P-50),fill=dk,anchor='mm'); d.text((P/2,P*.62),u,font=fit(d,u,'ERASDEMI.TTF',40,P-50),fill=dk,anchor='mm')
        # thirty years of light and heat: magenta and yellow are gone first, unevenly from panel to panel
        a=np.asarray(im,np.float32)/255; g=a.mean(2,keepdims=True); fd=r.uniform(.30,.62); a=a*(1-fd*.75)+g*fd*.75; a=a*(1-fd*.55)+np.array([.70,.80,.80])*fd*.55*(0.35+.65*g)+.0; warm=r.uniform(0,.5); a=a*(1-warm*.4*np.array([0,.10,.38]))
        yy,xx=np.mgrid[0:P,0:P]/P; edge=np.minimum(np.minimum(xx,1-xx),np.minimum(yy,1-yy)); a*=(.72+.28*np.clip(edge/.10,0,1))[...,None]*(1-.10*np.abs(np.sin(yy*np.pi*3))[...,None])      # tubes behind, dirt at the frame
        for k in range(r.integers(2,14)): x,y=r.integers(4,P-8),int(P-4-r.exponential(14)); a[max(y-3,0):y+3,x-4:x+4]*=.35       # dead flies lying at the bottom
        row.paste(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)),(slot*P,0))
    A.paste(row,(0,b*P)); q=fit(sd,name,fn,150,1980); sd.text((1024,b*200+100),name,font=q,fill=255,anchor='mm')
A.save(H+'/tex/menus.jpg',quality=92); S.save(H+'/work/names.png'); A.resize((1120,1280)).save(H+'/work/menus_s.png')
