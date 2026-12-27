"""dk_turn.py dir prefix out frames : upper part of the new frames alone, 3 in a row, 760 wide"""
import sys,os
from PIL import Image,ImageDraw
d,pre,out=sys.argv[1:4]; fs=[int(x) for x in sys.argv[4:]]; fs=[f for f in fs if os.path.exists('%s/%s%04d.png'%(d,pre,f))]; w,h=760,440; S=Image.new('RGB',(3*w,-(-len(fs)//3)*h))
for i,f in enumerate(fs): a=Image.open('%s/%s%04d.png'%(d,pre,f)).convert('RGB'); a=a.resize((w,w*5//4),1).crop((0,0,w,h)); ImageDraw.Draw(a).text((6,6),str(f),fill=(255,255,0)); S.paste(a,(i%3*w,i//3*h))
S.save(out,quality=92); print(fs)
