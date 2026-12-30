"""Mechanical onset, cabinet resonances, contact bounce and magnetic noise."""
from dsp import *
import sys
sys.path.insert(0,str(BASE.parents[1]/'common'))
import ct
CLOCKHITS=(.54277,3.55392,8.54259,7.53887,5.55537)
STARTERHITS=(.506,.574,1.866,2.094,2.25,2.616,3.116,4.364,5.142,6.554,7.87,8.236,8.5,8.818,12.646,16.096)
def tick(i,final=False):
    # The same dial, solenoid and axle. Alternate faces of the ratchet wear differently.
    name='clock_%02d'%i
    r=seed(name); y=blank(.39)
    v=1.014 if i%2 else .986
    put(y,0,whack(r,[342,621,818,1324,1992,2724],.017,v,.28,800,7300,.0018),.68)
    put(y,.0008,grain('clock',CLOCKHITS[i%5],.004,.028,r.uniform(.89,1.03),410,11200),1.04)
    put(y,.002,whack(r,[1288,1441,2604,2858,3977,6601],.012,v,.34,1740,10500,.0025),.77)
    if final:
        # The pawl remains seated. Keep the first stamped contact intact,
        # remove the bounce and the return, then damp the vibrating dial.
        t=ar(len(y))
        y*=np.exp(-np.maximum(t-.009,0)/.013)
        y*=1.-smooth(t,.049,.079)
        out(name,y[:round(.082*SR)])
        return
    put(y,r.uniform(.009,.014),whack(r,[939,1356,2759,5537],.011,1,.18),.25)
    # Brief flutter of a light stamped hand, then pawl contact two frames later.
    t=ar(len(y));y+=.042*shift(t,1488,1376,.053)*decay(t,.035,.002)*(1+.52*tone(34,t))
    y+=.058*shift(t,422,378,.029)*decay(t,.036,.004)*(1+.28*tone(26,t))
    pawl=2/ct.FPS+r.uniform(-.003,.002)
    put(y,pawl,whack(r,[682,1567,2408,4187],.020,v,.6,900,5700,.0022),.44)
    put(y,pawl+.007,whack(r,[1547,2720,5327],.013,1,.3),.12)
    if i==2:
        put(y,.013,whack(r,[160,306,377,540,1049,2163],.049,1,.34,250,2600,.007),.78)
        put(y,.054,whack(r,[257,603,768,2201],.025,1,.25),.28)
    out(name,y)
def last_tick():
    tick(len(ct.events(type='tick'))-1,final=True)
def clock():
    for i in range(len(ct.events(type='tick'))-1):tick(i)
    last_tick()
    r=seed('clock_flex')
    t=t_(.28)
    y=.21*shift(t,687,566,.078)*decay(t,.042,.0008)*(1+.77*tone(26,t))
    put(y,0,whack(r,[456,843,1856,3074],.024,1,.37,700,4700,.0021),.59)
    for i in range(5):
        put(y,.015+i*.024+r.random()*.004,whack(r,[417,1047,2846],.019,1,.7),.23*.64**i)
    out('clock_flex',y)
    t=t_(.105);y=shift(t,6320,2730,.005)*decay(t,.003,.0001)
    y+=1.17*air(r,t,2700,12000)*decay(t,.0016,.00015)
    put(y,.005,whack(r,[1907,3216,4658,7840],.008,.98,.3),.4)
    out('silk_release',y)
    y=blank(.36)
    for j in range(26):
        put(y,0 if j==0 else r.uniform(.006,.31),whack(r,[2401,3748,6183,8594],r.uniform(.002,.008),r.uniform(.73,1.12),.8,3200,11300,.0012),.58 if not j else r.uniform(.08,.53))
    grains(r,y,0,.25,42,4270,13500,.0015,.05)
    out('mica_dust',y)
def relay(r,y,at,size=1,gain=1):
    put(y,at,whack(r,[584,897,1648,2537,3064,5788],.021,size,.44,440,8600,.0021),gain)
    put(y,at+r.uniform(.003,.008),whack(r,[263,576,735,1632,3199],.024,size,.35),.73*gain)
    put(y,at+r.uniform(.011,.017),whack(r,[714,1097,2453,3211],.013,size,.45),.32*gain)
def cabinet(r,y,at,weight,speed=1,damp=1):
    put(y,at+.001,grain('switch',.17959,.008,.061,.74*speed,320,12700),weight*.45)
    put(y,at,whack(r,[97,163,223,310,478,861,1346],.082*damp,speed,.29,85,1050,.009),weight)
    put(y,at+.004,whack(r,[166,235,391,458,786,1052,1723],.047*damp,speed,.29,180,2700,.006),weight*.92)
    put(y,at+.019,whack(r,[231,488,525,731,1486,3905],.045*damp,speed,.33,240,3370,.005),weight*.55)
    for n in range(r.integers(3,8)):
        put(y,at+.022+n*.016+r.uniform(.004,.014),whack(r,[465,785,1428,2231],.021,speed,.52),weight*.25*.71**n)
def inrush(r,t,girth=1):
    i=shift(t,132*girth,61*girth,.026)
    i+=.57*shift(t,254*girth,137*girth,.020)
    i+=.32*shift(t,371*girth,218*girth,.019)
    y=.49*np.tanh(i*1.65)*decay(t,.077,.003)
    y+=.26*air(r,t,66,275)*decay(t,.057,.003)
    y+=.16*(tone(120,t)+.63*tone(240,t)+.34*tone(360,t,.7))*decay(t,.11,.013)
    return y
def starter(r,y,at,gain,hit):
    s=r.uniform(.86,1.07)
    put(y,at,grain('starter',STARTERHITS[hit%len(STARTERHITS)],.005,.024,s,730,13400),gain)
    put(y,at+.003,whack(r,[1467,2819,3456,4606,6400,8661],.025,s,.62,1870,12000,.001),.61*gain)
    grains(r,y,at+.004,.022,6,3000,9600,.0011,.21*gain)
def bank(i):
    name='bank_on_%02d'%i;r=seed(name)
    # Build detail into the near bank. Spatial perspective is left to MIX.
    detail=(.22,.33,.43,.60,.74,.91,1.1,.78)[i] if i<8 else r.uniform(.5,1)
    t=t_(1.32);s=r.uniform(.88,1.10)
    y=inrush(r,t,s)*(.91 if i==0 else .63)
    relay(r,y,0,r.uniform(.78,1.10),.62+.26*detail)
    cabinet(r,y,r.uniform(.002,.007),1.27 if i==0 else .93,s,1.37 if i==0 else 1.)
    # Vibrating conduit and a faulty string of fast thermal starters.
    u=t_(.66)
    z=(tone(120,u,.2)+.77*tone(240,u,1.6)+.56*tone(360,u)+.28*tone(840,u,.4))
    z+=.43*air(r,u,280,2750)
    z*=.084*(.37+detail)*decay(u,.195,.006)
    put(y,r.uniform(.022,.06),z)
    for j in range(r.integers(2,6)):
        at=.044+j*r.uniform(.059,.139)+r.uniform(.005,.062)
        starter(r,y,at,detail*r.uniform(.16,.48),i+j)
        u=t_(r.uniform(.058,.145))
        noise=air(r,u,630,4900)*(.67+.33*tone(120,u))
        put(y,at+.012,fade((.61*noise+tone(360,u)+.73*tone(600,u))*.037*detail,.004,.033))
    if i==0:
        put(y,.009,whack(r,[65,119,173,188,269,425],.131,1,.19,61,791,.012),1.16)
        put(y,.064,whack(r,[139,320,681,850],.067,.88,.34,120,1150,.009),.51)
    out(name,np.tanh(1.35*y))
def electrical():
    for i in range(2):
        r=seed('mains'+str(i))
        t=t_(1.05)
        y=inrush(r,t,.88)*1.14
        relay(r,y,0,.75,1.14)
        cabinet(r,y,.007,1.42,.80+i*.12,1.38)
        cabinet(r,y,.034,.47,.96,1.14)
        put(y,.024,whack(r,[69,126,188,241,310,528,717],.104,1,.19,65,1200,.010),1.1)
        put(y,.079,whack(r,[216,342,594,830,1869],.032,1,.62),.32)
        out('contactor_%02d'%i,np.tanh(y*1.27))
    for i in range(20):bank(i)
    for i in range(14):
        r=seed('off'+str(i));t=t_(.68)
        y=.4*shift(t,116,69,.046)*decay(t,.069,.004)
        y+=.27*air(r,t,95,348)*decay(t,.049,.002)
        y+=.27*tone(120,t,r.uniform(-pi,pi))*decay(t,.025,.001)
        cabinet(r,y,.001,.8,r.uniform(.83,1.02),.79)
        relay(r,y,.003,.72,.32)
        put(y,r.uniform(.022,.054),whack(r,[301,488,927,1763],.024,1,.5),.21)
        out('bank_off_%02d'%i,np.tanh(band(y,None,r.uniform(1850,3650))*1.25))
        y=blank(.226);relay(r,y,0,r.uniform(.8,1.21),1)
        out('relay_%02d'%i,y)
        y=blank(.64);starter(r,y,0,.91,i)
        for k in range(r.integers(1,4)):starter(r,y,.07+.11*k+r.uniform(.01,.077),r.uniform(.21,.72),i+k+1)
        out('starter_%02d'%i,y)
def mains(t,r,kind):
    # Mains is shared. Laminations, differing clamps and loose endcaps alter harmonics.
    weights={'ballast':[.13,1,.17,.61,.15,.39,.11,.22,.08,.16,.05,.09],
             'mercury':[.53,1,.32,.46,.19,.26,.12,.18,.14,.075],
             'neon':[.045,.48,.16,.51,.13,.66,.17,.45,.17,.34,.13,.27,.08,.19,.12,.13,.06,.07],
             'pendant':[.39,.32,.02,.18,.05,.075,.025,.052,.008,.03],
             'television':[.34,.46,.28,.13,.19,.21,.05,.11,.08,.06],
             'bad_choke':[.31,.96,.3,.92,.34,.65,.32,.61,.11,.55,.23,.36,.22,.27,.11,.16]}[kind]
    p=TAU*60*t+r.uniform(-pi,pi)+.011*drift(r,t,1.6)+.004*drift(r,t,15)
    z=np.zeros(len(t))
    for j,w in enumerate(weights):
        z+=np.sin(p*(j+1)+r.uniform(-pi,pi))*w*r.uniform(.73,1.17)*(1+.078*drift(r,t,r.uniform(1.4,5.7)))
    z=scale(z)
    buzz=np.maximum(0,np.sin(p*2))**10
    if kind in ('neon','bad_choke'):
        z+=.58*buzz*air(r,t,1400,4600)
        z+=.23*air(r,t,740,1940)*(.6+.4*drift(r,t,4))
        z*=1+.16*drift(r,t,23)+.105*drift(r,t,3.1)
        if kind=='bad_choke':
            z*=1+drift(r,t,2.2)**3*.48
            grains(r,z,.2,t[-1]-.3,44,1760,8800,.002,.36)
    elif kind=='television':
        z+=.34*air(r,t,1250,5980)
        z+=.022*shift(t,15729+r.uniform(-8,8),15734+r.uniform(-3,3),1.4)
    else:
        z+=.23*buzz*air(r,t,540,1800)
        z+=.087*air(r,t,170,650)
        z+=.035*air(r,t,2100,6300)
    return z*(1+.054*drift(r,t,2.37))
def hum():
    for kind,count in (('ballast',11),('neon',6),('mercury',2),('pendant',1),('bad_choke',2),('television',3)):
        for i in range(count):
            name=f'{kind}_bed_{i:02d}'
            r=seed(name)
            t=t_(r.integers(63,101)/10+.5)
            out(name,mains(t,r,kind),loop=.5)
    for i in range(14):
        name=f'neon_arc_{i:02d}';r=seed(name)
        t=t_(r.uniform(.51,.92))
        y=mains(t,r,'neon')*.105
        y*=decay(t,.16,.003)
        z=air(r,t,1800,10700)*(.68+.32*tone(120,t))
        y+=.18*z*decay(t,.053,.0008)
        relay(r,y,0,r.uniform(1,1.3),.44)
        for j in range(r.integers(2,6)):
            at=r.uniform(.008,.37)
            grains(r,y,at,.038,r.integers(5,16),2350,12500,.0017,r.uniform(.08,.19))
            a=t_(.09)
            put(y,at,shift(a,r.uniform(3260,5300),r.uniform(1230,1750),.007)*decay(a,.012,.00013),.105)
        out(name,np.tanh(y*2))
    for i in range(2):
        name=f'mercury_ignite_{i:02d}';r=seed(name);t=t_(2.9)
        y=mains(t,r,'mercury')*.27
        y+=.12*air(r,t,190,770)
        y*=decay(t,.71,.09)*(.83+.24*tone(4.47,t)*np.exp(-t/.43))
        relay(r,y,0,.85,.94)
        y+=.35*shift(t,170,119.7,.096)*decay(t,.32,.01)
        grains(r,y,.002,.315,32,500,7300,.004,.064)
        out(name,np.tanh(1.2*y))
def screens():
    for i in range(28):
        name='crt_%02d'%i;r=seed(name)
        t=t_(r.uniform(1.23,1.87))
        k=r.uniform(.75,1.25);s=r.uniform(.88,1.15)
        # Saturating PTC degaussing coil; 60/120 wobble, not a kick drum.
        p=TAU*60*t+r.uniform(-1,1)+.68*tone(9.8*k,t)*np.exp(-t/.16)
        hum=np.sin(p)+.48*np.sin(2*p+.56)+.24*np.sin(3*p+1.64)
        y=.56*np.tanh(1.72*hum)*decay(t,.173*k,.009)*(.83+.24*tone(12*k,t))
        y+=.36*air(r,t,89,283)*decay(t,.088*k,.006)
        y+=.34*shift(t,218*s,107*s,.046)*decay(t,.078,.002)
        relay(r,y,0,s,.93)
        # A real switch contact and degauss relay returning after the bloom.
        put(y,.004,grain('tube',(.228,7.088)[i%2],.006,.06,s,230,13800),.53)
        put(y,r.uniform(.48,1.12),grain('tube',(3.248,10.108)[i%2],.005,.036,r.uniform(.85,1.01),430,12300),.17)
        y+=.17*shift(t,423*s,391*s,.058)*decay(t,.103,.004)
        put(y,.009,whack(r,[155,273,471,675,1125,3217],.046,s,.31,210,2700,.006),.84)
        put(y,r.uniform(.021,.046),whack(r,[222,378,718,1027],.031,s,.28),.38)
        rise=r.uniform(.029,.098)
        y+=.09*air(r,t,1800,10200)*decay(np.maximum(t-rise,0),.094,.006)
        grains(r,y,rise,.61,r.integers(22,71),2670,14100,.00165,.127,2.1)
        y+=.005*shift(t,14570+r.uniform(-185,340),15734+r.uniform(-4,4),.047)*smooth(t,rise,rise+.066)*np.exp(-t/.75)
        out(name,np.tanh(y*1.36))
    for i in range(5):
        r=seed('snow'+str(i));t=t_(5.6+i*.3)
        y=air(r,t,440,7100)*.54+air(r,t,1290,3770)*.31+.15*air(r,t,170,615)
        y*=1+.117*drift(r,t,79)+.065*tone(59.94,t,.1)
        out('snow_%02d'%i,y,loop=.4)
