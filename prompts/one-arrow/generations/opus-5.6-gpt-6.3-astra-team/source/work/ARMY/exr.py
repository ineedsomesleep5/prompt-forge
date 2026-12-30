"""contact sheet of EXR frames: exr.py out.png frames.. (scene linear -> simple view)"""
import sys; sys.path[:0]=['core']; from common import *; import numpy as np
a=args(); ims=[]
for f in a[1:]:
    im=bpy.data.images.load(P(f)); w,h=im.size; x=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,-1)[::-1,:,:3]; ims.append(x)
h,w=ims[0].shape[:2]; n=3; r=-(-len(ims)//n); o=np.zeros((r*h,n*w,3))
for i,x in enumerate(ims): o[(i//n)*h:(i//n+1)*h,(i%n)*w:(i%n+1)*w]=x
print('mean',o.mean()); o=o*(.16/max(o.mean(),1e-6)); o=o/(1+o*.6); im=bpy.data.images.new('o',o.shape[1],o.shape[0]); im.pixels=np.dstack([np.clip(o,0,1),np.ones(o.shape[:2])])[::-1].ravel(); im.filepath_raw=P(a[0]); im.file_format='PNG'; im.save()
