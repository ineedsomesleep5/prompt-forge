import sys,numpy as np
from PIL import Image
d='tests/kgrey/f_%04d.png'
L=lambda f:np.asarray(Image.open(d%f).convert('RGB'),float)
B=24
bl=lambda a:a[:a.shape[0]//B*B,:a.shape[1]//B*B].reshape(a.shape[0]//B,B,-1,B).mean((1,3))
for f in map(int,sys.argv[1:]):
    I={k:L(k).mean(2) for k in range(f-2,f+2)}
    c={k:bl(abs(I[k]-I[k-1])) for k in range(f-1,f+2)}
    ex=c[f]-(c[f-1]+c[f+1])/2
    b={k:bl(I[k]) for k in I}
    br=(b[f]-b[f-1])-((b[f-1]-b[f-2])+(b[f+1]-b[f]))/2
    i=np.argsort(-ex.ravel())[:5]; j=np.argsort(-abs(br).ravel())[:5]
    w=ex.shape[1]
    print(f,'excess mean %.2f'%ex.mean(),'max',[(int(k%w*B),int(k//w*B),round(ex.ravel()[k],1)) for k in i],'| light mean %.2f'%br.mean(),[(int(k%w*B),int(k//w*B),round(br.ravel()[k],1)) for k in j])
