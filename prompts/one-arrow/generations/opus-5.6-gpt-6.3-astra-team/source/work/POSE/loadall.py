import sys,time; sys.path.insert(0,'core'); from common import *
f,pre=args()[:2]; reset(); t=time.time(); c0=time.process_time()
with bpy.data.libraries.load(P(f),link=False) as (a,b): b.collections=[n for n in a.collections if n.startswith(pre)]
print('ONE APPEND',f,len(b.collections),'%.1fs wall %.1fs cpu'%(time.time()-t,time.process_time()-c0),{k:len(getattr(bpy.data,k)) for k in ('materials','node_groups','objects','meshes','actions','images','collections')},'nodes',sum(len(m.node_tree.nodes) for m in bpy.data.materials if m.node_tree))
