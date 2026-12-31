"""A2 | Fine dust and glass in actual physical time. Fixed topology for Cycles vector blur."""
from pathlib import Path
import math,sys,json
import bpy,numpy as np
from mathutils import Vector
import freefall_common as ff
from materials import Graph
from lighting import SOURCE,FOCUS,COOL,SPOT_KEYS,aim,light,keys,curve,obj,D

def mesh(coll,name,xyz,faces,mat):
    data=bpy.data.meshes.new('A2_'+name)
    data.from_pydata(xyz,[],faces);data.update()
    data.materials.append(mat)
    o=obj(coll,name,data)
    o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
    o.visible_transmission=False;o.visible_volume_scatter=False
    return o

def graph(name):
    mat=bpy.data.materials.new('A2_'+name)
    mat.cycles.emission_sampling='NONE'
    return Graph(mat)

def interval(ob,a,b):
    for f,t in ((max(0,a-1),True),(a,False),(b,False),(b+1,True)):
        ob.hide_render=t;ob.keyframe_insert('hide_render',frame=f)
    ob.hide_render=not (a<=1<=b)

def beam(coll):
    """Radiance integrated over a chord of a tapered beam. Both surfaces add
    and neither absorbs, preserving the blacks outside the thin spot."""
    g=graph('Silver haze')
    geo=g.node('NewGeometry').outputs
    # Facing dot is proportional to chord length. Close to tangent, feather to zero.
    facing=g.math('ABSOLUTE',g.vec('DOT_PRODUCT',geo['Normal'],geo['Incoming']))
    face=g.remap(facing,.014,.704)
    close=g.remap(g.op('LightPath',out='Ray Length'),.06,1.3)
    xyz=g.op('TexCoord',out='Object')
    z=g.op('SeparateXYZ',xyz,out=2)
    mist=g.noise(xyz,.55,3)
    falloff=g.remap(z,-23,-9,.068,1.93)
    amount=g.mul(g.mul(g.mul(face,face),close),g.mul(falloff,g.add(.38,mist)))
    level=g.value([(1,.00034),(355,.00049),(418,.00092),(457,.00175),(493,.0135),(521,.0388),(606,.038),(633,.028),(682,.0046),(720,.0026)],'Dust in spotlight')
    g.finish(g.addsh(g.op('BsdfTransparent'),g.emission(COOL,g.mul(level,amount))))
    N=80
    verts=[(r*math.cos(a),r*math.sin(a),-z) for r,z in [(.11,.1),(2.59,24.9)] for a in np.arange(N)*math.tau/N]
    faces=[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
    ob=mesh(coll,'Follow beam',verts,faces,g.m)
    ob.data.polygons.foreach_set('use_smooth',np.ones(N,bool))
    ob.location=SOURCE;ob.rotation_mode='QUATERNION'
    fr=np.r_[1.,np.arange(90.,452,3.),465.,520.,720.]
    keys(ob,'rotation_quaternion',fr,[tuple(aim(SOURCE,(FOCUS[0],FOCUS[1],float(z)+FOCUS[2]))) for z in ff.fall_z(fr)])

def shockwave(coll):
    """Broken swells of floor dust. Drag increases with outward speed."""
    rng=np.random.default_rng(20171)
    for j in (0,1):
        g=graph('Low dust %d'%j)
        uv=g.op('TexCoord',out='Object')
        density=g.op('Attribute',attribute_name='a2density',out='Factor')
        perlin=g.noise(uv,6.3,4,.63)
        coarse=g.noise(uv,2.8,3,.65)
        breaks=g.mul(g.remap(coarse,.27,.71,.06,1),g.remap(perlin,.16,.78,.27,1.2))
        amount=g.value([(1,0),(447,0),(456,.015),(478,.041),(517,.119),(546,.093),(611,.088),(627,.069),(644,.023),(688,0)],'Shock-front density')
        value=g.mul(g.mul(density,breaks),amount)
        tint=g.mix((.68,.47,.24),(.59,.74,.905),g.value([(1,0),(476,.24),(520,.88)],'Colour temperature'))
        g.finish(g.addsh(g.op('BsdfTransparent'),g.emission(tint,value)))
        n=416
        a=np.linspace(0,math.tau,n,endpoint=False)
        r=1+.018*np.sin(7*a+.37*j)+.011*np.cos(19*a+j)+.014*np.cos(13*a+1.9*j)+.008*np.sin(52*a+.17)
        heights=np.maximum(.15,.78+.29*np.sin(8*a+j)+.22*np.sin(14*a+j*.3)+.21*np.cos(29*a+j)+.13*np.cos(39*a+1.1))
        verts=[];faces=[];dens=[]
        for i,(ds,dz,k) in enumerate([(1.03,.001,0),(1.,.105,.88),(.978,.35,.63),(.948,.70,.29),(.895,1.,.0)]):
            rr=r*(ds+.007*np.sin(14*a+dz))
            verts.extend(zip(np.cos(a)*rr,np.sin(a)*rr,heights*dz))
            dens.extend(np.full(n,k))
            if i:
                for l in range(n):
                    d=(i-1)*n+l;e=(i-1)*n+(l+1)%n
                    faces.append((d,e,e+n,d+n))
        ob=mesh(coll,'Moving dust front %d'%j,verts,faces,g.m)
        attr=ob.data.attributes.new('a2density','FLOAT','POINT')
        attr.data.foreach_set('value',np.asarray(dens,np.float32))
        fr=np.arange(445.,694.)
        t=np.maximum(0,ff.phys(fr)-ff.T_HIT-.016*j)
        radius=.017+5.31*(1-np.exp(-3.67*t))*(1-.085*j)
        h=.003+.34*(1-np.exp(-5.*t))*(1+.39*j)
        keys(ob,'scale',fr,np.column_stack([radius,radius,h]))
        ob.location.z=.0018
        interval(ob,447,684)

def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-8)
def basis(direction):
    e=unit(np.cross(direction,(.071,.087,1.)))
    return e,unit(np.cross(direction,e))

class Fragments:
    """One deforming mesh of tetrahedra per family. An indexed face attribute
    keeps an individual hot or cool glint attached to its mote, even in motion."""
    def __init__(self,coll,name,colors,brightness,active=(1,720)):
        self.name=name;self.active=active
        n=len(brightness)
        g=graph(name+' radiance')
        col=g.op('Attribute',attribute_name='a2glint',out='Color')
        strength=g.op('Attribute',attribute_name='a2power',out='Factor')
        g.finish(g.emission(col,strength))
        faces=np.array([[0,1,2],[1,0,3],[0,2,3],[2,1,3]])[None,:,:]+4*np.arange(n)[:,None,None]
        self.ob=mesh(coll,name,np.zeros((4*n,3)),faces.reshape(-1,3),g.m)
        data=self.ob.data
        color=data.attributes.new('a2glint','FLOAT_COLOR','POINT')
        rgba=np.column_stack([colors,np.ones(n)])
        color.data.foreach_set('color',np.repeat(rgba,4,axis=0).astype(np.float32).ravel())
        self.attr=data.attributes.new('a2power','FLOAT','POINT')
        self.base=brightness
        self.ob.cycles.use_deform_motion=True
        if active!=(1,720):interval(self.ob,*active)
        self.pos=np.empty((n,4,3),np.float32)
    def commit(self,p,x,y,z,gain):
        v=self.pos
        v[:,0]=p-z;v[:,1]=p+x;v[:,2]=p-x+y;v[:,3]=p-y+z
        me=self.ob.data
        me.vertices.foreach_set('co',v.ravel())
        me.attributes['a2power'].data.foreach_set('value',np.repeat(self.base*gain,4).astype(np.float32))
        me.update()

def dust(coll):
    rng=np.random.default_rng(430928)
    n=2350
    src=np.vstack([rng.uniform([-3,-3,11.5],[3,3,17.8],(1050,3)),
                   rng.uniform([-6.,-6.2,.024],[6,7,5.7],(1170,3)),
                   rng.uniform([-.22,-1.02,14.66],[.23,-.29,15.03],(130,3))])
    sz=(rng.uniform(.00014,.00093,n)*rng.uniform(.5,1,n))[:,None]
    sz[-130:]*=.32
    a=rng.uniform(0,math.tau,n)
    phase=rng.uniform(1,4,n)
    drift=rng.uniform([-.055,-.04,-.101],[.064,.02,-.011],(n,3))
    rgb=rng.uniform([.66,.56,.41],[1.,.79,.69],(n,3));rgb[1050:2220]*=(.86,1.14,1.52)
    f=Fragments(coll,'Motes',rgb,.17+3.4*rng.random(n)**7)
    d=unit(rng.normal(size=(n,3)));x,y=basis(d)
    def update(t):
        w=a+t*phase
        p=src+drift*t+.024*np.stack([np.sin(w),np.cos(w),.24*np.sin(w*.73)],1)
        p[:,2]=np.maximum(.001,p[:,2])
        gain=.23+.77*np.sin(w)**4
        f.commit(p,sz*x,sz*y,sz*d,gain)
    return update

def glitter(coll):
    rng=np.random.default_rng(210082)
    n=3640
    sectors=27
    k=rng.integers(0,sectors,n)
    a=rng.uniform(0,math.tau,sectors)[k]+rng.normal(size=n)*rng.uniform(.013,.132,sectors)[k]
    start=rng.uniform(.006,.206,sectors)[k]+rng.uniform(-.012,.019,n)
    speed=rng.uniform(4.8,16.6,sectors)[k]*np.clip(rng.normal(.92,.224,n),.33,1.27)
    zspeed=rng.uniform(.4,10.65,sectors)[k]*np.clip(rng.normal(.89,.238,n),.32,1.28)
    rad=rng.uniform(.07,2.,sectors)[k]+rng.uniform(-.065,.09,n)
    z0=rng.uniform(.065,.70,sectors)[k]*rng.uniform(.36,1.43,n)
    a0=a+rng.uniform(-.16,.16,n)
    x0=rad*np.cos(a0);y0=rad*np.sin(a0)
    sz=(.0005+.0037*rng.random(n)**2)[:,None]
    d=unit(rng.normal(size=(n,3)));x,y=basis(d)
    spin=rng.uniform(6,33,n)
    phi=rng.uniform(0,math.tau,n)
    rgb=np.asarray([COOL,(.95,.96,1.),(.57,.805,1.),(1,.75,.46)])[rng.choice(4,n,p=(.36,.35,.16,.13))]
    f=Fragments(coll,'Glass powder',rgb,3.2+48*rng.random(n)**4,(447,657))
    def update(t):
        dt=np.maximum(0,t-ff.T_HIT-start)
        # Flight under linear drag with a short secondary bounce.
        dtime=-np.expm1(-dt*1.88)/1.88
        z=z0+(zspeed+ff.G/1.88)*dtime-ff.G*dt/1.88
        hit=np.maximum(0,-z)
        z=np.maximum(0,z)+np.maximum(0,hit*.23-1.38*hit**2)+.001
        pos=np.column_stack([x0+np.cos(a)*speed*dtime,y0+np.sin(a)*speed*dtime,z])
        angle=dt*spin+phi
        glint=.036+np.cos(angle)**18
        gate=np.clip(dt*248,0,1)*np.exp(-dt*.34-hit*5)
        ds=sz*gate[:,None]
        f.commit(pos,x*ds,y*ds,d*(ds*1.8),glint)
    return update

def sparks(coll):
    rng=np.random.default_rng(418)
    n=142
    start=rng.uniform(0,.016,n)**1.21-.00167
    source=np.array([.05,.05,float(ff.fall_z(418))+4.9])
    time0=float(ff.phys(418))
    motion=sys.modules.get('motion')
    if hasattr(motion,'power_cable'):
        try:
            pieces=motion.power_cable(time0+.00012)
            if len(pieces)==2:source=.5*(pieces[0][-1]+pieces[1][0])
        except (KeyError,FileNotFoundError):pass
    print('[A2] copper break',np.round(source,4),flush=True)
    direction=unit(rng.normal(size=(n,3))*[1.34,.93,.82]+np.array([.05,.58,-.82]))
    velocity=direction*rng.uniform(4.2,46.,(n,1));velocity[:,2]-=ff.G*time0*.65
    sz=rng.uniform(.0011,.0069,n)[:,None]
    v=unit(velocity);x,y=basis(v)
    life=rng.uniform(.029,.16,n)
    rgb=np.asarray([(1,.376,.094),(1,.625,.22),(.714,.84,1.)])[rng.choice(3,n,p=(.52,.31,.17))]
    dust=Fragments(coll,'Severed copper',rgb,rng.uniform(16,87,n),(418,505))
    def update(t):
        dt=np.maximum(0,t-time0-start)
        p=source+(velocity*(-np.expm1(-3.75*dt)/3.75)[:,None]);p[:,2]-=.5*ff.G*dt**2+ff.G*time0*start
        power=np.clip(dt*2000,0,1)*np.clip(1-dt/life,0,1)**2
        ds=sz*np.minimum(1,power*6)[:,None]
        dust.commit(p,ds*x,ds*y,ds*5.6*v,power)
    flash=light(coll,'Electric arc',0,(.65,.84,1),source,.051)
    curve(flash.data,'energy',[(1,0),(417.6,0),(418.45,83),(419.2,31),(422.4,1.07),(424,0)])
    # The mains cable is hidden behind the brass cage in this view. At the break
    # a second short occurs at the eye of a live brass socket on the right rim.
    origin=np.array([1.604,-1.552,2.274])
    if hasattr(motion,'state') and getattr(motion,'T',None) is not None:
        T=motion.T
        idx=next((j for j in np.flatnonzero(T['lamp']==20) if T['kinds'][T['kind'][j]]['name']=='lampcup'),None)
        if idx is not None:
            from lighting import cache_pos
            sample=cache_pos('fall',np.array([time0]),np.array([idx]),len(T['kind']))
            if sample is not None:origin=sample[0,0]+(-.045,-.056,float(ff.fall_z(418))-.084)
    print('[A2] secondary arc',np.round(origin,4),flush=True)
    q=light(coll,'Socket arc',0,(.62,.84,1.),origin,.047)
    curve(q.data,'energy',[(1,0),(417.6,0),(418.19,362),(419.4,168),(420.5,33),(422,0)])
    k=87
    rgb=np.asarray([(1.,.83,.55),(1.,.4,.091),(.633,.815,1.)])[rng.choice(3,k,p=(.50,.28,.22))]
    fork=Fragments(coll,'Arc at rim',rgb,rng.uniform(42,170,k),(418,453))
    v2=unit(rng.normal(size=(k,3))*[.52,.49,.53]+np.array([-1.27,.26,-1.32]))
    u2,w2=basis(v2)
    speed=rng.uniform(48.,91.,(k,1))
    velocity2=v2*speed
    velocity2[:,2]-=ff.G*time0
    release=rng.uniform(-.0008,.0037,k)
    lifetime=rng.uniform(.027,.052,k)
    size=rng.uniform(.00069,.00335,k)[:,None]
    def both(t):
        update(t)
        dt=np.maximum(0.,t-time0-release)
        pos=origin+(velocity2*(-np.expm1(-7.5*dt)/7.5)[:,None])
        pos[:,2]-=.5*ff.G*dt**2+ff.G*time0*release
        pos[:,2]=np.maximum(.002,pos[:,2])
        power=np.clip(5500*dt,0,1)*np.clip(1-dt/lifetime,0,1)**1.69*np.minimum(1.,pos[:,2]*50.)
        d=size*np.minimum(1.,power*4.)[:,None]
        fork.commit(pos,d*u2,d*w2,d*(v2*6.2),power)
    return both

def build(scene,coll):
    beam(coll);shockwave(coll)
    motes=dust(coll);burst=glitter(coll);arc=sparks(coll)
    def update(sc,*_):
        f=sc.frame_current_final;t=float(ff.phys(f))
        motes(t)
        if 445<f<659:burst(t)
        if 416<f<507:arc(t)
    update(scene)
    bpy.app.handlers.frame_change_pre.append(update)

