"""EASTLIGHT four-faced street clock. Build via tools/bl.py build MACHINES seats/MACHINES/clock.py"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shopfloor as sf
from shopfloor import *
from dialtype import typeplate,mark_sun
import clock_weather as weather
R=random.Random(7099)
C=ct.CLOCK; H=ct.CLOCK_HALF; D=ct.DIAL_R

def stock():
    global teal,brass,brass2,nearblack,ink,oxide,felt,steel,hand,red,silver,mothw,mothb,thread
    teal=aged('Cast teal','427776','173e3f',.541,.24,12,.00041,'674537','807769')
    brass=aged('Seamed cartridge brass','aa7b42','5f4225',.366,.79,31,.00031,'406b60','9c895d')
    brass2=aged('Gilded ridge','c89a56','6c5231',.288,.84,60,.00019,'465f55')
    nearblack=aged('Seals','282320','0d0d0e',.72,0,34,.00031)
    ink,nt,bs=base('Fired indigo','2c3334',.45,.12)
    coarse=noise(nt,52,3.1)
    fine=noise(nt,500,2.1)
    tint=mix(nt,'121a21','3a3e3d',coarse)
    miss=mathn(nt,'ADD',fine,mathn(nt,'MULTIPLY',coarse,.22))
    pits=ramp(nt,miss,[(.335,.94),(.406,.0)])
    connect(nt,bs.inputs['Base Color'],mix(nt,tint,'c6b992',pits))
    relief(nt,bs,miss,.00052)
    for m in (brass,brass2,teal):
        nt=m.node_tree
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        original=bs.inputs['Base Color'].links[0].from_socket
        texco=node(nt,'TexCoord').outputs['Object']
        fine=noise(nt,318.,2.0,texco)
        coarse=noise(nt,13.7 if m==teal else 25.2,3.5,texco)
        patina=mathn(nt,'ADD',coarse,mathn(nt,'MULTIPLY',fine,.36))
        scar=ramp(nt,patina,[(.483,.96),(.581 if m==brass else .527,.01)])
        stain=mix(nt,'47402b','658976',fine) if m!=teal else mix(nt,'6e4329','a07f56',fine)
        connect(nt,bs.inputs['Base Color'],mix(nt,original,stain,scar))
        rm=bs.inputs['Roughness'].links[0].from_socket
        connect(nt,bs.inputs['Roughness'],mix(nt,rm,(.78,.78,.78,1),scar))
    oxide=aged('Red oxide','924731','69392e',.5,.14,76,.00019,'b79969')
    steel=aged('Screw','bca77f','53463c',.26,.88,69,.00018,'3d6157')
    hand=aged('Blued steel','1f2a30','090d13',.285,.71,60,.00037,'7c5834')
    red=aged('Vermilion','d63c22','9a2416',.287,.22,96,.00017,'603c22')
    # Broad scattering in the dusty enclosed glass softens the crisp sweep-hand shadow.
    nt=red.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    tr=node(nt,'BsdfTransparent')
    ms=node(nt,'MixShader')
    connect(nt,ms.inputs[0],mathn(nt,'MULTIPLY',node(nt,'LightPath').outputs['Is Shadow Ray'],.295))
    connect(nt,ms.inputs[1],bs.outputs[0]);connect(nt,ms.inputs[2],tr.outputs[0])
    connect(nt,nt.nodes.get('Material Output').inputs[0],ms.outputs[0])
    felt=aged('Felt','b1aea6','736f66',.94,0,316,.0012,'5f5349')
    next(n for n in felt.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Sheen Weight'].default_value=.29
    silver=base('Burr','aebfc7',.238,.78)[0]
    mothw=aged('Wing scales','886547','3d3021',.79,0,178,.00028,'b89e7c')
    mothb=base('Dry husk','433124',.8)[0]
    thread,nt,bs=base('Spider silk','eadfc6',.38,.15)
    bs.inputs['Sheen Weight'].default_value=.68
    # Near-grazing highlight of aligned silk filaments.
    bs.inputs['Coat Weight'].default_value=.61
    bs.inputs['Coat Roughness'].default_value=.16

def facepaint():
    m,nt,bs=base('Fired enamel','dbc897',.39,.06)
    enamel=tex(nt,'enamel')
    height=tex(nt,'relief',True)
    connect(nt,bs.inputs['Base Color'],enamel)
    t=noise(nt,310,2.4)
    connect(nt,bs.inputs['Roughness'],ramp(nt,height,[(.42,.82),(.68,.33)]))
    relief(nt,bs,mathn(nt,'ADD',height,mathn(nt,'MULTIPLY',t,.083)),.0012,.65)
    uv=node(nt,'TexCoord').outputs['UV']
    n=node(nt,'VectorMath',operation='DISTANCE')
    connect(nt,n.inputs[0],uv);n.inputs[1].default_value=(.5,.5,0)
    # Two semicircular tubes leave a falloff inside the lip
    glow=ramp(nt,n.outputs['Value'],[(0.,.55),(.16,.69),(.34,1.),(.422,.89),(.492,.19)])
    weather.enamel_light(nt,bs,uv,enamel,glow)
    return m
def glass():
    m,nt,bs=base('Domed glass','f0f1eb',.10,1)
    tr=node(nt,'BsdfTransparent');tr.inputs[0].default_value=rgb('fafbf9')
    fog=tex(nt,'fox',True)
    dirt=node(nt,'BsdfDiffuse');dirt.inputs[0].default_value=rgb('ac9f82')
    s=node(nt,'MixShader');connect(nt,s.inputs[0],mathn(nt,'MULTIPLY',fog,.79));connect(nt,s.inputs[1],tr.outputs[0]);connect(nt,s.inputs[2],dirt.outputs[0])
    f=node(nt,'Fresnel');f.inputs[0].default_value=1.52
    sh=node(nt,'MixShader')
    connect(nt,sh.inputs[0],mathn(nt,'MULTIPLY',f.outputs[0],.97));connect(nt,sh.inputs[1],s.outputs[0]);connect(nt,sh.inputs[2],bs.outputs[0])
    connect(nt,bs.inputs['Roughness'],mathn(nt,'ADD',.076,mathn(nt,'MULTIPLY',fog,.61)))
    relief(nt,bs,fog,.00014,.28)
    connect(nt,nt.nodes.get('Material Output').inputs['Surface'],weather.highlights(nt,bs,fog,sh.outputs[0]))
    return m
def post():
    p=empty('Fluted column',loc=(C[0],C[1],ct.Z0))
    lathe('Plinth',[(.298,.002),(.299,.029),(.288,.04),(.267,.052),(.268,.075),(.259,.081),(.248,.08),(.238,.11),(.216,.134),(.205,.162),(.2,.219),(.19,.229),(.183,.553),(.193,.557),(.192,.579),(.18,.583),(.17,.62),(.156,.648),(.143,.67),(.132,.71),(.115,.746),(.108,.95),(.096,2.58),(.108,2.62),(.123,2.636),(.135,2.67),(.135,2.703),(.164,2.721),(.163,2.774),(.205,2.817),(.237,2.846),(.242,2.88),(.255,2.884),(.257,2.928)],teal,p,n=96)
    for z,r,t in ((.057,.267,.007),(.226,.193,.006),(.571,.191,.007),(.724,.127,.009),(.763,.116,.004),(.856,.111,.006),(2.568,.1,.007),(2.68,.135,.006),(2.731,.164,.005),(2.85,.245,.008)):
        ring('Fillet',r,z,t,brass,p,n=72)
    for j in range(20):
        a=j*tau/20
        line('Reed',[(r*cos(a),r*sin(a),z,w) for r,z,w in ((.107,.88,.22),(.107,.902,.98),(.096,2.52,.93),(.096,2.54,.21))],.008,teal,p)
        if j%5==0:
            cylinder('Foundation nut',(.28*cos(a),.28*sin(a),.047),.014,.014,steel,p,n=6,b=.0017)
    for x in (-1,1):
        for y in (-1,1):
            box('Bracket',(x*.19,y*.19,2.803),(.29,.029,.039),teal,p,.008,(0,-.635,atan2(y,x)))
    h=C[2]-H
    box('Square casting',C,(2*H-.002,2*H-.002,2*H),teal,None,.018,s=5)
    for z,w,t,m in [(h-.05,.816,.05,teal),(h-.023,.849,.025,brass),(h-.01,.87,.021,teal),(C[2]+H-.008,.865,.018,brass),(C[2]+H+.018,.902,.034,teal),(C[2]+H+.043,.938,.021,teal),(C[2]+H+.055,.94,.007,brass2),(C[2]+H+.069,.904,.024,teal)]:
        box('Stepped cornice',(0,0,z),(w,w,t),m,None,min(t*.35,.008),s=3)
    z=C[2]+H+.082
    mesh('Tent cap',[(-.445,-.445,z),(.445,-.445,z),(.445,.445,z),(-.445,.445,z),(0,0,z+.115)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],teal)
    lathe('Urn finial',[(.072,0),(.072,.021),(.062,.027),(.045,.034),(.033,.062),(.032,.098),(.046,.116),(.045,.13),(.031,.134)],brass,p,(0,0,z+.098))
    ball('Finial ball',(0,0,z+.272),.055,brass,p,32)

def dial(p):
    face=cylinder('Enamel diffuser',(0,0,-.001),D,.002,facepaint(),p,n=240)
    mark(face,'CLOCK','bulb',1)
    uv_xy(face,.76,.76)
    lathe('Milled bezel',[(.369,-.004),(.397,-.004),(.406,.002),(.407,.008),(.401,.014),(.398,.027),(.394,.035),(.393,.037),(.389,.039),(.384,.0405),(.38,.04),(.375,.0385),(.371,.034),(.37,.031),(.368,.0306),(.368,.025),(.372,.013)],brass,p,n=256,closed=True)
    for r,z,t,m in ((.405,.008,.0031,brass2),(.399,.017,.0015,brass),(.397,.023,.0014,brass2),(.394,.03,.0016,brass2),(.383,.04,.0011,brass2),(.37,.032,.0025,nearblack),(.37,.009,.0018,brass2),(.369,.002,.0011,nearblack)):
        ring('Spun lip',r,z,t,m,p,224)
    for j in range(12):
        a=(j+.5)*tau/12
        x=.386*cos(a);y=.386*sin(a)
        cylinder('Retaining cup',(x,y,.0403),.0078,.0024,nearblack,p,32,.0006)
        cylinder('Slotted screw',(x,y,.0417),.00665,.0031,steel,p,32,.0013)
        box('Slot',(x,y,.04333),(.0104,.00152,.00025),nearblack,p,.0001,(0,0,R.uniform(-1,1)))
    # radial chapter ring, heavier ink at every five-minute station
    for r,t in ((.354,.00106),(.348,.00036),(.315,.00067),(.188,.00039),(.184,.00069)):
        ring('Rail',r,.00017,t,ink if r>.3 else oxide,p,n=256,seg=5)
    boxes=[]
    for j in range(60):
        a=j*pi/30+R.uniform(-.00062,.00062)
        major=j%5==0
        length=.032 if major else .0205
        r=.348-length/2;sz=.0106 if major else .00386
        boxes.append(((r*sin(a),r*cos(a),.00046),(sz,length,.00079),(0,0,-a),int(major)))
    block_batch('Minute track',boxes,[ink,ink],p,.00016)
    for j in range(1,13):
        a=j*pi/6;r=.263 if j!=10 else .255
        typeplate('Fired number '+str(j),j,(r*sin(a),r*cos(a),.00074),.077 if j<10 else .073,ink,p,depth=.00107,width=1.066,bevel=.00021)
    # four enamel fixings
    for j in range(4):
        a=pi*(j+.5)*.5
        k=.168
        cylinder('Enamel fixing',(k*sin(a),k*cos(a),.00056),.0056,.00126,oxide,p,32,.0004)
        cylinder('Enamel fixing head',(k*sin(a),k*cos(a),.00173),.00456,.00204,brass,p,32,.0006)
        box('Drive',(k*sin(a),k*cos(a),.00279),(.0067,.0009,.0002),nearblack,p,.00009,(0,0,R.random()*pi))
    mark_sun(p,ink,oxide)
    # Two riveted glazing clips are visible near the edge
    for side in (-1,1):
        for high in (-1,1):
            at=(side*.347,high*.342,.0011)
            prism('Corner inlay',[(0,.037),(.013,.013),(.037,0),(.013,-.013),(0,-.037),(-.013,-.013),(-.037,0),(-.013,.013)],.0009,.004,brass,p,.001,loc=at)
            cylinder('Corner button',(at[0],at[1],.004),.012,.009,teal,p,32,.003)
            cylinder('Pin',(at[0],at[1],.009),.006,.004,brass2,p,24,.001)
    for side in (-1,1):
        box('Door joint',(side*.411,0,.0008),(.004,.824,.002),nearblack,p,.0006)
        box('Door frog',(side*.409,0,.0029),(.004,.825,.004),brass,p,.0014)
    # dome, a continuous single surface with a thin, softly reflecting film
    v=[(0,0,cap(0,0))]
    f=[]
    n=200
    for i in range(1,29):
        r=.3706*i/28
        for j in range(n):
            a=tau*j/n
            x=r*cos(a);y=r*sin(a)
            v.append((x,y,cap(x,y)))
            k=(i-1)*n+1
            t=(j+1)%n
            f.append((0,k+j,k+t) if i==1 else (k+j-n,k+j,k+t,k+t-n))
    glassob=mesh('Crown glass',v,f,glass(),p,smooth=True)
    uv_xy(glassob,.76,.76)
    glassob.visible_shadow=False
def cap(x,y):return .046-.014*(x*x+y*y)/(.37*.37)
def fracture(p):
    # A single impact along the bead, three linked seams through the glass
    branches=[[(-.339,.145),(-.318,.139),(-.306,.119),(-.269,.095),(-.248,.087),(-.213,.06),(-.187,.056),(-.143,.023),(-.111,-.008),(-.096,-.011),(-.067,-.028)],
              [(-.306,.119),(-.295,.124),(-.264,.141),(-.23,.144),(-.206,.152)],
              [(-.248,.087),(-.244,.073),(-.247,.066),(-.233,.05),(-.233,.039)],
              [(-.318,.139),(-.334,.117),(-.337,.108)]]
    for q,branch in enumerate(branches):
        v=[]
        for a,b in zip(branches[q][:-1],branches[q][1:]):
            for j in range(7):
                x=a[0]+(b[0]-a[0])*j/7+(0 if not j else R.gauss(0,.00055))
                y=a[1]+(b[1]-a[1])*j/7+(0 if not j else R.gauss(0,.00054))
                w=(1-len(v)/(7*(len(branch)-1)))**.42*R.uniform(.77,1.32)
                v.append((x,y,cap(x,y)+.00024,w))
        t=.00052 if not q else .00027
        line('Fault',v,t,nearblack,p)
        line('Glint',[(x,y+t,z+t*.59,w) for x,y,z,w in v],t*.62,silver,p)


def handmotion(q,kind):
    # Unwrapped rotations avoid a one-frame reversal across twelve.
    baseangle={'Seconds':18.,'Minutes':.3,'Hours':90.025}[kind]
    stride={'Seconds':6.,'Minutes':.1,'Hours':1./120.}[kind]
    def angle(fr,deg):
        key(q,'rotation_euler',fr,radians(deg),2)
    t=ev['CONTACTOR']['frame']
    angle(ct.F_START,baseangle)
    gain={'Seconds':1.,'Minutes':.26,'Hours':.17}[kind]
    for dt,v in ((-1,0),(0,.47),(1,-.56),(2,.29),(3,-.15),(4,.09),(6,0)):
        angle(t+dt,baseangle+v*gain)
    for j,e in enumerate(sorted((e for e in ev.values() if e['id'].startswith('TICK_')),key=lambda e:e['frame'])):
        t=e['frame']
        for dt,w in ((-1,0),(-.59,.045),(0,1.),(.73,1.112),(1.82,.951),(3.04,1.018),(4.6,.997),(6,1.)):
            angle(t+dt,baseangle-stride*(j+w))

def felt_edge(p,profile,depth,thick):
    pts=[]
    grains=[]
    for (a,b),(c,d) in zip(profile[:-1],profile[1:]):
        n=max(int(math.hypot(a-c,b-d)/.00155),2)
        for j in range(n):
            t=j/n;x=a+(c-a)*t;y=b+(d-b)*t
            h=thick*R.uniform(.14,1.18)*(.74+.29*sin(y*172)+.23*sin(y*1073))
            pts.append((x,y,depth*.43,h/thick))
            for _ in range(3):
                r=h*R.uniform(.18,.83)
                grains.append((x+R.gauss(.00003,h*.45),y+R.gauss(0,.00083),R.uniform(-depth*.44,depth*.45),r,r*R.uniform(.57,1.8),r*.83))
    line('Soft lip',pts,thick,felt,p,res=1)
    fibers=[];fs=[]
    for x,y,z,w in pts:
        for k in range(R.randint(2,7)):
            a=R.uniform(-.9,.9)
            l=thick*R.uniform(.49,2.05)*max(w,.14)
            z+=R.gauss(0,.0005)
            i=len(fibers)
            fibers.extend([(x,y-.00013,z),(x,y+.00011,z),(x+l*cos(a),y+l*sin(a),z+.00017)])
            fs.append((i,i+1,i+2))
    mesh('Lint hairs',fibers,fs,felt,p)
    specks('Dust crumbs',grains,felt,p)

def levers(p):
    cylinder('Oil stain',(0,0,.00068),.038,.00131,oxide,p,n=80,b=.0005)
    lathe('Escutcheon',[(.034,.001),(.0345,.003),(.031,.0055),(.03,.006),(.019,.006),(.016,.0075),(.016,.022)],brass,p,n=96)
    ring('Dial liner',.03,.006,.0012,nearblack,p,128)
    for length,width,z,name in ((.221,.014,.008,'Hours'),(.317,.0092,.015,'Minutes')):
        q=empty(name,p,(0,0,z))
        handmotion(q,name)
        half=[(width*.72,-.044),(width*1.05,-.039),(width*1.05,-.019),(width*.84,.04),(width*.77,length*.53),(width*1.54,length*.597),(width*1.84,length*.653),(width*1.82,length*.698),(width*1.58,length*.739),(width*.73,length*.84),(.001,length)]
        outline=half+[(-x,y) for x,y in half[::-1]]
        prism('Brushed edge',outline,-.00023,.003,steel,q,.0005)
        prism('Baked black',[(x*.963,y*.997) for x,y in outline],.00046,.00273,hand,q,.00048)
        prism('Gilded lancet',[(0,length*.569),(width*.523,length*.669),(0,length*.761),(-width*.523,length*.669)],.00187,.00029,brass2,q,.0001)
        line('Embossed spine',[(0,.04,.00182,.53),(0,length*.363,.0019,1),(0,length*.56,.00186,.16)],.0011,hand,q)
        cylinder('Boss',(0,0,.0013),.0244 if name=='Hours' else .021,.0042,hand,q,88,.0007)
        ring('Boss rim',.022 if name=='Hours' else .019,.00321,.00075,brass,q)
        felt_edge(q,half,.0032,.00255 if name=='Hours' else .00161)
    sec=empty('Seconds',p,(0,0,.022))
    handmotion(sec,'Seconds')
    profile=[(.004,-.082),(.0045,-.03),(.0041,.031),(.00391,.25),(.0049,.294),(.0032,.319),(.00051,.346)]
    prism('Sweep needle',profile+[(-x,y) for x,y in profile[::-1]],0,.0025,red,sec,.00053)
    ring('Seconds tail',.0134,0,.0032,red,sec,64,10,loc=(0,-.088,0))
    cylinder('Lead balance',(0,-.077,-.00045),.007,.0034,brass,sec,40,.00063)
    cylinder('Pot eye',(0,0,.00024),.015,.0035,red,sec,64,.0008)
    felt_edge(sec,profile,.0026,.00168)
    cylinder('Knurled nut',(0,0,.0263),.01095,.0066,brass2,p,64,.00125)
    cylinder('Washer',(0,0,.0293),.008,.0017,nearblack,p,48,.00052)
    cylinder('Axle',(0,0,.03094),.00635,.003,steel,p,48,.0012)
    box('Axle slot',(0,0,.03249),(.0106,.00134,.00022),nearblack,p,.0001,(0,0,.31))
    return sec

def web(p):
    snap=ev['THREAD_SNAP']['frame']
    anchor=Vector((-.245,.277,.0251))
    beads=[(R.uniform(.012,.985),R.uniform(.00036,.00114)) for k in range(39)]
    beads.extend([(.233,.0018),(.715,.00164),(.73,.00111),(.091,.00124)])
    def spline(fr,t):
        if t==0:
            f=math.floor(fr)
            sf.sc.frame_set(f,subframe=fr-f)
        a=sec.rotation_euler.z
        tip=Vector((-.297*sin(a)-.0039*cos(a),.297*cos(a)-.0039*sin(a),.023))
        d=(tip-anchor).length
        sag=.021*max(0.,min(1,(.183-d)/.03))
        pos=anchor.lerp(tip,t)
        pos.y-=sag*sin(pi*t)
        pos.z+=.0011*sin(t*pi)
        if fr>=snap:
            dt=fr-snap
            # elastic contraction in four frames, then a swaying loose end held by the gasket
            theta=1.48-.57*math.exp(-dt/10.5)*cos(dt*.443)
            length=.143+.06*math.exp(-dt/1.85)
            q=anchor+Vector((cos(theta)*length*t,-sin(theta)*length*t,.00177*sin(pi*t)))
            q.x+=.009*sin(t*pi*2)*math.exp(-dt/14)
            pos=pos.lerp(q,min(1.,dt/4.)**.67)
        return pos
    n=52
    def buildgeo(fr):
        # sample once per frame, track every grain on the filament
        pts=[spline(fr,j/n) for j in range(n+1)]
        v=[];f=[]
        for j,(x,y,z) in enumerate(pts):
            axis=(pts[min(j+1,n)]-pts[max(0,j-1)]).normalized()
            span=axis.cross(Vector((0,0,1))).normalized()
            t=.000505*(.88+.116*sin(j*19.23))
            for k in range(5):
                v.append(Vector((x,y,z))+t*(span*cos(k*tau/5)+Vector((0,0,sin(k*tau/5)))))
                if j:
                    a=j*5+k;b=j*5+(k+1)%5
                    f.append((a-5,b-5,b,a))
        for u,r in beads:
            w=u*n;j=int(w)
            x,y,z=pts[j].lerp(pts[j+1],w-j)
            i=len(v)
            v.extend([(x-r,y,z),(x,y+.81*r,z),(x+r,y,z),(x,y-r,z),(x,y,z+r),(x,y,z-r)])
            f.extend((i+l,i+4,i+(l+1)%4) for l in range(4))
            f.extend((i+(l+1)%4,i+5,i+l) for l in range(4))
        return v,f
    v,f=buildgeo(ct.F_START)
    silk=mesh('Tensioned web',v,f,[thread,felt],p,smooth=True,mi=[0]*(n*5)+[1]*(len(f)-n*5))
    silk.shape_key_add(name='Rest')
    ks=silk.data.shape_keys;ks.name=sf.pre+'Silk deformation';ks.use_relative=False
    start=ev['CONTACTOR']['frame']
    times=[start-1,*range(start,start+7),*range(ev['TICK_02']['frame']-1,ev['TICK_02']['frame']+7),*range(snap-1,snap+24),*range(snap+24,snap+51,3),snap+68]
    for j,fr in enumerate(times):
        if j:
            k=silk.shape_key_add(name='Silk '+str(fr),from_mix=False)
            k.interpolation='KEY_LINEAR'
            v,_=buildgeo(fr)
            k.data.foreach_set('co',[x for vec in v for x in vec])
        key(ks,'eval_time',fr,j*10.)
    sf.sc.frame_set(1)
    return silk
def falling(p):
    start=ev['DUST_SLIDE']['frame']
    for j in range(67):
        t=start+R.uniform(-.9,7.9)
        s=R.uniform(.217,.313)
        a=radians(18)
        x=-sin(a)*s+.004*cos(a);y=cos(a)*s+.004*sin(a)
        r=R.uniform(.00052,.00131)*(1.65 if j in (1,2,4,8,13) else 1)
        o=ball('Flaking felt',(x,y,.023),(.94*r,1.58*r,.45*r),felt,p,n=7,rot=(0,0,R.uniform(0,pi)))
        wind=R.uniform(-.009,.015)
        fall=R.uniform(.00172,.00466)
        for dt in (0,1,2,3,5,7,9,11,13,15,17,19,21,23,25):
            yy=y-fall*dt**1.62
            xx=x+wind*(dt/8)+.001*sin(j+dt)
            floor=-sqrt(max(0,.364**2-xx**2))
            key(o,'location',t+dt,(xx,max(yy,floor),.0235+.00129*sin(.24*dt+j)))
            key(o,'rotation_euler',t+dt,.195*dt+.069*j,2)
            if yy<floor:break
        key(o,'location',t+dt+15,(xx,floor,.0243))
def litter(p):
    # fur on the upward half of the lip, grit and a dead moth in the bottom
    g=[]
    for j in range(2850):
        a=R.uniform(.2,pi-.26);r=.398+R.uniform(.001,.008)
        h=R.uniform(.0002,.0018)*(sin(a)**1.22)
        g.append((r*cos(a),r*sin(a),.015-(r-.399)*1.22,h*1.34,h*.9,h))
    for j in range(1990):
        a=R.gauss(-pi/2,.293);r=R.uniform(.358,.374)
        h=R.uniform(.00038,.00208)
        g.append((r*cos(a),r*sin(a),R.uniform(.005,.023),h,h*.56,h*.74))
    specks('Rim grit',g,felt,p)
    q=empty('Moth',p,(-.084,-.347,.017),(.35,.26,.244))
    ball('Abdomen',(0,0,0),(.0027,.009,.0021),mothb,q,12)
    ball('Head',(0,.0087,0),.0027,mothb,q,12)
    for side in (-1,1):
        prism('Wing',[(0,.007),(side*.013,.009),(side*.017,.005),(side*.014,-.004),(side*.006,-.009),(0,.001)],.00087,.00037,mothw,q,.00013,(0,-side*.33,0))
        line('Antenna',[(0,.009,0),(side*.003,.013,.0019),(side*.007,.015,.0029)],.00017,mothb,q)
        for j in range(4):
            line('Veins',[(0,.006,.00118),(side*(.009+.0019*j),-.004+.003*j,.00464)],.00016,mothb,q)
def mount(j):
    a=pi+j*pi/2
    f=Vector((cos(a),sin(a),0))
    p=empty(('West','South','East','North')[j],loc=Vector(C)+H*f)
    p.rotation_euler=Matrix(((-sin(a),cos(a),0),(0,0,1),f)).transposed().to_euler()
    return p

if __name__=='__main__':
    begin('CLOCK','COURT')
    stock();post()
    hero=mount(0)
    dial(hero)
    sec=levers(hero)
    for j in range(1,4):
        face=mount(j)
        dupe_tree(hero,face)
        if j==3:corner=face
    weather.age_case(hero,corner,felt,teal,nearblack)
    fracture(hero);litter(hero);falling(hero);web(hero)
    save('clock')
