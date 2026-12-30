"""pv_eye.py -- tag view[,view] closure[,closure] [mask] [w]"""
import sys; sys.path.insert(0,'core'); from common import *
a=args(); tag=a[0]; views=a[1].split(','); cl=[float(x) for x in a[2].split(',')]; s=reset(); c=append_collection('publish/CATCH_EYE.blend','CATCH_EYE')
if 'mask' in a:
    m=append_collection('publish/MASK_HERO.blend','MASK_A')
    for o in list(m.all_objects):
        if '_skin' in o.name or '_eye' in o.name: bpy.data.objects.remove(o)
CS=[-.12,.0,.2,.4,.6,.8,1.0]
def close(x):
    for o in c.objects:
        sk=o.data.shape_keys
        if not sk or 'c2' not in sk.key_blocks: continue
        for j,q in enumerate(CS):
            if q==0: continue
            i=max(k for k in range(len(CS)) if CS[k]<=x+1e-6); i=min(i,len(CS)-2); u=(x-CS[i])/(CS[i+1]-CS[i]); sk.key_blocks[f'c{j}'].value=(1-u if j==i else u if j==i+1 else 0)
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); g=nt.nodes.new('ShaderNodeTexGradient'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,1.57,0); r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.05,.06,.08,1); r.color_ramp.elements[1].color=(.35,.45,.62,1); e=r.color_ramp.elements.new(.47); e.color=(.10,.12,.16,1); e=r.color_ramp.elements.new(.5); e.color=(.9,.62,.42,1); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); mm=nt.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY_ADD'; mm.inputs[1].default_value=.5; mm.inputs[2].default_value=.5; nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],mm.inputs[0]); nt.links.new(mm.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0])
E=Vector((.034,-.1395,1.6355)); area('K',E+Vector((.35,-.45,.25)),E,.10,2.2,(1,.80,.62)); area('F',E+Vector((.1,-.6,-.35)),E,.05,.8,(1,.45,.15))
V=dict(side=(E+Vector((.150,-.118,.004)),E+Vector((0,.004,0)),70),front=(E+Vector((.02,-.16,.005)),E,80),mac=(E+Vector((.060,-.058,.004)),E+Vector((0,.004,0)),80),wide=(E+Vector((.173,-.142,.003)),E+Vector((-.02,-.02,0)),60))
W=int(a[-1]) if a[-1].isdigit() else 640
setup_render(s,W,W*9//16,40); s.cycles.caustics_refractive=False
for v in views:
    camera(*V[v])
    for x in cl: close(x); render(f'work/CATCH/tmp/e_{tag}_{v}_{int(x*100):03d}.png')
