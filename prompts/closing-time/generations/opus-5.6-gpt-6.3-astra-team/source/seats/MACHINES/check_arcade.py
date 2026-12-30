"""Check the candidate camera's two front tubes through the actual store opening and glazing.
27 monitor-plane probes per frame. Count a rear tube only after the first transparent surface."""
import bpy,json,sys,math,collections
from mathutils import Quaternion,Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'common'))
import ct
sc=ct.reset()
for seat,f in [('MACHINES','screens'),('MACHINES','ride'),('SHOPS','shops'),('SHELL','shell')]:
    ct.append(ct.out(seat,f+'.blend'),f.upper())
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
path=root/'seats/CAMERA/out/candidate.json' if 'candidate' in argv else root/'common/camera.json'
cam=json.loads(path.read_text(encoding='utf-8-sig'))
print('Camera',cam.get('version'),path)
sc.frame_set(521);deps=bpy.context.evaluated_depsgraph_get()
crt={o.get('ct_ev'):o for o in sc.objects if o.get('ct_kind')=='crt'}
def visibility(ray,p,q,crt):
    delta=q-p
    direction=delta.normalized()
    for _ in range(12):
        length=(q-p).length
        hit,co,normal,i,o,m=sc.ray_cast(ray,p,direction,distance=length+.055)
        if not hit:return 'miss'
        if o.original==crt or o==crt:return 'visible'
        mat=None
        if i<len(o.data.polygons) and o.material_slots:
            mat=o.material_slots[o.data.polygons[i].material_index].material
        if mat and mat.node_tree:
            if any(n.type in ('BSDF_GLASS','BSDF_TRANSPARENT','BSDF_REFRACTION') or n.type=='BSDF_PRINCIPLED' and n.inputs['Transmission Weight'].default_value>.5 for n in mat.node_tree.nodes) or 'glass' in mat.name.lower():
                p=co+direction*.00034;continue
        return o.name
    return 'obscured'
for k in ('CAB_01','CAB_02'):
    o=crt[k];e=ct.events(id=k)[0]
    limits=[];block=collections.Counter()
    for f in range(e['frame'],e['frame']+25):
        state=cam['frames'][f-1]
        p=Vector(state['pos'])
        R=Quaternion(state['quat']).inverted()
        seen=0;inside=0
        for j in range(-4,5):
            for l in (-1,0,1):
                q=o.matrix_world@Vector((.023,.057*j,.084*l))
                v=R@(q-p)
                x,y=.5-state['lens']*v.x/(36*v.z),.5+state['lens']*v.y/(20.25*v.z)
                if 0<=x<=1 and 0<=y<=1 and v.z<0:
                    inside+=1
                    answer=visibility(deps,p,q,o)
                    if answer=='visible':seen+=1
                    else:block[answer]+=1
        limits.append((f,seen,inside))
    print(k,'frame, clear rays, inside image',limits)
    print('blockers',block.most_common(6))
