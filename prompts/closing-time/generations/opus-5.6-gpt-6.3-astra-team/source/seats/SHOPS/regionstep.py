"""Even brightness per region and frame, percent. Usage: regionstep.py A B [limit]. Read only."""
import sys, os, numpy as np
from PIL import Image
A,B=int(sys.argv[1]),int(sys.argv[2]); lim=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
R={'all':(0,0,1920,1080),'top':(0,0,1920,360),'far':(1050,0,1500,240),'tabL':(60,860,400,1060),'tabR':(1300,860,1700,1060),'cup':(620,820,860,1040)}
rows=[]
for f in range(A,B+1):
    p=f'frames/final/f{f:04d}.png'
    if not os.path.exists(p): print('missing',f); continue
    a=np.asarray(Image.open(p).convert('RGB').resize((960,540),Image.BOX),np.float32)/255
    a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722],np.float32)
    rows.append([f]+[float(a[y0//2:y1//2,x0//2:x1//2].mean()) for x0,y0,x1,y1 in R.values()])
print('frame'+''.join(f'{k:>8}' for k in R)+'  steps in percent, only rows with a table or cup step above',lim)
mx=[0]*len(R)
for p,q in zip(rows,rows[1:]):
    s=[100*(b/a-1) for a,b in zip(p[1:],q[1:])]; mx=[max(m,abs(x)) for m,x in zip(mx,s)]
    if max(abs(x) for x in s[3:])>lim: print(q[0],''.join(f'{x:8.2f}' for x in s))
print('max  ',''.join(f'{x:8.2f}' for x in mx))
for r in (rows[0],rows[-1]): print('level',r[0],[round(x,4) for x in r[1:]])
