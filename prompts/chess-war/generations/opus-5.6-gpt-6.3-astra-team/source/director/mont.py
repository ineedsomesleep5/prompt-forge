"""python director/mont.py out.jpg W cols img img ...   quick montage with file names (any images)"""
import sys; from PIL import Image, ImageDraw
o,W,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
for p in sys.argv[4:]:
    try: i=Image.open(p).convert("RGB"); i=i.resize((W,round(i.height*W/i.width)),1); ImageDraw.Draw(i).text((4,3)," / ".join(p.replace("\\","/").split("/")[-3:]),fill=(255,255,0),stroke_width=1,stroke_fill=(0,0,0)); L.append(i)
    except Exception as e: print("skip",p,e)
H=max(i.height for i in L); m=Image.new("RGB",(W*min(c,len(L)),H*((len(L)-1)//c+1)),(30,30,30))
for k,i in enumerate(L): m.paste(i,(k%c*W,k//c*H))
m.save(o,quality=90); print(o,m.size)
