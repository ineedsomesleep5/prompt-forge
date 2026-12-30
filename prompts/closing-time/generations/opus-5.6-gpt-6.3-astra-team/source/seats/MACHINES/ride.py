"""Coin-operated fibreglass space ride, with a rotating eccentric under its pedestal."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from math import exp
from shopfloor import *
import shopfloor as sf
from workshop import *
R=random.Random(212735)
def matstock():
    global cream,verm,blue,wire,chrome,steel,teal,grey,black,leather,yellow,brass,lenses,felt,chip,primer,clear,poly,gloss,carbon
    cream=aged('Sun bleached gelcoat','ebe4d0','b9af96',.327,.08,19,.00047,'976b47','96928a')
    verm=aged('Poppy red','c5392e','7c201f',.336,.104,14,.00038,'a28461','96928a')
    teal=aged('Sea glass','478e8b','26605d',.352,.19,24,.00033,'867357','96928a')
    blue=aged('Twilight blue','264461','182436',.294,.157,24,.00043,'704934','96928a')
    grey=aged('Patrol base','494751','25282d',.404,.34,29,.00051,'76543a','96928a')
    chrome=aged('Tarnished plate','c1c4c1','717673',.242,.89,21,.00034,'5d4639','918e85')
    steel=aged('Zinc','8d908c','565858',.354,.69,21,.00051,'67472e','96928a')
    brass=aged('Coinbox','bd9046','7b633f',.34,.787,27,.00023,'496c56')
    black=base('Insert','161418',.54,.22)[0]
    leather=aged('Split vinyl','662422','3d1d1c',.341,.08,99,.00053,'9f8264','80796b')
    yellow=aged('Stripe','eabf58','9f6731',.294,.14,19,.00031,'885233')
    wire=aged('Rubber','252525','151415',.62,0.,38,.00053)
    poly=base('Red plastic','b4281b',.166,.037)[0]
    gloss=base('White dial','c2bfa9',.345,.12)[0]
    carbon=base('Old oil','302418',.221,.29)[0]
    felt=aged('Caked dust','a59e94','787770',.958,0.,140,.00081)
    primer=base('Primer','7d7971',.847)[0]
    chip=base('Matting','926954',.809)[0]
    clear=thin('Smoked windscreen','c7dfdb',.097,.135)
    lenses=[lamp('Lozenge '+str(i),c,3.39) for i,c in enumerate(('ffbe52','f63b26','ffcf95','76def9'))]
def chase(o,idx,grp=0):
    mark(o,'ROCKET','bulb',.59)
    o['ct_chase']=(idx%4,4,4)
    if (5*idx+grp)%13 in (1,5,9,11):o['ct_fate']='dead'
    else:o['ct_fate']='ok'
    if grp>1 or idx%3:o['ct_lamp']=0
    return o
def platform(p):
    # Rolled steel plinth, split service hatch and inset diamond plate
    for z,x,y,h,b,m in ((.07,1.55,.763,.126,.052,black),(.159,1.641,.844,.235,.094,blue),(.098,1.65,.853,.034,.015,chrome),(.244,1.638,.837,.065,.031,verm),(.279,1.591,.8,.034,.015,steel),(.289,1.521,.739,.028,.013,grey)):
        box('Plinth',(0,0,z),(x,y,h),m,p,b,s=5)
    k=Kit()
    for i in range(29):
        for j in range(15):
            x=-.695+i*.049;y=-.344+j*.049
            if abs(x)<.379 and abs(y)<.17:continue
            k.brick((x,y,.305),(.032,.006,.006),steel,(0,0,.785 if (i+j)%2 else -.785))
    k.emit('Tread plate',p,b=.0016,segments=1)
    for s in (-1,1):
        box('Door seal',(.052,s*.423,.174),(.519,.009,.101),black,p,.004)
        box('Gearbox access',(.052,s*.429,.174),(.508,.006,.091),grey,p,.002)
        for x in (-.183,.288):
            for z in (.144,.204):
                marker('Access screws',(x,s*.433,z),.008,chrome,black,p,(pi/2,0,0))
        box('Fender',(-.623,s*.424,.171),(.189,.012,.114),black,p,.005)
        for j in range(4):box('Louver',(-.623,s*.434,.136+j*.022),(.158,.019,.012),steel,p,.004)
        box('Foot plate',(.018,s*.298,.355),(.459,.183,.085),teal,p,.029)
        box('Non skid',(.018,s*.298,.401),(.439,.162,.011),wire,p,.004)
        for j in range(12):box('Step grip',(-.172+.035*j,s*.298,.41),(.012,.153,.006),grey,p,.0021)
    box('Gearbox',(0,0,.404),(.612,.337,.199),grey,p,.046)
    for k in range(6):box('Bellows',(0,0,.491+k*.035),(.512-.014*k,.329-.01*k,.042),wire,p,.018)
    cylinder('Pivot',(0,0,.632),.038,.454,steel,p,42,.006,(pi/2,0,0))
    for side in (-1,1):
        cylinder('Pivot cap',(0,side*.221,.632),.045,.027,chrome,p,24,.005,(pi/2,0,0))
        cylinder('Pivot bolt',(0,side*.241,.632),.026,.022,brass,p,6,.004,(pi/2,0,0))
    # Edge wear around the cable access, grey dust under the step and paint chipped where strollers struck.
    scars=[];silt=[]
    for s in (-1,1):
        for j in range(19):
            x=R.uniform(-.691,.672);z=R.choice((.128,.207,.257));y=s*(.422 if z!=.257 else .415)
            for i in range(R.randint(4,10)):
                scars.append((x+R.uniform(-.036,.036),y+s*.001,z+R.uniform(-.006,.006),R.uniform(.003,.017),.0025,R.uniform(.001,.004)))
        for j in range(270):
            x=R.uniform(-.735,.718);y=R.uniform(.235,.36)*s
            if abs(x)<.273:continue
            silt.append((x,y,.306,R.uniform(.003,.016),R.uniform(.003,.019),R.uniform(.001,.004)))
        for i in range(5):
            z=.122+R.uniform(0,.098)
            line('Kick',[(.816,-.187,z),(.82,-.242,z+.004),(.815,-.336,z-.005)],.0019,primer,p)
    specks('Step dust',silt,felt,p);specks('Scuffed edge',scars,primer,p)
    # Dropped quarters, rejected by a bent gate
    for j in range(3):
        x=R.uniform(.208,.592);y=R.uniform(.448,.565)
        cylinder('Quarter',(x,y,.0011),.0122,.0021,chrome,p,28,.00026)
        ring('Reeded edge',.011,.0022,.00021,steel,p,28,5,(x,y,0))
    # Power lead and conduit to recessed floor socket
    line('Flex',[(-.79,.126,.128),(-.859,.132,.065),(-.928,.13,.009),(-1.1,.224,.01),(-1.285,.174,.008),(-1.336,.043,.009),(-1.273,-.143,.009),(-1.13,-.281,.013)],.008,wire,p)
    box('Floor box',(-1.13,-.302,.006),(.179,.14,.012),brass,p,.004)
    box('Plug',(-1.13,-.302,.025),(.054,.042,.037),black,p,.007)
    # Remote coin stand angled toward the concourse
    box('Pay frame',(-.545,.389,.237),(.178,.343,.078),blue,p,.012)
    for i in (-1,1):
        axis_cyl('Brace',(-.545+.063*i,.385,.157),(-.545+.063*i,.483,.231),.019,steel,p,8,.001)
    q=empty('Pay box',p,(-.545,.501,.325),(0,0,.111))
    box('Coin pillar',(0,0,.206),(.136,.133,.54),blue,q,.024)
    box('Pillar shoe',(0,-.045,-.033),(.217,.252,.048),steel,q,.012)
    for s in (-1,1):cylinder('Pillar screw',(s*.086,-.086,-.007),.013,.012,brass,q,6,.002)
    box('Coin cabinet',(0,0,.55),(.211,.169,.343),verm,q,.029)
    box('Recess',(0,.091,.554),(.174,.019,.276),black,q,.007)
    box('Faceplate',(0,.104,.556),(.163,.011,.261),steel,q,.004)
    box('Mint',(0,.115,.601),(.083,.016,.074),chrome,q,.004)
    box('Accept',(0,.125,.603),(.009,.006,.051),black,q,.0014)
    box('Return tray',(0,.115,.483),(.075,.025,.048),black,q,.007)
    textplate('Fare','25c',(0,.113,.663),.038,blue,q,(pi/2,0,pi),1.2,.001)
    for x in (-.068,.068):
        for z in (.445,.668):marker('Lock stud',(x,.111,z),.006,brass,black,q,(-pi/2,0,0),.58)
    box('Canopy',(0.,.003,.729),(.221,.191,.04),chrome,q,.017)
    cylinder('Start surround',(0,0,.757),.048,.026,black,q,28,.006)
    chase(cylinder('Start button',(0,0,.777),.039,.028,lenses[1],q,28,.007),1,4)
    box('Lamp trim',(0,-.08,.582),(.144,.007,.19),cream,q,.003)
    textplate('Service','OUT OF',(0,-.087,.605),.024,verm,q,(pi/2,0,0))
    textplate('Service','ORDER',(0,-.087,.569),.026,verm,q,(pi/2,0,0))

# Station measurements of the asymmetric mould. X, half beam, vertical radius, centre height, cockpit angle.
stations=[(-.84,.132,.139,.32,0),(-.81,.158,.17,.32,0),(-.752,.179,.201,.316,0),(-.665,.209,.23,.327,0),
 (-.582,.241,.274,.332,0),(-.516,.274,.31,.336,0),(-.487,.285,.324,.338,0),(-.482,.287,.325,.338,.289),
 (-.464,.294,.333,.339,.554),(-.441,.3,.341,.341,.763),(-.404,.31,.349,.343,.955),(-.334,.322,.356,.346,1.091),
 (-.19,.338,.368,.35,1.179),(-.025,.344,.379,.359,1.197),(.083,.343,.383,.366,1.101),(.155,.34,.382,.369,.893),
 (.204,.335,.377,.371,.624),(.234,.332,.373,.372,.382),(.246,.33,.371,.372,.169),(.247,.33,.371,.372,0),
 (.307,.322,.36,.373,0),(.388,.307,.341,.377,0),(.469,.287,.321,.382,0),(.548,.261,.294,.384,0),
 (.617,.237,.271,.386,0),(.631,.232,.266,.387,0),(.658,.222,.256,.389,0),(.674,.217,.249,.39,0),
 (.732,.196,.228,.392,0),(.828,.161,.187,.395,0),(.918,.118,.135,.398,0),(.991,.068,.077,.399,0),
 (1.017,.041,.046,.4,0),(1.029,.022,.026,.4,0),(1.034,.001,.001,.401,0)]
def mould(x):
    for u,v in zip(stations,stations[1:]):
        if x<=v[0]:
            q=(x-u[0])/(v[0]-u[0])
            return tuple(a+(b-a)*q for a,b in zip(u[1:],v[1:]))
    return stations[-1][1:]
def skin(x,a,d=0):
    ry,rz,z,cut=mould(x)
    return Vector((x,(ry+d)*sin(a),z+(rz+d)*cos(a)))
def shell(p):
    k=Kit();m=[];rows=[];rim=[]
    for x,ry,rz,z,cut in stations:
        rows.append([skin(x,cut+(tau-2*cut)*j/72) for j in range(73)])
        if -.487<=x<=.247:rim.append((x,cut))
        m.append((blue if x<-.81 else chrome) if x<-.752 else (cream if x<.617 else (chrome if x<.631 else (teal if x<.658 else (yellow if x<.674 else verm)))))
    k.rows(rows,m)
    k.emit('Gelcoat',p,smooth=True)
    rim += [(x,-a) for x,a in reversed(rim[1:-1])]
    line('Coaming',[skin(x,a,.003) for x,a in rim],.024,teal,p,True,3)
    line('Seat welt',[skin(x,a,.021) for x,a in rim],.008,chrome,p,True)
    inside=Kit()
    inside.rows([[skin(x,a,-.009) for x,a in rim],
                 [(x*.963,y*.943,z-.06) for x,y,z in (skin(x,a) for x,a in rim)],
                 [(x*.935,y*.834,.23) for x,y,z in (skin(x,a) for x,a in rim)]],[teal,blue],True)
    inside.emit('Tub return',p,smooth=True)
    # Pinline on either mould half, wide at the rear, vanishing just before the red cowl.
    for sign in (-1,1):
        rings=[]
        ang=lambda q:1.561-.119*sin(q*pi)-.24*q
        for j in range(75):
            q=j/74;x=-.792+1.411*q
            rings.append([skin(x,sign*(ang(q)+a*(1.25-.97*q)),.0014) for a in (-.31,-.27,-.24,.184,.219,.28,.321)])
        k=Kit()
        for col,mat in enumerate((yellow,cream,teal,blue,teal,yellow)):
            k.rows([r[col:col+2] for r in rings],mat)
        k.emit('Tapered stripe',p,smooth=True)
        rail=[skin(-.694+1.218*j/52,sign*(1.951-.169*j/52),.005) for j in range(53)]
        line('Lamp plate',rail,.038,blue,p,False,3)
        for j,a in enumerate((1.823,2.079)):
            line('Moulding',[skin(-.695+1.221*t/52,sign*(a-.167*t/52),.005) for t in range(53)],.008,chrome,p)
        for j in range(14):
            x=-.672+1.175*j/13;a=sign*(1.948-.167*j/13)
            tip=skin(x,a,.038)
            u=skin(x,a,.075)-tip
            axis_cyl('Bulb socket',tip-u*.47,tip+u*.099,.032,brass,p,20,.0037)
            o=ball('Running light',tip+u*.254,(.022,.023,.022),lenses[j%4],p,16)
            chase(o,j,int(sign<0))
        # Raised compass star on the shoulder.
        for x,r,ang0 in ((.417,.095,1.372),(.258,.038,1.4),(.159,.024,1.415)):
            for thick,mat,dep in ((1.08,blue,.003),(.97,yellow,.006),(.65,verm,.009)):
                ry,rz,zc,_=mould(x)
                pts=[skin(x+cos(j*tau/16)*r*thick*ratio,sign*(ang0+sin(j*tau/16)*ratio*r*thick/rz),dep) for j in range(16) for ratio in [1 if not j%4 else (.69 if not j%2 else .276)]]
                xt=skin(x,sign*ang0,dep+.004)
                mesh('Star',pts+[xt],[(16,j,(j+1)%16) for j in range(16)],mat,p)
        for j in range(8):
            x=.573-j*.163
            pt=skin(x,sign*2.248,.002);rot=(sign*-2.248,0,0)
            marker('Seam rivet',pt,.01,steel,black,p,rot,.291*j)
    # Raised dorsal fin and twin tail fins. Outboard pay station needs a smaller lower fin on the near side.
    rudder=[(-.787,.44),(-.839,.741),(-.941,.891),(-.946,.915),(-.865,.909),(-.77,.872),(-.548,.624),(-.496,.593),(-.396,.515)]
    prism('Tail fin',rudder,0,.071,verm,p,.02,(pi/2,0,0))
    for s in (-1,1):
        prism('Fin inset',[(-.778,.539),(-.811,.755),(-.894,.872),(-.803,.825),(-.691,.624)],s*.036,.002,cream,p,0,(pi/2,0,0))
        outline=[(-.451,s*.119),(-.778,s*.341),(-.948,s*.411),(-.998,s*.421),(-.937,s*.29),(-.893,s*.173),(-.871,s*.11)]
        prism('Stabilizer',outline,.335,.065,verm,p,.018)
        lathe('Side jet',[(.035,-.123),(.048,-.11),(.051,-.047),(.041,.048),(.033,.08),(.009,.124)],chrome,p,(-.873,s*.338,.336),28,(0,pi/2,0))
        ball('Reactor',(-.988,s*.338,.336),(.024,.036,.036),poly,p,18)
    lathe('Exhaust casing',[(.157,-.111),(.161,-.094),(.139,-.073),(.127,-.024),(.134,.055),(.153,.102)],steel,p,(-.895,0,.318),48,(0,pi/2,0))
    for j in range(3):ring('Thrust ring',.158-j*.007,0,.012,chrome,p,48,8,(-1+j*.015,0,.318),(0,pi/2,0))
    cylinder('Outlet',(-1.011,0,.318),.133,.026,black,p,48,.004,(0,pi/2,0))
    chase(ball('Furnace',(-1.021,0,.318),(.036,.11,.11),lenses[1],p,24),0,3)
    for a in (.04,.067,.094):ring('Lens',a,0,.004,poly,p,48,6,(-1.061+a*.19,0,.318),(0,pi/2,0))
    # Pop rivets on the aluminium nose band.
    for j in range(18):
        a=j*tau/18
        ball('Nose rivet',skin(.624,a,.001),.006,steel,p,10)
    ball('Chrome tip',(1.02,0,.402),(.046,.049,.049),chrome,p,20)
def cockpit(p):
    # Padded tuck-and-roll backrest, cushion and cracked piping. Dash dips towards the wheel.
    box('Rear seat shell',(-.351,0,.46),(.099,.407,.451),blue,p,.046,(0,-.111,0),5)
    box('Seat',(-.151,0,.287),(.378,.422,.178),leather,p,.063,(0,.061,0),6)
    box('Back pad',(-.331,0,.494),(.107,.387,.381),leather,p,.051,(0,-.14,0),6)
    for j in range(5):
        y=(j-2)*.069
        box('Rolled pad',(-.298,y,.526),(.056,.062,.259),leather,p,.026,(0,-.14,0),4)
        box('Rolled seat',(-.139,y,.357),(.237,.062,.041),leather,p,.017,(0,.061,0),4)
    q=[(-.31,-.169,.443),(-.349,-.168,.632),(-.35,-.15,.673),(-.35,-.079,.684),(-.35,.113,.684),(-.346,.155,.674),(-.341,.175,.637),(-.299,.176,.418)]
    line('Seat piping',q,.0067,cream,p)
    line('Seat split',[(-.292,.137,.654),(-.284,.13,.607),(-.275,.134,.574),(-.27,.126,.529),(-.26,.138,.481)],.0044,black,p)
    for i in range(4):
        z=.589-i*.03
        line('Exposed foam',[(-.269-.14*(z-.492),.135,z),(-.27-.14*(z-.5),.157,z+.01),(-.27-.14*(z-.5),.162,z+.013)],.002,chip,p)
    box('Dash',(.169,0,.471),(.113,.402,.244),blue,p,.049,(0,-.19,0),4)
    for j,y in enumerate((-.095,0,.095)):
        q=empty('Gauge',p,(.107,y,.518),(0,-pi/2-.22,0))
        for r,z,m in ((.046,.0,chrome),(.041,.008,black),(.036,.012,gloss)):
            cylinder('Meter',(0,0,z),r,.012,m,q,24,.0016)
        box('Needle',(.01,0,.018),(.037,.0031,.002),verm,q,.0009,(0,0,j*.93))
        for l in range(7):
            a=(-.809+l*.798)
            box('Mark',(.029*cos(a),.029*sin(a),.018),(.007,.0023,.002),blue,q,0,(0,0,a))
    q=empty('Yoke',p,(.04,0,.484),(0,-1.07,0))
    cylinder('Spindle',(0,0,-.024),.023,.14,steel,q,28,.005)
    for j in range(3):
        a=tau*j/3+.183
        box('Spoke',(.059*cos(a),.059*sin(a),.046),(.105,.026,.021),chrome,q,.009,(0,0,a))
    ring('Wheel',.113,.048,.018,wire,q,48,10)
    cylinder('Horn',(0,0,.063),.039,.047,teal,q,24,.01)
    cylinder('Push',(0,0,.087),.027,.011,poly,q,24,.004)
    # Spun acrylic wind deflector with fine metal stiffener.
    verts=[];k=Kit()
    for i in range(27):
        t=-1.+i/13
        x=.268-.133*t*t;y=.253*t
        ry,rz,h,_=mould(x)
        z=h+rz*sqrt(1-(y/ry)**2)-.003
        v=(1.-t*t)**.7
        verts.append([(x-.048*v*u*u,y+.008*t*u*v,z+.159*u*v+.003*u) for u in (0,.25,.5,.75,1)])
    k.rows(verts,clear)
    k.emit('Wind deflector',p,smooth=True)
    for idx in (0,-1):line('Rub rail',[r[idx] for r in verts],.009,steel,p)
def motion(frame):
    e=ev['ROCKET_MOTOR']
    # A hard start against 1/12 s of slack, and one slow, damped final throw.
    t=max(0.,(min(frame,e['end'])-e['frame'])/ct.FPS)
    c=max(0.,(frame-e['end'])/ct.FPS)
    phase=tau*.68*(t-.073*(1-exp(-21*t))+.23*(1-exp(-c/.23)))
    throw=.166*(1-exp(-7.1*t))*exp(-2.6*c)
    pitch=-throw*(sin(phase)+.089*sin(phase*2+.31))+.026*sin(56*t)*exp(-7*t)
    return Euler((throw*.113*sin(phase*2-.73),pitch,throw*.065*sin(phase+.36)))
def eccentrics(root,q):
    e=ev['ROCKET_MOTOR'];start=e['frame'];stop=e['end']
    q['machine_cue']=e['id']
    for f in (ct.F_START,start-1,*range(start,min(ct.F_END+1,stop+70)),ct.F_END):
        key(q,'rotation_euler',f,motion(f))
def dirt(root,q,pivot):
    # Dust from separate parcels has different delays and momentum. Travel follows the mould until separation.
    e=ev['ROCKET_DUST'];start,stop=e['frame'],e['end']
    loose=aged('Loose ochre dust','857868','55534e',.97,0.,140,.0004)
    for i in range(41):
        side=1 if i%5 else -1
        x=R.uniform(.416,.855)
        a=side*R.uniform(.06,.751)
        d=R.uniform(.001,.0033)
        src=skin(x,a,d)
        grains=[]
        for j in range(R.randrange(12,31)):
            pos=skin(x+R.uniform(-.048,.049),a+R.uniform(-.104,.112),d)-src
            grains.append((*pos,R.uniform(.003,.013),R.uniform(.003,.009),R.uniform(.0013,.0031)))
        # Keep the old random sequence and the sound-matched ballistic paths.
        grains=[(u*.71,v*.71,w*.71,a*.74,b*.74,c*.75) for u,v,w,a,b,c in grains]
        delay=R.randrange(0,6)
        begin=start+delay;free=begin+R.randrange(5,9)
        span=free-begin
        def pos(f):
            t=max(0,min((f-begin)/span,1))
            u=a+side*((pi*.482-abs(a))*(t*t*.51+t*.49))
            return pivot+motion(f).to_matrix()@skin(x+.037*t*t,u,d+.034*t**3)
        last=pos(free);v=(last-pos(free-1))*ct.FPS
        v.z=max(v.z,-1.54);v.y=max(-1.4,min(1.4,v.y*1.43))
        k=R.uniform(2.1,4.5);spin=Vector((R.uniform(-4,4),R.uniform(-5,5),R.uniform(-3,3)))
        if i%4==3:continue
        g=specks('Loose dust',grains,loose,root)
        # Before the motor catches, even the resting specks are rigidly carried by the nose.
        for f in (ct.F_START,*range(ev['ROCKET_MOTOR']['frame']-1,free+44)):
            dt=max(0,(f-free)/ct.FPS);t=(1-exp(-k*dt))/k
            pt=pos(f) if dt<=0 else last+v*t+Vector((0,0,-9.81*(dt-t)/k))
            rot=Vector(motion(min(f,free)))+spin*dt
            target=.318 if abs(pt.x)<.782 and abs(pt.y)<.401 else .008
            if pt.z<target:
                pt.z=target
                key(g,'location',f,pt);key(g,'rotation_euler',f,rot)
                key(g,'scale',f-2,(1,1,1));key(g,'scale',f+1,(.58,.58,.14))
                break
            key(g,'location',f,pt);key(g,'rotation_euler',f,rot)
    # Dust stays embedded in seams and on the shaded tail.
    grains=[]
    for side in (1,-1):
        for i in range(370):
            x=R.uniform(-.8,.61);a=side*R.uniform(.068,1.371)
            cut=mould(x)[3]
            if abs(a)<cut:continue
            if x>.416 and abs(a)<.77:continue
            pt=skin(x,a,.0018)
            grains.append((*pt,R.uniform(.001,.006),R.uniform(.001,.007),R.uniform(.0008,.003)))
    specks('Caked seams',grains,felt,q)
def main():
    begin('RIDE','CONC')
    matstock()
    layout=json.loads((HERE.parent/'SHOPS'/'placement.json').read_text(encoding='utf-8-sig'))
    ent=next(row for row in layout['placements'] if row['asset']=='RIDE')
    # Older SHOPS layouts pointed the nose almost exactly at the entrance shot.
    yaw=-204 if ent['yaw']==-160 else ent['yaw']
    root=empty('Fairground',None,ent['pos'],(0,0,radians(yaw)))
    platform(root)
    pivot=Vector((0,0,.632))
    q=empty('Eccentric',root,pivot)
    shell(q);cockpit(q)
    eccentrics(root,q);dirt(root,q,pivot)
    save('ride')
if __name__=='__main__':main()
