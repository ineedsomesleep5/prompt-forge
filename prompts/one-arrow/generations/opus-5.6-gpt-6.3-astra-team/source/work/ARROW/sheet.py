import sys; from PIL import Image
out,cols,*L=sys.argv[1:]; cols=int(cols); I=[Image.open(p).convert('RGB') for p in L]; w,h=I[0].size; s=Image.new('RGB',(w*cols,h*((len(I)+cols-1)//cols))); [s.paste(i,(k%cols*w,k//cols*h)) for k,i in enumerate(I)]
if s.width>1920: s=s.resize((1920,s.height*1920//s.width),Image.LANCZOS)
s.save(out)
