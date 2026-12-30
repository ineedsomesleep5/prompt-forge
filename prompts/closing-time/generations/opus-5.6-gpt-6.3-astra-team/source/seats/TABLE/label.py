from PIL import Image,ImageDraw,ImageFont
import os
im=Image.new('RGB',(512,360),(226,214,186)); d=ImageDraw.Draw(im); F='{{FONTS}}/'; f=lambda n,s:ImageFont.truetype(F+n,s)
d.rectangle([12,12,500,348],outline=(60,55,50),width=5); d.rectangle([12,12,500,86],fill=(47,92,94)); d.text((34,24),'DUNMORE SEATING',font=f('ERASDEMI.TTF',44),fill=(226,214,186))
for i,t in enumerate(('MODEL 440-S   STACK 6 HIGH','EASTLIGHT MALL FOOD CT.','LOT 0391     DO NOT STAND ON SEAT','INSPECTED BY  14')): d.text((34,108+i*56),t,font=f('consola.ttf',26),fill=(52,46,42))
d.ellipse([400,250,480,330],outline=(150,60,60),width=5); d.text((420,272),'OK',font=f('arialbd.ttf',30),fill=(150,60,60)); im.save(os.path.dirname(os.path.abspath(__file__))+'/tex/label.png')
