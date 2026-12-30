"""workbench view of the melee mannequins at their places. pairs.py -- out [views: side,top,path] """
import sys; sys.path.insert(0,'core'); from common import *; import samurai as S, battle as B, copy
a=args(); out=a[0]; s=reset(); import fighters as F
F.build_px(None)
s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.background_type='VIEWPORT'; sh.background_color=(.45,.47,.5); s.display.render_aa='8'
bpy.ops.mesh.primitive_plane_add(size=60,location=(38,0,-.02)); bpy.context.object.data.materials.append(S.mat('gr',(.3,.3,.3)))
ar=S.tube('arrow',[(20,0,1.52),(46,0,1.52)],[.006,.006],s.collection,S.mat('rd',(1,.1,.02)),None)
s.render.resolution_x,s.render.resolution_y=1600,500; s.render.image_settings.file_format='PNG'; s.frame_set(385)
def shot(n,loc,tgt,lens=50,res=None):
    if res: s.render.resolution_x,s.render.resolution_y=res
    c=camera(loc,tgt,lens); s.render.filepath=P(f'work/POSE/v/{out}_{n}.png'); bpy.ops.render.render(write_still=True)
for v in (a[1].split(',') if len(a)>1 else ['left','right','top','path']):
    if v=='left': shot(v,(37,14,2.6),(37,0,1.0),28,(1800,560))
    if v=='right': shot(v,(37,-14,2.6),(37,0,1.0),28,(1800,560))
    if v=='top': shot(v,(37,-.01,17),(37,0,0),30,(1800,800))
    if v.startswith('p'): x=float(v[1:]); import path; shot(v,(x-.6,-.18,1.52+max(0,(38-x))*.03+.12),(x+4,0,1.45),24,(960,540))
    if v=='cross': 
        shot('c0',(35.6,-.2,1.75),(38,0,1.4),35,(800,600)); shot('c1',(38,-4,3.4),(38,0,1.2),40,(800,600)); shot('c2',(41,0.3,1.7),(38,0,1.3),35,(800,600))
