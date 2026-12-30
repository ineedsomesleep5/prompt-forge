"""One-time correction for the v2d inspection scene. The approved sections stay untouched."""
from pathlib import Path
import bpy,sys,json,time,hashlib,os
src=Path(bpy.data.filepath);out=src.parent
assert out.name=='v2d' and src.name=='master.blend'
doc=json.loads((out/'build.json').read_text())
def sig(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sig(src)==doc['master']['sha256']
s=bpy.context.scene
m=next(v.material for v in s.objects['SHELL_floor_ground'].material_slots if v.material.node_tree and v.material.node_tree.nodes.get('DK_Near'))
t=m.node_tree;mask=t.nodes['DK_Near'].inputs[0]
print('Water material',m.name,'linked',mask.is_linked,flush=True)
if mask.is_linked:
    assert mask.links[0].from_node.name=='DK_Swap'
    t.links.remove(mask.links[0])
    for fr,value in [(741,0.),(747,0.),(770,1.),(819,1.),(850,0.),(870,0.)]:
        mask.default_value=value;mask.keyframe_insert('default_value',frame=fr)
    for f,y in [(745,0),(793,1),(851,0)]:
        s.frame_set(f);assert abs(mask.default_value-y)<1e-4
    s.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    tmp=src.with_suffix('.keyed.blend')
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),copy=True,compress=False,relative_remap=True)
    os.replace(tmp,src)
    doc['master']['before_floor_envelope']=doc['master']['sha256']
    doc['master'].update(mtime=src.stat().st_mtime_ns,bytes=src.stat().st_size,sha256=sig(src))
    (out/'reports'/('lamps_'+doc['master']['sha256'][:12]+'.json')).write_bytes((out/'lamps.json').read_bytes())
    (out/'inputs'/'final_keys.py').write_bytes(Path(__file__).read_bytes())
    (out/'build.tmp').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf8')
    os.replace(out/'build.tmp',out/'build.json')
print('Checked',doc['master']['sha256'],flush=True)
