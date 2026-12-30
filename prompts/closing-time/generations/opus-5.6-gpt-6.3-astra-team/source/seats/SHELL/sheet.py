import sys
from PIL import Image
o=sys.argv[1]; fs=sys.argv[2:]; ims=[Image.open(f).convert("RGB") for f in fs]; w=960; ims=[i.resize((w,int(i.height*w/i.width))) for i in ims]; n=len(ims); c=2; r=(n+1)//2; h=ims[0].height
S=Image.new("RGB",(c*w,r*h))
for i,im in enumerate(ims): S.paste(im,((i%c)*w,(i//c)*h))
S.save(o,quality=90)
