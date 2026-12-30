import bpy,glob,os
for f in sorted(glob.glob('publish/F_*.blend')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(os.path.abspath(f),link=True) as (a,b): b.images=list(a.images)
    for i in bpy.data.images:
        if i.source=='FILE' and not i.packed_file: print('EXT',os.path.basename(f),i.name,i.filepath,os.path.exists(bpy.path.abspath(i.filepath,library=i.library)))
print('done')
