"""CLOSING TIME | The operator. CPython, no Blender session needed.
Every interpolation is in physical time. A Gaussian over velocity corners represents the
gimbal initially resisting a pan, then settling after it. No interpolated look-at targets.
"""
from pathlib import Path
import sys,os,json,math
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'common'))
import ct as c
sys.path.insert(0,str(root/'seats/TABLE'))
from cupgeo import TOPZ,LEVEL,RIM_C
version='1.8'
F=np.arange(c.F_START,c.F_END+1); t=c.t(F)
def blend(a,b):
    x=np.clip((t-a)/(b-a),0,1)
    return x**3*(10-15*x+6*x*x)
def curve(pts,sigma=.17,linear=False):
    T,*D=np.array(pts,float).T
    assert (np.diff(T)>0).all()
    def e(V):
        y=np.interp(t,T,V) if linear else PchipInterpolator(T,V)(np.clip(t,T[0],T[-1]))
        return gaussian_filter1d(y,sigma*c.FPS,mode='nearest') if sigma else y
    return np.array([e(v) for v in D]).T if len(D)>1 else e(D[0])
def osc(freq,cycle):
    return np.sin(2*np.pi*(freq*t+cycle))
def triples(x,y,z):
    return np.column_stack([x,y,z])
# The body floats to the opposite side of the aisle before each look. Settle the
# forward pace during the glance and make distance between storefronts.
# X and Y approach ct.CUP in its own coordinates. Approach low, then reveal the coffee.
X,Y,Z=c.CUP; R=TOPZ/1000; C=LEVEL/1000; CH=c.CLOCK_HALF; CZ=c.CLOCK[2]
P=curve([
    (-1,-CH-.583,.548,CZ+.252),(0,-CH-.583,.548,CZ+.252),(1.48,-CH-.587,.549,CZ+.25),
    (2.45,-CH-.616,.552,CZ+.24),(3.5,-CH-.70,.559,CZ+.214),(4,-CH-.789,.57,CZ+.183),
    (4.9,-1.86,.692,3.527),(5.84,-2.438,.415,3.50),(6.36,-2.34,-.18,3.41),
    (7.25,-1.52,-1.31,2.985),(8.34,.122,-1.737,2.307),(9.62,2.277,-1.199,1.761),
    (11.19,4.19,.224,1.615),(12.51,5.56,.676,1.539),(13.29,6.401,.656,1.535),
    (14.35,7.968,.314,1.623),(15.51,9.641,-.112,1.551),(16.29,10.493,-.056,1.552),
    (17.4,12.64,.301,1.607),(18.51,14.738,.584,1.555),(19.29,15.601,.547,1.537),
    (20.40,17.72,.217,1.595),(21.51,20.129,-.078,1.509),(22.29,21.05,-.109,1.482),
    (23.83,24.275,-.666,1.357),(24.92,26.796,-.965,1.317),
    (26.02,29.244,c.ESC_Y_UP,1.655),(26.72,30.56,-.66,2.06),
    (28.52,33.84,-.186,4.097),(30.60,37.545,-.137,6.033),
    (31.57,38.64,-.079,6.391),(32.32,38.763,-.054,6.441),
    (33.82,38.896,-.052,6.469),(34.67,39.22,-.13,6.53),
    (36.58,40.86,-.539,6.478),(38.56,43.02,-.884,6.244),
    (40.46,45.35,-.001,5.844),(41.59,46.93,.789,5.658),
    (43.3,49.4,1.848,5.521),(44.5,51.2,2.20,5.526),
    (45.87,53.116,1.854,5.723),(47.05,54.134,1.055,5.944),
    (48.21,54.36,-.24,6.022),(49.52,53.907,-.974,6.012),
    (50.96,X+1.51,Y+.088,Z+.415),(52.05,X+.87,Y+.07,Z+.335),
    (53.04,X+.546,Y+.055,Z+.266),(54.55,X+.338,Y+.051,Z+.204),
    (56.10,X+.252,Y+.045,Z+R+.089),(57.62,X+.22,Y+.04,Z+R+.079),
    (59.9,X+.214,Y+.038,Z+R+.077),(61,X+.214,Y+.038,Z+R+.077)
],.215)
# Handheld gimbal. No accumulated shake, no octave noise. Centimetres in the room,
# tenths of a millimetre at macro distance, two breaths in the still wide.
w=curve([(0,.022),(4,.117),(6.5,.77),(10.05,1),(24,.92),(26,.86),(28.2,.58),
         (31.8,.18),(34,.16),(37,.66),(41,.91),(45,.77),(48,.43),(52,.14),(56,.021),(60,.011)])
P+=w[:,None]*triples(.023*osc(.447,.47)+.004*osc(1.32,.35),
                      .030*osc(.338,.12)+.008*osc(.907,.73),
                      .017*osc(.318,.32)+.008*osc(1.47,.54)+.003*osc(1.152,.15))

# Open the arcade view early enough to see the two front cabinets ignite.
P[:,0]-=.155*(blend(19.39,21.35)-blend(21.39,23.40))
P[:,1]+=.126*(blend(19.45,21.46)-blend(21.61,23.35))
# The hand settles and the operator slows at the payphones before walking on.
P[:,0]+=.187*(blend(34.0,35.44)-2*blend(35.23,36.19)+blend(35.98,37.67))
# Pan through a shoulder, a soft velocity peak, then settle on a detail while
# translation continues. Integrate a symmetric speed profile to control hold duration.
def pan(a,b,u,v,profile):
    r=PchipInterpolator(*np.array(profile).T).antiderivative()
    x=np.clip((t-a)/(b-a),0,1); w=np.minimum(x,1-x)
    d=(r(w)-r(0))/(2*(r(.5)-r(0)))
    return u+(v-u)*np.where(x>.5,1-d,d)
yaw=curve([(0,-22.66),(1.55,-22.64),(2.44,-22.32),(3.77,-20.88),(4.28,-19.71),
           (5.93,-6.44),(6.74,-1.5),(7.43,7.20),(8.39,24.5),(9.11,30.4),(9.76,30.4),
           (12.9,-30.3),(15.9,33.78),(18.9,-27.63),(21.9,33.32),(22.31,33.21),
           (23.68,9.31),(24.34,3.25),(25.84,.8),(26.305,.81),
           (28.23,79.07),(29.525,110.8),(30.73,158.01),(31.25,179.65),(31.9,179.95),
           (33.86,179.77),(34.4,179.77),(37.63,44.6),(38.2,44.55),(39.0,44.5),
           (39.57,43.6),(40.62,32.9),(41.33,23),(42.34,7.7),(43.19,-5.1),
           (44.48,-44.8),(45.60,-85.0),(46.95,-130.2),(48.45,-162.7),
           (49.48,-174.1),(50.52,-177.97),(52.6,-179.2),(54,-179.62),
           (56.75,-175.4),(58.55,-175.86),(60,-176.07)],.218,True)
arc=[(0,0),(.05,.68),(.1,3.1),(.151,6.05),(.204,25.7),(.259,30.42),(.5,31.51)]
glance=[(9.43,30.4),(12.9,-30.3),(15.9,33.78),(18.9,-27.63),(21.9,33.32)]
for (a,u),(b,v) in zip(glance,glance[1:]):
    mask=(t>=a)&(t<=b)
    yaw[mask]=pan(a,b,u,v,arc)[mask]
mask=(t>=21.9)&(t<=24.37)
yaw[mask]=pan(21.9,24.37,33.32,3.32,[(0,0),(.15,4.5),(.31,20),(.5,25)])[mask]
# Land on the arrow without reversing direction.
landing=[(33.60,179.79),(35.36,117.4),(35.98,117.22),(38.03,44.75),(38.36,44.60)]
for (a,u),(b,v) in zip(landing,landing[1:]):
    mask=(t>=a)&(t<=b)
    yaw[mask]=pan(a,b,u,v,[(0,0),(.055,20),(.111,35.7),(.5,40)])[mask]
# Let the lens follow the feature by a couple degrees during each glance to
# cancel translation blur. Coefficients vary with projected subject depth.
gain=curve([(10,0),(11.8,.98),(12.9,1.13),(15.9,1.87),(18.9,1.53),(21.9,2.54),(23.72,0)])
yaw-=gain*np.sin(np.pi*(t-12.9)/3)
yaw+=pan(19.37,21.29,0,3.58,[(0,0),(.081,.8),(.16,1),(.5,1.02)])-3.58*blend(22.35,24.22)
yaw=gaussian_filter1d(yaw,.07*c.FPS,mode='nearest')
pitch=curve([(0,-5.15),(1.60,-5.12),(3.96,-2.94),(5.61,.28),(6.71,-2.25),
             (7.81,-5.0),(8.84,-13.31),(9.6,-16.17),(11.05,-6.5),(12.4,3.69),
             (12.92,3.98),(13.43,3.46),(14.33,-1.87),(15.44,3.85),(15.91,4.15),
             (16.43,3.45),(17.38,-1.68),(18.41,3.58),(18.92,4.01),(19.38,3.63),
             (20.37,-1.68),(21.42,3.62),(21.89,4.22),(22.3,3.65),(22.95,-2.33),
             (23.77,-10.92),(24.76,-17.3),(25.62,-17.0),(26.10,-11.27),
             (26.94,-7.3),(27.72,-18.47),(28.95,-29.36),(29.77,-31.08),
             (30.78,-13.8),(31.68,-10.12),(33.87,-10.04),(34.80,-6.85),(35.36,-1.25),(35.88,-1.17),
             (36.62,-.58),(38.18,3.22),(39.22,2.71),(40.39,-2.22),
             (41.78,2.64),(43.35,4.69),(44.8,3.15),(46.71,-1.07),
             (48.22,-3.58),(50.17,-6.32),(52,-10.23),(53.8,-11.0),
             (55.07,-11.21),(56.95,-15.82),(59.9,-16.02)],.227)
yaw+=w*(.239*osc(.361,.1)+.056*osc(.827,.17))
# Never reverse back toward the mall in the landing pivot.
ii=np.flatnonzero((t>=33.6)&(t<=39.4))
yaw[ii]=np.minimum.accumulate(yaw[ii])
pitch+=w*(.172*osc(.45,.24)+.061*osc(.836,.671))
# Directory reveal. Freeze the optical axis between the directory and the
# centre of the escalators. Redistribute rotation on long shoulders, preserving
# the original path at both ends. The physical dolly and cues are untouched.
def reveal_pan(y0,p0):
    x=F[:-1]+.5
    def smooth(u):
        u=np.clip(u,0,1)
        return u*u*(3-2*u)
    def window(a,b,c,d):return smooth((x-a)/(b-a))*smooth((d-x)/(d-c))
    hold=window(170,184,199,212)
    before=window(125,145,167,183);after=window(199,213,227,240)
    split=.435
    dist=np.interp(x,[170,185,198,215],[15.1,14.75,13.67,12.3])
    sh=split*before/before.sum()+(1-split)*after/after.sum()
    def correct(z,lock):
        dv=hold*(lock-np.diff(z));corr=np.r_[0,np.cumsum(dv-sh*dv.sum())]
        corr[(F<125)|(F>240)]=0
        return z+corr
    y,p=y0,p0
    dx,dy,dz=np.diff(P,axis=0).T
    for i in range(6):
        a=np.deg2rad((y[1:]+y[:-1])*.5);b=np.deg2rad((p[1:]+p[:-1])*.5)
        along=dx*np.cos(a)+dy*np.sin(a)
        y=correct(y0,np.rad2deg((dx*np.sin(a)-dy*np.cos(a))/(dist*np.cos(b))))
        p=correct(p0,np.rad2deg((along*np.sin(b)-dz*np.cos(b))/dist))
    return y,p
yaw,pitch=reveal_pan(yaw,pitch)
roll=w*(.243*osc(.329,.21)+.098*osc(.769,.337))-.0153*np.gradient(yaw)*c.FPS
# Blender sensor X right, Y up, -Z view, local Z roll. Never change quaternion hemisphere.
rot=Rotation.from_euler('ZXZ',triples(yaw-90,90+pitch,roll),degrees=True)
q=rot.as_quat(scalar_first=True)
for i in range(1,len(q)):
    if np.dot(q[i],q[i-1])<0: q[i]*=-1
forward=rot.apply([0,0,-1])
lens=curve([(0,29.37),(1.62,29.47),(4,32.86),(5.1,29.09),(6.77,24.53),(9.75,24.01),
            (12.9,24.15),(15.81,24.0),(18.82,24.48),(22.08,24.08),(24.96,25.49),
            (28.12,24.16),(32.13,25.13),(34.22,25.14),(35.47,24.0),(37.09,24.1),(41.02,24.48),
            (44.68,25.43),(48.18,28.14),(50.51,31.87),(52.03,31.86),
            (54.9,28.09),(57.5,28.87),(60,28.87)],.28)
fs=curve([(0,3.12),(3.06,3.38),(4.04,2.41),(6.1,4.03),(12.26,3.91),(15.82,3.58),
          (23,3.87),(25.7,3.33),(31.76,5.62),(34.4,5.62),(37.54,3.47),(41.9,3.37),
          (45.12,2.91),(48.6,3.45),(52.42,3.91),(55.67,5.19),(58.11,5.63),(60,5.63)],.27)
# Axial distance to the plane, not Euclidean distance to something off axis. Start on
# the dusted tip, follow the moving second hand a little, then rack in dioptres.
tip=triples(np.full_like(t,-CH-.022),curve([(0,.12),(1.94,.117),(2.48,.081),(3.08,.064),(3.64,.029),(4.25,.013)]),np.full_like(t,CZ+.316))
axial=lambda a: np.einsum('ij,ij->i',np.asarray(a)-P,forward)
near=np.maximum(.12,axial(tip))
room=curve([(0,10),(5.89,13),(6.8,11),(8.03,7.6),(9.74,4.68),(10.7,4.26),
            (12.37,8.4),(13.42,8.1),(14.41,9.12),(15.91,8.21),(17.12,8.82),
            (18.85,8.27),(20.02,8.89),(21.91,7.49),(22.8,6.54),(24.87,3.19),
            (25.82,2.35),(26.30,2.16),(26.58,2.36),(27.5,5.11),(28.8,5.99),(30.04,9.61),(32.3,19.48),
            (34.54,20.85),(35.43,7.41),(35.94,7.38),(37.71,5.57),(39.4,4.27),
            (40.86,3.67),(42.21,4.76),(43.22,6.04),(45.4,4.8),(47.98,3.7),
            (49,2.57),(52,1.2),(60,.4)])
rack=blend(4.12,5.96); foc=1/((1-rack)/near+rack/room)
# Land on lettering before shifting to the meniscus.
cup=triples(X+curve([(0,.021),(52.5,.029),(54.16,.024),(55.54,.011),(59.3,.014)]),
            Y+.003+0*t,Z+curve([(0,.064),(52.4,.065),(55,.082),(60,C)]))
b=blend(45.72,48.71)
focus=foc*(1-b)+np.maximum(.11,axial(cup)+.004*blend(49.1,50.5)*(1-blend(53,55)))*b
exp=curve([(0,.85),(3.95,.87),(5.93,.17),(8.32,.02),(11.94,0),(32,.0),(36.46,.34),
           (43.24,.46),(47.8,.23),(51.7,.02),(55.68,.13),(57.78,.74),(60,.74)])
import power
exp=power.exposure_curve()
def projection(sec,point):
    i=c.f(sec)-1
    xyz=rot[i].inv().apply(np.asarray(point)-P[i])
    uv=.5+xyz[:2]*[-1, c.RES[0]/c.RES[1]]*lens[i]/36/xyz[2]
    return np.array([*uv,-xyz[2]])
def diag():
    speed=np.linalg.norm(np.diff(P,axis=0),axis=1)*c.FPS
    angular=(rot[1:]*rot[:-1].inv()).magnitude()*c.FPS*180/np.pi
    for name,values in [('speed',speed),('turn',angular),('abs_roll',abs(roll))]:
        print(name,values.max(),'at',t[values.argmax()])
    for n,(l,r) in c.BEATS.items():
        sl=slice(c.f(l)-1,c.f(r)-1)
        print(f'{n:10s} {np.max(speed[sl]):.2f} m/s   {np.max(angular[sl]):.2f} deg/s')
    for sec in (0,2,3,4):
        i=c.f(sec)-1
        print('clock',sec,'focus',round(focus[i],4),'pos',np.round(P[i],3))
        for n,p in [('bezel',(-CH-.045,.405,CZ+.1)),('tip',tip[i]),('thread',(-CH-.025,.15,CZ+.3)),('XI',(-CH,.155,CZ+.265)),('XII',(-CH,0,CZ+.306)),('exit',c.EXIT_SIGNS[0]),('pendant',c.PENDANT)]:
            print(n,np.round(projection(sec,p),4))
    for sec,k in [(13,'RECORD'),(16,'TV'),(19,'FASHION'),(22,'ARCADE')]:
        _,d,u,v=c.STORES[k]
        print(k,[(projection(sec,(x,c.STORE_Y*d,1.5))[0]).round(2) for x in (u,(u+v)/2,v)])
    for sec in [33,37,38,39.5,41,42,44.5,46,47.5,49,52,54,56,59.95]:
        i=c.f(sec)-1
        print(f'{sec:.2f}',P[i].round(2),'yaw',yaw[i].round(1),'pitch',pitch[i].round(1),'focus',focus[i].round(3),'target',
              projection(sec,(c.CLOCK if sec==33 else (*c.PALM,c.Z1+1.8) if sec<44 else (X,Y,Z+R))).round(3))
        if sec>=52: print('base',projection(sec,c.CUP).round(3),'barY',[round(float(projection(sec,(v[0],0,c.BAR_Z))[1]),3) for k,v in c.BANKS.items() if k.startswith('B')],'angle',round(np.rad2deg(np.arctan2(P[i,2]-Z-C,np.linalg.norm(P[i,:2]-[X,Y]))),1))
def publish(path):
    rows=[dict(f=int(f),pos=p.tolist(),quat=r.tolist(),lens=l,focus=d,fstop=a,exposure=e,
               yaw=y,pitch=b,roll=h) for f,p,r,l,d,a,e,y,b,h in zip(F,P,q,lens,focus,fs,exp,yaw,pitch,roll)]
    # Keep the approved values for every unedited channel byte-for-byte.
    approved=root/'master/v2ab/camera.json'
    if approved.exists():
        ref=json.loads(approved.read_text(encoding='utf-8-sig'))
        for old,row in zip(ref['frames'],rows):
            if not 124<=row['f']<=241:
                assert abs(old['yaw']-row['yaw'])<1.e-9 and abs(old['pitch']-row['pitch'])<1.e-9
            for name in ('exposure','focus'):
                row[name]=old[name]
    payload=dict(version=version,fps=c.FPS,sensor=36,frames=rows,convention='m, quaternion wxyz, yaw from +X toward +Y, pitch up, degrees. Focus axial m. Exposure EV from LIGHT power.exposure_curve().')
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(payload,separators=(',',':'),allow_nan=False),encoding='utf8')
    os.replace(tmp,path)
if __name__=='__main__':
    diag()
    publish(root/'common/camera.json' if '--publish' in sys.argv else here/'out/candidate.json')
