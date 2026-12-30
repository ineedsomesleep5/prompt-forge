"""Read-only surface probes to distinguish in-frustum but concealed objects from real reflection risks.
CPU-only. Samples original evaluated mesh points. No image is generated and the section is unchanged."""
import bpy,sys,json,time,math,numpy as np
from pathlib import Path
from mathutils import Vector,Quaternion
HERE=Path(__file__).resolve().parent
src=Path(bpy.data.filepath)
k=src.stem[-1]
cam=json.loads((src.parent/'camera.json').read_text(encoding='utf-8-sig'))['frames']
s=bpy.context.scene
source=json.loads((HERE/'tests'/('pix_'+k+'.json')).read_text())
frames=(265,280,312,332,349,362,385,393,405,410,418,420,422,432) if k=='C' else (409,413,419,421,424,440,475,501,516,543,562,576,588)
first,last=frames[0]+12,frames[-1]-12
frames=range(first-12,last+13)
row={o['name']:o for o in source['objects'] if o['name'] in s.objects}
focus=['SHELL_BANNER_1','SHELL_BANNER_2','SHELL_BANNER_3','SHELL_floor_food','SHELL_fountain','SHELL_ledge','SHELL_DIRECTORY','SHOPS_FASHION_dressing','SHOPS_FASHION_mann_B','SHOPS_FASHION_mann_A','SHOPS_TV_dressing','SHOPS_ARCADE_dressing','SHOPS_RECORD_spinner','SHOPS_RECORD_dressing','MACHINES_ESC_Eastlight crushed','DECAY_ladder_section_01','DECAY_WetFloorSign_01','DECAY_round_spectacles','DECAY_plastic_broom','DECAY_trashbag','DECAY_trashbag2','DECAY_wheelchair_01','DECAY_palms_ESC','SHELL_planters']
from mathutils.bvhtree import BVHTree
def accel():
    global mins,maxs,tests,namesacc,cached
    candidates=[o for o in source['objects'] if not o['hidden'] and not o['instance'] and o['name'] in s.objects and 'glass' not in o['name'].lower() and not o['name'].startswith('LIGHT_')]
    mins=np.array([o['lo'] for o in candidates]).T.copy()
    maxs=np.array([o['hi'] for o in candidates]).T.copy()
    namesacc=[o['name'] for o in candidates]
    tests=[(s.objects[n].evaluated_get(deps),s.objects[n].matrix_world.inverted_safe()) for n in namesacc]
    cached={}
def probe(p,q,obj):
    d=q-p
    if d.length<.002:return True
    low=0.;high=1.
    for i in range(3):
        a=1./(d[i] if abs(d[i])>.000001 else .000001)
        b,c=((mins[i],maxs[i]) if a>0 else (maxs[i],mins[i]))
        low=np.maximum(low,(b-p[i])*a);high=np.minimum(high,(c-p[i])*a)
    for j in np.nonzero(low<=high)[0]:
        if namesacc[j]==obj:continue
        o,im=tests[j];key=o.data.as_pointer()
        if key not in cached:
            try:cached[key]=BVHTree.FromObject(o,deps)
            except:cached[key]=None
        tree=cached[key]
        if not tree:continue
        u=im@p;v=im@q-u
        if v.length<.00001:continue
        pt,n,idx,dist=tree.ray_cast(u,v.normalized(),v.length)
        if pt is not None and (o.matrix_world@pt-q).length>.003:return False
    return True
# The largest pieces are stationary relative to their openings in these shots.
s.frame_set(420 if k=='C' else 480)
deps=bpy.context.evaluated_depsgraph_get()
accel()
names=[n for n in focus if n in row]
pts={}
for n in names:
    o=s.objects[n].evaluated_get(deps)
    if o.type!='MESH':continue
    npoly=len(o.data.polygons)
    p=[o.matrix_world@o.data.polygons[i].center for i in np.linspace(0,npoly-1,min(npoly,64),dtype=int)]
    pts[n]=p
    if n=='SHELL_floor_food':pts[n]=[Vector((x,y,4.8)) for x in [41.6,42,44,47,54,66] for y in range(-12,13,3)]
stats={n:{} for n in names}
start=time.time();count=0
for f in frames:
    q=cam[f-1];eye=Vector(q['pos']);rot=Quaternion(q['quat']).inverted();lens=q['lens']*1920/36
    for n,points in pts.items():
        for key,axis,val in [('direct',-1,0),('floor',2,0),('window+',1,6.1),('window-',1,-6.1)]:
            coords=[]
            for p in points:
                target=p.copy()
                if axis>=0:
                    if (eye[axis]-val)*(p[axis]-val)<=0:continue
                    target[axis]=2*val-p[axis]
                x,y,z=rot@(target-eye)
                if z>-.04:continue
                u=960-lens*x/z;v=540+lens*y/z
                if u<0 or v<0 or u>=1920 or v>=1080:continue
                count+=1
                if axis>=0:
                    m=eye+(target-eye)*((val-eye[axis])/(target[axis]-eye[axis]))
                    if axis==1 and (m.z<.075 or m.z>2.91 or m.x<8 or m.x>29.6):continue
                    if not probe(eye,m-(m-eye).normalized()*.009,'SHELL_floor_ground' if axis==2 else 'SHELL_shopglass'):continue
                    if not probe(m+(p-m).normalized()*.009,p,n):continue
                elif not probe(eye,p,n):continue
                coords.append((u,v))
            if coords:
                x,y=np.asarray(coords).T
                stats[n].setdefault(key,[]).append([f,len(coords),round(max(max(x)-min(x),max(y)-min(y)),1)])
    dest=HERE/'tests'/('occ_'+k+'.json')
    dest.write_text(json.dumps(dict(last=f,samples=count,objects=stats),indent=1))
    print(f,count,round(time.time()-start,1),flush=True)
    if time.time()-start>150:break
