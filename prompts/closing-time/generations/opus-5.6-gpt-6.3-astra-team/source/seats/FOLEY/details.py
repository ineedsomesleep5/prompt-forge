"""Small, local details. A texture never keeps time with the room's music."""
from electrical import *
def span(id):
    e=ct.events(id=id)[0]
    return (e['end']-e['frame'])/ct.FPS
def water():
    # An entrained bubble chirps up as the surrounding column collapses.
    # The earliest 3 ms of impact are rougher than the secondary drop.
    for i in range(16):
        name=f'drip_{i:02d}';r=seed(name)
        t=t_(.34)
        f=r.uniform(920,2040)
        y=air(r,t,1580,9720)*decay(t,.0024,.00022)*.35
        y+=air(r,t,395,2300)*decay(t,.009,.00041)*.17
        y+=shift(t,293,513,.006)*decay(t,.011,.00092)*.31
        hit=r.choice([5.422,26.914,29.202])
        put(y,0,grain('drip',hit,.006,.047,r.uniform(.93,1.23),314,12500),.65)
        s=t_(.085)
        put(y,r.uniform(.003,.011),shift(s,f*.68,f,.008)*decay(s,.006,.00065),.7)
        if i%4!=2:
            put(y,r.uniform(.024,.07),shift(s,f*1.73,f*2.34,.004)*decay(s,.0034,.00037),r.uniform(.071,.27))
        grains(r,y,.002,.038,10,2900,8900,.001,.08)
        out(name,y)
    # Tiny, low-passed acoustic suggestion of pressure in the cup. No splashing.
    for i in range(10):
        name=f'coffee_{i:02d}';r=seed(name)
        t=t_(.256)
        y=shift(t,241,217,.019)*decay(t,.024,.002)*.65
        y+=.34*air(r,t,310,1070)*decay(t,.009,.00065)
        y+=.15*shift(t,733,862,.013)*decay(t,.023,.002)
        y+=.087*air(r,t,2750,6770)*decay(t,.002,.00031)
        put(y,.013+r.uniform(.002,.019),whack(r,[506,842,1342,1833],.011,r.uniform(.91,1.07),.22,610,2900,.0021),r.uniform(.088,.24))
        out(name,y)
    r=seed('steam'); t=t_(13.9)
    y=.46*air(r,t,1520,3930)+.31*air(r,t,3370,8290)+.19*air(r,t,610,2200)
    y*=.8+.27*drift(r,t,1.42)+.17*drift(r,t,5.3)+.096*drift(r,t,41)
    grains(r,y,.15,t[-1]-.4,21,3190,11400,.0011,.38)
    out('steam_bed_00',y,loop=.7)
def scratch(r,duration,lo=900,hi=9700):
    t=t_(duration)
    y=air(r,t,lo,hi)*(.13+.07*drift(r,t,38))
    y*=.53+.37*drift(r,t,5)+.17*drift(r,t,85)
    y+=.103*air(r,t,266,1637)*(.65+.39*drift(r,t,18))
    for _ in range(max(2,round(duration*19))):
        grains(r,y,r.uniform(0,duration*.93),.042,r.integers(5,17),lo,hi,.00117,r.uniform(.04,.27))
    return fade(y,.003,.013)
def rustle():
    for i,(name,id) in enumerate([('receipt','RECEIPT'),('crushed_cup','ESC_CUP'),('cup_seam','CUP_PAPER'),('fronds','PALM_RUSTLE'),('rocket_dust','ROCKET_DUST'),('leaves','ESC_LEAVES')]):
        r=seed(name);t=t_(span(id))
        y=scratch(r,t[-1]+1/SR,1280 if i!=2 else 2340,11400)
        if i==1:
            # The cup has already settled on the step. Air disturbs the
            # remaining fold. It makes two short creases without another impact.
            y*=.19+.83*np.exp(-t/.067)+.41*np.exp(-((t-.127)/.044)**2)
            for dt,g in [(0,.117),(.038,.065),(.119,.063)]:
                u=t_(.047)
                h=decay(u,.0085,.0008)
                z=air(r,u,1050,5770)*h+.4*shift(u,1420,870,.008)*h
                put(y,dt,z,g)
            y=band(y,340,9130,2)
        elif i==2:
            put(y,.003,whack(r,[362,606,1109,1462,2148],.016,1.18,.61,751,5280,.0045),.54)
            put(y,r.uniform(.041,.079),whack(r,[311,834,1291,2103],.012,1,.71,1060,5820,.0023),.21)
            y*=.24+np.exp(-t/.079)
        elif i==3:
            for j in range(12):
                put(y,r.uniform(.009,t[-1]*.9),whack(r,[531,837,1751,2534,5448],.008,r.uniform(.65,1.4),1,1600,8300,.003),.23)
            y*=.56+.26*tone(2.31,t,.2)+.23*drift(r,t,18)
        elif i==4:
            y=band(y,1500,7840)*(.17+decay(t,.179,.008))
            # Local landing tail from actual saved dust cluster keys. The
            # CAMERA event defines the release. Fall time varies per grain.
            import moving
            impacts=moving.dust_offsets()
            if impacts:
                n=round((max(v['offset'] for v in impacts)/ct.FPS+.09)*SR)
                y=np.pad(y,(0,max(0,n-len(y))))
                for hit in impacts:
                    at=hit['offset']/ct.FPS
                    body=[1380,3170,4750] if hit['platform'] else [2240,3510,6980]
                    put(y,at,whack(r,body,.009,r.uniform(.85,1.31),.68,2240,10300,.00088),r.uniform(.011,.035))
        elif i==5:
            for j in range(51):
                h=r.uniform(.001,.96)*t[-1]
                put(y,h,whack(r,[719,1240,2651,3395,4592],.007,r.uniform(.57,1.22),1.4,1450,8600,.0017),r.uniform(.11,.52))
            y*=.42+.78*smooth(t,.012,.29)+.25*drift(r,t,25)
        else:
            y*=.51+.34*tone(3.54,t,.43)+.16*drift(r,t,25)
        out(name,y)
    r=seed('glass')
    y=blank(span('GRIT'))
    for j in range(8):
        at=0 if not j else r.uniform(.011,.21)
        put(y,at,whack(r,[1847,2837,3371,5834,8278,11222],.029,r.uniform(.89,1.27),.55,3100,12700,.0021),1 if not j else r.uniform(.1,.53))
    grains(r,y,.008,.19,28,2270,13700,.001,.29)
    out('glass',y)
def vents():
    # Full-length continuous takes. The damper and foil follow SMALL's
    # exact 12-key phase interpolation and pressure ramp independently.
    for i in range(5):
        n=i+1;key='VENT_%02d'%n
        name=f'vent_bed_{i:02d}';r=seed(name)
        d=span(key);margin=.2
        t=t_(d+margin)-margin
        u=np.arange(-1,round(d*ct.FPS)+1)/ct.FPS
        power=1-np.exp(-3.63*np.maximum(0,u))
        ph=(u*(1.013+n*.119)+.074*np.sin(u*8.5+n)+.063*np.sin(u*4.31+n)+.731*n)*12
        step=np.floor(ph);m=ph-step
        def fringe(angle):
            return (.379*np.sin(angle-5.213)+.167*np.sin(2*angle+n-6.15))
        travel=power*((1-m)*fringe(step*TAU/12)+m*fringe((step+1)*TAU/12))
        speed=np.abs(np.gradient(travel,u))
        flutter=np.interp(t,u,np.minimum(1.,speed/4.2))
        fill=np.interp(t,u,power)
        y=air(r,t,153,791)*.30+air(r,t,680,1480)*.15+.08*air(r,t,2620,5520)
        y*=(.22+.39*fill+.12*drift(r,t,1.42)+.34*flutter)
        y+=.125*air(r,t,1270,7230)*flutter*(.86+.32*drift(r,t,29))
        # The thin tongue touches metal only on some of its deepest bends.
        contacts=np.where((travel[1:-1]<travel[:-2])&(travel[1:-1]<travel[2:])&(travel[1:-1]<-.12))[0]+1
        for j in contacts:
            if r.random()<.36:continue
            at=u[j]+margin
            put(y,at,whack(r,[201,348,743,1127,1633],.031,1,.34,210,3320,.004),r.uniform(.22,.51))
        out(name,y,loop=margin)
def squeal(r,d,f=1120,amount=.16,shape=1):
    t=t_(d)
    pressure=(.65+.29*tone(r.uniform(6,13),t)+.16*drift(r,t,37))
    rate=f*(1+amount*(.76*tone(1/d*.91,t)+drift(r,t,15)*.25)+.047*drift(r,t,64)+.018*drift(r,t,711))
    phase=TAU*np.cumsum(rate)/SR
    z=np.sin(phase)+.31*np.sin(phase*2+.4)+.24*np.sin(phase*3+.91)
    y=z*(.64+drift(r,t,93)*.4)+.51*air(r,t,f*.61,min(f*3,9100))
    return fade(y*pressure,.005*shape,.037*shape)
def servo():
    r=seed('servo')
    t=t_(span('SECURITY'))
    rate=(1-np.exp(-t/.043))*(1-smooth(t,t[-1]-.18,t[-1]))*(1+.037*drift(r,t,6)+.016*drift(r,t,175))
    p=TAU*np.cumsum(rate)/SR
    y=.31*np.sin(p*364)+.22*np.sin(p*736)+.119*np.sin(p*1482)+.073*np.sin(p*2184)
    y+=.38*air(r,t,412,2340)+.12*air(r,t,2051,5402)
    y*=rate*(.6+.21*np.sin(p*18)+.23*drift(r,t,55))
    relay(r,y,0,1.3,.74)
    put(y,t[-1]-.073,whack(r,[446,731,1211,2647],.017,1,.67),.61)
    out('security',y)
    # Start, stall briefly, and hunt for a stable rate through a dry bearing.
    for name,period,id in [('spinner',4.6,'SPINNER'),('turntable',7.8,'TURNTABLE')]:
        small=name=='spinner';r=seed(name)
        t=t_(span(id));fr=203 if small else 79
        d=.29 if small else .51
        rate=(.16+.84*smooth(t,0,d))*(1-.42*np.exp(-((t-.21)/.058)**2))
        rate*=1+.023*tone(1/period,t)+.012*drift(r,t,31)
        phase=TAU*np.cumsum(rate)/SR
        z=np.sin(fr*phase)+.57*np.sin(fr*phase*2)+.28*np.sin(fr*phase*4.17)
        z+=.87*air(r,t,fr*1.3,fr*5.2)+.18*air(r,t,1201,4900)
        z*=.059*(1+.22*np.sin(phase*9.3)+.18*drift(r,t,19))
        y=z*(1+.23*tone(1/period,t)+1.97*np.exp(-t/.6))
        relay(r,y,0,.98 if small else .77,.62)
        put(y,.009,whack(r,[113,252,361,493,825,1350],.058,1.54 if small else .94,.39,130,1440,.005),.43 if small else 1.06)
        import kinematics
        for j,at in enumerate(np.r_[.026,kinematics.table(id)]):
            put(y,at,squeal(r,r.uniform(.18,.42),r.uniform(1130,1550) if small else r.uniform(364,571),.21),(.48 if small else .22)*(1 if j==0 else .42))
            for k in range(3):
                put(y,at+.031*k,whack(r,[283,540,983,1200,2344],.022,1.4 if small else .8,.29),(.29 if j==0 else .072)*.62**k)
        out(name,np.tanh(y))
def fan():
    import moving
    r=seed('fan');t=t_(span('FAN'))
    # Five blade passages per turn, web and a soft mechanical knock once per revolution.
    u=1-np.exp(-np.maximum(t-.088,0)/.97)
    p=moving.fan_angle(t);rot=p/TAU
    y=air(r,t,101,490)*(.068+.025*np.sin(5*p))
    y+=air(r,t,610,1590)*(.024+.012*np.sin(5*p+.81))
    y+=.079*tone(120,t)+.046*tone(240,t,.77)+.017*tone(360,t,-.3)
    y*=.38+.62*u+.21*drift(r,t,3.4)
    relay(r,y,0,.83,.77)
    put(y,.036,squeal(r,.37,554,.26),.12)
    for i in np.where(np.diff(np.floor(rot+.8))>0)[0]:
        put(y,t[i],whack(r,[171,330,593,952],.025,1,.63),.19)
        grains(r,y,t[i],.11,7,1510,8300,.002,.054)
    out('fan',y)
