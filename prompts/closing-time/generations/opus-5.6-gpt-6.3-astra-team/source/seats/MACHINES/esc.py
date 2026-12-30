"""DORWICK STEP CO / twin escalator installation, 1983. Dimensions via ct, cues via events."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shopfloor import *
import shopfloor as sf
from workshop import Kit,strip,axis_cyl,textplate,marker
import drive_chain as drive
from drive_chain import length,track,elevation,motion,pitch,begin as start,jam,slip,run,stop
R=random.Random(724)
w=ct.ESC_STEP_W/2
x0,x1=ct.ESC_X0,ct.ESC_X1
W=.749
cleats=106
dy=(2*w-.004)/cleats
deck=.010
samples=sorted({ct.F_START,start-1,*range(start,run+16),*range(run+16,stop,3),stop,*range(stop+1,min(stop+43,ct.F_END),3),ct.F_END})

def steels():
    global satin,shadow,tread,nose,rubber,oil,brass,paint,red,chrome,yellow,side,bristle,tinsel,dust,glass,crack,reflector,edges,poly,signpaper
    satin=aged('Brushed 18-8','b1aca2','656662',.33,.81,9,.00034,'856b48','96928a')
    chrome=aged('Bullnose','d6cfc1','696b6a',.21,.91,24,.000144,'8b6f43')
    shadow=aged('Cavity','201e1c','0b0c0d',.54,.32,12,.00034)
    tread=aged('Cleats','999991','454746',.414,.74,22,.00047,'6f5040','96928a')
    nose=aged('Nose inserts','daab36','83622a',.5,.23,46,.00052,'898477','9b968d')
    brass=aged('Tarnished brass','b79452','645033',.35,.81,11,.00037,'5b7161','89867f')
    side=aged('Lower trim','565953','252825',.38,.79,12,.00035,'805a39','858179')
    bristle=aged('Nylon','403e39','171817',.71,.02,67,.00063)
    oil=aged('Residue','5a4c36','29211d',.4,.24,55,.00037)
    paint=aged('Old teal','24615f','183c3d',.41,.32,16,.00043,'7a5037')
    red=aged('Red bakelite','ae2c17','781e12',.32,.04,46,.00044,'956d50')
    yellow=aged('Caution','d4a43b','957b3a',.61,.03,69,.00027)
    signpaper=aged('Sticker paper','ded6bc','8e7b55',.57,.0,35,.00023)
    tinsel=aged('Trim','999c95','565d60',.3,.61,33,.0007)
    dust=aged('Sweepings','96928a','665f58',.89,0,62,.0006)
    edges=base('Float glass edge','63887c',.204,.52)[0]
    crack=base('Delaminated glint','afbfbc',.157,.67)[0]
    reflector=base('Prism','d6ba68',.15,.5)[0]
    poly=base('Infeed boot','161617',.414,.06)[0]
    glass=glaze()
def glaze():
    m,nt,bs=base('Ten millimetre toughened safety glass','d2e0dd',.076,1)
    tr=node(nt,'BsdfTransparent');tr.inputs[0].default_value=rgb('f4fbf9')
    dirt=node(nt,'BsdfDiffuse');dirt.inputs[0].default_value=rgb('91846c')
    # Vertical drying streaks and old greasy swipes, stronger near the shoe
    c=node(nt,'TexCoord')
    v=node(nt,'VectorMath',operation='MULTIPLY')
    connect(nt,v.inputs[0],c.outputs['Object']);v.inputs[1].default_value=(14,12,1.5)
    bands=noise(nt,3.1,3,v.outputs[0])
    grain=noise(nt,92.,1.9,c.outputs['Object'])
    smears=noise(nt,4.3,4,c.outputs['Object'])
    stain=mathn(nt,'MULTIPLY',ramp(nt,smears,[(.32,.36),(.45,.098),(.62,.008)]),bands)
    x=node(nt,'SeparateXYZ');connect(nt,x.inputs[0],c.outputs['Generated'])
    low=ramp(nt,x.outputs[2],[(.01,.15),(.17,.017),(.94,.013),(1.,.076)])
    dirtmask=mathn(nt,'ADD',low,mathn(nt,'MULTIPLY',grain,stain))
    rough=mathn(nt,'ADD',.062,mathn(nt,'MULTIPLY',dirtmask,.734))
    connect(nt,bs.inputs['Roughness'],rough)
    a=node(nt,'MixShader')
    for i,s in enumerate((dirtmask,tr.outputs[0],dirt.outputs[0])):connect(nt,a.inputs[i],s)
    f=node(nt,'Fresnel');f.inputs[0].default_value=1.49
    b=node(nt,'MixShader')
    for i,s in enumerate((mathn(nt,'MULTIPLY',f.outputs[0],.785),a.outputs[0],bs.outputs[0])):connect(nt,b.inputs[i],s)
    connect(nt,nt.nodes.get('Material Output').inputs[0],b.outputs[0])
    return m
def beltmat(side):
    # UV distance on a belt is in metres. A single moving offset makes wear and service splices follow the steps.
    m,nt,bs=base('Handrail '+str(side),'242122',.41,.12)
    v=node(nt,'TexCoord').outputs['UV']
    d=node(nt,'Value');d.label='Chain travel, m'
    for f in samples:
        d.outputs[0].default_value=-side*motion(f)
        d.outputs[0].keyframe_insert('default_value',frame=f)
    off=node(nt,'CombineXYZ');connect(nt,off.inputs[0],d.outputs[0])
    u=node(nt,'VectorMath',operation='ADD');connect(nt,u.inputs[0],v);connect(nt,u.inputs[1],off.outputs[0])
    v=u.outputs[0]
    s=node(nt,'SeparateXYZ');connect(nt,s.inputs[0],v)
    seam=mathn(nt,'PINGPONG',s.outputs[0],1.776)
    dull=noise(nt,2.27,1.51,v)
    grain=noise(nt,199,2.1,v)
    v2=node(nt,'VectorMath',operation='MULTIPLY')
    connect(nt,v2.inputs[0],v);v2.inputs[1].default_value=(47.,5.,1)
    crazing=ramp(nt,noise(nt,2.08,1.8,v2.outputs[0]),[(.236,1.),(.285,.0)])
    col=mix(nt,'141316','282522',dull)
    worn=mathn(nt,'MULTIPLY',ramp(nt,dull,[(.23,.038),(.76,.136)]),ramp(nt,s.outputs[1],[(.02,.037),(.075,.9),(.12,.89),(.177,.04)]))
    col=mix(nt,col,'96928a',worn)
    joint=ramp(nt,seam,[(.0002,1.),(.0018,.92),(.0037,.01)])
    # Bloom of polished rubber at the infeed and a split that travels along the belt
    dist=mathn(nt,'ABSOLUTE',mathn(nt,'SUBTRACT',s.outputs[0],1.32 if side==1 else 1.1))
    patch=ramp(nt,dist,[(.13,.92),(.35,.71),(.61,.0)])
    path=mathn(nt,'ADD',.078,mathn(nt,'MULTIPLY',noise(nt,27.,2.1,v),.021))
    gap=mathn(nt,'ABSOLUTE',mathn(nt,'SUBTRACT',s.outputs[1],path))
    longcrack=mathn(nt,'MULTIPLY',ramp(nt,gap,[(.00038,1.),(.0016,.0)]),ramp(nt,dist,[(.27,1.),(.381,.0)]))
    cracks=mathn(nt,'MAXIMUM',longcrack,mathn(nt,'MAXIMUM',crazing,joint))
    col=mix(nt,col,'141315',patch)
    connect(nt,bs.inputs['Base Color'],mix(nt,col,'090809',cracks))
    rough=mathn(nt,'ADD',.163,mathn(nt,'MULTIPLY',dull,.18))
    connect(nt,bs.inputs['Roughness'],mix(nt,rough,(.111,.111,.111,1),patch))
    relief(nt,bs,mathn(nt,'SUBTRACT',grain,mathn(nt,'MULTIPLY',cracks,2.1)),.00093)
    return m

def treadmesh():
    # Front edge follows the circular relief of the riser. A following step can
    # nest its back into the cleats as the step rollers enter the horizontal guide.
    k=Kit()
    riser=aged('Cast riser','aaa89e','837f78',.392,.37,18,.00031,'70604c')
    xz=[(.197,-.011),(-.183,-.011),(-.19,-.016)]
    for i in range(1,9):
        h=.0235*i
        xz.append((.2-sqrt(pitch**2-h*h)+.01,-h))
    xz.extend([(-.121,-.223),(.035,-.224),(.181,-.092)])
    k.rows([[(x,y,z) for x,z in xz] for y in (-w+.001,w-.001)],shadow,True,True)
    ribs=[(.196,.0),(-.168,.0),(-.193,0),(-.197,-.001),(-.198,-.004)]
    for i in range(1,10):
        h=i*.024
        ribs.append((.2-sqrt(pitch**2-h*h)+.0016,-h))
    for i in range(cleats):
        y=(i+.5)*dy-w+.002
        arr=[]
        for j,(x,z) in enumerate(ribs):
            if j<4:l,r=0,-1
            else:l,r=1,0
            arr.append([(x+l*d,y+c,z+r*d) for c,d in ((-.003,-.00001+.012),(-.00275,.00072),(-.00218,0),(.00218,0),(.00275,.00072),(.003,.012))])
        colour=nose if i in (1,2,3,4,101,102,103,104) else tread
        k.rows([a[::-1] for a in arr],[colour,nose,nose,nose]+[riser]*(len(arr)-5))
    for y in (-.477,.477):
        k.brick((0,y,-.007),(.39,.037,.005),nose)
    k.brick((-.169,0.,-.008),(.043,.99,.005),nose)
    # Narrow transverse tie bars in each die casting, and screw heads under the wear strips.
    for y in [-.435,.435]:
        for x in [.144,-.14]:k.brick((x,y,-.001),(.012,.013,.002),chrome)
    return k.data('Pressure die casting')

def stepchain(p,y,sign,me):
    items={}
    min_i=-41 if sign==1 else -2
    max_i=33 if sign==1 else 71
    for i in range(min_i,max_i):
        o=obj(('Up ' if sign==1 else 'Down ')+str(i),me,p)
        items[i]=o
        base=pitch*i+.193
        def pos(fr):
            s=base+sign*motion(fr)
            x,z,a=track(s)
            d=max(-s,s-length,0.)
            # A lowering cam hides the empty link after its far edge has cleared the comb.
            drop=min(.42,max(d-.286,0.)*1.5)
            return (x,y,z+deck-drop),d<.47
        last_vis=None
        for j,fr in enumerate(samples):
            pt,vis=pos(fr)
            if j==0 or vis!=last_vis:
                if j:key(o,'scale',fr-1,(1.,)*3 if last_vis else (.00001,)*3)
                key(o,'scale',fr,(1.,)*3 if vis else (.00001,)*3)
            if vis or j==0 or last_vis or (j+1<len(samples) and pos(samples[j+1])[1]):
                key(o,'location',fr,pt)
            last_vis=vis
    return items

def comb(y,sideid,sign,p):
    # Local X points OUT of a landing and onto the treads.
    x,z=(x0,ct.Z0) if sign==1 else (x1,ct.Z1)
    q=empty('Landing',p,(x,y,z),(0,0,0 if sign==1 else pi))
    box('Recess floor',(-.565,0,.005), (1.07,1.469,.011),side,q,.003)
    for i in range(3):
        x=-.928+i*.34
        box('Access tile',(x,0,.011),(.336,1.447,.011),satin,q,.0028)
        for sy in (-1,1):
            box('Outer nosing',(x,sy*.724,.014),(.334,.012,.012),chrome,q,.002)
            for a in (-1,1):
                marker('Quarter turn',(x+a*.139,sy*.695,.018),.0075,tinsel,shadow,q,phase=R.uniform(-2,2))
    k=Kit()
    for i in range(107):
        y0=dy*(i-53)
        for j in (0,1,2):
            x=-.928+j*.34
            leng=.325
            if j==1 and abs(y0)<.249:continue
            k.brick((x,y0,.018),(leng,.0039,.0044),satin)
    for sy in (-1,1):
        for i in range(22):
            k.brick((-.739,sy*(.51+i*.0097),.017),(.68,.003,.003),side)
    k.emit('Floor strakes',q,b=.00063,segments=1)
    box('Plate border',(-.59,0,.018),(.316,.502,.007),brass,q,.0055)
    box('Plate oxide',(-.59,0,.0217),(.29,.48,.002),oil,q,.0009)
    box('Plate',(-.59,0,.0226),(.281,.47,.0016),satin,q,.00066)
    textplate('Maker','DORWICK',(-.559,0,.02381),.064,side,q,(0,0,-pi/2),1.11,.00074,1.29)
    textplate('Foundry','STEP CO.   /   1983',(-.617,0,.02377),.025,side,q,(0,0,-pi/2),1,.0007,1.21)
    for yy in (-1,1):
        for xx in (-1,1):
            marker('Plate rivet',(-.59+xx*.114,yy*.21,.024),.006,brass,shadow,q,phase=R.random())
    below=box('Demarcation lamp',(.208,0,-.127),(.29,.936,.018),verde,q,.007)
    mark(below,'ESC_RUN','tube',.32)
    below['ct_rgb']=(.1,1.,.30);below['ct_fate']='ok';below['ct_esc']='comb'
    box('Threshold sensor',(-.084,0,.016),(.138,1.011,.014),side,q,.002)
    k=Kit()
    for i in range(5):
        a=-.4+.2*i
        k.brick((-.036,a,.022),(.074,.198,.011),nose)
        for j in (-.063,.063):
            marker('Comb bolt',(-.05,a+j,.028),.00645,chrome,shadow,q,phase=R.random()*pi)
    for i in range(1,cleats):
        y0=-w+.002+i*dy
        l=R.uniform(.007,.022) if i in ((19,22,23,75,92) if sideid==1 and sign==1 else (62,89)) else .054
        k.rows([[(-.029,y0+a,.027),(-.005,y0+a,.026),(l,y0+a,.0106),(l,y0+a,.0046),(-.025,y0+a,.0126)] for a in (-.00161,.00161)],nose if i%31 else satin,True,True)
    k.emit('Comb fingers',q,b=.00037,segments=1)
    for a in (-1,1):
        box('Skirt foot',(-.135,.597*a,.062),(.44,.171,.103),side,q,.026,s=4)
        box('Skirt base',(-.139,.601*a,.035),(.466,.183,.042),shadow,q,.011)


def trim(p,y,hand,sign,rail,broken):
    railY=y+.609*hand
    skirt=y+.521*hand
    lower=x0-.268
    upper=x1+.264
    seamA=x0+drive.flat
    seamB=x1-drive.flat
    xs=sorted({lower,x0,seamA,*(seamA+drive.xarc*i/9 for i in range(1,10)),*(seamB-drive.xarc*i/9 for i in range(1,10)),seamB,x1,upper})
    height=.947
    radius=.337
    def centre(x,h):return (x,railY,elevation(x)+h)
    # Rolled top and bottom casing. Butt joins move forward by a couple mm per panel.
    panels=[lower+.015,seamA+drive.xarc]+[seamA+drive.xarc+(seamB-seamA-2*drive.xarc)*i/7 for i in range(1,7)]+[seamB-drive.xarc,upper-.015]
    for i,(xa,xb) in enumerate(zip(panels[:-1],panels[1:])):
        a=xa+.0019;b=xb-.0019
        coords=[a]+[x for x in xs if a<x<b]+[b]
        lo,hi=.203,height-.031
        vs=[];fs=[]
        for j,x in enumerate(coords):
            z=elevation(x)
            vs.extend([(x,railY,z+lo),(x,railY,z+hi)])
            if j:fs.append((2*j-2,2*j,2*j+1,2*j-1))
        pane=mesh('Laminated glass',vs,fs,glass,p)
        pane.visible_shadow=False
        for x in (a,b):
            z=elevation(x)
            box('Green edge',(x,railY,z+(hi+lo)/2),(.00205,.0103,hi-lo),edges,p,.0007)
        if broken and i==4:
            # Internal fracture, retaining film still attached. No missing triangle.
            x=(a+b)/2-.137
            h=elevation(x)+.617
            for j in range(19):
                t=tau*j/19+R.gauss(0,.09);u=x;v=h
                pts=[]
                for k in range(R.randint(4,17)):
                    if u<a or u>b or v<elevation(u)+.223 or v>elevation(u)+.91:break
                    pts.append((u,railY-.006,v,max(.12,1-k/17)))
                    t+=R.gauss(0,.21);l=R.uniform(.009,.036)
                    u+=l*cos(t);v+=l*sin(t)
                if len(pts)>1:line('Star fracture',pts,R.uniform(.00039,.00124),crack,p,res=0)
            for k in range(4):
                rr=.025+k*.016
                line('Fret',[(x+rr*R.uniform(.8,1.23)*cos(tau*i/16),railY-.005,h+rr*R.uniform(.78,1.16)*sin(tau*i/16)) for i in range(16)],.00071,crack,p,True,0)
        # Bolted skirt, return channel and the brushed steel lines leading to the nose
        ymid=y+hand*.615
        for name,cen,width,top,bottom,m in [('Skirt',skirt,.036,.197,-.272,side),('Skirt cover',ymid,.211,.21,.183,satin),('Welt',railY,.065,.244,.211,chrome),('Gasket channel',railY,.03,.25,.242,poly),('Infeed',ymid+.078*hand,.067,.19,-.15,side),('Outside apron',y+.734*hand,.026,.167,-.915,paint)]:
            k=Kit()
            k.rows([[(x,cen+cc*width,elevation(x)+hh) for cc,hh in [(-.5,bottom),(.5,bottom),(.5,top),(-.5,top)]] for x in coords],m,True,True)
            k.emit(name,p,b=.0021,segments=1)
        # Spring-loaded skirt strip and paired stiff brushes above the step edges
        for hh in (.128,.154):
            strip('Brush carrier',[(x,y+.503*hand,elevation(x)+hh) for x in coords],.02,.016,poly,p)
            strip('Skirt brush',[(x,y+.475*hand,elevation(x)+hh-.007) for x in coords],.055,.013,bristle,p)
        for x in (a+.08,b-.08):
            for dz in (.008,.167):
                cylinder('Skirt screw',(x,skirt-hand*.018,elevation(x)+dz),.0066,.0039,chrome,p,12,.0006,(pi/2,0,0))
    k=Kit()
    for j in range(1310):
        x=lower+R.uniform(.03,upper-lower-.03)
        z=elevation(x)+R.choice((.12,.145))
        a=(x,y+.483*hand,z)
        b=(x+R.uniform(-.006,.006),y+R.uniform(.434,.453)*hand,z-R.uniform(-.002,.015))
        k.add([a,(x+.0019,a[1],z+.002),b,(b[0]+.001,b[1],b[2]+.0015)],bristle)
    k.emit('Broken bristles',p)
    # Warm opal skirt channels over the brush, the supply to one return has gone open.
    trackxs=[x for x in xs if lower+.1<x<upper-.1]
    course=[(x,y+.498*hand,elevation(x)+.181) for x in trackxs]
    strip('Tube channel',[(x,u+.005*hand,v) for x,u,v in course],.012,.034,poly,p)
    shoe=strip('Under-rail strip',course,.009,.024,stepglass,p)
    mark(shoe,'ESC','tube',.28)
    shoe['ct_rgb']=(1,.754,.47);shoe['ct_fate']='dead' if hand==1 and sign<0 else 'ok'
    shoe['ct_esc']='skirt'
    for x in panels[1:-1]:box('Sleeve',(x,y+.495*hand,elevation(x)+.181),(.027,.017,.036),satin,p,.003)
    # Semicircular glass newels at the two landings
    for xx,sg in ((lower,-1),(upper,1)):
        z=elevation(xx)
        pts=[(xx+sg*(radius-.029)*sin(j*pi/40),railY,z+height-radius+(radius-.029)*cos(j*pi/40)) for j in range(41)]
        o=mesh('Newel glazing',[(xx,railY,z+height-radius)]+pts,[(0,j+1,j+2) for j in range(40)],glass,p)
        o.visible_shadow=False
        strip('Curved guide',pts,.043,.018,chrome,p)
        strip('Rounded shoe',[(u,vy,z+height-radius+(hh-(z+height-radius))*.941) for u,vy,hh in pts],.022,.012,satin,p)
        for edge in (-1,1):
            for offset in (.096,.268):
                a=xx-sg*offset
                box('Guide clip',(a,railY+edge*.015,z+.281),(.06,.011,.073),chrome,p,.004)
                cylinder('Clip rivet',(a,railY+edge*.021,z+.294),.009,.0032,oil,p,16,.0003,(pi/2,0,0))
        box('Rail terminal',(xx+.117*(-sg),railY,z+.181),(.369,.17,.332),satin,p,.074,s=5)
        box('Return slot',(xx+.073*sg,railY,z+height-2*radius-.016),(.058,.131,.108),poly,p,.023,s=3)
        box('Terminal base',(xx-.13*sg,railY,z+.144),(.397,.193,.249),side,p,.046,s=4)
        # Stop, polished guard, yellow legend and direction lights
        yy=railY-hand*.092
        loc=(xx-.03*sg,yy,z+.206)
        for r,h,d,m in ((.057,.006,.0,poly),(.05,.012,.009,brass),(.04,.009,.018,yellow),(.032,.027,.029,red)):
            cylinder('Emergency stop',(loc[0],yy-d*hand,loc[2]),r,h,m,p,28,.003,(pi/2,0,0))
        a=0 if hand==1 else pi
        textplate('Stop','STOP',(loc[0],yy-.043*hand,z+.206),.014,signpaper,p,(pi/2,0,a),1,.0004)
        x=xx-.168*sg
        box('Maintenance cover',(x,yy,z+.145),(.117,.011,.109),oil,p,.008)
        cylinder('Key switch',(x,yy-.014*hand,z+.162),.018,.014,chrome,p,20,.002,(pi/2,0,0))
        box('Tumbler',(x,yy-.023*hand,z+.163),(.004,.0019,.023),shadow,p,.0007)
        textplate('Legend','RUN',(x,yy-.009*hand,z+.118),.0125,signpaper,p,(pi/2,0,a))
        # Stacked enamel safety badges, placed facing into the approach
        x=xx-.026*sg
        z1=z+.612
        box('Notice',(x,railY-.005*hand,z1),(.147,.0033,.273),signpaper,p,.0013)
        box('Notice bar',(x,railY-.007*hand,z1+.096),(.145,.002,.055),yellow,p,.0007)
        textplate('Warning','CAUTION',(x,railY-.009*hand,z1+.097),.026,shadow,p,(pi/2,0,a),.97,.00038)
        for j,legend in enumerate(('HOLD RAIL','WATCH STEP')):
            u=z1+.021-.094*j
            cylinder('Seal',(x,railY-.008*hand,u+.014),.025,.002,paint if not j else red,p,32,.00047,(pi/2,0,0))
            textplate('Safety',legend,(x,railY-.009*hand,u-.025),.0138,shadow,p,(pi/2,0,a),1,.00038)
            line('Tick',[(x-.014,railY-.011*hand,u+.015),(x-.004,railY-.011*hand,u+.004),(x+.012,railY-.011*hand,u+.025)],.0025,signpaper,p)
        for i in range(3):
            cylinder('Cap stud',(x,railY-.005*hand,z1+.126-.126*i),.002,.007,brass,p,10,.0003,(pi/2,0,0))
    strip('Crown guide',[centre(x,height-.034) for x in xs],.045,.025,chrome,p)
    strip('Finger guard',[centre(x,height-.053) for x in xs],.035,.016,shadow,p)
    # Handrail returned into a soft boot around each newel. UVs follow arc length.
    pts=[]
    for j in range(40):
        t=pi*(1-j/40)
        pts.append((lower-radius*sin(t),ct.Z0+height-radius+radius*cos(t)))
    pts.extend((x,elevation(x)+height) for x in xs)
    for j in range(1,41):
        t=pi*j/40
        pts.append((upper+radius*sin(t),ct.Z1+height-radius+radius*cos(t)))
    shape=[(-.022,-.014),(-.024,-.023),(-.033,-.024),(-.041,-.018),(-.043,-.009),(-.041,.009),(-.034,.018),(-.022,.023),(0,.025),(.022,.023),(.034,.018),(.041,.009),(.043,-.009),(.041,-.018),(.033,-.024),(.024,-.023),(.022,-.014)]
    rows=[];uv=[];distance=.537*hand+.179*sign
    for i,(x,z) in enumerate(pts):
        prev=Vector(pts[max(0,i-1)]);nxt=Vector(pts[min(len(pts)-1,i+1)])
        L=(nxt-prev).normalized()
        if i:distance+=(Vector((x,z))-prev).length
        rows.append([(x-L[1]*h,railY+v,z+L[0]*h) for v,h in shape])
        uv.extend([(distance,.19*j/(len(shape)-1)) for j in range(len(shape))])
    k=Kit();k.rows(rows,rail,False,False)
    o=k.emit('Haul rail',p,smooth=True)
    uvs=o.data.uv_layers.new(name='Belt')
    for loop in o.data.loops:uvs.data[loop.index].uv=uv[loop.vertex_index]
    # A few scuffs on the stainless stringers and a missing screw in the far slot
    for j in range(37):
        x=R.uniform(x0,x1);z=elevation(x)+R.uniform(-.019,.082)
        line('Shoe scuff',[(x,skirt-.0184*hand,z),(x+.029,skirt-.0184*hand,z+.007),(x+.051,skirt-.0184*hand,z+.01)],R.uniform(.00053,.00147),oil,p,res=0)


def foliage(p,steps):
    # Desiccated foliage, curled long edges and a pale raised vein. Shared by species.
    colours=[('977549','584028'),('7f5c32','4a371e'),('b0925c','79522f'),('735036','412e21'),('844624','59442c'),('9b7942','51391d')]
    mats=[aged('Leaf '+str(i),a,b,.81,.0,77,.00071,'39301c') for i,(a,b) in enumerate(colours)]
    stem=base('Leaf vein','b29562',.77)[0]
    species=[]
    for i in range(20):
        k=Kit();m=R.choice(mats)
        l=R.uniform(.052,.125)
        width=R.uniform(.14,.34)*l
        bow=R.uniform(-.017,.021);slope=R.uniform(-.01,.02)
        rows=[];vein=[]
        for j in range(13):
            t=j/12
            x=(t-.5)*l
            y=bow*sin(t*pi)
            soft=(max(.006,sin(pi*t))**R.uniform(.47,1.1))
            a=width*soft*(.81 if j%2 else 1)
            z=.0014+.009*(2*t-1)**2+.003*sin(7*t)+t*max(0,slope)
            rows.append([(x+v*.003,y+v*a*R.uniform(.85,1.19),z+abs(v)**1.3*.006+v*soft*.0026*cos(2*i+j)) for v in (-1,-.43,0,.43,1)])
            vein.append([(x,y-.00056,z+.00031),(x,y+.00056,z+.00039)])
        k.rows(rows,m)
        k.rows(vein,stem)
        k.add([(-.5*l,0,.011),(-.5*l,.0017,.011),(-.7*l,.004,.007),(-.7*l,.003,.007)],stem)
        zmin=min(v[2] for v in k.v)
        k.v=[(x,y,z-zmin) for x,y,z in k.v]
        species.append(k.data('Chinar leaf',smooth=True))
    def leaf(parent,x,y,z,size,mobile=False):
        a=R.uniform(-pi,pi)
        o=obj('Curled leaf',R.choice(species),parent,(x,y,z),(0,0,a))
        o.scale=(size*R.uniform(.74,1.13),size,size*R.uniform(.56,1.13))
        if mobile:
            delta=R.uniform(.008,.041)
            for fr,v,h in ((start,0,0),(start+3,-.06,.21),(jam-1,-.26,.0),(jam+2,.57,.58),(jam+5,.66,.0),(slip,.66,0),(run,.84,.07),(run+3,.55,.29),(run+9,.39,.0)):
                key(o,'location',fr,(x+v*delta,y-v*delta*.18,z+h*delta))
                key(o,'rotation_euler',fr,a+.88*v,2)
                key(o,'rotation_euler',fr,-1.1*h,1)
        return o
    for group in (ct.ESC_Y_UP,ct.ESC_Y_DOWN):
        for j in range(134 if group<0 else 76):
            a=R.choice([-.39,.412,-.403,.093,.239,-.156])
            y=max(-.47,min(.47,R.gauss(a,.081)))
            x=-.022-R.expovariate(6.)
            if x<-.71:x=-.68
            z=.027+R.uniform(.001,.015)*max(0,1+3*x)
            leaf(p,x0+x,group+y,z,R.uniform(.51,1.16),j%7==0 and group<0)
        grit=[]
        for i in range(1860):
            r=R.uniform(.00052,.0033);x=x0-R.random()**2*1.03
            y=group+R.uniform(-.49,.49)
            z=.0214 if x<x0-.09 else .0283
            grit.append((x,y,z,r,r*R.uniform(.55,1.93),r*.65))
        specks('Pulverised leaves',grit,dust,p)
    for i in range(24):
        for j in range(R.randrange(4,9) if i<8 and i else 17 if not i else R.randrange(1,5)):
            x=R.uniform(-.124,.135)
            y=R.uniform(-.409,.409)
            if i==6 and abs(y-.23)<.16:continue
            leaf(steps[i],x,y,.00061,R.uniform(.54,1.17),i<=8 and j<3)
        grit=[]
        for j in range(95):
            y=R.choice([-1,1])*min(.48,.45*R.random()**.48)
            r=R.uniform(.0006,.00241)
            grit.append((R.uniform(-.189,.19),y,.0002,r,r*1.34,r*.81))
        specks('Sand in flutes',grit,dust,steps[i])
    # Reuse the exact cup that TABLE supplied, including the printed seam and crushed side.
    path=ct.out('TABLE','cup.blend')
    with bpy.data.libraries.load(path,link=False) as (src,dst):dst.objects=['CUP_crushed2']
    cup=dst.objects[0];cup.name=sf.pre+'Eastlight crushed'
    sf.col.objects.link(cup);cup.parent=steps[6]
    # Lay the fold down on the cleats with its printed side up and the broad rim toward the lens.
    cup.data.transform(Matrix.Rotation(.58,4,'X'))
    basez=.00038-min(v.co.z for v in cup.data.vertices)
    for f,x,y,angle,h,lean in ((start,.053,.213,.16,0,0),(start+6,.045,.211,.12,.001,-.008),(jam-1,.031,.211,.092,0,0),(jam+2,.084,.204,.31,.017,.127),(jam+5,.097,.201,.38,.002,-.017),(jam+7,.096,.201,.384,0,0),(slip,.096,.201,.384,0,0),(run,.105,.211,.482,0,0),(run+3,.068,.214,.375,.004,-.05),(run+7,.049,.221,.33,0,0)):
        key(cup,'location',f,(x-.034,y,basez+h));key(cup,'rotation_euler',f,(0,lean,angle+2.41))

def build():
    begin('ESC','ESC')
    global stepglass,verde
    stepglass=lamp('Opal channel','ffe4ac',1.03)
    verde=lamp('Green fluorescent','59ff95',3.)
    steels();me=treadmesh()
    for sign,y in ((1,ct.ESC_Y_UP),(-1,ct.ESC_Y_DOWN)):
        p=empty('West drive' if sign>0 else 'East return')
        steps=stepchain(p,y,sign,me)
        rail=beltmat(sign)
        for hand in (-1,1):
            trim(p,y,hand,sign,rail,hand==1 and sign==1)
            comb(y,sign,hand,p)
        if sign==1:foliage(p,steps)
        path=[(x0-.32,y,ct.Z0-.2)]+[(track(i*length/63)[0],y,track(i*length/63)[1]-.269) for i in range(64)]+[(x1+.42,y,ct.Z1-.26)]
        strip('Step chase',path,1.333,.22,shadow,p)
    # Central wedge and closure plates over the pit
    path=[(x0-.49,0,-.107)]+[(track(i*length/63)[0],0,track(i*length/63)[1]-.107) for i in range(64)]+[(x1+.42,0,ct.Z1-.107)]
    strip('Centre deck',path,.286,.322,side)
    for a in (-1,1):
        sideX=x0 if a<0 else x1
        sideZ=ct.Z0 if a<0 else ct.Z1
        box('Sill',(sideX+.55*a,0,sideZ+.005),(1.099,.212,.012),satin,None,.003)
        for s in (-1,1):
            box('End cap',(sideX+.144*a,s*.815,sideZ-.21),(.04,1.49,.406),paint,None,.012)
    save('esc')
if __name__=='__main__':build()
