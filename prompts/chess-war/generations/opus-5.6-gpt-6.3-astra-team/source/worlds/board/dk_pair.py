"""dk_pair.py out dir prefix height frames : finished film above, new below"""
import os,sys
from PIL import Image,ImageDraw
out,d,pre,h=sys.argv[1:5]; h=float(h); fs=[int(x) for x in sys.argv[5:]]; w=576; c=4; H=int(720*h); S=Image.new('RGB',(c*w,-(-len(fs)//c)*2*H))
for i,f in enumerate(fs):
    for j,p in enumerate(('../../final/frames/f_%04d.png'%f,'%s/%s%04d.png'%(d,pre,f))):
        if os.path.exists(p): a=Image.open(p).convert('RGB').resize((576,720),1).crop((0,0,576,H)); ImageDraw.Draw(a).text((6,6),('old ','new ')[j]+str(f),fill=(255,255,0)); S.paste(a,(i%c*w,(i//c*2+j)*H))
S.save(out,quality=92)
