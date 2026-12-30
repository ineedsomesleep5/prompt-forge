"""Check one section's external IDs and raster limits before a full package build."""
import bpy,sys,json,time
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from detail import deduplicate,resize
from validate_images import inventory
s=bpy.context.scene
source=Path(bpy.data.filepath)
k=s.get('ct_section','B')
start=time.time()
changes=deduplicate()
print('Merged',changes,flush=True)
with resize(k,True) as remapped:
    img,errors=inventory()
    assert not errors,errors
    for item in remapped.values():
        h=img[item['image']]
        assert [h['w'],h['h']]==item['size'],item
    reduction=sum((r['source'][0]*r['source'][1]-r['size'][0]*r['size'][1])*4 for r in remapped.values())/1048576
    print('Checked',len(remapped),'repacked images, RGBA saving',round(reduction,1),'MiB in',round(time.time()-start,2),'s',flush=True)
    (here/'audit'/('trial_'+k+'.json')).write_text(json.dumps({'source':str(source),'duplicate':changes,'resized':remapped},indent=2),encoding='utf8')
print('PASS',len(bpy.data.images),flush=True)
