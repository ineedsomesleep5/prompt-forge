"""publish/HAIR_DRAW.blend: dry white yak mane for B_DRAW (mane_DRAW.npz) + the published face tufts"""
import sys; sys.path[:0]=['core','work/ARCHER/hair']
from common import *; import hairlib as H
reset(); c=coll('HAIR_B_DRAW'); mt=H.hair_mat('HAIR_yak_wet'); mt.name='ARCHER_yak_dry'; H.hair_mat=lambda *a,**k:mt
e=next(n for n in mt.node_tree.nodes if n.type=='VALTORGB').color_ramp.elements
for x,q in zip(e,((.34,.30,.24),(.58,.53,.45),(.78,.75,.68))): x.color=(*q,1)
h=next(n for n in mt.node_tree.nodes if n.type=='BSDF_HAIR_PRINCIPLED'); h.inputs['Roughness'].default_value=.30; h.inputs['Radial Roughness'].default_value=.38; h.inputs['Coat'].default_value=0.
o,w,F=H.mane('DRAW',c); bpy.data.objects.remove(w)
import numpy as np
d=np.load(P('work/ARCHER/hair','mane_DRAW.npz')); co=d['co'].astype('f8'); T=.92; W=sum(co[i]*T**i for i in range(len(co)))@F[:3,:3].T+F[:3,3]
a,b_=np.array([-.224,-.043,1.456]),np.array([-.446,.013,1.430]); ab=b_-a; u=np.clip(((W-a)@ab)/(ab@ab),0,1); D=np.linalg.norm(W-a-u[...,None]*ab,axis=2); x=np.clip((.125-D)/.075,0,1); k=x*x*(3-2*x)
for j in range(1,k.shape[1]): k[:,j]=np.maximum(k[:,j],k[:,j-1]*.90)      # what lies on the arm drags the rest of the lock along
kick=(k[...,None]*np.array([-.17,-.025,.045]))@np.linalg.inv(F[:3,:3]).T; o.data.attributes.new('kick','FLOAT_VECTOR','POINT').data.foreach_set('vector',kick.astype('f4').ravel()); print('KICK',(k>.5).mean(), 'hair x<-.2 at hand height', ((W[...,2]<1.52)&(W[...,0]>-.27)&(W[...,1]<.0)).mean())
sm=bpy.data.materials.new('ARCHER_hairsnow'); sm.use_nodes=True; q=next(n for n in sm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); q.inputs['Base Color'].default_value=(.76,.79,.82,1); q.inputs['Roughness'].default_value=.62; q.inputs['Subsurface Weight'].default_value=.25; q.inputs['Subsurface Radius'].default_value=(.002,.0025,.003)
H.snowbits('HAIR_B_DRAW_manesnow',co,F,sm,c,kick,n=2600)['bone']='head'
with bpy.data.libraries.load(P('publish/HAIR.blend')) as (a,b): b.objects=['HAIR_B_STANCE_face']
f=b.objects[0]; f.name='HAIR_B_DRAW_face'; c.objects.link(f); f['bone']='head'
print([x.name for x in c.objects]); publish('HAIR_DRAW')
