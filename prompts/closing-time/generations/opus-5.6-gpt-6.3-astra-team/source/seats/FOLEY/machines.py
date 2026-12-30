"""Mechanical signatures. Motion rates confirmed with MACHINES in board/mail/FOLEY.md."""
from details import *
def motor(r,t,rot,heavy=False):
    # A loaded induction motor has a fixed twice-line vibration and moving gear mesh.
    phase=np.cumsum(rot)*TAU/SR
    force=.4+.6*np.clip(rot,0,1)
    hum=.77*tone(60,t,.27)+.9*tone(120,t)+.39*tone(240,t,1.1)+.21*tone(360,t,-.8)
    gearbox=.62*np.sin(phase*68)+.27*np.sin(phase*137)+.24*np.sin(phase*388)
    gearbox+=.46*np.sin(phase*394+.32*np.sin(phase*9.1))+.19*np.sin(phase*662)
    load=1+.17*np.sin(phase*8.3)+.12*drift(r,t,4.83)
    grit=air(r,t,56,261)*.69+air(r,t,280,744)*.42+air(r,t,723,1980)*.22+air(r,t,1210,6890)*.082
    return (hum*(.61 if heavy else .42)+gearbox*force+grit*force)*load
def comb(r,y,at,level):
    # Shoe entering the comb. Two roller contacts, then one light fin tick.
    put(y,at,whack(r,[131,239,388,605,978,1307],.054,r.uniform(.92,1.06),.37,100,2190,.007),level)
    put(y,at+.034+r.uniform(-.004,.003),whack(r,[225,346,552,1107,2109],.035,1,.38,170,2310,.003),.46*level)
    put(y,at+.061,whack(r,[548,994,1367,2711,3678],.018,1,.62,810,4650,.002),.2*level)
    grains(r,y,at+.003,.052,7,590,7880,.0012,.056*level)
def escalator():
    r=seed('escalator')
    # First 19 cm of travel then a locked rotor. All sections are independently cued.
    d=span('ESC_START')
    t=t_(d+.05)
    rate=smooth(t,.044,min(.31,d*.8))*(1+.015*drift(r,t,31))
    y=.19*motor(r,t,rate,True)
    y*=smooth(t,0,.067)*(.49+.55*rate)
    put(y,0,whack(r,[103,187,343,493,812,1009],.055,1,.33,160,1900,.007),.69)
    cabinet(r,y,.007,.66,.83,.93)
    put(y,3/ct.FPS,squeal(r,d*.58,427,.37),.20)
    comb(r,y,d*.48,.42)
    y+=.14*shift(t,42,115,.157)*smooth(t,.03,.26)
    out('esc_start',np.tanh(y*1.41))
    t=t_(span('ESC_JAM')+.088)
    y=.22*motor(r,t,.012+np.exp(-t/.024),True)
    y+=.32*air(r,t,66,315)*decay(t,.078,.003)
    y+=.29*tone(120,t)*smooth(t,.011,.109)
    y*=1-.47*smooth(t,.19,t[-1])
    put(y,0,whack(r,[75,137,183,221,349,563,938,2360],.116,.87,.36,100,1470,.012),1.78)
    cabinet(r,y,.001,1.56,.93,1.34)
    put(y,.019,grain('switch',.17959,.007,.071,.58,300,10300),.92)
    comb(r,y,2/ct.FPS,.79)
    for j in range(5):
        put(y,.092+j*.027+r.uniform(.002,.015),whack(r,[332,527,713,1194,1740],.021,1,.33),.51*.66**j)
    out('esc_jam',np.tanh(y*1.02))
    d=span('ESC_SLIP');t=t_(d+.026)
    import kinematics
    drag,first,bottom=kinematics.slip_profile(t)
    rate=.07+.44*drag
    y=.12*motor(r,t,rate,True)
    scrape=.15*air(r,t,520,2370)
    # Relay time is the mechanical release. The scrape rides measured
    # backward tread velocity until the unique trough at re-engagement.
    cabinet(r,y,.002,.69,.91,.63)
    put(scrape,first-.5/ct.FPS,squeal(r,d*.91,893,.26),.51)
    put(scrape,d*.51,squeal(r,d*.44,1567,.29),.15)
    y+=scrape*drag
    put(y,bottom-.55/ct.FPS,whack(r,[527,823,1376,2925],.017,1,.52),.46)
    out('esc_slip',np.tanh(y))
    # Pitch 0.40 m at 0.5 m/s. First crest after sixteen frames, limp every fourth step.
    dt=kinematics.drive_chain.pitch/ct.ESC_SPEED
    contacts=kinematics.table('ESC_RUN')
    limp=.31
    for id,upper,name in [('ESC_RUN',False,'esc_run'),('ESC_HEAD',True,'esc_head')]:
        d=span(id);t=t_(d);r=seed(name)
        rate=(.12+.88*smooth(t,.003,.334))*(1+.009*tone(limp,t)+.003*drift(r,t,52))
        y=(.149 if upper else .104)*motor(r,t,rate,upper)
        y*=1+.055*tone(limp,t)+.71*np.exp(-t/.62)
        y+=.048*air(r,t,140,760)*(.75+.21*tone(1/dt,t,.3))
        if upper:
            y+=.044*air(r,t,131,312)*(.68+.24*tone(1/dt,t))
            y+=.072*shift(t,275,389,.064)*decay(t,.31,.003)
            put(y,.001,whack(r,[141,267,432,709,1123],.066,.91,.34,137,1740,.007),.67)
        else:
            comb(r,y,0,1.22)
            put(y,.035,whack(r,[72,164,313,441,715,973],.078,1,.47,86,1700,.008),.94)
            put(y,.05,squeal(r,.24,492,.37),.12)
        for j,at in enumerate(contacts):
            if at>=d:break
            volume=r.uniform(.58,.86)*(1.27 if j%4==1 else 1)
            if upper:
                put(y,at+.122,whack(r,[117,272,394,458,784,1776],.048,.95,.23,120,2381,.004),volume*.49)
            else:
                comb(r,y,at,volume)
                if j%4==1:
                    put(y,at+.125,whack(r,[298,453,809,1311],.028,.96,.4,650,3750,.003),.29)
            # Intermediate smaller chain-pin clatter, minimally irregular.
            for k in range(1,5):
                put(y,at+dt*k/5+r.uniform(-.007,.007),whack(r,[205,345,583,1129],.023,1,.29,210,1850,.003),volume*r.uniform(.071,.28))
        out(name,np.tanh(y*1.24),body=upper)
    r=seed('rail')
    d=span('ESC_RAIL')
    t=t_(d);y=.35*air(r,t,183,1901)*(.51+.24*drift(r,t,5))
    put(y,0,squeal(r,.47*d,782,.27),.68)
    put(y,.39*d,squeal(r,.54*d,994,.22),.37)
    out('esc_rail',y)
def coin(r,y,at,gain=1):
    for i,sec in enumerate([0,.071,.133,.177,.203,.229]):
        put(y,at+sec,whack(r,[1874,3384,5719,6996,8652],.042,r.uniform(.93,1.1),.37,2209,12720,.0012),gain*.63**i)
    put(y,at+.076,whack(r,[268,571,913,1956],.039,1,.32),.62*gain)
def chip(r,d,f,duty,slide=0,vibrato=0):
    """Bandlimited pulse at a drifting hardware divider. No samples or external music."""
    t=t_(d)
    p=TAU*np.cumsum(f*(1+slide*np.exp(-t/.029)+vibrato*tone(6.12,t)))/SR
    y=sum(np.sin(n*p)*np.sin(pi*n*duty)/n for n in range(1,min(int(10100/f),18)))
    y*=.88+.12*drift(r,t,27)
    y*=np.exp(-1.32*t/d)
    y+=.026*air(r,t,450,3700)
    return fade(y,.0019,min(.039,d/4))
def arcade():
    # Six different short original ROM boot acknowledgements. None loops into the music.
    cells=[[(0,62,.084),(.103,69,.068),(.192,65,.104),(.348,74,.192)],
           [(0,74,.061),(.081,68,.092),(.287,70,.134)],
           [(0,54,.12),(.109,65,.052),(.173,68,.066),(.332,61,.153)],
           [(0,66,.13),(.227,62,.082),(.303,71,.135)],
           [(0,57,.075),(.083,69,.064),(.174,64,.212),(.496,67,.093)],
           [(0,71,.052),(.092,63,.073),(.227,68,.061),(.306,65,.114)]]
    for i,notes in enumerate(cells):
        name=f'arcade_{i:02d}';r=seed(name)
        t=t_(1.65);y=.14*inrush(r,t,1.21)
        relay(r,y,0,r.uniform(.91,1.26),.83)
        grains(r,y,.069,.24,19,2300,8940,.002,.037)
        coin(r,y,r.uniform(.055,.31),.43 if i%2==0 else .19)
        # Preserve the original timbre RNG. On the visible front pair,
        # the acknowledgement lands on the first full title raster (+8f).
        firing=r.uniform(.108,.37)
        start=8/ct.FPS if i<2 else firing
        for offset,n,d in notes:
            f=440*2**((n-69)/12)*(1+(i-2.3)*.004)
            put(y,start+offset,chip(r,d,f,[.23,.34,.48,.21,.27,.42][i],slide=r.uniform(-.09,.09)),r.uniform(.22,.37))
        out(name,band(y,90,5800))
    name='claw';r=seed(name)
    y=blank(1.36);relay(r,y,0,.87,1)
    coin(r,y,.14,.7)
    put(y,.073,squeal(r,.48,572,.144),.17)
    put(y,.533,whack(r,[265,418,825,1446],.047,1,.4),.68)
    out(name,y)
    # The little ride has a tired, narrow piezo and an intermittent key contact.
    r=seed('ride');t=t_(5.8);y=blank(5.8)
    phrase=[(0,64,1), (1,71,.5), (1.7,68,1), (3,66,1.36), (4.5,61,.75), (5.5,None,1), (7,64,.58), (7.68,63,.69), (8.7,68,1.37), (10.4,66,1)]
    for tick,n,d in phrase:
        at=.305+tick*.43
        if n is None:
            put(y,at,whack(r,[809,1293,2350],.009,1,.35),.09);continue
        f=432*2**((n-69)/12)*r.uniform(.989,1.011)
        put(y,at,chip(r,.362*d,f,.41,slide=-.027,vibrato=.013),r.uniform(.39,.66))
        put(y,at+.003,chip(r,.27*d,f*.5,.27,slide=.023,vibrato=.009),.143)
    relay(r,y,0,1.21,.42)
    out('rocket_tune',band(np.tanh(y),280,3390,3))
    # Bulb chaser relays follow the bulb sequence. Motor begins separately.
    r=seed('chaser');t=t_(span('ROCKET'));y=np.zeros_like(t)
    for k,at in enumerate(np.arange(0,t[-1],3/ct.FPS)):
        relay(r,y,at,r.uniform(1,1.4),r.uniform(.14,.27)*(.88 if k%3 else 1.36))
    out('chaser',y)
def rocker():
    import moving
    r=seed('gear');t=t_(span('ROCKET_MOTOR'))
    rot=moving.ride_phase(t)
    rate=(.08+.92*smooth(t,.009,.34))*(1+.081*np.sin(TAU*rot+.43)+.019*drift(r,t,38))
    y=.107*motor(r,t,rate)
    y*=.71+.34*np.sin(TAU*rot+.23)**2
    y+=.069*tone(183*rate,t)
    relay(r,y,0,.81,1.1)
    put(y,.043,whack(r,[127,236,533,884],.061,.95,.31,190,3129,.007),.83)
    crests,lows=moving.extremes(span('ROCKET_MOTOR'),ct.FPS)
    for j,at in enumerate(lows):
        put(y,at,whack(r,[161,258,372,526,917,1678],.060,1,.38,120,1570,.008),r.uniform(.53,.77))
        put(y,crests[j],squeal(r,r.uniform(.16,.31),r.uniform(397,541),.14),r.uniform(.09,.2))
        put(y,at+.031,whack(r,[470,881,1531,2243],.029,1,.41),.23)
    out('rocket_motor',np.tanh(y))
