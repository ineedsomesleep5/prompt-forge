import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/POSE'); sys.path.insert(0,'work/POSE/cloth'); from common import *; import numpy as np, runpy
sys.argv=[sys.argv[0],'--','none']
import importlib.util; sp=importlib.util.spec_from_file_location('dress','work/POSE/dress.py'); DR=importlib.util.module_from_spec(sp); sp.loader.exec_module(DR)
n='kick1'; m=DR.FT.men()[n]; c,rig,D,p,V=DR.assemble(n,m,True); bpy.context.view_layer.update()
seen={}
for o in sorted(c.objects,key=lambda o:o.name):
    if o.type!='MESH': print('OBJ',o.name,o.type); continue
    k=(o.name.split('.')[0].rstrip('0123456789_'),o.parent_bone); seen.setdefault(k,[]).append(o.name)
for k,v in seen.items(): print('PART',k[0],'bone',k[1],len(v),v[:4])
print('BONES',[b.name+'<'+(b.parent.name if b.parent else '-') for b in rig.data.bones])
