"""FREEFALL | A1. Opera house and stage. All dimensions in metres.
The only scene entry point is build(scene, collection). Gold is leaf over bole.
A1_Impact has its origin at the impact. O2 owns the airborne splinters.
"""
from pathlib import Path
from math import pi, tau, sqrt, cos, sin, atan2, acos, exp, hypot
from random import Random
import math, time
try:
    from mathutils import Vector
    import bpy
except ImportError:
    # A2 can sample the public timing functions in standard Python.
    bpy=Vector=None
import numpy as np

ROOT = Path(__file__).resolve().parent
R = 12.0
PITCH = pi * R / 15
HALF = PITCH / 2
WINGS = 6
Z0 = 1.
TIERS = [Z0 + 3*i for i in range(5)]
AURA = 'A1_Aura'
PALETTE = {}
_MATS = {}
_COLL = None

def rgb(c):
    if isinstance(c, str):
        return tuple((v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4)
                     for v in [int(c[i:i+2],16)/255 for i in (0,2,4)])
    return tuple(c[:3])

def material(key, colour, rough=.48, metallic=0., glow=0., pool=0., sheen=0.):
    m = bpy.data.materials.new('A1_'+key)
    _MATS[key] = m
    m.use_nodes = True
    nt = m.node_tree
    shader = nt.nodes.get('Principled BSDF')
    col = rgb(colour)
    m.diffuse_color = (*col,1.)
    shader.inputs['Base Color'].default_value = (*col,1.)
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metallic
    if sheen:
        shader.inputs['Sheen Weight'].default_value = sheen
        shader.inputs['Sheen Tint'].default_value = (*rgb('8F3330'),1.)
    if glow or pool:
        if hasattr(m.cycles, 'emission_sampling'):
            m.cycles.emission_sampling = 'NONE'
        if pool:
            attr = nt.nodes.new('ShaderNodeVertexColor')
            attr.layer_name = AURA
            attr.location = (-500,-420)
            nt.links.new(attr.outputs['Color'],shader.inputs['Emission Color'])
            shader.inputs['Emission Strength'].default_value = pool
        else:
            shader.inputs['Emission Color'].default_value = (*col,1)
            shader.inputs['Emission Strength'].default_value = glow
    PALETTE[key] = (col, pool)
    return m

def library():
    material('Abyss','130F0D',.83)
    material('Understage','281D15',.7)
    material('Iron','382F2B',.29,.72)
    material('Brass','B78751',.27,.83)
    material('Rail','651716',.68,sheen=.12,pool=.239)
    material('Velvet','5A0E10',.8,sheen=.28,pool=.235)
    material('Crimson','831718',.73,sheen=.18,pool=.307)
    material('Wine','3D0B0A',.7,sheen=.2,pool=.153)
    material('Gesso','B49A7B',.62,pool=.105)
    material('Stone','DBC5A0',.53,pool=.15)
    material('Bole','673522',.47,.36,pool=.177)
    material('Leaf','D5A062',.32,.73,pool=.56)
    material('Burnish','EAC789',.225,.85,pool=.77)
    material('Umber','443027',.64,pool=.3)
    material('Walnut','653623',.38,.05,pool=.25)
    material('Coffer','69322A',.52,pool=.18)
    fresco(material('Ciel','466073',.84))
    material('Ghost',(1.,.41,.135),.3,glow=15.)
    material('Hot',(1.,.58,.2),.24,glow=11.4)
    material('Silk',(1.,.48,.199),.6,glow=3.5)
    material('Satin',(1.,.41,.165),.55,glow=1.86)
    material('Unlit','74563D',.71)
    material('Apricot',(1.,.405,.154),.43,glow=21.)
    material('Pale',(1.,.571,.23),.41,glow=34.)
    material('Pearl',(1.,.72,.439),.47,glow=18.)
    material('Quiet',(1.,.421,.103),.39,glow=9.)
    maple(material('Blackwash','302827',.245))
    material('Nails','71635C',.32,.65)
    material('Glue','66594A',.59)
    material('Sap','BB8A55',.49)
    material('Fresh cut','DAAC76',.655)
    material('Crushed glass','BFC8C8',.144,.391)
    material('Salt','C1B79D',.51)
    material('Scoring','97826F',.479)
    flax=material('Twine','8B7253',.699)
    g=Shader(flax)
    fibre=g.noise(g.node('NewGeometry').outputs['Position'],427.,2.31)
    g.bump(fibre,.57,.0033)
    g.pin(g.bs,'Base Color',g.ramp(fibre,[(.25,'644830'),(.62,'927850'),(.8,'BEA67D')]))
    for key in ('Leaf','Burnish'):
        gild(_MATS[key],key=='Burnish')
    for key in ('Rail','Velvet','Crimson','Wine'):
        fabric(_MATS[key],key)

def place(name, data, loc=(0,0,0), angle=0., scale=None):
    ob = bpy.data.objects.new('A1_'+name,data)
    ob.location = loc
    ob.rotation_euler.z = angle
    if scale is not None:
        ob.scale = scale
    _COLL.objects.link(ob)
    return ob

def light(name, loc, power, colour, size, aim=None, height=0., cone=None):
    typ = 'POINT' if aim is None else 'AREA' if cone is None else 'SPOT'
    data = bpy.data.lights.new('A1_'+name,typ)
    data.color=colour
    data.energy=power
    ob=place(name,data,loc)
    if typ == 'AREA':
        data.shape = 'RECTANGLE' if height else 'DISK'
        data.size = size
        data.spread = 1.95
        if height:
            data.size_y = height
    else:
        data.shadow_soft_size=size
        if cone:
            data.spot_size=cone
            data.spot_blend=.7
    if aim is not None:
        ob.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return ob

def seq(n):
    return range(n+1)

def lerp(a,b,f):
    return a+(b-a)*f

def xyz(a,b,t):
    return tuple(lerp(a[i],b[i],t) for i in range(3))

def bez(a,b,c,d,n=12):
    return [tuple((1-t)**3*a[k]+3*t*(1-t)**2*b[k]+3*t*t*(1-t)*c[k]+t**3*d[k]
                  for k in range(3)) for t in (i/n for i in seq(n))]

# Compact indexed meshes. Only master copies go through Python for repeated bays.
class Piece:
    def __init__(self, name):
        self.name = name
        self.verts, self.faces, self.indices, self.shade = [], [], [], []
        self.slots={}
    def face(self, key, v, smooth=False):
        self.indices.append(self.slots.setdefault(key,len(self.slots)))
        self.faces.append(v)
        self.shade.append(smooth)
    def grid(self, key, rows, close=False, smooth=True, cap=False, flip=False):
        a=len(self.verts)
        m,n=len(rows),len(rows[0])
        for row in rows:
            self.verts.extend(row)
        for j in range(m-1):
            t=a+j*n
            for k in range(n if close else n-1):
                u=t+k
                v=t+(k+1)%n
                f = (u,v,v+n,u+n)
                self.face(key if isinstance(key,str) else key[j], f[::-1] if flip else f, smooth)
        if cap:
            lo=tuple(range(a+n-1,a-1,-1))
            hi=tuple(range(a+(m-1)*n,a+m*n))
            self.face(key if isinstance(key,str) else key[0],lo[::-1] if flip else lo)
            self.face(key if isinstance(key,str) else key[-1],hi[::-1] if flip else hi)
    def box(self,key,x,y,z,w,d,h,bevel=0.):
        x0,x1=x-w/2,x+w/2
        y0,y1=y-d/2,y+d/2
        z0,z1=z-h/2,z+h/2
        if bevel:
            b=min(bevel,min(w,d,h)*.45)
            u=b*.65
            def corners(q,z):
                return [(x0+b,y0+q,z),(x1-b,y0+q,z),(x1-q,y0+b,z),(x1-q,y1-b,z),
                        (x1-b,y1-q,z),(x0+b,y1-q,z),(x0+q,y1-b,z),(x0+q,y0+b,z)]
            self.grid(key,[corners(u,z0),corners(0,z0+b),corners(0,z1-b),corners(u,z1)],True,False,True)
        else:
            self.grid(key,[[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)] for z in (z0,z1)],True,False,True)
    def turn(self,key,x,y,profile,n=16,cap=True,smooth=True,flutes=0.,count=8):
        ring=[(cos(tau*i/n)*(1+flutes*cos(count*tau*i/n)),sin(tau*i/n)*(1+flutes*cos(count*tau*i/n))) for i in range(n)]
        self.grid(key,[[(x+a*r,y+b*r,z) for a,b in ring] for z,r in profile],True,smooth,cap)
    def oval(self,key,p,rad,n=10,m=6,tilt=0.):
        x,y,z=p
        a,b,h=rad if isinstance(rad,(tuple,list)) else (rad,rad,rad)
        c,s=cos(tilt),sin(tilt)
        ring=[(a*cos(tau*i/n),b*sin(tau*i/n)) for i in range(n)]
        rows=[]
        for j in seq(m):
            t=pi*(j/m-.5)*.98
            v,u=h*sin(t),cos(t)
            rows.append([(x+c*X*u+s*v,y+Y*u,z-s*X*u+c*v) for X,Y in ring])
        self.grid(key,rows,True,True,True)
    def tube(self,key,path,r,n=7,cap=True,smooth=True):
        points=list(map(Vector,path))
        rows=[]
        circle=[(sin(tau*i/n),cos(tau*i/n)) for i in range(n)]
        p=None
        for k,v in enumerate(points):
            d=(points[min(k+1,len(points)-1)]-points[max(0,k-1)]).normalized()
            if p is None:
                p=d.orthogonal().normalized()
            q=d.cross(p).normalized()
            p=q.cross(d)
            radius=r[k] if isinstance(r,(tuple,list,np.ndarray)) else r
            rows.append([tuple(v+radius*(a*q+b*p)) for a,b in circle])
        self.grid(key,rows,True,smooth,cap)
    def torus(self,key,x,y,z,r,thick,n=48,m=8):
        self.grid(key,[[(x+(r+thick*cos(tau*j/m))*cos(tau*i/n),y+(r+thick*cos(tau*j/m))*sin(tau*i/n),
                         z+thick*sin(tau*j/m)) for i in range(n)] for j in seq(m)],True)
    def cornice(self,key,profile,left=-HALF,right=HALF,n=12,smooth=True):
        # Profile is (depth, height), tracing upwards on the audience side.
        self.grid(key,[[(lerp(left,right,i/n),y,z) for i in seq(n)] for y,z in profile],False,smooth)
    def finish(self,warp=False,pools=None,ambient=0.):
        mesh=bpy.data.meshes.new('A1_'+self.name)
        pos=np.array(self.verts,dtype='f')
        if pools is not None:
            self._bake(pos,pools,ambient)
        if warp:
            x=pos[:,0]/R
            r=pos[:,1]+R
            pos[:,0],pos[:,1]=(r*np.sin(x),r*np.cos(x)-R)
        mesh.from_pydata(pos.tolist(),[],self.faces)
        for mat in self.slots:
            mesh.materials.append(_MATS[mat])
        mesh.polygons.foreach_set('material_index',np.asarray(self.indices,dtype='i'))
        mesh.polygons.foreach_set('use_smooth',np.asarray(self.shade,dtype=bool))
        if pools is not None:
            attr=mesh.color_attributes.new(name=AURA,type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',self.colours.ravel())
        mesh.update()
        return mesh
    def _bake(self,xyz,pools,base):
        flux=np.full(len(xyz),base,dtype='f')
        for x,y,z,f in pools:
            d2=((xyz-[x,y,z])**2).sum(axis=1)
            flux+=f/(1.+d2*4.)**1.25
        # Per-vertex spill, restricted to local receiving surfaces. Real lights
        # still model directional specular and dynamic shadows.
        albedo=np.asarray([PALETTE[mat][0] for mat in self.slots],dtype='f')
        ids=np.zeros(len(xyz),dtype='i')
        for i,f in zip(self.indices,self.faces):
            for v in f:
                ids[v]=i
        self.colours=np.ones((len(xyz),4),dtype='f')
        self.colours[:,:3]=albedo[ids]*flux[:,None]*[1.,.572,.324]
    def emit(self,loc=(0,0,0),angle=0.,**kwargs):
        return place(self.name,self.finish(**kwargs),loc,angle)


def front(x):
    return 5. - .023*x*x

def deck():
    boards=Piece('Blackened maple | 140 mm')
    dent=Piece('Impact')
    fittings=Piece('Clout nails and spike marks')
    slab=Piece('Apron and pit')
    rng=Random(17273)
    # Seven different joins parry across the grain. Midboard flattens at the
    # origin so the finial kisses the surface at precisely zero.
    for i in range(-64,65):
        cx=i*.14
        end=front(cx)
        joint=.00085+rng.random()*.00048
        left=max(-9.,cx-.07+joint)
        right=min(9.,cx+.07-joint)
        lift=0. if i==0 else rng.uniform(-.00045,.00024)
        slope=0. if i==0 else rng.uniform(-.00042,.00042)
        crown=0. if i==0 else rng.uniform(-.00012,.00019)
        phase=rng.uniform(-pi,pi)
        def height(x,y,cx=cx,lift=lift,slope=slope,crown=crown,phase=phase):
            q=(x-cx)/.07
            return (lift+slope*q+crown*(1-q*q)
                    +.00016*(sin(2.1*y+phase)-sin(phase))*(1-.5*q*q))
        _TOP[i]=height
        stage_marks(fittings,cx,right,height,i)
        seams=[-14.]
        while seams[-1]+5.35<end:
            b=seams[-1]+rng.uniform(2.82,4.72)
            if abs(i)<4 and abs(b)<.86:
                b=1.13+rng.uniform(-.18,.12)
            if end-b<1.35:
                break
            seams.append(b)
        seams.append(end)
        for y0,y1 in zip(seams,seams[1:]):
            closeup=abs(i)<=24 and y1>=-10.5
            impact=abs(i)<=2 and y0<-.3<.3<y1
            bevel=rng.uniform(.00075,.0016)
            x0,x1=left+bevel,right-bevel
            count=40 if impact else 8 if closeup else 3
            cols=[(left,-.038),(left,-.00175),(left+.22*bevel,-.00048)]
            cols+=[(x0-.00012,-.000053),(x0,0.)]
            cols+=[(lerp(x0+.00041,x1-.00041,j/count),0.) for j in seq(count)]
            cols+=[(x1,0.),(x1+.00012,-.000053)]
            cols+=[(right-.22*bevel,-.00048),(right,-.00175),(right,-.038)]
            stops=[y0,-.30,.30,y1] if impact else [y0,y1]
            for a,b in zip(stops,stops[1:]):
                mark=(a==-.30 and b==.30)
                m=dent if mark else boards
                steps=160 if mark else max(3,int((b-a)*(3.5 if closeup else 1.6)))
                aa=a+.002 if a==y0 else a
                bb=b-.002 if b==y1 else b
                rows=[]
                if a==y0:
                    rows+=[(a+.00075,-.038),(a+.00075,-.0013),(a+.001,-.0004),(a+.00181,-.000054),(a+.00192,0.)]
                rows+=[(lerp(aa,bb,t/steps),0.) for t in seq(steps)]
                if b==y1:
                    rows+=[(b-.00192,0.),(b-.00181,-.000054),(b-.001,-.0004),(b-.00075,-.0013),(b-.00075,-.038)]
                surface=[]
                for y,bz in rows:
                    warp=max(0.,min(1.,(y-y0)/(y1-y0))) if y1==end else 0.
                    row=[]
                    for j,(x,h) in enumerate(cols):
                        yy=y+(front(x)-end)*warp
                        if j in (0,1,2,len(cols)-1,len(cols)-2,len(cols)-3):
                            x+=.00023*sin(51.4*yy+phase+j//3)+.000185*cos(24.*yy+.6*phase)
                        row.append((x,yy,height(x,yy)+h+bz))
                    surface.append(row)
                m.grid('Blackwash',surface)
            # Hand driven heads sit very slightly proud. One or two have been
            # overpainted or lost. At the edge their positions follow the apron.
            for s in (-1,1):
                x=cx+s*(.045+rng.uniform(-.004,.004))
                if not left+.005<x<right-.005:
                    continue
                for e in (y0+.034, (front(x) if y1==end else y1)-.034):
                    if rng.random()<.135:
                        continue
                    y=e+rng.uniform(-.008,.008)
                    z=height(x,y)
                    rad=rng.uniform(.00235,.00375)
                    fittings.turn('Nails' if rng.random()>.18 else 'Iron',x,y,
                        [(z-.001,rad*.81),(z+.00013,rad),(z+.00029,rad*.74)],n=10 if closeup else 6)
    boards.emit()
    obj=dent.emit()
    obj['contract']='Neutral absolute XYZ. A1 holds the crushed maple deformation. O2 drives airborne fragments.'
    contact(obj,_impact_time())
    fittings.emit()
    for key,y,z0,z1 in [('Understage',0.,-1.98,-.032),('Brass',.003,-.15,-.133),('Iron',.005,-.051,-.01)]:
        slab.grid(key,[[(x,front(x)+y,z) for x in np.linspace(-9.,9.,121)] for z in (z1,z0)])
    slab.grid('Understage',[[(x,yy(x),-.032) for x in np.linspace(-9.,9.,121)] for yy in (lambda x:-14.,lambda x:front(x))])
    for side in (-1,1):
        slab.box('Understage',side*8.978,-5.45,-.84,.044,17.09,1.65)
    slab.box('Abyss',0.,2.,-2.47,34.,34.,.35)
    slab.box('Abyss',0.,12.92,-1.35,25.,11.84,.30)
    for s in (-1,1):
        slab.box('Abyss',s*10.53,-.5,-1.39,3.,15.,.38)
    slab.box('Walnut',0.,6.95,-1.61,19.25,.14,1.39)
    slab.box('Rail',0.,6.945,-.898,19.25,.155,.066,.028)
    slab.box('Brass',0.,6.86,-.974,19.25,.015,.024)
    slab.emit()

def ghost():
    # This practical has its own circuit. A narrow burnished edge on the post
    # catches the bulb, still readable against the dark galleries at 640.
    x,y=2.85,-3.2
    material('Ghost rim','CBA578',.31,.77,glow=.28)
    stand=Piece('Ghost | wrought iron and cage')
    for j in range(3):
        stand.oval('Iron',(.128*cos(tau*j/3),.128*sin(tau*j/3),.009),(.027,.027,.011),9,5)
    shaft=len(stand.faces)
    stand.turn('Iron',0,0,[(.012,.167),(.021,.181),(.036,.172),(.041,.145),(.05,.141),
                           (.058,.110),(.061,.08),(.083,.042),(.112,.033),(.115,.027),
                           (.128,.02),(.809,.02),(.826,.024),(.853,.023),(.862,.0135),
                           (1.328,.0135),(1.352,.026),(1.36,.029),(1.374,.036)],n=28)
    rim=stand.slots.setdefault('Ghost rim',len(stand.slots))
    for face in range(shaft,len(stand.faces)-2):
        if (face-shaft)%28 in (14,15,16):
            stand.indices[face]=rim
    for z,r in [(.055,.127),(.133,.021),(.839,.024),(1.368,.035)]:
        stand.torus('Brass',0,0,z,r,.0028,24)
    stand.tube('Iron',[(0,0,.843),(.05,0,.843)],.004)
    stand.oval('Iron',(.051,0,.843),(.006,.012,.019))
    stand.turn('Brass',0,0,[(1.374,.031),(1.398,.031),(1.401,.034),(1.409,.034),
                            (1.414,.027),(1.43,.025),(1.433,.023)],n=18)
    bulb=Piece('Ghost | bulb')
    bulb.turn('Ghost',0,0,[(1.426,.022),(1.453,.026),(1.474,.04),(1.491,.044),
                            (1.506,.043),(1.521,.037),(1.532,.025),(1.538,.008)],n=24)
    for z,r in [(1.428,.081),(1.47,.082),(1.546,.082),(1.606,.028)]:
        stand.torus('Iron',0,0,z,r,.003,32)
    for k in range(9):
        t=tau*(k+.15)/9.
        stand.tube('Iron',[(r*cos(t),r*sin(t),z) for z,r in
               [(1.4,.031),(1.42,.068),(1.438,.082),(1.554,.082),(1.58,.073),(1.596,.052),(1.607,.022),(1.609,.008)]],.0025,6)
    stand.oval('Brass',(0,0,1.609),(.013,.013,.006))
    stand.tube('Iron',bez((.05,0,.03),(.53,-.55,.003),(.87,.57,.008),(1.49,-.13,.009),34)
               +bez((1.49,-.13,.009),(2.6,-.85,.006),(3.1,.43,.01),(5.69,-.97,.007),48)[1:],.006,6)
    stand.emit((x,y,0))
    bulb.emit((x,y,0)).visible_shadow=False
    light('Ghost practical',(x,y,1.496),8.,(1.,.411,.14),.055)

def proscenium():
    c=Piece('House curtain | Austrian border')
    xs=np.linspace(-9.55,9.55,481)
    def fold(x,v):
        t=x*(13.15+.08*v)+v*1.1*sin(.79*x)+.33*sin(3.36*x+.8*v)
        return (-10.025+(.156+.033*sin(1.7*x))*cos(t)+.044*sin(2*t+.1*x)
                +.022*sin(5.5*t)+.018*cos(7.*x))
    def curtain(z,shift=0.):
        return [(x,fold(x,z/14)+shift,z+.023*sin(x*8.)) for x in xs]
    c.grid('Velvet',[curtain(i*14./30-.04) for i in seq(30)],flip=True)
    for z,h in [(.14,.04),(.22,.012),(.45,.072),(1.10,.018),(1.15,.016)]:
        c.grid('Leaf',[curtain(z,.004),curtain(z+h,.004)],flip=True)
    c.emit(ambient=.045,pools=[])
    b=Piece('Proscenium | architrave')
    for s in (-1.,1.):
        b.box('Gesso',s*11.65,-10.5,7.75,5.35,1.0,16.6)
        b.box('Bole',s*9.32,-9.99,7.35,.64,.54,14.7)
        for x in (9.14,9.58,10.63,11.16):
            b.turn('Leaf',s*x,-9.815,[(-.05,.218),(.65,.217),(.708,.25),(.8,.19),(.94,.16),
                 (12.82,.138),(12.94,.16),(13.18,.24),(13.25,.246),(13.29,.273)],32,flutes=.064)
            b.box('Burnish',s*x,-9.8,13.41,.54,.55,.24,.03)
    b.box('Gesso',0,-10.64,15.,27.,1.65,3.35)
    for z,w,d,h,mat in [(13.4,22.,.44,.36,'Bole'),(13.67,22.8,.59,.18,'Leaf'),(14.15,23.,.51,.76,'Coffer'),
                         (14.7,23.5,.59,.21,'Leaf'),(14.9,23.7,.72,.19,'Gesso'),(15.02,24.,.8,.08,'Burnish')]:
        b.box(mat,0,-9.77,z,w,d,h,.039)
    b.emit(ambient=.055,pools=[])

def ceiling():
    arch=Piece('Cap | fresco')
    # The lip of the dome rests over a pierced ceiling and is centred on the action.
    def dome(r):
        return 21.-4.63*(1.-max(0.,1.-(r/12.05)**2)**.61)
    def band(m,key,profile,n=144):
        m.turn(key,0.,0.,[(z,r) for r,z in profile],n,False)
    band(arch,'Ciel',[(r,dome(r)) for r in np.linspace(.15,12.04,57)],192)
    # Spandrels vanish into the canvas and side walls.
    arch.grid('Abyss',[[(min(16/max(.00001,abs(cos(a))), (22 if sin(a)>0 else 14)/max(.00001,abs(sin(a))))*cos(a),
                          min(16/max(.00001,abs(cos(a))), (22 if sin(a)>0 else 14)/max(.00001,abs(sin(a))))*sin(a),16.02)
                         for a in np.arange(192)*tau/192],
                        [(11.63*cos(a),11.63*sin(a),16.02) for a in np.arange(192)*tau/192]],True,False,flip=True)
    band(arch,'Umber',[(11.63,15.99),(11.64,16.52),(12.1,16.72)])
    arch.emit(pools=[],ambient=.38)
    rims=Piece('Oculus | concentric gilded moulding')
    rims.turn('Iron',0,0,[(20.74,.16),(20.72,.28),(20.83,.4),(20.93,.53),(21.,.545)],48,False)
    for r,f in [(.17,.06),(.34,.065),(.46,.05),(.61,.044),(.92,.052),(1.04,.077),(1.58,.033),
                (1.7,.077),(1.87,.104),(2.11,.052),(10.1,.05),(10.4,.13),(10.69,.048),(11.48,.085),(11.74,.16)]:
        z=dome(r)-(.055 if r>.5 else .23)
        rims.torus('Leaf',0,0,z,r,f,144 if r>4 else 72,9)
    rims.turn('Abyss',0,0,[(21.,.7),(21.15,.7)],24)
    rims.emit(pools=[],ambient=.2)
    vault_gilding(dome)


def lamp(m,x,y,z,shade='Silk',size=1.0):
    """Paired brass arms with tapered pleated silk shades, mounted facing -Y."""
    p=lambda a,b,c:(x+size*a,y+size*b,z+size*c)
    m.oval('Leaf',p(0,0,-.14),(.095*size,.045*size,.155*size),12,6)
    m.oval('Burnish',p(0,-.05,-.19),.04*size,8,5)
    for s in (-1.,1.):
        m.tube('Burnish',bez(p(0,-.02,-.2),p(.04*s,-.3,-.26),p(.203*s,-.212,-.177),p(.175*s,-.19,-.081),9),
               .013*size,6)
        X,Y,_=p(.175*s,-.19,0.)
        m.turn('Leaf',X,Y,[(z+size*q,r*size) for q,r in
               [(-.173,.018),(-.136,.024),(-.111,.059),(-.099,.069),(-.091,.062),(-.086,.032),(-.045,.032)]],10)
        m.turn(shade,X,Y,[(z+size*q,r*size) for q,r in
               [(-.065,.109),(-.04,.096),(.082,.059),(.112,.062)]],16,True,flutes=.045)
        if shade!='Unlit':
            m.oval('Silk' if shade=='Satin' else 'Hot',(X,Y,z-.065*size),(.041*size,.041*size,.021*size),8,4)
        for ht,rad in ((-.065,.109),(.112,.062)):
            m.torus('Brass',X,Y,z+ht*size,rad*size,.0045*size,14,4)

def column(m,x,y,bottom=0.,top=2.665,w=1.):
    h=top-bottom
    def z(a):return bottom+h*a
    m.box('Bole',x,y,z(.15),.29*w,.31*w,h*.3,.015)
    m.box('Burnish',x,y,z(.295),.358*w,.34*w,.084,.013)
    m.turn('Leaf',x,y,[(z(a),r*w) for a,r in [(.3,.159),(.314,.167),(.327,.14),(.335,.152),(.346,.115),(.84,.089),
           (.851,.111),(.86,.1),(.89,.129),(.94,.187)]],24,flutes=.077)
    for a,r in [(.313,.166),(.35,.122),(.851,.115),(.936,.184)]:
        m.torus('Burnish',x,y,z(a),r*w,.011*w,16,5)
    m.box('Bole',x,y,z(.958),.393*w,.393*w,h*.046,.019)
    m.box('Leaf',x,y,z(.987),.48*w,.46*w,h*.041,.019)
    for s in (-1,1):
        m.oval('Burnish',(x+s*w*.138,y-w*.15,z(.925)),(.053*w,.042*w,.075*w),8,4,-s*.33)
    for i in (-1.,0.,1.):
        m.oval('Leaf',(x+i*w*.086,y-w*.133,z(.899)),(.035*w,.031*w,.099*w),7,4,i*.54)

def swag(m,x,y,top,w,depth,key='Velvet',n=30,loops=4,drop=.20):
    # A sewn festoon: shorter inner cloth chords, successive nested folds.
    def pt(u,v):
        arch=max(0.,1.-u*u)**.72
        crest=cos(tau*loops*v+sin(5*u))
        return (x+u*w*.5, y-.10*arch+(.012+.027*arch)*crest-.033*v,
                top-(drop+(depth-drop)*v)*arch-.048*v)
    rows=[[pt(2*i/n-1,j/(loops*5)) for i in seq(n)] for j in seq(loops*5)]
    m.grid(key,rows,flip=True)
    m.tube('Leaf',rows[-1],.016,5)
    m.tube('Burnish',rows[-2],.006,5)

def hanging(m,x,y,z,s,h=1.93,width=.25,key='Velvet'):
    rows=[]
    for j in seq(14):
        u=j/14.
        f=(.25+.96*abs(u-.39)**1.42*3.)*width
        row=[]
        for k in seq(18):
            t=k/18.
            xx=x+s*(t*f-.05*width)
            yy=y+.068*sin(5*t*tau+.18*cos(j*.38))-.039*cos(u*pi*2)
            zz=z+h*u+(.12*t if j==0 else 0)
            row.append((xx,yy,zz))
        rows.append(row)
    m.grid(key,rows,flip=(s<0))
    m.tube('Burnish',[r[-1] for r in rows],.012,5)
    m.tube('Burnish',[(x+s*t*.16,y-.102,z+h*.39-.055*t) for t in (0,.5,1.)],.021,6)
    m.turn('Leaf',x+s*.149,y-.11,[(z+h*.39+dz,r) for dz,r in
          [(-.31,.039),(-.18,.017),(-.17,.027),(-.15,.024),(-.135,.016),(-.047,.006)]],8)

def rail(m,left,right,bow=0.,style=0):
    def sec(k,profile,smooth=False):
        n=12 if not bow else 48
        m.grid(k,[[(lerp(left,right,t/n),y-bow*sin(pi*t/n)**2,z) for t in seq(n)] for y,z in profile],smooth=smooth)
    sec('Umber',[(3.4,-.29),(.31,-.29),(.31,.0),(3.4,0.)])
    sec('Bole',[(.34,-.295),(.04,-.295),(-.046,-.194),(-.087,-.109),(-.095,.75),(.245,.75),(.245,0.)])
    sec('Leaf',[(.17,-.316),(.008,-.316),(-.027,-.301),(-.031,-.267),(-.008,-.24),(-.025,-.222),
                (-.068,-.205),(-.112,-.16),(-.132,-.13),(-.13,-.119)],True)
    sec('Burnish',[(-.08,-.12),(-.156,-.10),(-.17,-.066),(-.165,-.032),(-.14,-.015),(-.09,-.012)],True)
    sec('Gesso' if style in (0,2,4) else 'Coffer',[(-.101,-.004),(-.104,.034),(-.105,.252),(-.112,.462),(-.13,.56)],True)
    sec('Leaf',[(-.104,.493),(-.141,.514),(-.17,.542),(-.164,.571),(-.132,.593),(-.134,.624),(-.157,.641)],True)
    sec('Burnish',[(-.14,.611),(-.187,.632),(-.196,.672),(-.179,.694),(-.139,.699)],True)
    sec('Walnut',[(-.161,.677),(-.18,.71),(.26,.71),(.26,.676)])
    sec('Rail',[(-.153,.69),(-.19,.716),(-.196,.773),(-.169,.813),(-.109,.833),(.163,.833),
                (.196,.81),(.21,.736),(.18,.695)],True)

def box_room(m,style):
    h=2.70
    m.box('Wine',0.,3.,1.38,PITCH+.04,.13,2.84)
    m.box('Walnut',0.,2.917,1.11,.944,.116,2.27,.028)
    for z,d in ((.47,.69),(1.54,1.12)):
        m.box('Umber',0.,2.85,z,.747,.03,d,.012)
        m.box('Walnut',0.,2.827,z,.649,.037,d-.085,.016)
    for s in (-1.,1.):
        m.box('Bole',.513*s,2.86,1.17,.087,.17,2.34,.018)
    m.box('Leaf',0,2.91,2.323,1.19,.16,.087,.018)
    m.oval('Burnish',(.383,2.763,1.054),.038,8,4)
    m.box('Coffer',-HALF,1.67,1.37,.10,2.75,2.74)
    m.box('Wine',-HALF,.923,.584,.20,1.14,1.16)
    m.box('Walnut',-HALF,.923,1.17,.215,1.17,.08,.014)
    # The supporting pair of fluted pilasters land just behind the velvet rail.
    column(m,-HALF,.11)
    if style==4:
        # Open gallery with a shallow arch below the ceiling.
        path=[(HALF*cos(pi*j/28),.115,1.98+.68*sin(pi*j/28)) for j in seq(28)]
        m.tube('Leaf',path,.082,8)
        m.tube('Burnish',[(a,.024,b+.06) for a,_,b in path],.025,6)
    else:
        swag(m,0,.358,h-.028,PITCH,.405 if style in (0,3) else .32,'Crimson',24,3,.061)
        for s in [-1,1]:
            hanging(m,s*(HALF-.068),.478,.765,-s,width=.228 if style==1 else .291,key='Velvet' if style!=3 else 'Crimson')
    m.cornice('Bole',[(.64,2.44),(.19,2.44),(.157,2.65),(.36,2.76)])
    m.cornice('Leaf',[(.302,2.46),(.132,2.446),(.113,2.48),(.131,2.536)],smooth=True)

def seat_mesh(stalls=True,variant=0):
    m=Piece('Stalls | tip-up' if stalls else 'Gilt chair')
    for s in [-1.,1.]:
        x=s*.226
        m.tube('Iron' if stalls else 'Leaf',[(x,-.174,.006),(x,-.145,.44),(x,-.178,.596)],.021,6)
        m.tube('Walnut' if stalls else 'Leaf',[(x,.165,.006),(x,.127,.42),(x,.17,.63),(x,.221,.844)],.022,6)
        m.box('Walnut' if stalls else 'Leaf',x,-.011,.59,.058,.394,.057,.023)
        m.box('Rail',x,-.021,.623,.055,.349,.025,.012)
    if stalls:
        upholstery(m,variant)
        return m.finish(pools=[(0,-.73,1.03,.187)],ambient=.012)
    m.box('Velvet',0,0,.45,.437,.399,.086,.038)
    m.oval('Walnut' if stalls else 'Burnish',(0,.187,.742),(.269,.055,.294),14,8)
    m.oval('Crimson',(0,.14,.743),(.239,.061,.27),14,8)
    m.oval('Wine',(0,.23,.74),(.234,.041,.25),12,6)
    return m.finish(pools=[(0,-.79,1.03,.4)],ambient=.021)

def stalls():
    data=[seat_mesh(True,j) for j in range(3)]
    rng=Random(107)
    # Broken arcs with central aisle and two cross passages.
    count=0
    for row in range(11):
        d=11.1+.89*row
        for j in range(-18,19):
            if abs(j) in (0,10):
                continue
            a=(j+(.25 if j>0 else -.25))*.548/d
            x=d*sin(a)
            y=d*cos(a)-2.34
            if y<7.48 or hypot(x,y-6.)>11.55:
                continue
            z=-1.2+.035*row
            place('Parterre',rng.choices(data,[.75,.061,.189])[0],(x,y,z+rng.uniform(-.005,.002)),-a+rng.uniform(-.027,.027))
            count+=1
    return count

def bay_pose(i,z):
    a=min(7.5,max(-7.5,float(i)))*PITCH/R
    extra=max(0.,abs(i)-7.5)*PITCH
    return (R*sin(a),6.+R*cos(a)-extra,z), -a

def box_chair(data,i,level,x,d,yaw):
    loc,ang=bay_pose(i,TIERS[level])
    if abs(i)<8:
        ang-=x/R
        pos=((R+d)*sin(-ang),6+(R+d)*cos(ang),loc[2])
    else:
        pos=(loc[0]+d*sin(-ang),loc[1]-x*sin(-ang),loc[2])
    place('Box chair',data,pos,ang+yaw)

def royal_box():
    index=2*len(BAYS)
    def twin(x,y,z,mat,size):
        nonlocal index
        assert FIXTURES[index]==mat
        part=Piece('Royal sconce')
        lamp(part,x,y,z,mat,size)
        _fixture(part.finish(warp=True,pools=[],ambient=.33),index,(0.,18.,4.),0.)
        index+=1
    m=Piece('Grand loge | two storeys')
    half=PITCH*1.5
    rail(m,-half,half,1.03,1)
    m.box('Wine',0.,2.93,2.81,half*2,.18,5.7)
    for s in (-1.,1.):
        m.box('Walnut',s*.59,2.761,1.62,1.173,.202,3.3,.039)
        m.box('Coffer',s*.59,2.633,1.679,.99,.056,2.978,.03)
        m.box('Bole',s*.59,2.577,1.679,.892,.046,2.889,.018)
        m.box('Wine',s*.59,2.54,1.679,.791,.055,2.79,.034)
        m.box('Leaf',s*1.22,2.606,1.656,.115,.212,3.31,.026)
        for z in (.756,2.56):
            crest(m,s*.593,2.515,z,.88)
        twin(s*1.63,2.42,2.175,'Satin',.882)
        hanging(m,s*2.218,1.671,.0,s,h=5.35,width=1.02,key='Crimson')
    m.box('Leaf',0.,2.583,3.29,2.983,.293,.15,.04)
    swag(m,0.,2.116,4.75,6.42,1.56,'Velvet',48,5,.136)
    crest(m,0.,2.07,3.36,1.61,1)
    for s in (-1,1):
        for dx in (.1,.645):
            x=s*(half-dx)
            m.box('Leaf',x,-.273,.86,.44,.092,1.256,.024)
            m.box('Bole',x,-.328,.86,.341,.031,1.135,.013)
            crest(m,x,-.343,1.12,.781)
            fan(m,x,-.347,.385,.794)
        for k in range(3):
            x=s*(.61+.636*k)
            y=-1.03*cos(x*pi/(half*2))**2-.136
            crest(m,x,y,.266,.968)
        scroll(m,.436*s,-.475,5.348,s,1.83,1)
    crest(m,0.,-.657,5.324,2.147,2)
    for s in [-1.,1.]:
        m.box('Coffer',s*(half-.065),1.49,2.79,.155,3.,5.63)
        for x in (half-.1,half-.645):
            column(m,s*x,-.108,0.,5.46,1.65)
            twin(s*x,-.376,2.095,'Silk',1.38)
            twin(s*x,-.376,4.41,'Satin',1.21)
        hanging(m,s*(half-.82),.065,.627,-s,h=4.79,width=.896,key='Crimson')
    m.cornice('Leaf',[(.48,5.47),(-.44,5.46),(-.49,5.54),(-.485,5.64),(-.38,5.69),(.21,5.73)],-half,half,36)
    swag(m,0,.202,5.46,half*2.-1.,1.18,'Crimson',48,6,.193)
    for s in [-1.,1.]:
        swag(m,s*1.66,-.092,5.47,3.83,.898,'Velvet',36,5,.245)
    m.oval('Leaf',(0,-.485,5.324),(.575,.17,.53),24,12)
    m.oval('Wine',(0,-.58,5.324),(.47,.12,.407),24,12)
    for x in (-2.3,0,2.3):
        y=-1.03*cos(x*pi/(half*2))**2-.148
        twin(x,y,.337,'Silk',1.15)
    pools=[(s*3.33,-.8,z,1.1) for s in (-1,1) for z in (2.1,4.41)]
    pools.extend([(s*1.63,1.977,2.175,1.09) for s in (-1.,1.)])
    pools.extend([(x,-1.13,.44,.54) for x in (-2.3,0,2.3)])
    m.emit((0.,18.,4.),warp=True,pools=pools,ambient=.048)

def houses():
    rng=Random(2217)
    chairs=seat_mesh(stalls=False)
    templates={}
    lamps={}
    details={}
    for level,z in enumerate(TIERS):
        for i in range(-13,14):
            warp=abs(i)<8
            if level in (1,2) and abs(i)<2:
                continue
            loc,ang=bay_pose(i,z)
            key=level,warp
            if key not in templates:
                m=Piece('Tier %d | balcony'%(level+1))
                rail(m,-HALF,HALF,style=level)
                box_room(m,level)
                details[key]=carving(level,warp)
                templates[key]=m.finish(warp=warp,pools=[(-HALF,-.33,1.56,.81),(HALF,-.33,1.56,.81),(0.,-.37,.286,.54)],ambient=.027)
            place('Balcony leaf',details[key],loc,ang)
            place('Loge %02d.%+03d'%(level+1,i),templates[key],loc,ang)
            idx,shade,low,positions=BAYS[level,i]
            for slot,mat in enumerate((shade,low)):
                k=mat,slot,warp
                if k not in lamps:
                    m=Piece('Silk sconces')
                    if slot:
                        lamp(m,0.,-.139,.29,low,.689)
                    else:
                        lamp(m,-HALF,-.006,1.568,shade,.975 if shade=='Satin' else 1.01)
                    lamps[k]=m.finish(warp=warp,pools=[],ambient=.32)
                _fixture(lamps[k],idx+slot,loc,ang)
            for x,d,yaw in positions:
                box_chair(chairs,i,level,x,d,yaw)
    for i in [-1,0,1]:
        for j in (-1,0,1):
            box_chair(chairs,i,1,j*.553,.61,rng.uniform(-.14,.14))
    royal_box()
    # Stalls surround and the deep upper entablature.
    for do_curve in [True,False]:
        m=Piece('Perimeter')
        m.cornice('Wine',[(1.13,-1.9),(1.13,.86)],smooth=False)
        m.cornice('Bole',[(2.23,15.625),(.05,15.625),(-.092,15.738),(-.139,15.933),(-.28,16.018),(-.33,16.25),(2.06,16.25)])
        m.cornice('Leaf',[(.104,15.61),(-.17,15.66),(-.194,15.708),(-.149,15.76),(-.123,15.787)])
        m.cornice('Burnish',[(-.124,15.885),(-.2,15.878),(-.215,15.905),(-.193,15.95)])
        m.box('Walnut',0,1.,-.39,1.249,.16,2.146,.033)
        m.box('Umber',0,.90,-.39,1.128,.05,1.96,.021)
        for s in [-1.,1.]:
            m.box('Leaf',s*.54,.86,-.39,.021,.015,1.886)
        m.turn('Bole',-HALF,.523,[(-1.31,.235),(-.9,.227),(-.8,.16),(.36,.167),(.61,.291),(.73,.291)],14)
        data=m.finish(warp=do_curve,pools=[(0,-.49,1.3,.7)],ambient=.023)
        for i in range(-13,14):
            if do_curve==(abs(i)<8):
                place('Cornice and arcade',data,*bay_pose(i,0.))
    for s in [-1.,1.]:
        m=Piece('Stage return')
        m.box('Coffer',s*13.,-9.536,7.51,2.14,.932,17.28)
        m.emit()

def house_lights():
    for i in (-10,-5,0,5,10):
        loc,ang=bay_pose(i,7.2)
        x,y=sin(-ang),cos(-ang)
        lamp_loc=(loc[0]-4.53*x,loc[1]-4.53*y,8.91)
        ob=light('Loge wash',lamp_loc,35.,(1.,.586,.279),3.,loc,7.9)
        _keys(ob.data,'energy',[(f,35.*v) for f,v in HOUSE_KEYS])

def build(scene,collection):
    global _COLL
    _COLL=collection
    _MATS.clear()
    start=time.monotonic()
    library()
    house_circuit()
    reveal_circuit()
    deck()
    abrasion(_impact_time())
    proscenium()
    grand_drape()
    ceiling()
    festal()
    ghost()
    dressing()
    houses()
    stall_count=stalls()
    rake()
    music_pit()
    house_lights()
    print('A1 | %d stalls, %d house objects, %.3fs'%(stall_count,len(collection.objects),time.monotonic()-start),flush=True)


# Carved enrichments. Relief is mesh, including the hollows between the leaves.
def fan(m,x,y,z,w=1.,invert=1.):
    """Nine flutes and two ears of a scallop, pinched at its hinge."""
    for k in range(-4,5):
        a=k*.235
        key='Burnish' if abs(k)%2==0 else 'Leaf'
        b=.31*w*(1.-.072*abs(k))
        outer=.041*w
        tip=x+sin(a)*b
        top=z+invert*cos(a)*b
        m.oval(key,((x+tip)*.5,y-.015*w*cos(a),(z+top)*.5),
            (outer*(1.-.038*abs(k)),.063*w,b*.54),7,5,a*invert)
    for side in [-1.,1.]:
        m.oval('Burnish',(x+side*.10*w,y,z+.044*w*invert),(.046*w,.035*w,.107*w),7,4,1.15*side*invert)
    m.oval('Leaf',(x,y-.035*w,z),(.082*w,.061*w,.055*w),9,5)

def crest(m,x,y,z,w=.94,style=0):
    """An oval cabochon on a repousse mount."""
    a,h=.169*w,.203*w
    m.oval('Bole',(x,y+.014*w,z),(a*1.3,.055*w,h*1.12),14,6)
    m.oval('Leaf',(x,y-.031*w,z),(a*1.12,.05*w,h*1.01),14,6)
    m.oval('Coffer' if style%2 else 'Wine',(x,y-.063*w,z),(a*.91,.036*w,h*.89),14,6)
    m.tube('Burnish',[(x+a*.88*cos(tau*i/26),y-.087*w,z+h*.85*sin(tau*i/26)) for i in seq(26)],
           .015*w,5,False)
    for k in range(7):
        t=tau*k/7.
        m.oval('Leaf',(x+.067*w*sin(t),y-.109*w,z+.083*w*cos(t)),(.027*w,.017*w,.068*w),6,4,t)
    m.oval('Burnish',(x,y-.125*w,z),.041*w,8,4)
    for s in (-1.,1.):
        m.oval('Leaf',(x+s*.212*w,y-.029*w,z),(.044*w,.047*w,.12*w),7,4,s*.13)
    if style in (1,2):
        fan(m,x,y-.02*w,z+.12*w,.591*w)

def scroll(m,x,y,z,s=1.,f=1.,inv=1.):
    """Reverse-curve console ending in a solid tapering volute."""
    def point(dx,depth,dz):
        return (x+s*f*dx,y-f*depth,z+inv*f*dz)
    path=bez(point(0,.01,0.),point(.145,.06,.284),point(.296,.005,-.248),point(.601,.03,-.128),9)
    for j in range(1,22):
        t=j/21
        r=.183*(1.-.941*t)
        a=-1.152+tau*t*1.355
        path.append(point(.527+r*cos(a),.03+.018*t,.041+r*sin(a)))
    sizes=[f*(.013+.024*max(0.,sin(pi*j/(len(path)-1)))**.6) for j in range(len(path))]
    m.tube('Leaf',path,sizes,7)
    m.tube('Burnish',[(p[0],p[1]-.026*f,p[2]+.011*f) for p in path],.009*f,5)
    m.oval('Burnish',point(.532,.066,.046),.042*f,7,4)
    for j in range(5):
        t=(j+.15)/5.
        xx=.143+t*.325
        m.oval('Burnish' if j in (0,3) else 'Leaf',point(xx,.034,.089-.16*t),(.03*f,.032*f,.094*f),6,4,s*inv*.92)
    for j in range(3):
        t=(j+.05)/3.
        m.oval('Leaf',point(.6+t*.17,.016,-.137+.176*t),(.034*f,.035*f,.10*f),6,4,s*inv*(.873-.38*t))

def festoon(m,x0,x1,y,z,drop,n=12):
    def center(t):
        return (lerp(x0,x1,t),y-.032*sin(t*pi),z-drop*4*t*(1.-t))
    m.tube('Bole',[center(i/n) for i in seq(n)],.038,6)
    for j in range(n):
        t=(j+.5)/n
        a,b,c=center(t)
        rot=atan2(x1-x0,-4*drop+8*drop*t)
        for k in [-1,1]:
            # Leaves alternate high points so small glints move along the mould.
            m.oval('Leaf' if (j+k)%3 else 'Burnish',(a,b-.025,c+.023*k),
                   (.034,.029,.067),6,4,rot+k*.632)
    for t in (0.,.5,1.):
        a,b,c=center(t)
        for k in range(5):
            u=tau*k/5
            m.oval('Leaf',(a+.049*cos(u),b-.025,c+.049*sin(u)),(.036,.028,.04),6,4)
        m.oval('Burnish',(a,b-.059,c),.031,7,4)

def carving(style,warp):
    m=Piece('Chasing | tier %d'%(style+1))
    p=HALF
    # Sawn dentils tucked under the shadow line, egg and darts above the reglet.
    for j in range(16):
        x=-p+PITCH*j/16.
        m.box('Leaf',x,.002,-.261,.091,.149,.11,.008)
        m.oval('Burnish',(x,-.147,.565),(.041,.029,.052),7,4)
        m.oval('Bole',(x+.077,-.145,.561),(.019,.02,.052),6,3)
    m.cornice('Burnish',[(-.107,.016),(-.148,.038),(-.151,.054),(-.132,.066)],smooth=True)
    # Deep keystone with a narrow pendant under the balcony at each pilaster.
    m.box('Bole',-p,-.156,.179,.406,.176,.673,.043)
    m.box('Leaf',-p,-.161,.471,.467,.23,.122,.036)
    m.box('Leaf',-p,-.191,-.087,.331,.153,.128,.023)
    m.oval('Bole',(-p,-.064,-.247),(.134,.121,.187),8,5)
    fan(m,-p,-.253,.063,1.14) if style in (0,2,4) else crest(m,-p,-.222,.208,1.03,style)
    fan(m,-p,-.186,-.128,.688,-1)
    for s in (-1.,1.):
        m.tube('Burnish',bez((-p+s*.179,-.243,.46),(-p+s*.137,-.303,.129),
                   (-p+s*.248,-.256,-.20),(-p+s*.07,-.172,-.31),9),.017,5)
    if style in (0,3):
        for s in (-1.,1.):
            scroll(m,s*.149,-.148,.262,s,1.19,1 if style==0 else -1)
            m.oval('Leaf',(s*.44,-.159,.374),(.045,.031,.161),8,4,s*.99)
            m.oval('Burnish',(s*.289,-.184,.155),(.031,.035,.112),8,4,-s*.91)
        m.oval('Leaf',(0.,-.149,.235),(.213,.044,.257),14,6)
    if style in (1,2):
        for s in (-1.,1.):
            festoon(m,s*.143,s*1.04,-.174,.425,.24 if style==1 else .296)
            m.tube('Burnish',[(s*(.11+j*.946/16),-.173,.45-.134*sin(pi*j/16)) for j in seq(16)],.013,5)
            if style==1:
                crest(m,s*.605,-.189,.257,.648)
            else:
                fan(m,s*.592,-.197,.184,.811)
    if style==4:
        for s in (-1.,1.):
            for j in range(3):
                fan(m,s*(.302+.302*j),-.15,.101,.747)
    m.box('Bole',0,-.158,.072,.239,.122,.114,.016)
    return m.finish(warp=warp,pools=[(0,-.414,.32,.646),(-HALF,-.278,1.51,.44),(HALF,-.278,1.51,.44)],ambient=.014)


class Shader:
    """Small node authoring helpers, kept inside the seat so builds are independent."""
    def __init__(self,m):
        self.nt=m.node_tree
        self.bs=self.nt.nodes.get('Principled BSDF')
        self.bs.location=(650,100)
        self.nt.nodes.get('Material Output').location=(1000,100)
        self.place=0
    def node(self,kind):
        n=self.nt.nodes.new('ShaderNode'+kind)
        n.location=(-1910+200*(self.place//5),490-265*(self.place%5))
        self.place+=1
        return n
    def pin(self,n,s,x):
        if isinstance(x,bpy.types.NodeSocket):
            self.nt.links.new(x,n.inputs[s])
        else:
            n.inputs[s].default_value=x
    def op(self,op,*args):
        n=self.node('Math')
        n.operation=op
        for k,v in enumerate(args):
            self.pin(n,k,v)
        return n.outputs[0]
    def add(self,a,b):
        return self.op('ADD',a,b)
    def mul(self,a,b):
        return self.op('MULTIPLY',a,b)
    def madd(self,a,b,c):
        return self.op('MULTIPLY_ADD',a,b,c)
    def vector(self,a,b,c=0.):
        n=self.node('CombineXYZ')
        for k,v in enumerate((a,b,c)):
            self.pin(n,k,v)
        return n.outputs[0]
    def vector_op(self,op,a,b):
        n=self.node('VectorMath')
        n.operation=op
        self.pin(n,0,a)
        self.pin(n,1,b)
        return n.outputs[0]
    def separate(self,src):
        n=self.node('SeparateXYZ')
        self.pin(n,0,src)
        return tuple(n.outputs[:])
    def tex(self,filename,coord,space='Non-Color'):
        n=self.node('TexImage')
        n.image=bpy.data.images.load(str(ROOT/filename),check_existing=True)
        n.image.colorspace_settings.name=space
        n.interpolation='Linear'
        self.pin(n,0,coord)
        return n.outputs['Color']
    def noise(self,pt,scale,detail=2.):
        n=self.node('TexNoise')
        self.pin(n,'Vector',pt)
        self.pin(n,'Scale',scale)
        self.pin(n,'Detail',detail)
        return n.outputs[0]
    def ramp(self,fac,points):
        n=self.node('ValToRGB')
        self.pin(n,0,fac)
        for i,(pos,c) in enumerate(points):
            item=n.color_ramp.elements[i] if i<2 else n.color_ramp.elements.new(pos)
            item.position=pos
            item.color=(*rgb(c),1.)
        return n.outputs[0]
    def bump(self,height,strength,distance):
        n=self.node('Bump')
        self.pin(n,'Height',height)
        self.pin(n,'Strength',strength)
        self.pin(n,'Distance',distance)
        self.pin(self.bs,'Normal',n.outputs[0])
        return n

def maple(m):
    g=Shader(m)
    pos=g.node('NewGeometry').outputs['Position']
    x,y,z=g.separate(pos)
    # Random shift only at real gaps. World coordinates keep the independent
    # high-resolution dent surface continuous with the rest of its boards.
    index=g.op('FLOOR',g.madd(x,1/.14,.5))
    rand=g.node('TexWhiteNoise')
    rand.noise_dimensions='1D'
    g.pin(rand,'W',index)
    r=rand.outputs[0]
    u=g.madd(x,1./.84,1/12.)
    v=g.madd(y,1./2.52,r)
    wood=g.tex('black_maple.png',g.vector(u,v))
    grain,rough,relief=g.separate(wood)
    coat=g.tex('stage_wear.png',g.vector(g.madd(x,.294,g.mul(y,-.095)),g.madd(x,.095,g.mul(y,.294))))
    score,smear,scuff=g.separate(coat)
    pigment=g.add(g.madd(score,.654,grain),g.madd(r,.153,g.madd(smear,.235,-.161)))
    pressure=g.madd(z,-144.,-.132)
    pressure.node.use_clamp=True
    hull=g.madd(g.madd(x,x,g.mul(y,y)),-103.,1.24)
    hull.node.use_clamp=True
    crush=g.node('Value')
    crush.name='A1_Pressure'
    _keys(crush.outputs[0],'default_value',[(447.4,0.),(448.,.58),(449.,1.)])
    pressure=g.mul(g.mul(pressure,hull),crush.outputs[0])
    pigment=g.madd(pressure,g.madd(grain,.433,.157),pigment)
    albedo=g.ramp(pigment,[(.006,'110F10'),(.207,'1C1918'),(.392,'2A2623'),(.64,'47392F'),(.889,'746050'),(1.,'B49065')])
    g.pin(g.bs,'Base Color',albedo)
    rag=g.add(g.madd(rough,.229,.048),g.madd(smear,.13,g.madd(r,.059,g.mul(score,.159))))
    # The dancers' lane has polished the varnish smooth. Blend back into the
    # same boards well before the wings. Keep grains, nicks and seams continuous.
    d2=g.madd(x,x,g.mul(g.mul(y,y),.297))
    gloss=g.op('DIVIDE',1.,g.madd(d2,.919,1.))
    ex,ey=g.add(x,-.585),g.add(y,7.365)
    near=g.op('DIVIDE',1.,g.madd(g.madd(ex,ex,g.mul(ey,ey)),3.78,1.))
    gloss=g.op('MAXIMUM',gloss,g.mul(near,.905))
    lane=g.madd(gloss,-.622,1.)
    g.pin(g.bs,'Roughness',g.madd(pressure,.41,g.mul(rag,lane)))
    g.pin(g.bs,'IOR',g.madd(gloss,.144,1.445))
    height=g.add(g.madd(score,-.57,relief),g.madd(smear,.111,g.mul(scuff,-.06)))
    g.bump(height,g.mul(.29,lane),.00028)


def gild(m,burnish):
    """Torn water gilding: copper-red grounds in recesses, pale rub on convexities."""
    g=Shader(m)
    geom=g.node('NewGeometry')
    pos=geom.outputs['Position']
    curvature=geom.outputs['Pointiness']
    flake=g.noise(pos,20.,2.)
    soot=g.noise(pos,2.6,2.)
    p=g.madd(curvature,1.71,-.844+(.04 if burnish else 0.))
    wear=g.madd(flake,.73,g.madd(soot,.27,p))
    c=g.ramp(wear,[(0.,'352319'),(.28,'603425'),(.391,'956338'),(.507,'C39966'),(.65,'DEBB80'),(.86,'F7DEA7')])
    g.pin(g.bs,'Base Color',c)
    gloss=g.madd(wear,-.335,.421 if burnish else .542)
    g.pin(g.bs,'Roughness',gloss)
    g.pin(g.bs,'Metallic',.90 if burnish else .755)
    g.bump(flake,.33,.00113)
    # An unsampled fill from the adjacent lamp. The actual broad iris lights
    # supply directional highlights. Keep shadowed relief deep and readable.
    key=g.node('ObjectInfo')
    bounce=g.node('VertexColor')
    bounce.layer_name=AURA
    mod=g.madd(key.outputs['Random'],.207,.102)
    relief=g.op('MAXIMUM',.193,g.madd(wear,1.967,-.433))
    g.pin(g.bs,'Emission Strength',g.mul(mod,relief))
    g.pin(g.bs,'Emission Color',bounce.outputs['Color'])

def fabric(m,key):
    g=Shader(m)
    geo=g.node('NewGeometry')
    pos=geo.outputs['Position']
    nap=g.noise(pos,9.,1.)
    rnd=g.node('ObjectInfo').outputs['Random']
    light=g.madd(nap,.71,g.mul(rnd,.28))
    base=PALETTE[key][0]
    vari=g.ramp(light,[(.07,tuple(x*.51 for x in base)),(.47,base),(.96,tuple(x*1.41 for x in base))])
    g.pin(g.bs,'Base Color',vari)
    g.pin(g.bs,'Sheen Roughness',.57)
    g.pin(g.bs,'Sheen Weight',.19 if key!='Rail' else .25)
    g.pin(g.bs,'Sheen Tint',(*rgb('BB7362' if key=='Rail' else 'AF504B'),1.))
    g.pin(g.bs,'Specular IOR Level',.277)


def fresco(m):
    g=Shader(m)
    p=g.node('NewGeometry').outputs['Position']
    uv=g.vector_op('ADD',g.vector_op('MULTIPLY',p,(1/24.12,1/24.12,0.)),(.5,.5,0.))
    paint=g.tex('vault.png',uv,'sRGB')
    g.pin(g.bs,'Base Color',paint)
    g.pin(g.bs,'Emission Color',paint)
    g.pin(g.bs,'Emission Strength',.126)
    g.pin(g.bs,'Specular IOR Level',.15)
    m.cycles.emission_sampling='NONE'

def vault_gilding(dome):
    """Radial soffit coffers, pierced gold boss and alternating laurel sprays."""
    m=Piece('Coving | putty and leaf')
    for mat,x0,x1,d in [('Bole',.38,2.08,.09),('Bole',10.31,11.69,.09),('Gesso',11.7,11.98,.092)]:
        m.turn(mat,0.,0.,[(dome(r)-d,r) for r in np.linspace(x0,x1,9)],144,False)
    m.turn('Coffer',0.,0.,[(dome(r)-.11,r) for r in (10.419,10.64,10.91,11.18,11.466)],192,False)
    m.torus('Burnish',0,0,dome(11.24)-.12,11.24,.06,192,7)
    m.torus('Burnish',0,0,dome(10.58)-.12,10.58,.046,192,7)
    m.emit(pools=[],ambient=.165)
    def bent(m,angle,rc,z,method='dome'):
        ct,st=cos(angle),sin(angle)
        for i,(x,y,h) in enumerate(m.verts):
            r=rc+h
            xx=x*ct-r*st
            yy=x*st+r*ct
            m.verts[i]=(xx,yy,dome(hypot(xx,yy))+y+z)
    for mode,count in [(1,48),(2,28)]:
        m=Piece('Oculus | carved rosette')
        if mode==1:
            fan(m,0,-.106,-.33,1.91)
            for s in (-1,1):
                scroll(m,.12*s,-.097,.017,s,.749)
                m.oval('Burnish',(s*.56,-.052,-.002),(.047,.072,.22),7,4,s*.35)
                m.oval('Leaf',(s*.48,-.051,-.046),(.042,.049,.218),7,4,s*.69)
            for j in range(6):
                m.oval('Leaf',(-.666+j*.226,-.07,.717),(.084,.094,.059),7,4)
            bent(m,0.,10.916,-.132)
        else:
            m.oval('Burnish',(0.,-.127,.041),(.118,.098,.28),9,6)
            fan(m,0,-.13,.196,.74)
            m.oval('Leaf',(0.,-.078,-.433),(.071,.069,.165),7,4)
            m.oval('Burnish',(0.,-.118,.859),(.091,.077,.141),7,4)
            bent(m,0.,1.275,-.09)
        data=m.finish(pools=[],ambient=.231 if mode==1 else .348)
        for j in range(count):
            place('Rosette',data,(0,0,0),tau*j/count)
    # Small gold leaf punctuations at the shaded edge of the painting.
    for mode,r0,count in [(0,9.68,44),(1,2.16,24)]:
        m=Piece('Eight pointed stars')
        def star(x,y,w):
            y+=r0
            rr=hypot(x,y)
            z=dome(rr)-.07
            p=len(m.verts)
            m.verts.append((x,y,z-.06))
            for j in range(16):
                a=tau*j/16
                d=(1. if j%4==0 else .62 if j%2==0 else .271)*w
                xx=x+d*sin(a)
                yy=y+d*cos(a)
                m.verts.append((xx,yy,dome(hypot(xx,yy))-.039))
                m.face('Burnish',(p,p+1+j,p+1+(j+1)%16))
        if mode==0:
            star(0,.05,.247)
            star(.679,.226,.082)
            m.tube('Leaf',[(x,9.421-.108*cos(x*4.64),dome(hypot(x,9.421-.108*cos(x*4.64)))-.046)
                             for x in np.linspace(-.69,.69,17)],.022,5)
        else:
            star(0,.21,.184)
        data=m.finish(pools=[],ambient=.313)
        for j in range(count):
            place('Gilt stars',data,(0,0,0),tau*j/count)


def festal():
    """Frosted globes around the entablature and the upper arcade. No sampled lights."""
    rng=Random(142)
    # Fluted lip around the aperture. Shadow lands between the two light rails.
    m=Piece('Electrolier | frieze')
    m.turn('Wine',0,0,[(15.984,11.695),(16.114,11.57),(16.642,11.57),(16.95,11.694)],192,False)
    for z,r,t in [(15.98,11.632,.085),(16.065,11.53,.048),(16.452,11.546,.028),(16.705,11.539,.061)]:
        m.torus('Leaf',0.,0.,z,r,t,192,6)
    m.emit(pools=[],ambient=.074)
    def lamp_key():
        return rng.choices(['Apricot','Pale','Pearl','Quiet','Unlit'],[.22,.31,.25,.147,.073])[0]
    # Recessed sockets on a shallow wavy garland. The raised centre of the
    # cove rim blocks these globes from most low-angle sightlines.
    m=Piece('Soffit | gaselier rings')
    for j in range(84):
        a=tau*j/84
        for k in range(2):
            t=a+.043*k
            u=11.54
            z=16.59 if k==0 else 16.246
            x,y=sin(t),cos(t)
            size=.054 if k==0 else .041
            m.oval('Leaf',(u*x,u*y,z),(.10,.10,.113),7,4)
            m.oval(lamp_key(),((u-.107)*x,(u-.107)*y,z),size,9,6)
    m.emit(pools=[],ambient=.087)
    # Gilt pendants alternating at two heights. Fewer lamps on the upper
    # gallery toward the wings. Fixture spacing follows architecture.
    for j in range(-7,8):
        m=Piece('Arcade | upper practicals')
        for i in range(-2,3):
            x=.48*i
            z=2.504-.44*(i/2)**2
            if not i:
                m.oval('Leaf',(x,.044,z+.13),(.124,.079,.165),9,5)
            h=(.175 if i==0 else .061 if abs(i)==1 else .185)
            m.tube('Brass',[(x,.09,z+.11),(x,-.131,z+.07),(x,-.131,z-h)],.0125,6)
            m.turn('Leaf',x,-.131,[(z-h,.047),(z-h+.06,.026),(z-h+.082,.035)],8)
            m.oval(lamp_key(),(x,-.131,z-h-.039),.055 if i else .074,9,6)
            if abs(i)==1 and abs(j)<5:
                m.oval(lamp_key(),(x,2.607,1.152+.148*sin(j*1.32+i)),.046,8,6)
        m.emit(*bay_pose(j,13.),warp=True,pools=[],ambient=.19)
    # Recessed ceiling roses span the wedge between the circle and the U.
    m=Piece('Secession | soffit')
    for i in range(-12,13):
        a=i*pi/24.
        x,y=sin(a),cos(a)
        end=6*y+sqrt(144.-36.*x*x)
        mask=round((end-12.16)/.99)
        if mask<=0: continue
        m.tube('Bole',[(x*12.,y*12.,15.996),(x*end,y*end,15.996)],.052,6)
        for s in [-.075,.075]:
            m.tube('Leaf',[(x*12.+y*s,y*12.-x*s,15.989),(x*end+y*s,y*end-x*s,15.989)],.018,5)
        for j in range(mask):
            r=lerp(12.,end,(j+.5)/mask)
            X,Y=x*r,y*r
            m.oval('Leaf',(X,Y,15.98),(.181,.186,.073),9,4)
            m.torus('Bole',X,Y,15.99,.34,.065,16,5)
            m.torus('Burnish',X,Y,15.945,.312,.023,16,4)
            if j%2==0:
                m.turn('Brass',X,Y,[(15.848,.050),(15.91,.069)],10)
                m.oval(lamp_key(),(X,Y,15.839),.049,8,5)
    m.emit(pools=[],ambient=.131)


def dressing():
    m=Piece('Call chair | beech')
    # A cross-legged wooden folding chair and an old straw broom against its back.
    for s in (-1.,1.):
        x=.209*s
        m.tube('Walnut',[(x,.267,.016),(x,-.204,.475)],.024,8)
        m.tube('Walnut',[(x+s*.034,-.246,.016),(x+s*.034,.153,.443),(x+s*.034,.249,.893)],.023,8)
        m.oval('Brass',(x+s*.058,.002,.292),(.006,.013,.013),9,5)
    for i in range(6):
        m.box('Walnut',0,-.182+i*.063,.476,.438,.059,.024,.006)
    for i in range(3):
        m.box('Walnut',0,.202+.019*i,.72+.067*i,.502,.03,.062,.006)
    m.box('Walnut',0,.176,.121,.417,.033,.045,.007)
    m.box('Walnut',0,-.104,.163,.485,.034,.053,.007)
    a=(.617,.202,.158)
    b=(-.095,.277,1.402)
    m.tube('Twine',[a,b],.016,9)
    m.oval('Twine',b,.016,8,5)
    m.oval('Twine',(.604,.205,.156),(.07,.045,.111),12,6,-.447)
    rng=Random(387)
    for j in range(103):
        k=rng.uniform(-.117,.117)
        tip=(.69+k,.197+rng.uniform(-.034,.034),rng.uniform(0.,.021))
        m.tube('Twine' if j%3 else 'Glue',[tip,xyz(tip,a,.35),(.6+.446*k,.212,.182),(.584+.20*k,.219,.232)],
               [.0021,.006,.006,.005],5)
    for j in range(4):
        t=.149+.019*j
        m.torus('Wine',.617-j*.009,.205,t,.068-.006*j,.005,14,5)
    path=[]
    for j in range(650):
        t=j/649.
        a=t*11.4*tau
        radius=.327-.104*t+.024*sin(a*2+.45)+.009*sin(a*3.14)
        pos=(-.871+radius*cos(a),.063+(radius+.063)*sin(a),.013+t*.073+.004*sin(.75*a))
        path.append(pos)
    # Three lay ridges run counter to the fibres of the rope.
    ropes=[[] for _ in range(3)]
    for j in range(len(path)-1):
        a,b=Vector(path[j]),Vector(path[j+1])
        d=(b-a).normalized()
        v=d.cross(Vector((0,0,1))).normalized()
        w=d.cross(v)
        for i in range(4):
            for k in range(3):
                t=tau*(k/3.+(j+i/4.)*.32)
                ropes[k].append(tuple(a.lerp(b,i/4)+.00558*(v*sin(t)+w*cos(t))))
    for strand in ropes:
        m.tube('Twine',strand,.0068,5)
    m.tube('Twine',bez(path[0],(-.42,-.38,.013),(-1.017,-.843,.013),(-1.429,-.68,.014),31),.0116,8)
    m.emit((-6.479,-2.9,.0),.284)


def stage_marks(m,cx,edge,ht,i):
    """Flakes of varnish in the cracks, old spike tape and tool marks on the boards."""
    r=Random(1178+i)
    def fleck(x,y,z,w,h,d,key):
        first=len(m.verts)
        c=r.uniform(.45,.86)
        m.verts.extend([(x-w,y-h,z),(x+w,y-h*c,z+.15*d),(x+w*c,y+h,z),
                         (x-w*.7,y+h*c,z+.09*d),(x-.43*w,y-.08*h,z+d)])
        for k in range(4):
            m.face(key,(first+k,first+(k+1)%4,first+4))
    if abs(i)<32:
        # At the downstage camera height these slivers break the hard black seams.
        runs=10 if abs(i)<8 else 3
        for j in range(runs):
            yc=r.uniform(-9.1,3.9)
            if 2<=i<=5 and j<3:
                yc=-7.35+r.uniform(-.15,.13)
            for _ in range(r.randrange(7,18)):
                y=yc+r.uniform(-.121,.121)
                if abs(y)<.33 and abs(i)<4:continue
                x=edge+r.uniform(.00018,.00191)
                z=ht(edge,y)-r.uniform(.00094,.00295)
                fleck(x,y,z,r.uniform(.00019,.00066),r.uniform(.00045,.0035),
                      r.uniform(.00018,.00069),r.choice(['Glue','Understage','Walnut','Twine']))
    if i in range(-7,10):
        for k in range(69 if i in (3,4,5) else 19):
            y=r.uniform(-7.52,-7.02) if k<55 and i in (3,4,5) else r.uniform(-8.4,2.4)
            if abs(y)<.34:continue
            x=cx+r.uniform(-.065,.065)
            w=r.uniform(.000071,.00035)
            fleck(x,y,ht(x,y)-.00003,w,w*r.uniform(.54,2.83),r.uniform(.00011,.00037),
                  r.choice(['Glue','Walnut','Twine','Iron']))
    # Widely spaced, darkened patches of adhesive. Cross-piece and ragged tear
    # land on the same board so no tape remains suspended across a joint.
    marks={-45:3.01,-39:-2.34,-25:1.678,-17:-5.6,-10:-1.86,-7:-6.361,
           -3:2.614,1:-4.371,3:-7.065,6:-3.46,12:.411,16:3.01,22:-4.6,35:-3.74,46:1.62}
    if i in marks:
        y0=marks[i]
        x0=cx+r.uniform(-.014,.014)
        ang=r.uniform(-.169,.169)
        def strip(x,y,angle,w,h):
            rows=[]
            for j in seq(8):
                line=[]
                for k in seq(6):
                    u=w*(k/6-.5)*r.uniform(.927,1.023)
                    v=h*(j/8.-.5)+r.uniform(-.003,.004)
                    X=x+cos(angle)*u+sin(angle)*v
                    Y=y+cos(angle)*v-sin(angle)*u
                    line.append((X,Y,ht(X,Y)+.000141))
                rows.append(line)
            for j in range(8):
                for k in range(6):
                    if (k in (0,5) or j in (0,7)) and r.random()<.33:
                        continue
                    a=len(m.verts)
                    m.verts.extend([rows[j][k],rows[j][k+1],rows[j+1][k+1],rows[j+1][k]])
                    m.face('Glue' if r.random()>.061 else 'Understage',(a,a+1,a+2,a+3))
        strip(x0,y0,ang,.019,.114)
        if i%3:strip(x0+.017,y0+.064,ang+pi/2,.016,.065)
    # Worn black headed nail at the rim of the macro shot.
    if i in (3,4,5):
        x=cx-.047
        y=-7.29+.053*(i-4)
        z=ht(x,y)
        m.turn('Understage',x,y,[(z-.003,.0038),(z+.000073,.00469),(z+.00013,.0038)],18)
        m.turn('Nails',x,y,[(z+.00013,.00311),(z+.000217,.00346),(z+.000297,.00328),(z+.000362,.00257)],20)
        m.tube('Iron',[(x-.00121,y-.00177,z+.000359),(x+.0014,y+.0019,z+.000359)],.000124,5)

def rake():
    m=Piece('Raked parterre')
    for j in range(1,11):
        r=11.1+.89*j
        lo=r-.445
        hi=r+.445
        z=-1.201+.035*j
        # The angular sweep follows the stepped centre aisle.
        theta=min(acos(9.39/lo),math.asin(min(1.,10.68/hi)))
        def edge(radius,height):
            return [(radius*sin(a),radius*cos(a)-2.34,height)
                    for a in np.linspace(-theta,theta,40)]
        m.grid('Wine',[edge(lo,z-.039),edge(lo,z),edge(hi,z),edge(hi,z-.039)],smooth=False)
        m.box('Walnut',0.,lo-2.34,z-.02,1.164,.014,.036)
    m.emit(pools=[],ambient=.029)

def music_pit():
    rng=Random(53091)
    # The pit is dormant. No sources, all the furniture below the apron.
    m=Piece('Pit | unoccupied desks')
    m.turn('Iron',0.,0.,[(.006,.167),(.029,.169),(.045,.042),(.603,.016),(.95,.013),(1.043,.029)],10)
    m.grid('Iron',[[(x,y,z) for x in (-.258,.258)] for y,z in [(-.121,.979),(.084,1.304)]],smooth=False)
    m.box('Walnut',0,-.119,.97,.535,.057,.027)
    m.box('Iron',0,-.122,.954,.541,.06,.012)
    stand=m.finish()
    chairs=seat_mesh()
    for s in (-1,1):
        for j in range(8):
            x=s*(1.071+j*1.075)
            y=5.525-.014*x*x
            place('Music desk',stand,(x,y,-2.294),-s*.27+rng.uniform(-.11,.11))
            place('Orchestra',chairs,(x+rng.uniform(-.11,.11),y+.64,-2.294),-s*.25+rng.uniform(-.24,.23))
    m=Piece('Pit | podium and old footlight trough')
    m.box('Walnut',0.,5.851,-2.16,1.08,.82,.275,.026)
    m.box('Rail',0.,5.851,-2.012,1.071,.802,.027,.009)
    for t in (-1,1):
        m.tube('Brass',[(.469*t,6.18,-2.04),(.469*t,6.18,-1.196)],.023)
    m.tube('Brass',[(-.469,6.18,-1.196),(.469,6.18,-1.196)],.022)
    for j in range(59):
        x=(j-29)*.291
        y=front(x)
        m.box('Iron',x,y+.035,-.217,.247,.095,.094,.019)
        m.oval('Brass',(x,y+.072,-.21),(.084,.022,.037),8,4)
    m.emit()


def upholstery(m,variant):
    # Slightly fan-shaped tip-up seats. Wrapped backs, a rolled top edge and
    # a narrow welt to catch the cool rim in the wide shot.
    fabric=('Velvet','Wine','Crimson')[variant]
    def back(t,d):
        row=[]
        for i in seq(10):
            u=i*.2-1.
            w=.197+.046*sin(.9*t*pi)-.011*t**6
            z=.478+.539*t-.057*t*abs(u)**3.4
            y=.094+.112*t+.041*(1.-u*u)
            row.append((w*u,y+d,z))
        return row
    grid=[back(t,d) for t,d in [(.0,-.009),(.051,-.037),(.376,-.048),(.69,-.041),(.91,-.041),
                                 (.976,-.033),(1.,0.),(.99,.031),(.936,.042),(.67,.039),(.11,.035),(0.,.022)]]
    m.grid(fabric,grid)
    for k in [0,-1]:
        m.tube('Walnut',[r[k] for r in grid],.015,6)
        m.tube('Bole',[(r[k][0],r[k][1]-.014,r[k][2]) for r in grid[:7]],.004,4)
    m.tube('Rail',grid[6],.009,6)
    m.tube('Walnut',grid[8],.017,6)
    if variant==1:
        m.box('Wine',0,-.016,.445,.447,.39,.097,.042)
    else:
        a=len(m.verts)
        m.box('Walnut',0.,0.,-.018,.459,.395,.062,.026)
        m.box(fabric,0.,-.012,.026,.444,.38,.078,.035)
        for i in range(a,len(m.verts)):
            x,y,z=m.verts[i]
            m.verts[i]=(x,.014+y*.261+z*.965,.62-y*.965+z*.261)


def grand_drape():
    # The cloth faces +Y. All the backstage decoration stays behind the fly line.
    g=Piece('Portiere | pelmet and bullion')
    for j in range(-2,3):
        x=j*3.54
        w=3.81 if j else 4.09
        h=(1.705 if j==0 else 1.343 if abs(j)==1 else 1.18)
        n=76
        def pt(t,v):
            arc=max(.0,1.-t*t)**.64
            fold=.019*cos(t*65+1.2*v)+.042*cos(v*tau*6.8+.41*sin(6*t))
            return (x+.5*w*t,-9.654+fold+.063*arc+.046*v,
                    13.43-.24*v-arc*(.19+v*(h-.19))+.045*cos(t*7.+v*2.))
        # Thick folded hem with two woven lines and loose twisted fringe.
        cloth=[[pt(k*2./n-1,i/34) for k in seq(n)] for i in seq(34)]
        g.grid('Crimson' if j in (0,-2,2) else 'Velvet',cloth)
        for k,wid in [(26,.014),(30,.023),(34,.027)]:
            g.tube('Leaf',cloth[k],wid,6)
        for k in range(93):
            a,b,c=pt(2.*k/92.-1.,1.)
            g.tube('Twine',[(a,b,c),(a+.003,b+.009,c-.082-.008*sin(k*11.3))],[.015,.019],4)
        for s in (-1.,1.):
            if s<0. and j!=-2:continue
            u=x+s*1.767
            g.oval('Leaf',(u,-9.624,12.93),(.157,.107,.219),9,6)
            g.turn('Leaf',u,-9.586,[(12.139,.124),(12.27,.106),(12.522,.057),(12.58,.073),
                            (12.636,.075),(12.67,.041),(12.787,.019)],13,flutes=.117,count=5)
    g.emit(pools=[],ambient=.061)
    m=Piece('Pediment | cartouche and palmettes')
    # Local carvings face -Y. Rotate the complete front before placing.
    crest(m,0.,-.057,.0,3.022,1)
    for s in (-1.,1.):
        scroll(m,s*.638,-.025,.027,s,1.69)
        for j in range(7):
            x=s*(2.084+j*1.135)
            if j%2:
                crest(m,x,0.,.0,1.25)
            else:
                fan(m,x,-.042,-.253,1.56)
            m.oval('Burnish',(x+s*.584,-.027,0.),(.066,.071,.106),8,5)
            m.oval('Leaf',(x+s*.584,-.004,.0),(.156,.06,.167),10,5)
    m.emit((0.,-9.482,14.182),pi,pools=[],ambient=.191)



# Public timing interface for A2. Piecewise-linear keys match Blender exactly,
# including shutter samples. No handlers or previous-frame state.
def _house_curve(f):
    u=max(0.,min(1.,(f-452.)/68.))
    return 1.-.723*u*u*(3.-2.*u)

HOUSE_KEYS=tuple((f,_house_curve(f)) for f in range(452,521,2))
def house_level(frame):
    """House fill in linear units, excluding the independent ghost practical."""
    return float(np.interp(float(frame),_HOUSE_T,_HOUSE_V))

_HOUSE_T,_HOUSE_V=np.asarray(HOUSE_KEYS).T

def _box_layout():
    # Seeded independently of the stage. Keep the established first-frame bokeh.
    rng=Random(2217)
    settings={}
    fixtures=[]
    for level in range(5):
        for i in range(-13,14):
            if level in (1,2) and abs(i)<2:continue
            a=rng.choices(['Silk','Satin','Unlit'],[.552,.397,.051])[0]
            b=rng.choices(['Satin','Silk','Unlit'],[.605,.307,.088])[0]
            chairs=[]
            for j in (-1,0,1):
                if j and rng.random()<.093:continue
                x=j*.601+rng.uniform(-.063,.063)
                d=rng.uniform(.63,1.019)
                yaw=rng.uniform(-.13,.13)+(rng.choice([-.39,.32]) if rng.random()<.12 else 0.)
                chairs.append((x,d,yaw))
            settings[level,i]=(len(fixtures),a,b,chairs)
            fixtures.extend([a,b])
    fixtures+=['Satin','Satin']+['Silk','Satin']*4+['Silk']*3
    return settings,fixtures

BAYS,FIXTURES=_box_layout()
def _filament_plan():
    rng=Random(84104)
    active=[i for i,s in enumerate(FIXTURES) if s!='Unlit']
    live=set(rng.sample(active,round(len(active)/6)))
    end=set(rng.sample([i for i in active if i not in live],9))
    curves=[]
    for i,shade in enumerate(FIXTURES):
        if shade=='Unlit':
            keys=[(1,0.)]
        elif i in live:
            # Emergency circuit. Old bulbs of slightly different wattages.
            level=rng.uniform(.45,.86)
            keys=[(452,1.),(477,.88),(504,level+.04),(520,level)]
        elif i in end:
            t=rng.randrange(508,523)
            keys=[(452,1.),(486,.81),(t-3,.57),(t,.046),(t+2,.32),(t+4,.047),(t+7,0.)]
        else:
            t=round(rng.triangular(452,513,478))
            keys=[(452,1.)]
            if t>452:keys.append((t,rng.uniform(.76,.995)))
            keys+=[(t+1,.46),(t+3,.069),(t+rng.randint(5,7),0.)]
        curves.append(tuple(keys))
    return tuple(curves)
LAMP_KEYS=_filament_plan()
_LAMP_DATA=tuple(np.array(keys).T for keys in LAMP_KEYS)

def lamp_level(frame,lamp_id):
    """Normalised intensity for the twin sconce with property A1_lamp_id."""
    u,v=_LAMP_DATA[int(lamp_id)]
    return float(np.interp(float(frame),u,v))

def lamp_levels(frame):
    """One result per fixture (two shades). Dead fixtures are 0 even on frame 1."""
    return np.fromiter((np.interp(float(frame),t,v) for t,v in _LAMP_DATA),dtype=np.float32)

def _keys(owner,attr,keys,channel=-1):
    """Install predictable linear keys without touching the timeline."""
    for f,value in keys:
        if channel==-1:
            setattr(owner,attr,value)
        else:
            getattr(owner,attr)[channel]=value
        owner.keyframe_insert(data_path=attr,index=channel,frame=float(f))
    data=owner.id_data if hasattr(owner,'id_data') else owner
    action=data.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:
                        key.interpolation='LINEAR'
    if channel==-1:
        setattr(owner,attr,keys[0][1])
    else:
        getattr(owner,attr)[channel]=keys[0][1]

def _fixture(data,index,loc,ang):
    ob=place('Twin sconces %03d'%index,data,loc,ang)
    ob['A1_lamp_id']=index
    if len(LAMP_KEYS[index])>1:
        _keys(ob,'color',LAMP_KEYS[index],0)
    else:
        ob.color[0]=0.
    return ob

def house_circuit():
    for name,m in _MATS.items():
        if name=='Ghost':
            continue
        g=Shader(m)
        s=g.bs.inputs['Emission Strength']
        if not s.is_linked and s.default_value==0.:
            continue
        source=s.links[0].from_socket if s.is_linked else s.default_value
        if name in {'Silk','Satin','Hot'}:
            level=g.separate(g.node('ObjectInfo').outputs['Color'])[0]
            # Shade fabric and filament disappear at different rates. A little
            # light from the neighbouring boxes can still reach the silk.
            col=tuple(g.bs.inputs['Base Color'].default_value[:3])
            shade=g.ramp(level,[(.0,tuple(.086*c for c in col)),(1.,col)])
            g.pin(g.bs,'Base Color',shade)
        else:
            v=g.node('Value')
            v.name='A1_HouseLevel'
            level=v.outputs[0]
            _keys(level,'default_value',HOUSE_KEYS)
            if name in {'Apricot','Pale','Pearl','Quiet'}:
                level=g.op('POWER',level,4.19)
        out=g.mul(source,level)
        g.pin(g.bs,'Emission Strength',out)


# Impact geometry. Only the fixed floor, attached fibres and residual marks
# live here. Every free piece follows O2's cache.
_TOP={}
def _height(x,y):
    return _TOP[round(x/.14)](x,y)

def _deform(ob,coords,name,keys):
    ob.shape_key_add(name='Basis',from_mix=False)
    key=ob.shape_key_add(name=name,from_mix=False)
    key.data.foreach_set('co',np.ascontiguousarray(coords,dtype='f').ravel())
    _keys(key,'value',keys)
    return key

def _dent(x,y):
    # Contact footprint of a ball with a .11 m radius pressed 15 mm into soft
    # wood. The shallow peripheral deformation extends along the fibres.
    r=(x/.0571)**2+(y/.0618)**2
    torn=.061*np.sin(177*x+31*y)+.049*np.sin(49*x+133*y)+.026*np.cos(402*x-62*y)
    r=np.maximum(.0,r*(1.+torn))
    s=np.minimum(1.,np.maximum(0.,1.-r))
    pocket=-.01232*s
    bruise=-.00282*np.exp(-((x/.076)**2+(y/.106)**2)*1.97)
    ridge=.000743*(1.+.53*np.cos(117*x+66*y))*np.exp(-((np.sqrt(r)-1.124)/.199)**2)
    return pocket+bruise+ridge

def contact(ob,fc):
    verts=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
    ob.data.vertices.foreach_get('co',verts)
    verts=verts.reshape((-1,3))
    verts[:,2]+=_dent(verts[:,0],verts[:,1])
    frs=np.r_[447.,447.4,np.arange(447.5,450.51,.25),451.,452.,455.,459.,468.]
    seconds=fc.phys(frs)-fc.T_HIT
    amount=np.interp(seconds,[0.,.00069,.00187,.00292,.00432,.0067,.0092,.017],
                            [0.,.597,1.,.964,.936,.934,.956,.95])
    motion=list(zip(frs,amount))
    _deform(ob,verts,'Crushed maple',motion)
    rng=Random(1519)
    m=Piece('Impact | ruptured fibres')
    base=[]
    # Upper edges of the splinters lift and expose unpainted wood below.
    # The breadth of the large splits is about 2 mm near the crushed centre.
    def tear(x0,y0,x1,y1,width,branch=False):
        n=max(7,round(hypot(x1-x0,y1-y0)*190))
        phi=atan2(y1-y0,x1-x0)
        c,s=cos(phi),sin(phi)
        outer=[]
        inner=[]
        lip=rng.uniform(.0019,.0056)
        for j in seq(n):
            t=j/n
            fade=max(.013,sin(pi*t)**.56)
            sway=fade*width*(rng.uniform(-.49,.49)+.64*sin(7*t)+.57*sin(13.35*t))
            xx=lerp(x0,x1,t)-s*sway
            yy=lerp(y0,y1,t)+c*sway
            w=width*fade*rng.uniform(.57,1.33)
            h=lip*fade*(.784+.15*sin(12*t)+.114*cos(33*t))
            rows=[]
            for d,dz in [(-1.6,.00024),(-.94,.00055),(-.52,.00008),(.36,.00008),(.68,h),(1.33,.00055),(2.43,-.0002)]:
                x=xx-s*d*w
                y=yy+c*d*w
                z=_height(x,y)
                rows.append((x,y,z+float(_dent(x,y))+dz+.00025))
                base.append((x,y,z-.00113))
            outer.append(rows)
            if j==int(n*.47) and not branch:
                inner.append((xx,yy))
        # Different faces of the tear are clean heartwood, stain, and a dark
        # recessed cleavage. Double-side silhouettes are intentional.
        start=len(m.verts)
        for line in outer:
            m.verts.extend(line)
        for row in range(n):
            for k,key in enumerate(('Understage','Bole','Abyss','Fresh cut','Sap','Blackwash')):
                v=start+7*row+k
                m.face(key,(v,v+7,v+8,v+1),k in (3,4,5))
        if inner:
            a,b=inner[0]
            dx=(x1-x0)*.37+rng.uniform(-.014,.014)
            dy=(y1-y0)*.39+rng.uniform(-.021,.021)
            tear(a,b,max(-.062,min(.062,a+dx)),b+dy,width*.563,True)
    for j in range(12):
        a=tau*j/12+rng.uniform(-.184,.204)
        dx,dy=cos(a),sin(a)
        length=min(rng.uniform(.046,.06)/max(abs(dx),.0001),rng.uniform(.091,.2))
        tear(dx*.007,dy*.012,dx*length,dy*length,rng.uniform(.00063,.00165))
    for s in (-1.,1.):
        for j in range(5):
            x=rng.uniform(-.057,.056)
            end=rng.uniform(.069,.234)
            tear(x,s*rng.uniform(.035,.051),x+rng.uniform(-.007,.007),s*end,rng.uniform(.00042,.00089),True)
    final=np.asarray(m.verts,dtype='f')
    m.verts=base
    scars=m.emit()
    _deform(scars,final,'Splayed wood',motion)

def _impact_time():
    import sys
    name=str(ROOT.parents[1]/'common')
    if name not in sys.path:sys.path.insert(0,name)
    import freefall_common
    return freefall_common


def reveal_level(frame):
    """One broad dip, about 1.2 stops, to let the descending silhouette read."""
    u=min(1.,max(0.,(float(frame)-340.)/25.),max(0.,(428.-float(frame))/26.))
    return 1.-(1.-.43528)*u*u*(3.-2.*u)

def reveal_circuit():
    # Attenuate the ceiling materials, including their reflections of A2's
    # moving lights. Position mask keeps the stage and chandelier untouched.
    envelope=[(f,1.-reveal_level(f)) for f in (*range(340,365,2),365,*range(402,429,2))]
    for name in ['Leaf','Burnish','Bole','Ciel','Wine','Iron','Umber','Gesso','Coffer','Brass','Abyss',
                 'Apricot','Pale','Pearl','Quiet','Unlit']:
        m=_MATS[name]
        g=Shader(m)
        z=g.separate(g.node('NewGeometry').outputs['Position'])[2]
        mask=g.madd(z,1.90,-29.032)
        mask.node.use_clamp=True
        val=g.node('Value')
        val.name='A1_Reveal'
        _keys(val.outputs[0],'default_value',envelope)
        out=m.node_tree.nodes.get('Material Output')
        old=out.inputs['Surface'].links[0].from_socket
        blend=g.node('MixShader')
        blend.location=(886,86)
        out.location=(1153,88)
        g.pin(blend,0,g.mul(mask,val.outputs[0]))
        g.pin(blend,1,old)
        g.pin(out,'Surface',blend.outputs[0])


# Longest, well-separated low skids, extracted by print_tracks.py from O2's
# table. These are scars in the material, not extra animated projectiles.
SKIDS=(
    (621,626,-0.384,-2.251,-0.572,-3.358),  # shard 7318
    (628,633,+0.845,-5.129,+1.200,-6.733),  # shard 7284
    (618,623,-1.811,-2.038,-2.383,-2.679),  # shard 7270
    (618,623,+0.463,-3.203,+0.606,-4.208),  # shard 7298
    (619,624,+1.661,-0.920,+2.268,-1.263),  # shard 7280
    (628,633,+3.950,-3.630,+5.091,-4.656),  # shard 1650
    (618,623,+1.699,-2.303,+2.269,-3.047),  # shard 7293
    (618,623,-3.193,+0.066,-4.185,+0.079),  # shard 7285
    (625,630,+3.498,-0.620,+4.704,-0.905),  # shard 2642
    (631,636,-4.448,-4.852,-5.401,-6.002),  # shard 2286
    (634,639,+1.878,-6.314,+2.309,-7.642),  # shard 1645
    (623,628,-2.917,-2.551,-3.933,-3.641),  # shard 2173
)

def _progress(fc,a,b):
    fr=np.linspace(a,b,max(3,round(2*(b-a))+1))
    t=fc.phys(fr)
    return list(zip(fr,(t-t[0])/(t[-1]-t[0])))

def abrasion(fc):
    rng=Random(9893)
    def etch(track,w):
        a,b,x0,y0,x1,y1=track
        m=Piece('Score | torn stain')
        basis=[]
        angle=atan2(y1-y0,x1-x0)
        c,s=cos(angle),sin(angle)
        L=hypot(x1-x0,y1-y0)
        def drag(start,stop,offset,width,mat):
            n=max(4,round((stop-start)*L/.0031))
            last=None
            for j in seq(n):
                t=lerp(start,stop,j/n)
                y=lerp(y0,y1,t)
                x=lerp(x0,x1,t)
                fade=max(.037,max(0.,sin(pi*j/n))**.429)
                taper=width*fade*rng.uniform(.624,1.269)
                scratch=offset+.325*w*sin(t*8.32)+rng.uniform(-.138,.127)*width
                x-=s*scratch
                y+=c*scratch
                if abs(x-.14*round(x/.14))>.066-taper:
                    last=None
                    continue
                row=len(m.verts)
                for amt in (-taper,taper):
                    u=x-s*amt
                    v=y+c*amt
                    z=_height(u,v)
                    rise=.00015+rng.uniform(-.000026,.000029)
                    m.verts.append((u,v,z+rise))
                    # Each cross section of the cut breaks through the finish
                    # as the shard reaches it, timed in physical seconds.
                    q=.12+.79*t
                    basis.append((u,v,z-.000145-(q/(1.-q))*.00019))
                if last is not None:
                    m.face(mat,(last,row,row+1,last+1))
                last=row
        drag(.0,1.,0.,w,'Scoring')
        drag(.0,.18,.32*w,1.457*w,'Salt')
        for j in range(5):
            v=rng.uniform(0.,.69)
            drag(v,v+rng.uniform(.052,.306),rng.uniform(-3.23,3.8)*w,rng.uniform(.11,.33)*w,rng.choice(['Salt','Sap','Glue']))
        if m.faces:
            target=m.verts
            m.verts=basis
            _deform(m.emit(),target,'Score',_progress(fc,a,b))
    for track in SKIDS:
        etch(track,rng.uniform(.00053,.00147))
    # A few chalky traces in the closing field, clear of the stone's flat face.
    for track,w in [((668,672,.771,-6.521,.738,-6.899),.00048),
                    ((672,675,.738,-6.899,.717,-7.123),.00046),
                    ((675,678,.717,-7.123,.679,-7.278),.000362),
                    ((678,681,.679,-7.278,.622,-7.358),.000291),
                    ((681,684,.622,-7.358,.585,-7.365),.000251),
                    ((634,641,.457,-7.178,.533,-7.416),.00031),
                    ((636,641,.667,-7.243,.646,-7.44),.00034),
                    ((643,647,.551,-7.271,.543,-7.344),.000221)]:
        etch(track,w)
    # Chips are trapped, glittering in the gap. They are smaller than the free
    # shards. The key reveals settled material inside the floor recess itself.
    for age in range(7):
        m=Piece('Accumulation | glass flour')
        basis=[]
        def chip(x,y,w,dz):
            z=_height(x,y)+dz
            n=rng.choice([3,4,5])
            a=len(m.verts)
            stretch=rng.uniform(.71,2.33)
            psi=rng.uniform(0.,tau)
            for j in range(n):
                theta=psi+tau*j/n
                r=w*rng.uniform(.453,1.12)
                X=x+cos(theta)*r
                Y=y+sin(theta)*r*stretch
                m.verts.append((X,Y,z+w*rng.uniform(-.37,.15)))
                basis.append((X,Y,z-.005))
            m.verts.append((x+rng.uniform(-.35,.35)*w,y+.26*w,z+w*rng.uniform(.57,1.63)))
            basis.append((x,y,z-.004))
            for j in range(n):
                m.face(rng.choice(['Crushed glass','Crushed glass','Salt','Nails']),(a+j,a+(j+1)%n,a+n))
        for j in range(37):
            end=age>4 and j<9
            x=.63 if end and j<6 else .49 if end else (.5+rng.randint(-32,31))*.14
            y=rng.uniform(-7.471,-7.278) if end else rng.uniform(-3.73-.52*age,2.21)
            for k in range(rng.randrange(9,24)):
                dx=rng.uniform(-.00081,.00081)
                dy=rng.gauss(0.,.009 if end else .05)
                chip(x+dx,y+dy,rng.uniform(.000167,.00073),rng.uniform(-.000979,-.000144))
            for k in range(rng.randrange(2,8)):
                dx=rng.uniform(-.012,.014) if end else rng.uniform(-.061,.061)
                chip(x+dx,y+rng.uniform(-.069,.063),rng.uniform(.000048,.000305),.000022)
        target=m.verts
        m.verts=basis
        start=612+age*4
        _deform(m.emit(),target,'Embedded chips',_progress(fc,start,start+9))

