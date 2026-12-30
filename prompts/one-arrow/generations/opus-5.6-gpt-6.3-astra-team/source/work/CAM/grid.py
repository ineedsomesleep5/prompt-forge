"""grid.py OUT.jpg COLS WIDTH files...   contact sheet of whole frames, big enough to judge"""
import sys
from PIL import Image
out,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[Image.open(f).convert('RGB') for f in sys.argv[4:]]
h=int(w*ims[0].height/ims[0].width); o=Image.new('RGB',(c*w,-(-len(ims)//c)*h))
for i,m in enumerate(ims): o.paste(m.resize((w,h),3),((i%c)*w,(i//c)*h))
o.save(out,quality=90); print(out,o.size)
