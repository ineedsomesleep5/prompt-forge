"""Native-resolution, same-frame volume and sample controls on the frozen World1 scene."""
import bpy,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[2];driver=root/'farm'/'drive.py';base=list(sys.argv[:sys.argv.index('--')+1]);start=time.time()
cases=sys.argv[sys.argv.index('--')+1:]
volume=[]
for ob in bpy.context.scene.objects:
    if ob.type=='MESH':
        for m in ob.data.materials:
            if m and m.node_tree and any(n.type=='OUTPUT_MATERIAL' and n.inputs['Volume'].is_linked for n in m.node_tree.nodes):
                volume.append(ob);break
print('VOLUME',[o.name for o in volume])
for i,arg in enumerate(cases):
    name,spp,thr,fog,frames=arg.split(':')
    for o in volume:o.hide_render=fog=='0'
    sys.argv=base+['out='+str(root/'bench'/'masterbench'/name),'samples='+spp,'threshold='+thr,'frames='+frames,'final=1','exr=PIZ','budget='+str(max(1,46-(time.time()-start))),'pre='+str(root/'farm'/'quality.py')]
    print('SWEEP',name,flush=True)
    exec(compile(driver.read_text(),str(driver),'exec'),{'__name__':'__main__'})
    if time.time()-start>43:break
