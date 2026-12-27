"""look at the raw pictures dusk_i.npy: light of the eclipse, sky, glow side by side"""
import sys,numpy as np
from PIL import Image
for i in sys.argv[1:]:
    a=np.load('cache/dusk_%s.npy'%i).astype(float); al=np.maximum(a[...,3:],.02); print(i,a.shape,'means R %.2f G %.2f B %.2f A %.2f'%tuple(a.mean((0,1))),'R95 %.2f'%np.percentile(a[...,0],95))
    c=a[...,:1]*np.array([.5,.68,1.])*.9+a[...,1:2]*np.array([.05,.08,.2])+a[...,2:3]*np.array([.5,.04,0]); c=c+(1-a[...,3:])*np.array([.02,.03,.08]); Image.fromarray((np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)).save('tests/dusk/raw_%s.png'%i)
