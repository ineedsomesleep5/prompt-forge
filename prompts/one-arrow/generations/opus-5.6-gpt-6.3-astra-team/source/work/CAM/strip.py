"""strip.py OUT.jpg COLS WIDTH a-b/step [dir]   frames of a preview with numbers"""
import sys, os
from PIL import Image, ImageDraw
out,c,w,r=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; d=sys.argv[5] if len(sys.argv)>5 else 'render/preview/v1'
a,b=map(int,r.split('/')[0].split('-')); st=int(r.split('/')[1]); fs=[f for f in range(a,b+1,st) if os.path.exists(f'{d}/F_{f:04d}.png')]
ims=[Image.open(f'{d}/F_{f:04d}.png').convert('RGB') for f in fs]; h=int(w*ims[0].height/ims[0].width); o=Image.new('RGB',(c*w,-(-len(ims)//c)*h))
for i,(f,m) in enumerate(zip(fs,ims)): m=m.resize((w,h),3); ImageDraw.Draw(m).text((4,2),str(f),fill=(255,255,0)); o.paste(m,((i%c)*w,(i//c)*h))
o.save(out,quality=88); print(out,o.size,len(fs))
