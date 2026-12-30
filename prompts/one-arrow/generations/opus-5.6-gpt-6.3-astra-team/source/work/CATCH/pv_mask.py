"""pv_mask.py -- tag [w]: mask + eye in a small studio like B7/B8 (cold soft key from the camera side, two fire rims)"""
import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/CATCH'); from common import *; import iron, ice
a=args(); tag=a[0]; W=int(a[1]) if len(a)>1 else 800; s=reset(); c=append_collection('publish/CATCH_EYE.blend','CATCH_EYE'); m=append_collection('publish/MASK_HERO.blend','MASK_A')
for o in list(m.all_objects):
    if '_skin' in o.name or '_eye' in o.name: bpy.data.objects.remove(o)
im=iron.iron(); ice.rime(im,float(a[2]) if len(a)>2 else .62)
for o in m.all_objects:
    if 'shell' in o.name or 'teeth' in o.name:
        for q in o.material_slots: q.material=im
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.10,.14,.21,1); bg.inputs[1].default_value=.8
E=Vector((.034,-.1395,1.6355)); area('K',E+Vector((1.9,-2.0,1.0)),E,1.1,85,(.52,.74,1.)); area('R1',E+Vector((-1.2,1.0,.7)),E,.9,50,(1,.42,.13)); area('R2',E+Vector((1.1,1.0,.3)),E,.6,26,(1,.42,.13)); area('KI',E+Vector((.9,-.8,-.45)),E,.3,5.5,(1.,.40,.115))
V=dict(far=(E+Vector((.33,-.39,.02)),E+Vector((-.01,0,-.015)),62),mac=(E+Vector((.173,-.142,.003)),E+Vector((-.012,-.02,0)),62))
setup_render(s,W,W*9//16,48)
for v in V: camera(*V[v]); render(f'work/CATCH/tmp/m_{tag}_{v}.png')
