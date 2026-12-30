"""Built-up dust and oxidation on key edges of the glazed street clock."""
from shopfloor import *
import shopfloor as sf
R=random.Random(74001)

def enamel_light(nt,bs,uv,enamel,glow):
    # Two tungsten lamps, one blackened by heat. Their light pools behind the clock.
    def pool(u,v):
        n=node(nt,'VectorMath',operation='DISTANCE')
        connect(nt,n.inputs[0],uv);n.inputs[1].default_value=(u,v,0)
        return ramp(nt,n.outputs['Value'],[(.0,1.),(.075,.89),(.195,.43),(.4,.096),(.78,.026)])
    mask=mathn(nt,'ADD',pool(.246,.332),mathn(nt,'MULTIPLY',pool(.752,.356),.8))
    mask=mathn(nt,'ADD',mathn(nt,'MULTIPLY',mask,1.8),.135)
    lit=ct.lit_node(nt).outputs['Fac']
    c=mix(nt,'ff6a1d','ffcf7a',ramp(nt,lit,[(0.,.04),(.031,1.)]))
    connect(nt,bs.inputs['Emission Color'],mix(nt,enamel,c,1,'MULTIPLY'))
    connect(nt,bs.inputs['Emission Strength'],mathn(nt,'MULTIPLY',mathn(nt,'MULTIPLY',lit,glow),mathn(nt,'MULTIPLY',2.4,mask)))

def highlights(nt,bs,dirty,existing):
    # A projected strip of high windows, visible only through a narrow range of
    # reflected directions on the dome. The shared lighting rig supplies the colour.
    v=node(nt,'TexCoord').outputs['Reflection']
    s=node(nt,'SeparateXYZ');connect(nt,s.inputs[0],v)
    x,y,z=s.outputs
    y=mathn(nt,'ABSOLUTE',y)
    skew=mathn(nt,'ADD',mathn(nt,'MULTIPLY',y,.17),z)
    side=mathn(nt,'ADD',y,mathn(nt,'MULTIPLY',z,.12))
    width=ramp(nt,side,[(.39,.0),(.48,1.),(.8,1.),(.88,0)])
    band=ramp(nt,skew,[(.182,0.),(.207,.99),(.253,.68),(.282,0.),(.303,.59),(.383,.81),(.404,.0)])
    rails=mathn(nt,'PINGPONG',mathn(nt,'ADD',side,.041),.098)
    tracery=mathn(nt,'MULTIPLY',ramp(nt,rails,[(.003,0.),(.013,1.)]),band)
    mask=mathn(nt,'MULTIPLY',width,mathn(nt,'MULTIPLY',tracery,.094))
    dif=node(nt,'BsdfDiffuse')
    dif.inputs[0].default_value=(.51,.63,.785,1)
    m=node(nt,'MixShader')
    connect(nt,m.inputs[0],mask);connect(nt,m.inputs[1],existing);connect(nt,m.inputs[2],dif.outputs[0])
    return m.outputs[0]

def dustbank(p,mat,name,path,amount):
    v=[];fs=[];gr=[];fib=[];ff=[]
    # Convex accumulated dust, varying depth and fuzzy grain at its boundary
    for j,(x,y,z,dx,dy,wide) in enumerate(path):
        progress=j/(len(path)-1)
        if name=='Drift in bead':
            falloff=max(0.,sin(pi*progress))**1.13
            falloff*=min(1.,max(0.,(abs(progress-.268)-.029)*54))
            falloff*=min(1.,max(0.,(abs(progress-.65)-.008)*70))
            wide*=.61+.19*sin(125*progress)+.13*sin(302*progress)+R.gauss(0,.14)
        else:
            falloff=.78
        t=.51+.21*sin(.083*j+4)+.12*sin(.28*j)+.11*sin(j*.037)+R.gauss(0,.11)
        h=amount*max(0,t)*falloff
        for l,(dz,profile) in enumerate(((0,.1),(.1,.56),(.32,.95),(.65,1.),(.88,.72),(1.,.1))):
            w=(profile+R.uniform(-.06,.1))*h
            if name=='Drift in bead' and dy>0 and y>0:w-=.00089+max(dz*wide,0)*.18
            v.append((x+dx*w,y+dy*w,z+dz*wide))
            i=len(v)-1
            if l and j:fs.append((i-7,i-6,i,i-1))
        if h>.00045:
            for k in range(3):
                w=h*R.uniform(.34,.99);r=R.uniform(.00016,.00074)
                if name=='Drift in bead' and dy>0 and y>0:w-=.00108
                a=x+dx*w+R.gauss(0,.00049);b=y+dy*w;c=z+R.uniform(.12,.85)*wide
                gr.append((a,b,c,r*1.22,r*.9,r))
                if k and R.random()>.45:continue
                i=len(fib)
                fib.extend([(a-.00021,b,c),(a+.00021,b+.00012,c),(a+R.uniform(-.0017,.0017),b+R.uniform(0,.0019),c+.00036)])
                ff.append((i,i+1,i+2))
    mesh(name,v,fs,mat,p,smooth=True)
    mesh('Rim fuzz',fib,ff,mat,p)
    specks('Dust bank',gr,mat,p)

def age_case(hero,corner,felt,teal,black):
    verd=aged('Copper salts','658571','283e34',.81,.15,124,.00069,'876343')
    rus=aged('Rust','885335','462f22',.82,.12,109,.0007,'332a21')
    primer=aged('Primer','95907e','656960',.79,.07,117,.00047)
    drip=aged('Chalk runoff','4e7270','2f5656',.89,.19,60,.00062,'394438')
    c=ct.CLOCK
    # Broken bands of material along the upper arc, the gasket recess and the bottom pocket
    grime=aged('Chalk dust','927f69','615c4f',.94,.0,147,.00091,'605442')
    for p,scale in ((hero,1.),(corner,.83)):
        for a0,a1,r,z,d,fluff,inside in [(.43,2.70,.401,.013,.014,.0059,False),(.58,2.57,.397,.024,.01,.0042,False),(3.52,5.9,.37,.002,.022,.006,True)]:
            pts=[]
            for j in range(460):
                a=a0+j*(a1-a0)/459;x=cos(a);y=sin(a)
                pts.append((r*x,r*y,z,-x if inside else x,-y if inside else y,d))
            dustbank(p,grime,'Drift in bead',pts,fluff*scale)
        for j in range(12):
            a=(j+.5)*tau/12
            x=.386*cos(a);y=.386*sin(a)
            stains=[]
            for k in range(105 if p==hero else 30):
                t=R.uniform(0,tau);r=R.gauss(.0073,.0010)
                size=R.uniform(.00013,.00094)
                stains.append((x+r*cos(t),y+r*sin(t),.04045+R.uniform(-.00037,.00057),size,size*R.uniform(.61,1.81),size*.54))
            specks('Oxidised cup',stains,verd,p)
        # Cast surfaces lose their paint on outside corners and under the roof drip
        def chip(x,y,z,w,h,m):
            pts=[]
            for k in range(19):
                a=tau*k/19;r=R.uniform(.59,1.27)
                pts.append((x+r*w*cos(a),y+r*h*sin(a)))
            i=len(chipv)
            chipv.extend([(a,b,z) for a,b in pts])
            chipf.append(tuple(range(i,i+len(pts))))
            chipi.append(m)
        chipv=[];chipf=[];chipi=[]
        for side in (-1,1):
            for i in range(24):
                center=R.uniform(-.39,.39)
                for j in range(R.randrange(2,12)):
                    y=R.gauss(center,.008)
                    x=R.gauss(side*.397,.0039)
                    a=R.uniform(.00051,.0039)
                    b=a*R.uniform(1.,3.7)
                    chip(x,y,-.00079,a,b,0)
                    if a>.0016:chip(x,y,-.00069,a*.68,b*.64,1)
            for _ in range(88):
                x=side*R.uniform(.405,.413)
                y=R.uniform(-.398,.398)
                chip(x,y,.00505,R.uniform(.00022,.00112),R.uniform(.00047,.0044),R.choice([0,1,2]))
        for i in range(85):
            x=R.uniform(-.416,.416)
            for j in range(R.randrange(1,6)):
                chip(R.gauss(x,.005),R.uniform(.410,.415),.0127,R.uniform(.001,.0056),R.uniform(.00037,.00187),R.choice([1,2]))
        for x0,h in ((-.371,.19),(-.325,.105)):
            for j in range(9):
                x=R.gauss(x0,.00381 if j else .002)
                b=.406-R.uniform(.49,1.24)*h
                width=R.uniform(.00032,.0023)
                i=len(chipv)
                for k in range(32):
                    t=k/31;z=.406+(b-.406)*t
                    a=x+.0013*sin(6*t+4*x)+R.gauss(0,.00034)
                    w=width*(1.14-.81*t)+R.uniform(.0,.00048)
                    chipv.extend(((a-w,z,-.0007+j*.000019),(a+w,z,-.0007+j*.000019)))
                    if k:chipf.append((i+2*k-2,i+2*k,i+2*k+1,i+2*k-1));chipi.append(3 if j>1 else 1)
                chip(x,b,-.00046,width*1.19,width*2,3)
        mesh('Losses in enamel',chipv,chipf,[primer,rus,verd,drip],p,mi=chipi)
    # On the clock, the two nearest panel corners are .84 m apart across X.
    # Cobwebs here are outside the glass, with their apex attached to the cornice.
    for j,(start,end,droop) in enumerate([
        ((-.407,.464,3.877),(-.45,.287,3.672),.034),
        ((-.407,.464,3.877),(-.444,.369,3.537),.017),
        ((-.454,.451,3.862),(-.305,.459,3.655),.024),
        ((-.431,.429,3.83),(-.452,.37,3.543),.037)]):
        v=[]
        for i in range(42):
            t=i/41
            pos=Vector(start).lerp(Vector(end),t)
            pos.z-=droop*sin(pi*t)
            pos.x-=.006*sin(pi*t)
            v.append((*pos,R.uniform(.76,1.14)))
        line('Porch web',v,R.uniform(.000153,.00029),felt)
        specks('Gypsum on web',[(*a[:3],q,q,q*1.67) for a in v if R.random()<.51 for q in [R.uniform(.0002,.00063)]],felt)
    for z,depth,ledge in ((.053,.436,.021),(.058,.448,.021)):
        path=[(-.45+j*.0015,ct.CLOCK_HALF+z,depth-ct.CLOCK_HALF,0,1,ledge) for j in range(600)]
        dustbank(hero,felt,'Cornice lint',path,.0041)
