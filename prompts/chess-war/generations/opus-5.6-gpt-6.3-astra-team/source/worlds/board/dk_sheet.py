"""dk_sheet.py out.jpg w crop|full dir prefix frame ...  : contact sheet, 'old' as dir = finished finals; crop = upper part only"""
import sys,os
from PIL import Image,ImageDraw
out,w,mode,d,pre=sys.argv[1:6]; w=int(w); fs=[int(x) for x in sys.argv[6:]]; old='{{FOLDER}}/final/frames'
I=[]
for f in fs:
    for D,P in ((old,'f_'),(d,pre)) if mode=='pair' else ((old,'f_') if d=='old' else (d,pre),):
        p='%s/%s%04d.png'%(D,P,f)
        if not os.path.exists(p): continue
        a=Image.open(p).convert('RGB')
        if mode in('crop','pair'): a=a.crop((0,0,a.width,int(a.height*.55)))
        a=a.resize((w,int(a.height*w/a.width)),1); ImageDraw.Draw(a).text((6,6),'%s %d'%('old' if D==old else 'new',f),fill=(255,255,0)); I.append(a)
c=max(1,2300//w); c=c-c%2 if mode=='pair' and c>1 else c; h=max(i.height for i in I); S=Image.new('RGB',(c*w,-(-len(I)//c)*h))
for i,a in enumerate(I): S.paste(a,(i%c*w,i//c*h))
S.save(out,quality=92); print(S.size)
