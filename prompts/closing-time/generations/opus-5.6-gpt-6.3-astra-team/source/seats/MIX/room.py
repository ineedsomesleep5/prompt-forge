"""Representative stereo room sends for the camera.

Specular first reflections + second bounces via image sources on finite polygons.
The late field uses the estimated absorption budget of visible finishes plus
openings, fitted to an Eyring decay per band. No direct path in these returns.
"""
from scene import *
from dataclasses import dataclass
from math import pi, tan, cos, sin
from itertools import product
from functools import cached_property
import time

DIR=SOUND/'ir'
C=343.
# Effective absorption estimates (bass / mid / treble). Wet hard floors, ageing tiles,
# shuttered shopfronts. A portal loses part of its energy into the adjoining space.
COEFF={
'terrazzo':(.025,.026,.043),'tile':(.043,.053,.081),'glass':(.119,.056,.057),
'brass':(.037,.036,.053),'soffit':(.133,.275,.391),'opening':(.247,.302,.449),
'ceiling':(.13,.205,.335),'wall':(.093,.075,.097),'counter':(.11,.143,.216),
'roof':(.125,.123,.208),'shop':(.136,.171,.235),'oak':(.082,.083,.129),
'leak':(.72,.805,.88)}
@dataclass
class Face:
    name:str
    v:np.ndarray
    @cached_property
    def normal(self):
        n=np.cross(self.v[1]-self.v[0],self.v[-1]-self.v[0])
        return n/np.linalg.norm(n)
    @cached_property
    def edge(self): return np.cross(np.roll(self.v,-1,axis=0)-self.v,self.normal)
    @cached_property
    def area(self):
        return .5*abs(np.sum(np.cross(self.v,np.roll(self.v,-1,axis=0)),axis=0)@self.normal)
    def reflect(self,p):
        return p-2*((p-self.v[0])@self.normal)*self.normal
    def hit(self,p,q):
        d=(q-p)@self.normal
        if abs(d)<1.e-8:return None
        s=((self.v[0]-p)@self.normal)/d
        if not .0001<s<.9999:return None
        pt=p+s*(q-p)
        if np.any(np.sum((pt-self.v)*self.edge,axis=1)>1.e-6):return None
        return pt

class Room:
    def __init__(self,name,listener,src,right,volume):
        self.name=name; self.faces=[]; self.loss=np.zeros(3)
        self.listener=np.asarray(listener)
        self.src=np.asarray(src); self.right=np.asarray(right)
        self.vol=volume
    def plane(self,kind,*pts): self.faces.append(Face(kind,np.array(pts,float)))
    def rect(self,kind,x,y,z):
        abc=[v if isinstance(v,(tuple,list,np.ndarray)) else [v] for v in (x,y,z)]
        a,b,c,d=product(*abc)
        self.plane(kind,a,b,d,c)
    def decay(self):
        area=sum(f.area for f in self.faces)
        absorp=sum(np.asarray(COEFF[f.name])*f.area for f in self.faces)+self.loss
        avg=np.clip(absorp/area,.035,.87)
        air=np.array([.00024,.0018,.020])
        self.budget=dict(volume_m3=round(self.vol,2),area_m2=round(area,2),
                         effective_alpha=np.round(avg,3).tolist())
        return .161*self.vol/(-area*np.log(1-avg)+air*self.vol)
    def paths(self):
        paths=[]
        # Test finite plane boundaries in reverse reflection order.
        dist=np.linalg.norm(self.src-self.listener)
        surfaces=[s for s in self.faces if s.name not in ('opening','leak')]
        def addpath(p,planes):
            points=[self.listener]; origin=self.listener
            length=np.linalg.norm(p-origin)
            if length-dist>C*.16:return
            coeff=1.
            for face in reversed(planes):
                h=face.hit(origin,p)
                if h is None:return
                points.append(h); origin=h; p=face.reflect(p)
                coeff*=(1-COEFF[face.name][1])**.5
            points.append(self.src)
            # Internal gallery slabs and the ramp are relevant blockers.
            for a,b in zip(points,points[1:]):
                for s in surfaces:
                    if s.hit(a,b) is not None:return
            dr=points[1]-self.listener
            pan=(dr@self.right)/np.linalg.norm(dr)
            # Regularise near-case geometry to avoid a coincident source/return at a surface.
            gap=(length-dist)/C
            if gap<.0004:return
            paths.append((gap,pan,coeff*(dist+.54)/(length+.54)*.79**(len(planes)-1),[s.name for s in planes]))
        for i,a in enumerate(surfaces):
            ap=a.reflect(self.src)
            addpath(ap,[a])
            for j,b in enumerate(surfaces):
                if i!=j:addpath(b.reflect(ap),[a,b])
        return sorted(paths)
    def impulse(self,seed,early_fraction):
        T=self.decay()
        t=length(np.max(T)*1.17+.10)
        rng=np.random.default_rng(seed)
        early=np.zeros((len(t),2),F)
        paths=self.paths()
        if not paths: raise ValueError(self.name)
        for gap,pan,a,kinds in paths:
            for channel,sign in enumerate([-1,1]):
                at=gap-.000286*pan*sign
                amp_pan=a*np.sqrt(1+.73*pan*sign)
                tap=np.zeros(200,F)
                # Mild scattering of an otherwise specular return.
                tap[0]=1.
                for bounce in range(4):
                    tap[rng.integers(9,197)]+=rng.normal(0,.058)
                lp=(14700 if 'soffit' not in kinds else 6320)*(.88**len(kinds))
                add(early[:,channel],at,filt(tap,lp*(.89+.09*pan*sign),n=2),amp_pan)
        # A few discreet higher-order returns grow into a diffuse field after
        # approximately 1.6 mean free paths. Correlation falls with frequency.
        late=np.zeros_like(early)
        mfp=4*self.vol/self.budget['area_m2']/C
        onset=.35*mfp+min(.009,paths[0][0])
        rise=ramp(t,onset,onset+1.7*mfp)
        for band_id,(lo,hi,rho,level) in enumerate([(54,331,.67,.72),(331,2920,.215,1.),(2920,12580,.055,.58)]):
            noise=rng.normal(size=(len(t),2))
            noise[:,1]=noise[:,0]*rho+noise[:,1]*np.sqrt(1-rho**2)
            decay=rise*np.exp(-np.log(1000)*np.maximum(0,t-onset)/T[band_id])
            density=.09+.91*ramp(t,onset,onset+.11)
            noise*=((rng.random(noise.shape)<density[:,None])/np.sqrt(density[:,None]))
            layer=band(noise,lo,hi)*decay[:,None]
            late+=layer*(level/np.linalg.norm(layer))
        out=early*np.sqrt(early_fraction)/np.linalg.norm(early)+late*np.sqrt(1-early_fraction)/np.linalg.norm(late)
        out=fade(out,0,.065)
        out*=.87/np.linalg.norm(out)
        meta={**self.budget,'listener':self.listener.tolist(),'source':self.src.tolist(),'right':self.right.tolist(),
              'target_rt60_s':np.round(T,3).tolist(),'measured_t30_s':times(out),
              'early_energy':early_fraction,'lr_corr':round(float(np.corrcoef(out.T)[0,1]),3),
              'paths_ms_pan_relative_gain_surfaces':[[round(d*1000,3),round(float(p),3),round(a,4),s] for d,p,a,s in paths]}
        return out,meta
def times(out):
    # Extrapolate T30 from -5..-35 dB of the integrated decay.
    rt=[]
    for lo,hi in ((76,214),(705,1410),(4020,7900)):
        energy=(band(out,lo,hi,n=4).astype(float)**2).sum(axis=1)
        integral=np.cumsum(energy[::-1])[::-1]
        d=10*np.log10(np.maximum(integral/integral[0],1e-13))
        i=np.flatnonzero((d< -5)&(d> -35))[::24]
        rt.append(round(float(-60/np.polyfit(i/FS,d[i],1)[0]),3))
    return rt

def court(name,xyz,right):
    a=ct.COURT_AP; base=ct.CEIL; cx,cy=ct.COURT_C
    hole=ct.SKY_BASE_AP; sky=ct.SKY_BASE_Z
    A=lambda r: 8*r*r*tan(pi/8)
    V=A(a)*base+A(hole)*((sky-base)+(ct.SKY_APEX_Z-sky)/3)-(A(a)-A(ct.COURT_VOID_AP))*(ct.Z1-ct.SOFFIT)
    src=ct.CLOCK if name=='clock' else (*ct.FOUNTAIN,1.1)
    # The west dead end returns diffuse energy through the wide open court wall.
    # Approximate coupling to this volume, without assigning specular paths across it.
    coupled=.84*(ct.WEST_X[1]-ct.WEST_X[0])*2*ct.STORE_Y*ct.CEIL
    hall=Room(name,xyz,src,right,V+coupled)
    def octagon(r,h):
        return [[cx+r*cos(b)/cos(pi/8),cy+r*sin(b)/cos(pi/8),h] for b in np.arange(8)*pi/4-pi/8]
    def connect(a,b,kinds):
        for i in range(8):
            j=(i+1)%8
            hall.plane(kinds[i] if isinstance(kinds,list) else kinds,a[i],a[j],b[j],b[i])
    hall.plane('terrazzo',*octagon(a,ct.Z0))
    connect(octagon(a,ct.Z0),octagon(a,base),['opening','glass','wall','glass']*2)
    connect(octagon(ct.COURT_VOID_AP,ct.SOFFIT),octagon(a,ct.SOFFIT),'soffit')
    connect(octagon(ct.COURT_VOID_AP,ct.Z1),octagon(a,ct.Z1),'tile')
    connect(octagon(ct.COURT_VOID_AP,ct.SOFFIT),octagon(ct.COURT_VOID_AP,ct.Z1),'brass')
    connect(octagon(a,base),octagon(hole,sky),'ceiling')
    rim=octagon(hole,sky)
    for i in range(8):
        hall.plane('roof',rim[i],rim[(i+1)%8],(cx,cy,ct.SKY_APEX_Z))
    hall.loss+=np.array([4.,8.,13.]) # planters, dry fountain, benches and banner cloth
    return hall

def concourse(name,xyz,right):
    x=ct.CONC_X; h=ct.CEIL; g=ct.SOFFIT; a=ct.STORE_Y; b=ct.UPPER_Y; o=ct.VOID_Y
    width=x[1]-x[0]
    if name in ('gallery','shop'):
        # Open gallery return coupled to the storefront. Above the listener the
        # soffit only exists from VOID_Y to STORE_Y. The aperture has no return.
        sign=-1 if name=='shop' else 1
        sx=ct.STORES['RECORD' if sign<0 else 'ARCADE']
        u=sx[2]-(sx[3]-sx[2])*.49; v=sx[3]+(sx[3]-sx[2])*.49
        y=(0,sign*a)
        src=((sx[2]+sx[3])/2,sign*(a-.22),2.32)
        r=Room(name,xyz,src,right,(v-u)*a*g)
        r.rect('terrazzo',(u,v),y,ct.Z0)
        r.rect('soffit',(u,v),(o*sign,a*sign),g)
        r.rect('opening',(u,v),(0,o*sign),g)
        r.rect('shop',(u,v),sign*a,(ct.Z0,g))
        r.rect('opening',(u,v),0,(ct.Z0,g))
        for xx in (u,v):r.rect('opening',xx,y,(ct.Z0,g))
        return r
    V=2*width*(a*g+b*(h-ct.Z1)+o*(ct.Z1-g))
    if name=='escalator':
        src=(.5*(ct.ESC_X0+ct.ESC_X1),ct.ESC_Y_UP,ct.Z1*.5+.36)
    else:src=(ct.BANKS['B3'][0],-o+.42,g-.11)
    r=Room(name,xyz,src,right,V)
    r.rect('terrazzo',x,(-a,a),ct.Z0)
    r.rect('ceiling',x,(-b,b),h)
    for s in (-1,1):
        r.rect('glass',x,s*a,(ct.Z0,g))
        r.rect('glass',x,s*b,(ct.Z1,h))
        r.rect('soffit',x,(s*a,s*o),g)
        r.rect('tile',x,(s*b,s*o),ct.Z1)
        r.rect('brass',x,s*o,(g,ct.Z1))
    for xx in x:r.rect('opening',xx,(-a,a),(ct.Z0,h))

    u,v=ct.ESC_X0+ct.ESC_FLAT,ct.ESC_X1-ct.ESC_FLAT
    dy=ct.ESC_Y_DOWN+.64*ct.ESC_STEP_W
    r.plane('brass',(u,-dy,ct.Z0),(u,dy,ct.Z0),(v,dy,ct.Z1),(v,-dy,ct.Z1))
    r.loss+=np.array([7,16,27])
    return r

def food(name,xyz,right):
    u,v=ct.FOOD_X; a=ct.FOOD_Y; h0,h1=ct.FOOD_ROOF_Z; g=ct.Z1
    V=(v-u)*2*a*((h0+h1)/2-g)
    src=(*ct.CUP[:2],ct.CUP[2]+.128) if name=='cup' else (*ct.PALM,ct.Z1+2.24)
    r=Room(name,xyz,src,right,V)
    r.rect('tile',(u,v),(-a,a),g)
    r.plane('roof',(u,-a,h0),(v,-a,h1),(v,a,h1),(u,a,h0))
    r.rect('counter',v,(-a,a),(g,h1))
    for s in [-1,1]:
        r.plane('counter',(u,s*a,g),(v,s*a,g),(v,s*a,h1),(u,s*a,h0))
        r.rect('wall',u,(s*a,s*ct.FOOD_OPEN_Y),(g,h0))
    r.rect('opening',u,(-ct.FOOD_OPEN_Y,ct.FOOD_OPEN_Y),(g,ct.FOOD_OPEN_Z))
    r.rect('wall',u,(-ct.FOOD_OPEN_Y,ct.FOOD_OPEN_Y),(ct.FOOD_OPEN_Z,h0))
    # e.g. suspended signs, 45 tables, chairs, cloth and mall debris.
    r.loss+=np.array([27.,54.,96.])
    if name=='cup':
        tx,ty,tz=ct.TABLE
        r.rect('oak',(tx-.43,tx+.43),(ty-.43,ty+.43),tz)
    return r
def build():
    pos,right,_=camera()
    beats=moments()
    details={}
    records=[]
    for i,(name,b,phase,func,early) in enumerate([
        ('clock','strike',-.45,court,.28),('court','court',.41,court,.24),
        ('concourse','fashion',.50,concourse,.31),('shop','record',.82,concourse,.42),
        ('gallery','arcade',.79,concourse,.53),('escalator','escalator',.69,concourse,.34),
        ('food','food',.72,food,.29),('cup','shutdown',.83,food,.76)]):
        frac=beats[b]
        fr=ct.f(frac[0]+(frac[1]-frac[0])*phase)
        xyz=pos[fr-1].copy()
        if name=='gallery':xyz[1]=(ct.STORE_Y+ct.VOID_Y)*.5 # lateral diffuse return
        if name=='shop':xyz[1]=-(ct.STORE_Y+ct.VOID_Y)*.35
        r=func(name,xyz,right[fr-1])
        ir,meta=r.impulse(2005+i*199,early)
        meta['anchor_frame']=fr
        p=DIR/(name+'.wav')
        wav(p,ir)
        records.append((p,'room.py',name+' stereo room impulse response'))
        details[name]=meta
        print(name,len(meta['paths_ms_pan_relative_gain_surfaces']),'paths, T30',meta['measured_t30_s'],'rho',meta['lr_corr'])
    writejson(DIR/'model.json',details)
    ledger(records)
if __name__=='__main__':build()
