"""contact sheet of battle poses: sheet.py -- out POSE,POSE,.. az,az   (workbench, grey, light real parts if PARTS_L exists)"""
import sys; sys.path.insert(0,'core'); from common import *; import samurai as S, battle as B, time
a=args(); out=a[0]; keys=a[1].split(',') if a[1]!='all' else list(B.P); azs=[float(x) for x in a[2].split(',')]; W,H=300,340
S.SKIP=set(S.PARTS); t0=time.time(); s=reset(); c=append_collection("publish/BODY.blend","BODY"); rig=S.fix_rig(c,"RIG")
full='--full' in a
if full:
    S.SKIP=set()
    for part in ("KABUTO","MASK","CUIRASS","SLEEVES","LEGS","HANDS"): S.take(P("publish",part+".blend"),part+"_"+(a[a.index('--full')+1]),part,c)
    for o in c.objects:
        if o.get('hi') or o.get('hand')=='SAYA_L' or any(x in o.name.lower() for x in ('crest','horn')): o.hide_render=True
else:
    for part in ("KABUTO","MASK","KATANA","HANDS"): S.proxy(part,"B" if part!="KABUTO" else "A",c)
S.proxy("KATANA","A",c) if full else None
for o in list(c.objects):
    if 'crest' in o.name or 'saya' in o.name: bpy.data.objects.remove(o); continue
    if o!=rig and (o.parent is None or o.parent.type=='ARMATURE') and not o.name.startswith("BODY_"): S.attach(o,rig)
# poles
st=S.mat("POSE_pole",(.10,.06,.03)); sp=[S.tube("YARI",[(0,0,-1.5),(0,0,1.9)],[.016,.014],c,st,"sword"),S.tube("YARI_h",[(0,0,1.9),(0,0,2.05),(0,0,2.2)],[.012,.016,.001],c,S.mat("POSE_steel",(.6,.62,.65),.25,1),"sword",8,.4)]
na=[S.tube("NAGI",[(0,0,-1.0),(0,0,1.15)],[.017,.015],c,st,"sword"),S.tube("NAGI_h",[(0,0,1.15),(0,-.01,1.4),(0,.04,1.68)],[.018,.022,.002],c,S.mat("POSE_steel",(.6,.62,.65)),"sword",8,.25,Vector((0,1,0)))]
for o in sp+na: S.attach(o,rig)
kat=[o for o in c.objects if 'px_KATANA' in o.name]
s.render.engine='BLENDER_WORKBENCH'; sh=s.display.shading; sh.light='STUDIO'; sh.color_type='MATERIAL'; sh.show_cavity=True; sh.show_shadows=True; sh.background_type='VIEWPORT'; sh.background_color=(.45,.47,.5); s.display.render_aa='8'
s.render.resolution_x=W; s.render.resolution_y=H; bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.02)); bpy.context.object.data.materials.append(S.mat('gr',(.3,.3,.3)))
import tempfile, numpy as np; cam=camera((0,-5,1),(0,0,1),50)
COL=7; ROW=(len(keys)+COL-1)//COL; sheet=np.ones((H*len(azs)*ROW,W*min(COL,len(keys)),4),np.float32)
for i,k in enumerate(keys):
    p=(lambda x:x)(__import__('copy').deepcopy(S.POSES["S_"+k])); r=[]; D=S.solve(p,r); S.apply(rig,D); print(k,p.get('grip_turn',''),*r,sep='\n    ')
    w=p.get('weapon')
    for o in sp: o.hide_render=w!='yari'
    for o in na: o.hide_render=w!='naginata'
    for o in kat: o.hide_render=w!='katana'
    rig.matrix_world=S.place_matrix(dict(place=(0,0,0)))
    for j,az in enumerate(azs):
        t=math.radians(az); d=5.0; cam.location=(d*math.sin(t),-d*math.cos(t),1.5); cam.rotation_euler=(Vector((0,0,1.08))-cam.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath=P('work/POSE/v/_t.png'); s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(P('work/POSE/v/_t.png')); a_=np.empty(W*H*4,np.float32); im.pixels.foreach_get(a_); bpy.data.images.remove(im); y=((ROW-1-i//COL)*len(azs)+len(azs)-1-j)*H; sheet[y:y+H,(i%COL)*W:(i%COL)*W+W]=a_.reshape(H,W,4)
im=bpy.data.images.new('s',sheet.shape[1],sheet.shape[0]); im.pixels.foreach_set(sheet.ravel()); im.filepath_raw=P(f'work/POSE/v/{out}.png'); im.file_format='PNG'; im.save(); print('SHEET',out,time.time()-t0)
