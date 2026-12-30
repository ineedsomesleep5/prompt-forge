"""Check only source assets used by MACHINES integration tests, no master writes."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shopfloor as sf
import ct,pivots
sc=ct.reset();bad=[];total=0
for seat,name in [('SHELL','shell'),('SHOPS','shops'),('LIGHT','light'),('MACHINES','screens'),('MACHINES','ride')]:
    top=ct.append(ct.out(seat,name+'.blend'),name.upper())
    for i in bpy.data.images:
        if i.source=='FILE' and i.type=='IMAGE':
            total+=1
            try:
                dims=tuple(i.size)
                if i.filepath.lower().endswith('.exr') or i.file_format=='OPEN_EXR' or min(dims)<1:
                    print(seat,i.name,i.filepath,dims, i.packed_file.size if i.packed_file else 'unpacked')
                if min(dims)<1:bad.append((seat,i.name))
            except Exception as exc:bad.append((seat,i.name,str(exc)))
    if seat=='SHOPS':
        for event in ('TURNTABLE','SPINNER'):
            o=bpy.data.objects.get('SHOPS_pivot_'+event)
            assert o and o['machine_cue']==event
            e=ct.events(id=event)[0]
            for f in [ct.F_END, e['frame'], e['frame']+29,1, e['end']-40, e['frame']+40]:
                sc.frame_set(f)
                assert abs(o.rotation_euler.z-pivots.angle(e,f,*o.location[:2]))<.003,(o.name,f,o.rotation_euler.z)
            print('PASS baked',event)
    sc=ct.reset()
print('Checked',total,'images. Failures',bad)
