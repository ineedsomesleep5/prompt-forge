import numpy as np, json
from PIL import Image, ImageDraw
S=[s["pose"] for s in json.load(open('work/ARMY/stage/army_meta.json'))["soldiers"]]
im=Image.new('RGB',(1000,1100),(235,238,242)); d=ImageDraw.Draw(im)
for k,f in enumerate(('core/army_layout.npz','work/ARMY/stage/army_layout.npz')):
    for m in np.load(f)['men']:
        if 74<m[0]<96 and abs(m[1])<20:
            x=500-m[1]*25; y=(m[0]-74)*25+k*550; c=(190,60,40) if S[int(m[4])] in ("KBOW","KNEE") else (40,50,70); d.ellipse((x-6,y-4,x+6,y+4),fill=c)
im.save('stills/ARMY/planA.png')
