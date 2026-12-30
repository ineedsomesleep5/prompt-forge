import bpy,sys,numpy as np; sys.path.insert(0,r"{{FOLDER}}/seats/TABLE"); sys.argv+=['--','out=work/ab2','pct=25','samples=96','rig=rig_none.py','views=film:1400']
src=open(r"{{FOLDER}}/seats/TABLE/views.py").read(); i=src.index("for q in a['views']"); exec(src[:i])
sc.frame_set(1400); r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='32'
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc.camera=bpy.data.objects['CAM_film']; dg=bpy.context.evaluated_depsgraph_get()
def px(p): q=w2c(sc,sc.camera,Vector(p)); return q.x,q.y
# points on the cup front (blank paper left of the drip, right of the sun) and on the table left and right of the cup
import cupgeo as g
def wall(th,z): r_=g.router(z); return (51.5+r_*np.cos(th)/1000,-1.2+r_*np.sin(th)/1000,5.54+z/1000)
PT=dict(wall_l=wall(np.radians(-30),76),wall_c=wall(np.radians(8),78),wall_r=wall(np.radians(38),74),table_l=(51.38,-1.38,5.541),table_r=(51.34,-1.05,5.541)); PT={k:px(v) for k,v in PT.items()}; print('VIEW pts',{k:(round(v[0],2),round(v[1],2)) for k,v in PT.items()})
def shot(n):
    r.filepath=f'{out}/{n}.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(r.filepath); w,h=im.size; A=np.array(im.pixels[:]).reshape(h,w,4)[...,:3]; bpy.data.images.remove(im); L=A@np.array([.2126,.7152,.0722]); o={}
    for k,(x,y) in PT.items(): X,Y=int(x*w),int(y*h); o[k]=round(float(L[max(Y-3,0):Y+4,max(X-3,0):X+4].mean()),5)
    print('VIEW',n,o,flush=True)
shot('base')
cup=bpy.data.objects['TABLE_cup']; keep=list(cup.data.materials); d=bpy.data.materials.new('d'); d.use_nodes=True; d.node_tree.nodes.clear(); b=d.node_tree.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value=(.8,.8,.8,1); u=d.node_tree.nodes.new('ShaderNodeOutputMaterial'); d.node_tree.links.new(b.outputs[0],u.inputs[0])
for j in range(3): cup.data.materials[j]=d
shot('plain_diffuse_cup')
top=bpy.data.objects['TABLE_hero_top']; kt=top.data.materials[0]; t=d.copy(); t.node_tree.nodes['Diffuse BSDF'].inputs[0].default_value=(.33,.33,.33,1); top.data.materials[0]=t; shot('plain_cup_and_table')
sc.cycles.use_light_tree=False; shot('plain_no_light_tree')
for o in bpy.data.objects:
    if o.type=='LIGHT' and 'pendant' not in o.name.lower(): o.hide_render=True
shot('plain_pendant_only')
