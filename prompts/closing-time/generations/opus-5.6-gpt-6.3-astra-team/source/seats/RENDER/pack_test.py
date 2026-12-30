"""Pack currently open test world to an isolated snapshot, no changes to anyone's source."""
import bpy,os,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
dest=root/'bench'/'fixed'/'packed.blend'
tmp=dest.with_suffix('.tmp.blend')
bpy.ops.file.pack_all()
missing=[im.name for im in bpy.data.images if im.users and im.source in {'FILE','TILED','SEQUENCE','MOVIE'} and im.filepath and not im.packed_file]
assert not missing,missing
bpy.ops.wm.save_as_mainfile(filepath=str(tmp),copy=True,compress=False,relative_remap=True)
os.replace(tmp,dest)
print('SAVED',dest,dest.stat().st_size)
