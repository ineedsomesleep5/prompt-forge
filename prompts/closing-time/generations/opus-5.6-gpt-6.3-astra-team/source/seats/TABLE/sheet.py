import sys
from PIL import Image
o,cols,w,*fs=sys.argv[1:]; cols,w=int(cols),int(w); ims=[Image.open(f).convert('RGB') for f in fs]; ims=[i.resize((w,int(i.height*w/i.width)),Image.LANCZOS) for i in ims]; h=max(i.height for i in ims)
s=Image.new('RGB',(w*cols,h*((len(ims)+cols-1)//cols)))
for k,i in enumerate(ims): s.paste(i,((k%cols)*w,(k//cols)*h))
s.save(o)
