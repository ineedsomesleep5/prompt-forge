import sys; sys.path.insert(0,'core'); import film; from common import *
S=film.build([370],(322,413),only=["POSE"])
for i in bpy.data.images:
    if i.library or 'hamon' in i.name: print('IMG',i.name,'|',i.library and i.library.filepath[-60:],'|',i.filepath[-70:],'|',i.source,bool(i.packed_file),i.users,tuple(i.size))
