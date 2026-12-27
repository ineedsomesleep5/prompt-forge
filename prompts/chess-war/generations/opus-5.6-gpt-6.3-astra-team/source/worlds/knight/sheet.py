import sys; from PIL import Image, ImageDraw; import os
D=sys.argv[1]; fr=[int(x) for x in sys.argv[2].split(",")]; cols=int(sys.argv[3]); w=int(sys.argv[4]); out=sys.argv[5]; h=int(w*1.25); im=Image.new("RGB",(cols*w,-(-len(fr)//cols)*h))
for i,f in enumerate(fr):
    p=None
    for q in ("f_%04d.png"%f,"p_%04d.png"%f):
        if os.path.exists(os.path.join(D,q)): p=os.path.join(D,q)
    if p: im.paste(Image.open(p).convert("RGB").resize((w,h),Image.LANCZOS),(i%cols*w,i//cols*h))
    ImageDraw.Draw(im).text((i%cols*w+4,i//cols*h+2),str(f),fill=(255,255,0),font_size=18)
im.save(out)
