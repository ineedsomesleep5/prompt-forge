"""pview.py out.jpg a.npy ... : quick look at the panorama channels with the colours of the day"""
import sys, numpy as np
from PIL import Image
def view(a):
    a=a.astype(np.float32); R,G,B,A=a[...,0:1],a[...,1:2],a[...,2:3],np.clip(a[...,3:4],0,1); e=5.3/np.pi
    c=R*np.array([1,.61,.37])*e+G*np.array([.10,.12,.22])+B*np.array([.75,.45,.32]); h=np.linspace(0,1,a.shape[0])[:,None,None]; c=c+(1-A)*np.array([.75,.42,.30]); c=c*.9
    c=c*(1+c/9)/(1+c*.75); return (np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)
ims=[Image.fromarray(view(np.load(f))) for f in sys.argv[2:]]; w=sum(i.width for i in ims); h=max(i.height for i in ims); s=Image.new("RGB",(w,h)); x=0
for i in ims: s.paste(i,(x,0)); x+=i.width
s.save(sys.argv[1],quality=93); print(s.size)
