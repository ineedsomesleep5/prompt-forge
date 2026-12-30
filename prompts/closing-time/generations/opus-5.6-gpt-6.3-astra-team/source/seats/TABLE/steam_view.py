import numpy as np,sys,glob
from PIL import Image
d=sys.argv[1]; g=float(sys.argv[2]) if len(sys.argv)>2 else 1; fs=sorted(glob.glob(d+'/s*.npz')); step=max(1,len(fs)//int(sys.argv[3]) if len(sys.argv)>3 else 1); ims=[]
for f in fs[::step]:
    z=np.load(f); c=z['card'].astype(np.float32)[::-1]; s=1-np.exp(-c*g*.12); im=np.clip(s*.9,0,1)**(1/2.2)*255; dd=z['disc'].astype(np.float32); dd=(1-np.exp(-dd*g*.12))**(1/2.2)*255; pad=np.zeros((256,640)); pad[:, :256]=dd; ims.append(np.vstack([im,pad]))
print(len(fs),[round(float(np.load(f)['card'].max()),2) for f in fs[:6]],[round(float(np.percentile(np.load(f)['card'],95)),2) for f in fs[:6]])
im=Image.fromarray(np.hstack(ims).astype(np.uint8)); im.save('work/steam_view.png'); print(im.size)
