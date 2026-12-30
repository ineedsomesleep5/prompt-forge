"""studio look at dressed soldiers under a stand-in dusk: still.py -- out NAME[,NAME] az,az [dist] [z] [lens] [W,H] [spp]"""
import sys; sys.path.insert(0,'core'); from common import *; import samurai as S
a=args(); out=a[0]; names=a[1].split(','); azs=[float(x) for x in a[2].split(',')]; dist=float(a[3]) if len(a)>3 else 5; z=float(a[4]) if len(a)>4 else 1.0; lens=float(a[5]) if len(a)>5 else 50; W,H=(int(x) for x in (a[6] if len(a)>6 else '640,720').split(',')); spp=int(a[7]) if len(a)>7 else 32
s=reset(); P0=S.place_matrix(dict(place=(0,0,0))); X=0
for i,n in enumerate(names):
    c=append_collection(f"publish/F_{n}.blend",f"F_{n}"); e=bpy.data.objects.new('E'+n,None); s.collection.objects.link(e)
    for o in c.objects:
        if o.parent is None: o.parent=e; o.matrix_parent_inverse=Matrix.Identity(4)
    e.location=(0,i*1.9-(len(names)-1)*.95,0)
s.frame_set(385); setup_render(s,W,H,spp)
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.30,.40,.55,1); bg.inputs[1].default_value=.55
bpy.ops.mesh.primitive_plane_add(size=30); g=S.mat('sn',(.62,.66,.72),.7); bpy.context.object.data.materials.append(g)
area('BK',(4,3,2.6),(0,0,1),3,420,(1,.72,.48)); area('KY',(-3,-4,4),(0,0,1),4,160,(.75,.87,1))
s.view_settings.exposure=.4
for i,az in enumerate(azs):
    t=math.radians(az); tx=float(os.environ.get('TX',0)); camera((tx+dist*math.cos(t),dist*math.sin(t),z+.12*dist),(tx,0,z),lens); render(f'stills/POSE/{out}_{i}.png')
