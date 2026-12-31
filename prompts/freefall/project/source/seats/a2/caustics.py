"""A2 | Animated prismatic caustic gobos, projected into the actual set."""
import numpy as np,math,bpy
from mathutils import Vector,Quaternion
from materials import Graph
import opticmaps,freefall_common as ff
from lighting import aim,light,keys,curve

def project(coll,name,targets,width,power,roll=0.,tracking=False):
    """Keys are frame, source, centre of projected fold, intensity."""
    frames,src,dst,gain=zip(*targets)
    if tracking:
        fr=np.arange(frames[0],frames[-1]+.25,.5)
    else:fr=np.arange(frames[0],frames[-1]+.5,1.)
    p,q=[np.stack([np.interp(fr,frames,vec) for vec in zip(*pairs)],axis=1) for pairs in (src,dst)]
    if tracking:
        dz=ff.fall_z(fr);p[:,2]+=dz;q[:,2]+=dz
    dist=np.linalg.norm(p-q,axis=1)
    aperture=width/np.median(dist)
    # Small enough to project sharply onto a lacquered board.
    ob=light(coll,'Prism '+name,0.,(1.,1.,1.),p[0],rad=.0009,target=q[0],angle=math.degrees(aperture)*1.33,shadows=True)
    lt=ob.data
    if lt.node_tree is None:lt.use_nodes=True
    lt.cycles.max_bounces=1;lt.spot_blend=.1
    g=Graph(lt)
    v=g.op('TexCoord',out='Normal')
    uv=g.vec('ADD',(.5,.5,0.),g.scale(v,1./aperture))
    c=g.image(opticmaps.image('prism',opticmaps.caustic),uv,'CLIP')
    g.node('OutputLight',g.emission(c))
    ob.rotation_mode='QUATERNION'
    turns=[tuple(aim(s,e)@Quaternion((0,0,1),roll+.13*math.sin(.063*f))) for s,e,f in zip(p,q,fr)]
    keys(ob,'location',fr,p)
    keys(ob,'rotation_quaternion',fr,turns)
    curve(lt,'energy',list(zip(frames,gain)),power)
    return ob

def build(coll):
    # Board left of the ball and one briefly near the lens on the right.
    project(coll,'apron',[
        (420,(-.52,-.48,1.2),(-.63,.51,0),0),
        (433,(-.44,-.48,1.0),(-.52,.08,0),.26),
        (442,(-.34,-.36,.72),(-.345,-.09,0),.91),
        (447,(-.29,-.32,.61),(-.246,-.127,0),1.),
        (461,(-.244,-.29,.51),(-.104,-.167,0),.04),
        (466,(-.244,-.29,.51),(-.1,-.17,0),0)],.187,150.,-.29)
    project(coll,'arc',[
        (451,(.92,-1.13,1.),(.74,-.7,0),0),
        (472,(.98,-1.22,.83),(.65,-.92,0),.32),
        (501,(.7,-1.8,.44),(.88,-1.67,0),.79),
        (536,(.92,-2.42,.55),(1.14,-2.66,0),1.),
        (608,(.96,-2.52,.54),(1.20,-2.78,0),.88),
        (625,(1.44,-3.07,.63),(1.73,-3.33,0),.35),
        (630,(1.64,-3.11,.51),(1.93,-3.37,0),0)],.354,143.,.6)
    # Wash across the lip of the balcony, illuminating the relief it crosses.
    project(coll,'balcony',[
        (470,(-5.1,11.84,5.04),(-5.36,16.85,4.11),0),
        (501,(-5.1,11.84,5.04),(-4.21,17.16,4.21),.5),
        (540,(-5.1,11.84,5.04),(-3.41,17.49,4.14),1.),
        (606,(-5.1,11.84,5.04),(-3.23,17.52,4.05),.87),
        (625,(-5.1,11.84,5.04),(-2.03,17.83,4.36),0)],.88,612.,.22)
    # A narrow flash skims the brass stem as the eye climbs.
    project(coll,'shaft',[
        (49,(-.14,-.31,4.15),(-.058,-.04,4.03),0),
        (56,(-.14,-.31,4.15),(-.028,-.04,4.18),.62),
        (62,(-.12,-.28,4.21),(.013,-.04,4.29),1.),
        (68,(-.12,-.28,4.25),(.054,-.04,4.44),0)],.094,2.9,.7,True)

