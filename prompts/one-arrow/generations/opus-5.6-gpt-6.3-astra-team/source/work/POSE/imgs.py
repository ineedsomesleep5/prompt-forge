import sys; sys.path.insert(0,'core'); from common import *
tot=0
for n in args():
    reset()
    with bpy.data.libraries.load(P(f'publish/F_{n}.blend'),link=True) as (a,b): b.collections=[f'F_{n}']
    for i in bpy.data.images:
        if i.source=='VIEWER': continue
        w,h=i.size; print('IMG',n,i.name[:40],i.source,w,h,'packed' if i.packed_file else 'file',i.filepath[-60:],'float' if i.is_float else '', i.colorspace_settings.name)
