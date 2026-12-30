import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from herolib import *
import herolib, json
ct.reset(); top=ct.coll('TABLE'); F=ct.coll('TABLE.FOOD',top)
root=bpy.data.objects.new('TABLE_root',None); root.location=ct.TABLE; F.objects.link(root); root.empty_display_size=.1
lam=top_mat(); obj('TABLE_hero_top',table_top_mesh('TABLE_hero_top',[lam]),F,parent=root)
obj('TABLE_hero_edge',tmould('TABLE_hero_edge',edge_mat()),F,parent=root); obj('TABLE_lint',lint('TABLE_lint',lint_mat()),F,parent=root); obj('TABLE_flakes',flakes('TABLE_flakes'),F,parent=root)
ch,ir=metal_mats(); column_base(F,root,(ch,ir))
cup_hero(F,root)
pendant(F)
if os.path.exists(TEX+'/steam.json'):
    from steam import add_steam; add_steam(F)
else: print('NO STEAM ATLAS YET: table saved without steam')
bpy.ops.file.pack_all(); ct.save('TABLE',os.environ.get('TABLE_OUT','table_next.blend'))     # never straight over the delivery: look at a render first, then copy to table.blend
print('TRIS',sum(len(o.data.loop_triangles) or sum(len(p.vertices)-2 for p in o.data.polygons) for o in F.objects if o.type=='MESH'))
