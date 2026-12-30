import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cuplib import *
clear(); C=coll('CUP')
cl=paper_mats('hero'); m0=Mat('TABLE_cup_clean_wall')
clean=paper_mats('dusty'); cr=paper_mats('crushed')
a=obj('CUP_clean',cup_mesh('TABLE_cup_clean',cl),C)
b=obj('CUP_dusty',cup_mesh('TABLE_cup_dusty',clean,na=160,nz=30,simple=True,seed=2),C,loc=(.14,0,0))
c=obj('CUP_crushed',cup_mesh('TABLE_cup_crushed',cr,na=260,nz=60,crush=1,simple=True,seed=3),C,loc=(.30,0,0))
d=obj('CUP_crushed2',cup_mesh('TABLE_cup_crushed2',cr,na=260,nz=60,crush=1,simple=True,seed=8),C,loc=(.46,0,0))
import mathutils
for o in (c,d):   # lay them on their side and drop to z=0
    o.data.transform(mathutils.Matrix.Rotation(1.42,4,'X')); zz=min(v.co.z for v in o.data.vertices); o.data.transform(mathutils.Matrix.Translation((0,0,-zz)))
bpy.ops.file.pack_all(); save(OUT+'/cup.blend')
for o in C.objects: print(o.name,len(o.data.polygons),[round(x,3) for x in o.dimensions])
