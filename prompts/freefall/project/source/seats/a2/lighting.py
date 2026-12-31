"""FREEFALL | A2. Sixty independent practicals, side keys and the upper loge spot."""
import bpy,sys,math,json,os
from pathlib import Path
from mathutils import Vector
import numpy as np
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
sys.path[:0]=[str(ROOT/'common'),str(D)]
import freefall_common as ff
from materials import Graph

SOURCE=(-10.65,8.74,14.64)
FOCUS=(.22,.15,1.63)
COOL=(.728,.866,1.)
LAMP=(1.,.43,.138)
GOLD=(1.,.576,.266)
SPOT_KEYS=[(1,.044),(97,.066),(280,.088),(385,.125),(447,.146),(465,.245),(492,.57),(510,1.071),(521,1.292),(607,1.298),(628,1.538),(649,1.087),(669,.869),(681,.422),(720,.371)]

def keys(obj,prop,fr,vals):
    vals=np.asarray(vals,float)
    if vals.ndim==1:vals=vals[:,None]
    setattr(obj,prop,vals[0].tolist() if vals.shape[1]>1 else float(vals[0,0]))
    obj.keyframe_insert(prop,frame=float(fr[0]))
    act=obj.animation_data.action
    curves=[c for layer in act.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves]
    for c in curves:
        if c.data_path!=prop:continue
        k=c.keyframe_points
        k.add(len(fr)-1)
        k.foreach_set('co',np.ascontiguousarray(np.column_stack([fr,vals[:,c.array_index]]),np.float32).ravel())
        k.foreach_set('interpolation',np.full(len(fr),1,np.int32))
        c.update()

def curve(obj,prop,points,scale=1):
    frames,values=zip(*points)
    keys(obj,prop,frames,np.asarray(values)*scale)

def obj(coll,name,data):
    ob=bpy.data.objects.new('A2_'+name,data);coll.objects.link(ob)
    return ob

def aim(p,target):return (Vector(target)-Vector(p)).to_track_quat('-Z','Y')

def light(coll,name,power,color,p,rad=.045,target=None,rectangle=None,angle=None,shadows=True):
    lt=bpy.data.lights.new('A2_'+name,'AREA' if rectangle else 'SPOT' if angle else 'POINT')
    ob=obj(coll,name,lt)
    ob.location=p;lt.energy=power;lt.color=color;lt.use_shadow=shadows
    if rectangle:lt.shape='RECTANGLE';lt.size,lt.size_y=rectangle
    else:lt.shadow_soft_size=rad
    if angle:lt.spot_size=math.radians(angle);lt.spot_blend=.25
    if target is not None:ob.rotation_euler=aim(p,target).to_euler()
    return ob

def cache_folder(key):
    base=D.parent/'o2/cache'
    current=base/'current.json'
    if current.is_file():
        return base/json.loads(current.read_text()).get(key,'')
    return base

def read_table():
    table=cache_folder('fall')
    if not (table/'pieces.npz').exists() or not (table/'kinds.json').exists():table=ROOT/'layout'
    fn=table/'pieces.npz';kn=table/'kinds.json'
    if not fn.exists() or not kn.exists():return
    with np.load(fn) as cols:
        tab={k:cols[k] for k in ('pos','kind','lamp','tier','lamp_gain') if k in cols.files}
    kinds=json.loads(kn.read_text())
    if isinstance(kinds,dict):kinds=kinds['kinds']
    names=np.array([x['name'] for x in kinds])[tab['kind']]
    ii=np.flatnonzero((names=='filament') & (tab['lamp']>=0))
    if not len(ii):ii=np.flatnonzero((names=='bulb') & (tab['lamp']>=0))
    ii=ii[np.argsort(tab['lamp'][ii])]
    return tab,names,ii

def cache_pos(phase,t,ii,n):
    """Only page in a few lamp coordinates. O2 motion.state() fully expands 45k rows."""
    path=cache_folder(phase)
    f=path/(phase+'_p.npy');times=path/(phase+'.npz')
    if not (f.is_file() and times.is_file()):return
    try:arr=np.load(f,mmap_mode='r')
    except (ValueError,OSError,EOFError):return
    if arr.shape[1]!=n:return
    with np.load(times) as tfile:clock=tfile['t']
    if len(clock)!=len(arr):return
    idx=np.clip(np.searchsorted(clock,t,side='right')-1,0,len(arr)-2)
    w=np.clip((t-clock[idx])/(clock[idx+1]-clock[idx]),0,1)[:,None,None]
    a=arr[idx[:,None],ii[None,:]];b=arr[idx[:,None]+1,ii[None,:]]
    return a+(b-a)*w

def lamp_points():
    a=read_table()
    if a is None:return
    tab,names,ii=a
    fr=np.arange(0.,645)
    t=ff.phys(fr)
    n=len(tab['pos']); nf=(t<ff.T_HIT).sum()
    p=np.broadcast_to(tab['pos'][None,ii,:],(len(fr),len(ii),3)).copy()
    fall=cache_pos('fall',t[:nf],ii,n)
    if fall is not None:p[:nf]=fall
    p[:nf,:,2]+=ff.fall_z(fr[:nf])[:,None]
    burst=cache_pos('burst',t[nf:],ii,n)
    if burst is not None:p[nf:]=burst
    # A1/O3 can run independently of O2 during layout revisions.
    motion=sys.modules.get('motion')
    if motion is None and (D.parent/'o2'/'motion.py').exists():
        try:
            sys.path.insert(0,str(D.parent/'o2'))
            import motion
        except ImportError:motion=None
    if hasattr(motion,'lamp_level') and burst is not None and (cache_folder('burst')/'shards.npz').is_file():
        if hasattr(motion,'_open'): motion._open()
        lv=np.stack([np.asarray(motion.lamp_level(float(u)),float) for u in t])
        level=lv[:,tab['lamp'][ii]]
        # A tiny local discharge as each metal coil opens. Never brighten a whole tier.
        gone=np.argmax(level<.36,axis=0)
        pulse=np.exp(-((fr[:,None]-gone[None,:]+1.36)/.89)**2)
        level=level+.82*pulse*(gone[None,:]>447)
    else:
        rng=np.random.default_rng(232)
        die=451+17*(np.maximum(1,tab['tier'][ii])-1)+rng.uniform(1,16,len(ii))
        dt=fr[:,None]-die[None,:]
        level=np.clip(-dt/3+.24,0,1)+1.64*np.exp(-((dt+1.56)/.79)**2)
        level*=tab.get('lamp_gain',np.ones(len(ii)))[None,:]
    return fr,p,np.maximum(level,0),tab['lamp'][ii]

def cooling_wire(coll,number,fr,pos,lv):
    """A handful of copper filaments stay incandescent for a fraction of a second.
    The lamps themselves are dead. Decay is integrated on the physical time map."""
    crossed=np.flatnonzero((fr>449)&(lv<.17))
    if not len(crossed):return
    f0=int(crossed[0]); t0=float(ff.phys(f0));dt=ff.phys(fr)-t0
    amount=np.exp(-np.maximum(0,dt)/.174)*np.clip(dt/.006+1,0,1)
    amount*=np.clip(1.-(dt-.51)/.071,0,1)
    hot=(1.,.038,.0018)
    lamp=light(coll,'Ember_%d'%number,0,hot,pos[0],.022)
    keys(lamp,'location',fr,pos)
    keys(lamp.data,'energy',fr,amount*np.interp(fr,[1,502,515,538],[.45,.45,1.97,3.67]))
    keys(lamp.data,'color',[1,493,507,538],[(1.,.205,.024),(1.,.205,.024),(1.,.144,.012),hot])
    if number not in (34,35,47):return
    m=bpy.data.materials.new('A2_Ember_%d'%number);m.cycles.emission_sampling='NONE'
    g=Graph(m)
    power=g.value([(f0-3,0),(f0,13.4),(f0+3,12.5)]+[(int(i),float(amount[i])*12.5) for i in range(f0+6,len(fr),3)]+[(650,0)],'Incandescence')
    geo=g.node('NewGeometry').outputs
    face=g.remap(g.vec('DOT_PRODUCT',geo['Normal'],geo['Incoming']),.08,.995)
    centre=g.mul(face,face)
    heat=g.mix((.539,.009,.0002),(1.,.099,.006),centre)
    g.finish(g.emission(heat,g.mul(power,g.add(.028,g.mul(centre,1.14)))))
    # A tiny, softly shaded ellipsoid around the core of three coils. The other
    # cooling filaments only return red light to the brass beside them.
    import bmesh
    data=bpy.data.meshes.new('A2_Hot Coil')
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=3,radius=.0045)
    for v in bm.verts:v.co.z*=1.47
    bm.to_mesh(data);bm.free()
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),bool))
    data.update();data.materials.append(m)
    ob=obj(coll,'Afterglow_%d'%number,data);ob.visible_shadow=False
    keys(ob,'location',fr,pos)
    sz=np.sqrt(np.minimum(1.,amount*2.8))
    keys(ob,'scale',fr,np.repeat(sz[:,None],3,axis=1))

BREATH=[(1,1.),(231,1.),(234,.964),(236,1.041),(238,.951),(241,1.017),(244,.893),(245,.93),(247,1.039),(250,.963),(253,1.017),(257,1.)]

def accents(coll):
    """A thin strip reflected through the one crystal O1 is focusing on.
    The coordinates come from O2's table, including the physical strand movement.
    """
    table=read_table()
    where=ROOT/'layout/subjects.json'
    if table is None or not where.exists():return
    tab,names,_=table
    schedule=json.loads(where.read_text())
    times=[];targets=[]
    colors=[(1.,.735,.465),(.753,.876,1.),(1.,.731,.372),(.801,.91,1.),(1.,.797,.574)]
    offsets=[(-.172,.236,.156),(-.214,.097,.06),(.042,.193,.017),(.196,.045,.067),(-.156,.051,.046)]
    for j,subject in enumerate(s for s in schedule if 'row' in s):
        if j>=len(colors):break
        if subject['kind']=='drop_l':j=4
        lo,hi,anchor=subject['first'],subject['last'],np.array(subject['hang'])
        row=subject['row']
        if row>=len(names) or names[row]!=subject['kind'] or np.linalg.norm(tab['pos'][row]-anchor)>.066:
            matches=np.flatnonzero(names==subject['kind'])
            if not len(matches):continue
            row=matches[np.argmin(np.linalg.norm(tab['pos'][matches]-anchor,axis=1))]
        fr=np.arange(lo-7.,hi+8.)
        pos=cache_pos('fall',ff.phys(fr),np.array([row]),len(names))
        pos=np.repeat(anchor[None,:],len(fr),axis=0) if pos is None else pos[:,0]
        pos[:,2]+=ff.fall_z(fr)
        d=np.array(offsets[j])
        ob=light(coll,'Facet strip %d'%j,0,colors[j],pos[0]+d,target=pos[0],rectangle=(.018,.211))
        ob.data.cycles.max_bounces=4
        keys(ob,'location',fr,pos+d)
        curve(ob.data,'energy',[(lo-7,0),(lo+1,.77),((lo+hi)*.5,1.),(hi-1,.77),(hi+7,0)],(.216,.253,.219,.282,.126)[j])
        for f,p in zip(fr,pos):
            if lo<=f<=hi:
                times.append(f);targets.append(p)
    if times:
        target=obj(coll,'Lens target',None)
        keys(target,'location',times,targets)

def lamps(coll):
    packet=lamp_points()
    if packet is None:return
    fr,pos,lv,ids=packet
    for j,num in enumerate(ids):
        lv[:,j]*=np.interp(fr,*zip(*BREATH))
        ob=light(coll,'Tungsten_%02d'%num,0,LAMP,pos[0,j],.0162)
        # Keep transmission from these small sphere emitters. A little variation
        # between ageing bulbs is encoded in O2's lamp_level attribute.
        ob.data.cycles.max_bounces=6
        keys(ob,'location',fr,pos[:,j])
        keys(ob.data,'energy',fr[::1],lv[:,j]*(np.interp(fr,[1,245,263,288,301,318,341,369,402,427],[.063,.063,1.18,1.62,1.22,.063,.063,2.,2.35,.085]) if int(num)>=60 else 1.)*np.interp(fr,[1,32,68,129,170,341,369,387,403,437,526],[1.53,1.62,3.48,3.46,2.31,2.48,8.53,12.57,11.08,3.66,3.66]))
        if int(num) in (32,34,35,37,44,46,47,56,58):cooling_wire(coll,int(num),fr,pos[:,j],lv[:,j])
    print('[A2] practicals',len(ids),'positions',np.round(pos[1,0],3),'level f1/455/495/525',np.round(lv[[1,455,495,525]].mean(axis=1),3),flush=True)

def follow(coll):
    s=light(coll,'Follow',0,COOL,SOURCE,.109,FOCUS,angle=11.2)
    s.data.spot_blend=.22
    s.rotation_mode='QUATERNION'
    fr=np.r_[1.,np.arange(90.,452,3.),465.,520.,720.]
    keys(s,'rotation_quaternion',fr,[tuple(aim(SOURCE,(FOCUS[0],FOCUS[1],float(z)+FOCUS[2]))) for z in ff.fall_z(fr)])
    curve(s.data,'energy',SPOT_KEYS,24200)
    # A narrow reflector around the lens, for crystal and specular edges.
    q=light(coll,'Parabolic return',0,COOL,(-8.54,6.96,11.96),target=FOCUS,rectangle=(.85,.36),shadows=True)
    curve(q.data,'energy',SPOT_KEYS,256)
    return s

def bounce(coll):
    # Thin house reflections. Rigged to the fall, these travel through bevels
    # rather than painting a broad fill over the boards.
    fr=np.r_[1.,np.arange(95.,451,2),451.,525.,720.]
    for i,(p,target,wh,c,power,tail) in enumerate([
        ((-3.6,-1.75,4.98),(-.2,.01,2.59),(.42,3.18),(1,.71,.415),85.,.056),
        ((3.5,.84,2.02),(.18,.0,2.27),(.29,3.24),(1,.84,.603),58.,.037),
        ((-1.,3.50,3.15),(0,0,2.52),(2.27,.17),(.69,.807,1.),54.,.058),
        ((1.56,-1.64,6.1),(0.,0.,4.5),(.26,1.04),(1,.645,.392),36.,.028),
    ]):
        q=light(coll,'Return_%d'%i,0,c,p,target=target,rectangle=wh)
        values=np.broadcast_to(np.array(p), (len(fr),3)).copy()
        values[:,2]+=ff.fall_z(fr)
        keys(q,'location',fr,values)
        curve(q.data,'energy',[(1,.43),(34,.47),(68,1.),(112,1.),(140,.61),(180,.309),(210,.243),(285,.259),(330,.42),(377,.62),(407,.81),(451,1.),(485,.42),(520,tail),(695,tail)],power)
    # Cross the steel with a warm filament return and a cool upper gallery slit.
    # Long, narrow sources catch individual wires without filling their valleys.
    for name,p,wh,c,w in [
            ('Wire amber',(-.285,.073,16.866),(.074,.47),(1.,.614,.292),1.83),
            ('Wire silver',(.26,.095,16.891),(.059,.41),(.67,.835,1.),1.47),
            ('Wire eyelight',(.156,-.248,16.94),(.136,.042),(.96,.87,.71),.41)]:
        q=light(coll,name,0,c,p,target=(0.,0.,16.844),rectangle=wh)
        curve(q.data,'energy',[(1,0),(42,0),(56,.61),(69,1.),(94,1.12),(98,1.19),(113,.41),(136,0)],w)
    # A narrow bounce from below catches the dishes and the base of the stem
    # when O1 racks focus over the bowl.
    p=(-.35,.31,.17)
    q=light(coll,'Lower bowl',0,(1.,.731,.418),p,target=(.0,0.,.72),rectangle=(.065,.29))
    lower=np.broadcast_to(np.array(p),(len(fr),3)).copy()
    lower[:,2]+=ff.fall_z(fr)
    keys(q,'location',fr,lower)
    curve(q.data,'energy',[(1,0),(248,0),(264,1.04),(283,2.86),(296,2.28),(309,0)])
    # Warm spill over the crown while the camera peers down past the shackle.
    q=light(coll,'Crown return',0,(1.,.729,.437),(-1.22,-1.33,17.35),target=(.09,.04,15.88),rectangle=(.36,1.36))
    curve(q.data,'energy',[(1,0),(106,0),(120,5.7),(133,18.2),(151,21.3),(168,6.1),(181,0)])
    # Gentle upward bounce to reveal the ceiling behind the chandelier.
    q=light(coll,'Vault',0,(1,.671,.382),(0,0,17.94),target=(0,0,21),rectangle=(4.3,3.8))
    curve(q.data,'energy',[(1,41),(165,55),(248,47),(381,90),(454,77),(520,34),(715,21)])
    # A final sliver of the follow spot across the collapsed brass. Far enough
    # upstage to reflect only in the bent crowns and the ridges of the wreck.
    q=light(coll,'Wreck rim',0,(.716,.875,1.),(-2.82,2.91,2.39),target=(0.,-.42,.67),rectangle=(.09,2.12))
    curve(q.data,'energy',[(1,0),(604,0),(622,21.),(640,69.),(656,83.),(669,76.),(681,16.),(692,6.2),(720,6.2)])
    q=light(coll,'Skid',0,(.874,.923,1.),(2.33,-5.51,.756),target=(.81,-5.82,.10),rectangle=(.089,1.21))
    curve(q.data,'energy',[(1,0),(639,0),(649,3.88),(658,5.23),(670,4.42),(683,0.)])
    # Natural floor reflection makes the last piece read in the dark.
    for name,p,wh,c,power in [
            ('Footlight',(.94,-6.88,.57),(.035,.29),(1,.652,.308),1.03),
            ('Side return',(.07,-7.44,.38),(.2,.063),COOL,.43)]:
        q=light(coll,name,0,c,p,target=(.585,-7.365,.017),rectangle=wh)
        curve(q.data,'energy',[(1,0),(619,0),(644,.46),(672,1.),(720,1.)],power)

def build(scene,collection):
    w=bpy.data.worlds.new('A2_WarmBlack')
    scene.world=w
    w.color=(.0083,.0043,.0028)
    lamps(collection);follow(collection);bounce(collection);accents(collection)

