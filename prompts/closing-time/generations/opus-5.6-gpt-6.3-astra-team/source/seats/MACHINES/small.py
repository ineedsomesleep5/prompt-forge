"""Overhead mechanisms and loose foil. Scene motion is baked, including the tinsel and web."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shopfloor import *
import shopfloor as sf
from workshop import *
from math import exp,ceil
R=random.Random(142321)
def stock():
    global bronze,steel,pewter,oxide,bisque,wood,umber,dark,screw,coal,glass,red,dusty,fuzz,ash,foil,rust,rotor_tip,teal
    bronze=aged('Brown brass','a38050','785534',.311,.78,31,.00044,'4f6850','96928a')
    steel=aged('Bright edges','c7b886','996f45',.229,.849,18,.00017,'87582e','96928a')
    pewter=aged('Aluminum','a49d92','76746d',.366,.636,33,.00027,'624b33','96928a')
    oxide=aged('Servo housing','c2b6a2','888276',.39,.259,23,.00022,'896541','96928a')
    bisque=aged('Enamel','dacfb5','a79e8d',.423,.183,27,.00048,'80552e','96928a')
    wood=aged('Walnut','a47651','654225',.506,.073,21,.0004,'998063','96928a')
    umber=aged('Mahogany','794431','462d20',.46,.083,28,.00049,'9e7657','96928a')
    dark=aged('Gunmetal','39362f','201f1e',.299,.57,31,.00026,'604435')
    screw=base('BNC','a29f93',.211,.816)[0]
    coal=base('Bakelite','191718',.383,.109)[0]
    glass=base('Lens','183344',.082,.718)[0]
    red=lamp('Watch','fc2919',8.33)
    dusty=aged('Felt','a69e90','82786d',.897,.0,24,.00065)
    fuzz=base('Web','d2cec1',.81,.0)[0]
    foil=aged('Sunburnt foil','e5cb93','b7a88c',.409,.38,39,.00037)
    rust=aged('Oxide','926445','68401d',.774,.18,57,.00059)
    teal=aged('Mount','347575','24494b',.428,.25,28,.00057,'7f4633','96928a')
def pan(f):
    e=ev['SECURITY']
    duration=(e['end']-e['frame'])/ct.FPS
    t=max(0,(f-e['frame'])/ct.FPS)
    u=max(0,min((t-.07)/(duration-.186),1))
    mid=(.5-.5*cos(pi*u))
    vib=(sin(53*t)*.96*exp(-7*t)+sin(40*t)*.12*sin(pi*u)+sin(42*max(t-duration+.116,0))*.66*exp(-14*max(t-duration+.116,0)))
    return radians(170.1-13.6*mid+vib)
def surveillance():
    e=ev['SECURITY']
    p=empty('Surveillance camera',None,e['pos'])
    # Overhead pan motor and suspended tilt clevis under the stub from SHELL.
    cylinder('Mount',(0,0,.076),.051,.033,oxide,p,28,.0048)
    cylinder('Gear cover',(0,0,.038),.067,.076,bisque,p,32,.007)
    cylinder('Seam',(0,0,.002),.061,.012,coal,p,32,.002)
    yaw=empty('Pan motor',p);yaw['machine_cue']=e['id']
    cylinder('Rotator',(0,0,-.016),.053,.036,oxide,yaw,24,.005)
    box('Top stay',(0,0,-.034),(.064,.231,.023),pewter,yaw,.006)
    for side in (-1,1):
        box('Clevis',(0,.113*side,-.102),(.048,.016,.161),pewter,yaw,.006)
        cylinder('Tilt lock',(0,.108*side,-.164),.021,.052,coal,yaw,16,.003,(pi/2,0,0))
        cylinder('Tilt stud',(0,.137*side,-.164),.016,.012,screw,yaw,6,.001,(pi/2,0,0))
    q=empty('Box camera',yaw,(0,0,-.164),(0,.206,.0))
    box('Die casting',(-.038,0,0),(.334,.18,.158),oxide,q,.017,s=4)
    box('Black seal',(.125,0,0),(.013,.181,.161),dark,q,.005)
    box('Front cap',(.146,0,0),(.039,.185,.164),bisque,q,.012,s=3)
    box('Back plate',(-.209,0,0),(.013,.161,.14),dark,q,.005)
    box('Rain shield',(.026,0,.084),(.455,.203,.017),bisque,q,.008)
    for s in (-1,1):
        box('Return',(.026,s*.098,.059),(.451,.011,.052),bisque,q,.005)
        box('ID strip',(-.036,s*.09,-.048),(.295,.004,.029),dark,q,.0017)
        for j in range(5):
            box('Flute',(-.049,.091*s,-.018+j*.01),(.245,.005,.005),pewter,q,.0016)
        for x in (-.173,.098):marker('Service screw',(x,s*.092,-.026),.008,coal,pewter,q,(-s*pi/2,0,0),s*.93)
    lathe('Focus tube',[(.047,0),(.054,.006),(.054,.033),(.058,.041),(.058,.063),(.071,.095),(.071,.123),(.064,.13)],coal,q,(.159,0,0),40,(0,pi/2,0))
    for x,r in [(.176,.055),(.188,.056),(.198,.056),(.220,.059),(.272,.072),(.28,.071)]:
        cylinder('Focus grip',(x,0,0),r,.006,dark,q,32,.0017,(0,pi/2,0))
    ring('Lip',.064,0,.004,screw,q,42,8,(.29,0,0),(0,pi/2,0))
    ball('Front element',(.289,0,0),(.014,.053,.053),glass,q,24)
    ball('Iris',(.301,0,0),(.003,.023,.023),coal,q,20)
    for y in (-.046,.048):
        cylinder('Video out',(-.230,y,0),.017,.041,screw,q,10,.0013,(0,pi/2,0))
    line('Coax',[(-.245,.048,0),(-.287,.048,-.015),(-.323,.048,-.075),(-.321,.021,-.136),(-.279,-.013,-.168),(-.218,-.065,-.151),(-.163,-.11,-.097),(-.164,-.131,.142),(-.148,-.106,.264),(-.117,-.09,.312),(-.066,-.043,.334)],.006,coal,q)
    line('Low voltage',[(-.245,-.046,0),(-.307,-.046,.012),(-.313,-.063,.083),(-.22,-.092,.222),(-.15,-.043,.26),(-.048,-.032,.279)],.004,coal,q)
    led=mark(ball('Pilot',(.169,.069,-.059),.0107,red,q,12),e['id'],'led',.02);led['ct_lamp']=0
    # Wind-row of grey dust above the lens and split enamel on one corner.
    specks('Dust',[(R.uniform(-.201,.245),R.uniform(-.096,.096),.092,R.uniform(.004,.018),R.uniform(.002,.013),R.uniform(.001,.004)) for j in range(251)],dusty,q)
    for f in range(e['frame']-1,e['end']+10):key(yaw,'rotation_euler',f,pan(f),2)
def flutter(n,frame):
    e=ev['VENT_%02d'%n];t=max((frame-e['frame'])/ct.FPS,0);release=max(0,(frame-e['end'])/ct.FPS)
    return (1-exp(-3.63*t))*exp(-2.56*release)
def ribbon(q,n):
    e=ev['VENT_%02d'%n]
    # Bending wave and counter-twist propagate from the hinge. The edge is torn, the foil stays nearly inextensible.
    length=(.421,.492,.376,.554,.433)[n-1]
    def coords(t):
        vs=[];pt=Vector((0,0,-.031))
        for i in range(18):
            u=i/17
            if t is None:
                a=.069+.131*sin(u*5.795+n);ang=.017;twist=.493*u+.31*n
            else:
                a=.447+.265*u+.379*sin(t-u*5.213)+.167*sin(2*t+n-u*6.15)
                ang=.221*sin(t+u)+.036*sin(2*t+u*7.25+n)
                twist=.39*n+.91*sin(u*4.25-t)+.864*sin(2*t-2*u)
            if i:pt+=length/17*Vector((sin(a)*cos(ang),sin(ang),-cos(a)*cos(ang)))
            edge=.023*(1+.106*sin(2.7*i))*Vector((cos(a)*cos(twist),sin(twist),sin(a)*cos(twist)))
            vs.extend((pt-edge,pt+edge,pt+Vector((.002,.001,.008))))
        return vs
    v=coords(None)
    faces=[]
    for i in range(17):
        j=3*i;faces.extend(((j,j+3,j+5,j+2),(j+2,j+5,j+4,j+1)))
    o=mesh('Ribbon %02d'%n,v,faces,foil,q,(.003,.027,-.029),(.0,.0,-.72 if n%2 else .92),smooth=True)
    o['machine_cue']=e['id']
    o.shape_key_add(name='Droop')
    count=12
    keys=[]
    for j in range(count):
        k=o.shape_key_add(name='Flutter %02d'%j);keys.append(k)
        for pt,x in zip(k.data,coords(tau*j/count)):pt.co=x
    o.data.shape_keys.name=sf.pre+'Damper %02d'%n
    last={}
    for f in range(e['frame']-1,e['end']+61):
        t=(f-e['frame'])/ct.FPS
        amp=flutter(n,f)
        phase=(t*(1.013+n*.119)+.074*sin(t*8.5+n)+.063*sin(t*4.31+n)+.731*n)%1*count
        i=int(phase);u=phase-i
        cur={i:(1-u)*amp,(i+1)%count:u*amp}
        for idx in set(last)|set(cur):
            k=keys[idx]
            if idx not in last:key(k,'value',f-1,0.)
            key(k,'value',f,cur.get(idx,0))
        last=cur
    linear(o.data.shape_keys)
def linear(data):
    a=data.animation_data
    for layer in a.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(a.action_slot)
            if bag:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
                    fc.update()
def ducts():
    for n in range(1,6):
        e=ev['VENT_%02d'%n]
        x,y,z=e['pos']
        p=empty('Return air %02d'%n,None,(x,y,ct.SOFFIT))
        # Deep commercial vents 4 and 5 sit beside the gallery lip, clear of its return.
        if n>=4:p.scale.y=.734
        thick=ct.SOFFIT-z
        box('Plenum',(0,0,-.006-thick*.5),(.646,.427,.022+thick),bisque,p,.009)
        q=empty('Slipped grille',p,(0,0,-thick))
        box('Cavity',(0,0,-.016),(.586,.364,.009),coal,q,.003)
        for j in range(16):
            x=(j-7.5)*.036
            box('Slat',(x,0,-.032),(.019,.35,.008),bisque if j!=3 else rust,q,.003,(0,.672 if j!=3 else 1.27,0))
        for y in [-.176,.176]:
            box('Track',(0,y,-.029),(.59,.013,.02),pewter,q,.003)
        for x in (-.254,.254):marker('Loose screw',(x,.198,-.018),.009,screw,coal,q,(pi,0,0),x)
        box('Cloth tape',(0,.027,-.048),(.078,.046,.014),dusty,q,.003)
        ribbon(q,n)
        t=e['frame']
        for f in range(t-1,t+34):
            s=max(0,(f-t)/ct.FPS)
            key(q,'rotation_euler',f,(.002+.026*exp(-4*s)*sin(53*s))*sin(35*s),1)
def spin(f):
    e=ev['FAN']
    t=max(0,min((f-e['frame'])/ct.FPS,(e['end']-e['frame'])/ct.FPS))
    u=max(0,t-.088);c=max(0,(f-e['end'])/ct.FPS)
    # Rotor stalls against a sticky thrust collar, then builds to 32.4 rpm by its fourth second.
    tau0=.97
    phi=tau*.54*(u-tau0*(1-exp(-u/tau0))+1.13*(1-exp(-c/1.13)))
    return phi+.041*sin(t*39)*exp(-4.41*t)+.011*sin(2*phi)
def fanweb(rotor):
    # Narrow strips represent dust heavy enough to drag. Three strands joined by incomplete cross threads.
    def hanging(speed):
        v=[]
        def point(strand,u):
            end=Vector((.687-.008*strand,.05-.021*strand,-.025))
            off=(strand-1)
            return end+Vector((.028*sin(pi*u*1.5)+speed*.209*u*u+.023*off*sin(7*u),
                               +.297*u*u*speed+(.01+speed*.047)*sin(pi*u)*off+.027*u*sin(9*u),
                               -.555*u*(1-speed*.17)-.043*speed*sin(6*u)*u))
        for strand in range(3):
            for i in range(19):
                u=i/18
                width=.0036*(1+.55*sin(i*2.8+strand))
                pt=point(strand,u)
                w=Vector((.68*width,.74*width,0))
                v.extend((pt-w,pt+w))
        for i in range(7):
            u=(i+2)/10
            x=point(0,u);y=point(2,u-.033)
            for j in range(6):
                t=j/5
                pt=x.lerp(y,t)+Vector((0,0,-.021*sin(t*pi)))
                w=Vector((0,0,.00131))
                v.extend((pt-w,pt+w))
        return v
    faces=[]
    for start,n in [(s*38,19) for s in range(3)]+[(114+s*12,6) for s in range(7)]:
        for j in range(n-1):
            i=start+2*j
            faces.append((i,i+1,i+3,i+2))
    web=mesh('Web',hanging(0),faces,fuzz,rotor)
    web.shape_key_add(name='Slack')
    k=web.shape_key_add(name='Drag')
    for p,pt in zip(k.data,hanging(1)):p.co=pt
    web.data.shape_keys.name=sf.pre+'Drag thread'
    e=ev['FAN']
    for f in range(e['frame']-1,ct.F_END+1,2):
        t=max(0,(f-e['frame'])/ct.FPS);coast=max(0,(f-e['end'])/ct.FPS)
        drag=(1-exp(-1.48*t))*(.895+.062*sin(14*t)+.04*sin(24*t))*exp(-coast*.8)
        key(k,'value',f,drag)
    linear(web.data.shape_keys)
def roof(x):
    a,b=ct.FOOD_X;low,high=ct.FOOD_ROOF_Z
    return low+(x-a)/(b-a)*(high-low)
def hanging_bracket(q,x,y,z):
    # Hangers bolt to both flanking purlins. Steel channel stays below the glass.
    lo=ct.FOOD_X[0]+math.floor((x-ct.FOOD_X[0])/2)*2;hi=lo+2
    def at(x_):return (x_-x,0,roof(x_)-z-.241)
    strip('Saddle',[at(lo),at(hi)],.081,.067,teal,q)
    for a in (lo,hi):
        p=Vector(at(a))
        box('Purlin clip',p+Vector((0,0,.105)),(.068,.091,.228),teal,q,.005)
        for s in (-1,1):marker('Hex stud',p+Vector((0,.049*s,.085)),.016,steel,dark,q,(s*pi/2,0,0))
    h=roof(x)-z-.245
    lathe('Ceiling canopy',[(.031,-.124),(.054,-.102),(.087,-.077),(.104,-.036),(.111,-.018),(.106,-.014)],bronze,q,(0,0,h),32)
    cylinder('Downrod',(0,0,(h+.053)*.5),.0211,h-.116,bronze,q,20,.0021)
    ring('Raised bead',.098,h-.047,.006,steel,q,32,6)
    for z0 in (.16,h-.114):cylinder('Collar',(0,0,z0),.032,.053,steel,q,20,.004)
def impeller(q,idx):
    # Cast housing, punched cooling slots, grooved switch cup, pull chain with a hardwood drop.
    lathe('Bell',[(.047,-.05),(.118,-.023),(.146,.011),(.17,.031),(.168,.077),(.163,.098),(.15,.119),(.083,.16),(.031,.17)],bronze,q,n=48)
    for r,z in ((.107,-.023),(.169,.032),(.17,.076),(.161,.106),(.063,.165)):
        ring('Rim',r,z,.005,steel,q,48,6)
    for j in range(32):
        a=j*tau/32;u=R.random()
        box('Vent',(.169*cos(a),.169*sin(a),.056),(.004,.011,.026+.003*u),dark,q,.0015,(0,0,a))
    lathe('Switch cup',[(.031,-.169),(.043,-.157),(.071,-.146),(.08,-.13),(.08,-.084),(.059,-.071),(.051,-.031)],bronze,q,n=36)
    for z in (-.139,-.083):ring('Rolled lip',.077,z,.005,steel,q,36,6)
    cylinder('Finial',(0,0,-.172),.023,.03,steel,q,12,.004)
    start=(.051,0,-.159)
    line('Chain',[start,(.053,-.001,-.343),(.05,.002,-.527)],.0021,bronze,q)
    for i in range(29):ball('Bead',(.052,0,-.164-i*.0127),.0046,steel,q,8)
    lathe('Wooden pull',[(.012,-.036),(.024,-.026),(.021,-.008),(.011,.003),(.011,.031)],wood,q,(.05,0,-.529),16)
    rotor=empty('Rotor %02d'%idx,q,(0,0,-.046))
    cylinder('Hub',(0,0,0),.105,.031,dark,rotor,36,.006)
    outline=[(.216,-.049),(.248,-.057),(.492,-.072),(.629,-.074),(.664,-.067),(.689,-.054),(.707,-.031),(.713,.002),(.705,.032),(.688,.057),(.659,.071),(.62,.078),(.261,.063),(.222,.056),(.199,.039),(.193,.019),(.194,-.016),(.203,-.039)]
    iron=[(.057,-.023),(.123,-.034),(.169,-.018),(.196,-.026),(.239,-.046),(.291,-.033),(.31,-.012),(.308,.021),(.274,.043),(.239,.041),(.19,.018),(.128,.027),(.066,.032)]
    for j in range(5):
        a=tau*j/5
        p=empty('Bracket',rotor,(0,0,0),(0,0,a))
        prism('Blade iron',iron,0,.017,bronze,p,.005)
        vane=empty('Vane',p,(0,0,.013),(.19+.002*sin(j),.011-.003*cos(4*j),.0))
        prism('Paddle',outline,0,.012,wood if idx!=2 else umber,vane,.004)
        line('Trace',[(x,y,-.005) for x,y in outline],.0038,steel if idx==0 else bronze,vane,True)
        if idx==0:
            line('Veneer inlay',[(.305+(x-.305)*.977,y*.881,-.0062) for x,y in outline],.0029,bisque,vane,True)
        for a,b in ((.226,-.021),(.227,.021),(.289,0.)):
            marker('Paddle anchor',(a,b,-.012),.009,steel,dark,p,(pi,0,0),j*.3)
        line('Filth',[(.229,.054,.008),(.407,.063,.009),(.607,.071,.008),(.674,.062,.008)],.0048,dusty,vane)
        gr=[(R.uniform(.233,.673),R.uniform(-.05,.053),.006,R.uniform(.003,.019),R.uniform(.003,.011),R.uniform(.001,.003)) for _ in range(64)]
        specks('Blade felt',gr,dusty,vane)
    if idx==0:
        fanweb(rotor)
        e=ev['FAN']
        rotor['machine_cue']=e['id']
        for f in range(e['frame']-1,ct.F_END+1):
            a=spin(f);m=min(1,max(0,(f-e['frame'])/ct.FPS))*exp(-max(0,(f-e['end'])/ct.FPS))
            key(rotor,'rotation_euler',f,(.014*m*sin(a),.015*m*cos(a),.138-a))
        linear(rotor)
    else:
        rotor.rotation_euler.z=idx*1.23
def fans():
    for idx,(x,y,z) in enumerate((ev['FAN']['pos'],(49,-6.5,8.5),(58,-5.5,8.7))):
        p=empty('Ceiling fan %02d'%idx,None,(x,y,z))
        hanging_bracket(p,x,y,z)
        impeller(p,idx)
if __name__=='__main__':
    begin('SMALL','CONC')
    stock()
    surveillance()
    ducts()
    zone('FOOD')
    fans()
    save('small')
