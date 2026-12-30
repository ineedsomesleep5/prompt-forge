"""Video Lagoon and Cosmic Quarter. Shop placements always come from SHOPS."""
from pathlib import Path
import sys
from math import exp
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shopfloor import *
from workshop import *
from tube import tube_mesh,flatprint,keyvalue
import shopfloor as sf
R=random.Random(7257)
forward=(pi/2,0,pi/2)
def stock():
    global graphite,navy,back,iron,cream,veneer,screenbody,shadow,chrome,brass,red,printwhite,green,coin,cable,grit,stick,brown,paint,button,led,door,rope
    graphite=aged('Black injection ABS','302e2f','1e1c1d',.402,.071,27,.00027,None,'938e84')
    navy=aged('Navy bezel','232838','17171c',.341,.124,22,.00019,None,'96928a')
    back=aged('Back bakelite','2d2a28','201f1d',.52,.037,28,.00038,None,'85817b')
    iron=aged('Grey lacquer','646766','4a4d4c',.288,.36,46,.00019,None,'96928a')
    cream=aged('Discoloured cream','c5b695','8f826c',.477,.03,28,.00033,'674632','96928a')
    veneer=aged('Walnut','633c2a','3e261e',.37,.09,16,.00023,None,'938e87')
    screenbody=[graphite,iron,back,navy,veneer]
    shadow=base('Slots','0e0e0f',.58,.1)[0]
    chrome=aged('Polished hardware','c3c5c3','737271',.191,.79,39,.00019,'856345')
    brass=aged('Tarnish','b58a41','78613b',.34,.71,35,.0003,'446c5d')
    red=aged('Coin reject','b52c21','811513',.25,.016,45,.00031)
    printwhite=base('Plastic transfer','cac6b6',.42,.01)[0]
    green=base('Signal glass','103832',.182,.25)[0]
    coin=lamp('Coin lights','ee4826',1.61)
    led=lamp('Power LED','73ee8f',2.51)
    cable=base('PVC cable','262121',.49)[0]
    grit=aged('Ash','9c978e','746f67',.9,0,92,.00047)
    stick=aged('Rubbed phenolic','221e24','120f12',.209,.02,16,.0002)
    brown=aged('Chipboard','a88253','654931',.75,0,62,.00062)
    paint=[aged('Vinyl '+str(i),c,b,.349,.08,18,.00048,'704a32','928c81') for i,(c,b) in enumerate((('304d60','10192f'),('aa4223','66141c'),('24695d','1d433c'),('6a3163','2a213c'),('5d5c82','282546'),('2c6080','203048')))]
    button=[base('Button '+str(i),c,.249,.05)[0] for i,c in enumerate(('bd2b26','d0af36','3670bf','41896a','a38a68','dbd6bd'))]
    door=thin('Prize door','f4fafb',.081,.022)
    rope=base('Torsion spring','333737',.272,.68)[0]

def control_light(o,cue,power=.11):
    mark(o,cue,'led',power)
    o['ct_lamp']=0
    return o
def tube_box(p,v):
    body=screenbody[v]
    # Case split, cabinet relief, dropped foot and service vents
    box('Rear cabinet',(-.026,0,.259),(.302,.648,.465),back,p,.026,s=4)
    box('Neck hood',(-.193,0,.268),(.106,.399,.312),back,p,.033,s=4)
    box('Face moulding',(.154,0,.264),(.126,.679,.501),body,p,.027,s=5)
    box('Case joint',(.099,0,.263),(.004,.68,.468),shadow,p,.0017)
    box('Plinth',(-.004,0,.016),(.417,.597,.03),shadow,p,.009)
    box('Toe',(.187,0,.018),(.046,.598,.023),body,p,.008)
    k=Kit()
    for side in (-1,1):
        for j in range(23):
            x=-.128+j*.0082
            k.brick((x,side*.3247,.40),(.0034,.002,.095),shadow)
            k.brick((x,side*.3246,.094),(.0035,.002,.058),shadow)
        k.brick((.024,side*.294,.486),(.104,.034,.011),shadow)
        for j in range(4):
            x=-.152+R.random()*.012
            k.brick((x,side*.283,.266+j*.009),(.026,.056,.003),shadow)
        k.brick((.222,side*.306,.271),(.022,.044,.383),body)
    for j in range(36):k.brick((-.094,-.213+j*.012,.493),(.094,.005,.003),shadow)
    k.emit('Case louvers',p)
    if v in (1,4):
        # Side speakers with alternating black fins
        k=Kit()
        for side in (-1,1):
            k.brick((.235,.304*side,.277),(.012,.052,.364),shadow)
            for j in range(72):k.brick((.242,.304*side,.106+j*.00479),(.003,.045,.00234),body)
        k.emit('Stereo grilles',p)
    else:
        k=Kit()
        for side in (-1,1):
            k.brick((.229,side*.214,.054),(.014,.186,.041),shadow)
            for j in range(39):k.brick((.237,side*(.127+j*.00455),.054),(.002,.00175,.037),body)
        k.emit('Baffle',p)
    box('Remote sensor panel',(.227,0,.052),(.023,.231,.042),shadow,p,.0058)
    for j in range(5):
        box('Tactile switch',(.241,-.041+j*.023,.049),(.009,.02,.0105),iron,p,.0022)
    box('Power key',(.239,-.091,.053),(.008,.028,.021),iron,p,.0031)
    box('Infrared',(.241,.088,.051),(.007,.036,.02),green,p,.003)
    textplate('Tuner legend','VOL      CH      TV / VIDEO',(.244,.005,.062),.0055,printwhite,p,forward)
    if v in (1,2,4):
        for j in range(2):
            cylinder('Detent knob',(.245,.165+j*.039,.054),.014,.018,iron,p,24,.002,(0,pi/2,0))
    if v==4:
        for side in (-1,1):
            box('Wood cap',(.149,side*.335,.263),(.13,.012,.462),veneer,p,.004)
        box('Gold rail',(.234,0,.081),(.004,.566,.004),brass,p,.001)
    textplate('Set description',('COLOR STEREO','HI-FI STEREO','MTS','STEREO','COLOR TV')[v],(.247,.207,.081),.0076,printwhite,p,forward)
    box('Model badge',(.236,-.192,.079),(.008,.091,.011),chrome,p,.0012)
    box('Badge inset',(.241,-.192,.079),(.003,.084,.008),shadow,p,.0007)
    textplate('Model number','CX - '+str(210+v*21),(.243,-.192,.079),.0063,printwhite,p,forward)
    for y in (-.273,.273):
        for z in (.057,.442):
            marker('Housing screw',(-.177,y,z),.0063,chrome,shadow,p,(0,-pi/2,0),R.uniform(-1,1))
def television(p,idx,cue,cache):
    v=R.choices((0,1,2,3,4),weights=(8,3,7,5,2))[0]
    if v not in cache:
        q=empty('Housing group',p)
        tube_box(q,v)
        cache[v]=q
    else:dupe_tree(cache[v],empty('Housing group',p))
    wide=[.518,.49,.535,.526,.491][v]
    high=wide*.746
    tube_mesh('Glass '+cue,p,cue,idx,(.222,0,.286),wide,high,screenbody[v] if v!=4 else graphite,shadow)
    control_light(cylinder('Pilot',(.246,-.064,.056),.0037,.004,led,p,12,.0008,(0,pi/2,0)),cue)
    # Lost or mismatched serial tags, tape, lint under the vents and bottle rings
    if idx%4==0:
        box('Clearance ticket',(.249,-.246,.449),(.0009,.074,.045),cream,p,.0003,(.078,0,0))
        textplate('Ticket','AS IS',(.2497,-.246,.452),.012,shadow,p,forward)
    grains=[]
    for i in range(81):
        x=R.uniform(.108,.185)
        w=R.uniform(.00053,.0021)
        grains.append((x,R.uniform(-.297,.297),.515,w,w*.9,w*.6))
    specks('Vent dust',grains,grit,p)
    line('Mains cable',[(-.246,.147,.14),(-.27,.141,.118),(-.286,.162,.037),(-.295,.189,-.003),(-.317,.232,-.281)],.0041,cable,p,res=0)

def gameboard(p,idx,cue,skin):
    # The top of the control panel slopes away by 5 degrees.
    q=empty('Control deck',p,(.261,0,.97),(0,.1,0))
    box('Control carcass',(0,0,0),(.31,.649,.118),graphite,q,.013)
    box('Control graphics',(0,0,.06),(.304,.638,.008),skin,q,.0037)
    box('Control edge',(.143,0,.062),(.021,.645,.008),iron,q,.0035)
    for z in (.001,.034):
        box('T moulding',(.155,0,z),(.008,.642,.009),shadow,q,.003)
    for s in (-1,1):
        y=s*.151
        x=.016
        for j in range(3):
            cylinder('Dust washer',(x,y-.074,.069+j*.004),.04-j*.008,.006,stick,q,24,.0015)
        cylinder('Joystick shaft',(x,y-.074,.111),.0068,.107,chrome,q,16,.001)
        ball('Balltop',(x,y-.074,.163),.024,stick if idx%2 else red,q,18)
        for i in range(3 if idx%2 else 5):
            u=x+.029*(i//3)-.037
            v=y+.034*(i%3)
            if i==2 and idx==3 and s==1:
                cylinder('Broken actuator',(u,v,.0655),.014,.004,shadow,q,20,.001)
                continue
            cylinder('Button collar',(u,v,.069),.016,.01,shadow,q,20,.0015)
            cylinder('Pushbutton',(u,v,.077),.0126,.009,button[(i+idx)%5],q,20,.002)
        cylinder('Start button',(-.104,y+.11,.073),.0138,.018,button[5],q,20,.0021)
    for x in (-.132,.117):
        for y in (-.295,.295):marker('Deck bolts',(x,y,.066),.0067,chrome,shadow,q,phase=R.uniform(-1,1))
    textplate('Controls','1 PLAYER                                     2 PLAYERS',(-.107,0,.0645),.011,cream,q,(0,0,pi/2))
    box('Coin door',(.272,0,.52),(.043,.337,.463),shadow,p,.019,s=3)
    for i in (-1,1):
        box('Coin compartment',(.296,0,.52+i*.106),(.014,.293,.201),graphite,p,.009)
        box('Reject surround',(.304,i*.086,.642),(.015,.08,.116),chrome,p,.009)
        control_light(box('Reject',(.319,i*.086,.651),(.021,.052,.069),coin,p,.006),cue)
        box('Slot',(.33,i*.086,.649),(.005,.006,.045),shadow,p,.0012)
        box('Token return',(.312,i*.084,.455),(.032,.067,.052),shadow,p,.005)
        cylinder('Barrel',(.305,0,.518+i*.092),.016,.017,chrome,p,20,.002,(0,pi/2,0))
        box('Keyway',(.314,0,.518+i*.092),(.002,.004,.02),shadow,p,.0006)
    textplate('Token price','1 TOKEN',(.316,0,.545),.014,cream,p,forward)
    box('Kick plate',(.292,0,.134),(.016,.583,.149),iron,p,.004)
    for i in range(6):box('Kick ribs',(.301,0,.078+.022*i),(.005,.565,.0056),chrome,p,.0019)
def cabinet(p,idx,cue):
    skin=paint[idx-1]
    sideprint=flatprint('sides','Side screen print '+cue,(3,2),idx-1)
    marqueemat=flatprint('marquees','Backlit marquee '+cue,(1,6),idx-1,1.69)
    # Extruded plywood with a real dog-leg, rounded T-moulding and a rear access panel
    profile=[(-.448,.053),(.295,.053),(.295,.203),(.271,.265),(.271,.739),(.402,.88),(.413,1.033),(.155,1.074),(.035,1.566),(.231,1.667),(.209,1.837),(-.393,1.837),(-.448,1.714)]
    box('Case',(-.085,0,.491),(.706,.643,.905),skin,p,.013)
    box('Cabinet rear',(-.233,0,1.31),(.414,.639,.976),graphite,p,.013)
    for side in (-1,1):
        u=side*.336
        panel=prism('Side slab',profile,0,.023,skin,p,.005,(pi/2,0,0),(0,u,0))
        line('Vinyl edge',[(x,u,z) for x,z in profile],.0116,shadow,p,True,1)
        wrap=mesh('Illustration',[(x,u+side*.0117,z) for x,z in profile], [tuple(range(len(profile)))],sideprint,p)
        uv_xy(wrap,.883,1.791,(.516,-.029),axes=(0,2))
        for i in range(7):
            x=R.uniform(-.386,.226)
            size=R.uniform(.002,.014)
            box('Scuff',(x,u+side*.0122,R.uniform(.072,.284)),(size*1.71,.0012,size*.536),brown,p,.00041,(0,R.random(),0))
    for x in (-.372,.224):
        for y in (-.243,.243):cylinder('Foot',(x,y,.033),.044,.061,shadow,p,12,.002)
    panel=empty('Tilted tube',p,(.067,0,1.325),(0,-.221,0))
    box('Monitor surround',(-.033,0,0),(.05,.643,.562),graphite,p,.006)
    tube_mesh('Game tube '+cue,panel,cue,idx,(.0,0,.0),.531,.4,graphite,shadow,True)
    for y in (-.291,.291):
        box('Glazing bead',(.004,y,0),(.014,.027,.494),navy,p,.004)
    box('Header',(.052,0,1.743),(.322,.642,.198),graphite,p,.008)
    sign=mesh('Marquee '+cue,[(.241,-.316,1.658),(.241,.316,1.658),(.227,.316,1.825),(.227,-.316,1.825)],[(0,1,2,3)],marqueemat,p)
    uv_xy(sign,.634,.168,(.5,-1.657/.168),(1,2))
    mark(sign,cue,'sign',.18);sign['ct_lamp']=0
    for z in (1.65,1.833):box('Marquee clamp',(.223,0,z),(.045,.647,.019),shadow,p,.003)
    k=Kit()
    for i in range(38):
        k.brick((.113,-.275+i*.0147,1.630),(.093,.006,.014),shadow)
    k.emit('Vent slots',p)
    box('Speaker recess',(.10,0,1.636),(.24,.627,.012),iron,p,.003)
    gameboard(p,idx,cue,skin)
    line('Mains',[(-.396,.211,.197),(-.489,.2,.052),(-.51,.19,.005),(-.67,.08,.005)],.005,cable,p)
    if idx in (1,4):
        box('Repair tag',(.307,-.194,.737),(.001,.094,.054),cream,p,.0004,(.119,0,0))
        textplate('Credit','25c',(.31,-.194,.738),.032,shadow,p,forward)


def claw(p,cue):
    e=ev[cue];t=e['frame']
    rose=aged('Berry vinyl','a44161','782343',.426,.076,22,.00033,'7b6342','96928a')
    cyan=aged('Seafoam trim','489993','28716e',.304,.319,23,.00042,'443819')
    signmat=lamp('Prize box','ffcb7a',1.3)
    box('Toe',(0,0,.082),(.891,.896,.164),shadow,p,.029)
    box('Crane cabinet',(0,0,.425),(.929,.926,.627),rose,p,.021)
    for z in (.176,.615,.701,.77,1.658,1.854):
        box('Bright trim',(0,0,z),(.956,.954,.031),chrome if z in (.176,.615,.77,1.854) else cyan,p,.007)
    box('Tray',(0,0,.736),(.917,.921,.048),navy,p,.008)
    box('Cabinet roof',(0,0,1.759),(.944,.947,.188),rose,p,.019)
    box('Lamp box',(.481,0,1.763),(.033,.867,.147),cyan,p,.013)
    head=box('Letter board',(.501,0,1.762),(.019,.809,.122),signmat,p,.011)
    mark(head,cue,'sign',.39);head['ct_rgb']=(1.,.7,.23)
    textplate('Top prize','WIN A PRIZE',(.514,0,1.76),.102,rose,p,forward,1.12,.0032)
    for side in (-1,1):
        for x in (-.447,.447):
            box('Corner guard',(x,side*.447,1.207),(.058,.058,.88),cyan,p,.012)
            box('Rib',(x+.017,side*.469,1.214),(.009,.014,.876),chrome,p,.0031)
            for z in (.803,1.621):marker('Cabinet bolt',(x+.03,side*.447,z),.008,iron,shadow,p,(0,pi/2,0))
        o=mesh('Side glass',[(-.44,side*.449,.768),(.44,side*.449,.768),(.44,side*.449,1.655),(-.44,side*.449,1.655)],[(0,1,2,3)],door,p)
        o.visible_shadow=False
        for j in range(5):
            z=.218+j*.044
            box('Side stripe',(0,side*.464,z),(.91,.003,.012),chrome if j%2 else cyan,p,.0008,(0,.16,0))
        box('Column',(.451,side*.397,1.217),(.037,.043,.854),iron,p,.0056)
        for j in range(11):
            dot=ball('Prize chase',(.475,side*.397,.839+j*.076),(.016,.018,.018),signmat if j%3!=1 else coin,p,12)
            mark(dot,cue,'bulb',.04);dot['ct_chase']=(j%4,4,4);dot['ct_lamp']=0
    o=mesh('Front glass',[(.449,-.446,.768),(.449,.446,.768),(.449,.446,1.655),(.449,-.446,1.655)],[(0,1,2,3)],door,p)
    o.visible_shadow=False
    box('Mirrored back',(-.452,0,1.21),(.013,.896,.868),chrome,p,.003)
    box('Base plate',(.485,.262,.455),(.052,.272,.329),graphite,p,.015)
    box('Token slot',(.519,.27,.534),(.026,.134,.111),chrome,p,.004)
    box('Coin tube',(.536,.27,.534),(.009,.013,.059),shadow,p,.002)
    cylinder('Key',(.529,.253,.354),.021,.024,chrome,p,24,.002,(0,pi/2,0))
    box('Hatch',(.476,-.152,.389),(.03,.431,.276),shadow,p,.022)
    box('Hatch flap',(.496,-.151,.398),(.025,.377,.219),iron,p,.018,(0,.082,0))
    textplate('Prize hatch','PUSH',(.52,-.151,.403),.063,cream,p,forward)
    box('Shelf',(.48,.093,.717),(.236,.54,.102),cyan,p,.018)
    for y in (-.066,.21):
        cylinder('Switch',(.532,y,.781),.038,.025,chrome,p,22,.006)
    cylinder('Joystick rod',(.532,.21,.829),.011,.077,chrome,p,16,.002)
    ball('Crane handle',(.532,.21,.874),.031,red,p,18)
    control_light(cylinder('Drop',(.532,-.066,.796),.031,.014,coin,p,20,.003),cue)
    textplate('Button label','DROP',(.563,-.065,.77),.016,cream,p,(0,0,pi/2))
    for yy in (-.349,.349):
        axis_cyl('Carriage slide',(-.395,yy,1.593),(.411,yy,1.593),.016,chrome,p)
    for xx in (.063,.182):
        axis_cyl('Carriage axle',(xx,-.392,1.571),(xx,.389,1.571),.014,chrome,p)
    carriage=empty('Grab carriage',p,(.119,-.094,1.547))
    box('Winch',(0,0,0),(.179,.149,.092),graphite,carriage,.011)
    box('Winch cap',(0,0,-.044),(.126,.097,.039),red,carriage,.009)
    q=empty('Claw hanger',carriage)
    coil=[]
    for i in range(161):
        a=i*tau*17/160
        coil.append((.016*cos(a),.016*sin(a),-.045-.173*i/160))
    line('Coiled lead',coil,.0033,cable,q,res=0)
    cylinder('Tether',(0,0,-.133),.0031,.199,chrome,q,8)
    cylinder('Claw body',(0,0,-.226),.038,.079,chrome,q,20,.004)
    for j in range(3):
        arm=empty('Grabber arm',q,(0,0,-.255),(0,0,j*tau/3))
        line('Grabber',[(.014,0,.0),(.078,0,-.058),(.074,0,-.103),(.027,0,-.144)],.009,chrome,arm)
        axis_cyl('Linkage',(.023,0,.039),(.063,0,-.044),.0057,chrome,arm)
        cylinder('Jaw hinge',(.077,0,-.061),.014,.019,iron,arm,16,.002,(pi/2,0,0))
        ball('Rubber tip',(.027,0,-.144),.009,shadow,arm,10)
    for i in range(0,112,2):
        d=i/ct.FPS
        key(carriage,'location',t+i,-.094+.25*(1-exp(-d*2.45)),1)
        key(q,'rotation_euler',t+i,.32*sin(d*8.08)*exp(-1.14*d),0)
        key(q,'rotation_euler',t+i,.21*sin(d*3.16)*exp(-.78*d),2)
    felt=[aged('Prize felt '+str(i),x,y,.88,0,82,.00093) for i,(x,y) in enumerate([('cba365','8c6335'),('b47992','854663'),('568c98','446477'),('8e789f','693c72'),('96b377','598558'),('d6c8a6','968775')])]
    # Hand-sewn prize animals, left under the lamp for three decades.
    for j in range(45):
        layer=j//16;k=j%16
        x=-.29+(k%4)*.181+R.gauss(0,.025)
        y=-.297+(k//4)*.187+R.gauss(0,.019)
        z=.816+layer*.101+R.uniform(-.018,.021)
        g=empty('Plush',p,(x,y,z),(R.uniform(-.62,.55),R.uniform(-.451,.41),R.uniform(-2.1,2.1)))
        body=R.choice(felt);s=R.uniform(.78,1.07)
        g.scale=(s,s,s)
        ball('Stuffed toy',(0,0,0),(.092,.086,.078),body,g,12)
        if j<15:continue
        for s in (-1,1):
            ball('Ear',(-.022,s*.052,.065),(.025,.034,.029 if j%2 else .064),body,g,10)
            ball('Bead eye',(.082,s*.031,.019),(.006,.008,.009),stick,g,8)
            ball('Paw',(.032,s*.069,-.041),.027,body,g,10)
        ball('Muzzle',(.081,0,-.008),(.02,.029,.018),felt[5],g,10)
        ball('Nose',(.101,0,.001),.007,stick,g,8)
def main():
    begin('SCREENS','CONC')
    stock()
    layout=json.loads((HERE.parent/'SHOPS'/'placement.json').read_text(encoding='utf-8-sig'))
    cache={}
    for entry in layout['placements']:
        tag=entry['asset'];cue=entry['event']
        if tag not in ['TV','CAB','CLAW']:continue
        p=empty(cue,None,entry['pos'],(0,0,radians(entry['yaw'])))
        if tag=='TV':television(p,int(cue[-2:]),cue,cache)
        elif tag=='CAB':cabinet(p,int(cue[-2:]),cue)
        else:claw(p,cue)
    save('screens')
if __name__=='__main__':main()
