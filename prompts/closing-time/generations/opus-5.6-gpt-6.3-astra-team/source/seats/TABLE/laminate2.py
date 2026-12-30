"""Worn tabletop print for the other tables: same confetti, plus carving, burns, pen, stickers."""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); im=Image.open(H+'/tex/laminate.jpg').convert('RGB').resize((1536,1536),Image.LANCZOS); d=ImageDraw.Draw(im,'RGBA'); r=np.random.default_rng(4); F='{{FONTS}}/'
def carve(t,x,y,s,a,f='Inkfree.ttf',c=(70,48,30,235)):
    l=Image.new('RGBA',(900,300),(0,0,0,0)); q=ImageDraw.Draw(l); ft=ImageFont.truetype(F+f,s); q.text((43,43),t,font=ft,fill=(250,244,230,150),stroke_width=2,stroke_fill=(250,244,230,150)); q.text((40,40),t,font=ft,fill=c,stroke_width=2,stroke_fill=c); l=l.rotate(a,expand=True,resample=Image.BICUBIC); im.paste(l,(x,y),l)
carve('T + R  94',150,1000,82,14); carve('JM',1080,240,96,-22); carve('KATIE WUZ HERE',560,1180,58,-6,c=(40,50,110,190)); carve('no more fries',820,80,44,9,c=(110,30,40,170)); carve('6/29/96',240,300,54,-12,c=(40,40,44,200))
for i in range(9):   # cigarette burns: brown halo, black core, long
    x,y=r.uniform(80,1450,2); a=r.uniform(0,6.28); L=r.uniform(10,34)
    for k,(w,c) in enumerate(((17,(150,104,54,90)),(12,(96,58,28,170)),(7,(24,16,12,235)))): d.line([(x,y),(x+L*np.cos(a),y+L*np.sin(a))],fill=c,width=w); d.ellipse([x-w/2,y-w/2,x+w/2,y+w/2],fill=c)
for i in range(7):   # old cup rings
    x,y=r.uniform(100,1430,2); R=r.uniform(52,60); d.arc([x-R,y-R,x+R,y+R],r.uniform(0,360),r.uniform(400,640),fill=(120,84,46,int(r.uniform(50,120))),width=int(r.uniform(3,7)))
for i in range(260): x,y=r.uniform(0,1536,2); a=r.normal(0,1.2); L=r.exponential(60); d.line([(x,y),(x+L*np.cos(a),y+L*np.sin(a))],fill=(110,96,78,int(r.uniform(40,130))),width=1)
im.save(H+'/tex/laminate2.jpg',quality=90)
