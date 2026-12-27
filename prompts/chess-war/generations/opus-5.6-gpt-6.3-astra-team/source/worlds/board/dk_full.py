"""dk_full.py key x0 y0 x1 y1 out : part of a full-size picture of the sky line in roughly the final colours"""
import sys,numpy as np
from PIL import Image
i,x0,y0,x1,y1=map(int,sys.argv[1:6]); a=np.load('cache/dusk_%d.npy'%i,mmap_mode='r')[y0:y1,x0:x1].astype(float)
al=np.maximum(a[...,3:],.02); r=np.maximum(a[...,:1]/al,0)**1.35*1.3; c=r*np.array([.151,.206,.302])+a[...,1:2]/al*np.array([.009,.015,.042])+np.maximum(a[...,2:3],0)**1.3*np.array([.3,.024,.0015]); c=c*.65+np.array([.044,.058,.112])*.35; c=c*a[...,3:]+(1-a[...,3:])*np.array([.02,.03,.065])
Image.fromarray((np.clip(c*1.3,0,1)**(1/2.2)*255).astype(np.uint8)).save(sys.argv[6])
