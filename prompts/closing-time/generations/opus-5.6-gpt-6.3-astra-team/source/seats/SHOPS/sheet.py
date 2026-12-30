import sys; from PIL import Image
out=sys.argv[1]; cols=int(sys.argv[2]); I=[Image.open(p).convert("RGB") for p in sys.argv[3:]]; w,h=I[0].size; r=-(-len(I)//cols); S=Image.new("RGB",(w*cols,h*r))
for i,m in enumerate(I): S.paste(m.resize((w,h)) if m.size!=(w,h) else m,(i%cols*w,i//cols*h))
if S.width>2000: S=S.resize((2000,S.height*2000//S.width),Image.LANCZOS)
S.save(out,quality=92)
