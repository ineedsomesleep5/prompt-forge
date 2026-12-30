import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from furn import *
ct.reset(); C=ct.coll('CHT'); M_=chair_mats()
for i,(k,s) in enumerate((('teal',1),('rose',2),('oak',3))):
    me=chair_mesh('TABLE_chair_'+k,M_,k,s,webs=i==0); print(k,sum(len(p.vertices)-2 for p in me.polygons))
    obj('up'+k,me,C,loc=(i*.62,0,0),rot=(0,0,2.4+i*.5)); obj('dn'+k,me,C,loc=(i*.62,.95,.90),rot=(np.pi,0,.5+i*.4))
fl=Mat('fl'); obj('fl',mesh('fl',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],np.array([[0,1,2,3]]),[fl.done(fl.bsdf(Base_Color=(.25,.22,.19,1),Roughness=.6))]),C)
for n,l,e,c,s in (('k',(2.5,-1.5,2.6),60,(1,.85,.7),.5),('p',(-1.5,2.2,1.6),30,(1,.3,.5),.6),('g',(1.4,3.0,1.9),25,(.3,1,.5),.6)):
    d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.color=c; d.size=s; o=bpy.data.objects.new(n,d); o.location=l; o.rotation_euler=(__import__('mathutils').Vector(l)-__import__('mathutils').Vector((.6,.4,.5))).to_track_quat('Z','Y').to_euler(); C.objects.link(o)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=WORK+'/chairtest.blend')
