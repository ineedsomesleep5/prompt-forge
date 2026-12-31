"""FREEFALL close sound, deep room, moving field of hanging glass and the final return to gravity."""
from acoustics import *
from sync_events import envelope

def layer(bus,a,b,key,off,level,speed=1.,pan=0.,lo=40,hi=15000,rise=.025,tail=.07,level_keys=None,width=.83,reverse=False):
    n=span(a,b)
    y=clip(key,off,n,speed,lo,hi,reverse)
    scale=db_line(a,b,level_keys) if level_keys is not None else 1.
    place(bus,at(a),y,level,pan,width,rise,tail,scale)

def opening(t):
    c=t.markers
    a,steel,crack=stereo(),stereo(),stereo()
    # Head inches from the chipped tip. One recognisable bright tap returns on the stop.
    front=t.pan(1,np.asarray(t.hero['hang'])+[0.,0.,12.])
    t.strike(a,'hero',2.1,'low_crystal',0.,1.83,-17.,1.011,front,340,8800,.00014,.28,1.)
    t.strike(a,'pin',2.14,'rattle',4.328,.075,-23.,.81,front,1200,9950,.0003,.018,1.2)
    for j,(f,key,off,gain,speed,pan) in enumerate([
        (13.5,'lamp',.42,-24.,.89,.47),(24.2,'tinkles',35.873,-25.,.83,-.29),
        (30.8,'lamp',.254,-23.,.93,-.48),(36.2,'rattle',1.668,-24.,.81,.29),
        (41.1,'stem',9.596,-21.,.94,-.24),(46.2,'lamp',.891,-25.,1.06,.63),
        (51.4,'crystal',.049,-22.,.71,.13)]):
        t.strike(a,'shiver %02d'%j,f,key,off,.61,gain,speed,pan,380,10200,.00035,.10,1.)
    layer(a,26,61,'chandelier',9.36,-35.,1.04,-.2,1750,10000,.29,.28,[(26,-13),(46,3),(56,0),(61,-13)])
    layer(a,32,57,'lamp',.02,-35.,.68,.31,1800,9000,.22,.19)
    layer(a,41,63,'swish',.4,-31.,1.8,line(41,span(41,63),[(41,-.14),(63,.18)]),90,3400,.25,.09)
    a=hall(a,.21,1.63,6800,.91)
    # Steel under load. A contact mic on a working steel stay provides the grain.
    layer(steel,3,97,'wire',25.2,-29.,.75,0.,29,241,.63,.09,[(3,-11),(49,-5),(72,1),(88,4),(94,0),(97,-3)])
    layer(steel,40,96.7,'wire',.45,-29.,.61,-.04,58,1340,.31,.08,[(40,-8),(65,0),(86,1),(94,-7)])
    layer(steel,52,96.3,'metal',87.2,-38.,.33,.24,202,1420,.69,.13,[(52,-10),(86,0),(95,4)])
    for j,(pitch,pan,gain) in enumerate([(1.08,-.13,-14.),(.91,.10,-13.),(.72,-.035,-12.2)],1):
        f=c['ping'+str(j)]
        t.strike(steel,'strand %d'%j,f,'drop',29.255,.48,gain,pitch,pan,104,8000,.00032,.08,2.1,.34)
        t.strike(steel,'strand core',f+.045,'wire',13.616,.35,gain-4,.78*pitch,pan,120,5700,.0006,.056,2.3)
        t.strike(steel,'strand pluck',f,'snap',2.281,.107,gain-6,.77*pitch,pan,260,8900,.0002,.018,1.1)
    steel=duck(hall(steel,.29,1.5,4330,.9),[(1,0.),(87,0.),(93,-6.),(96,-30.),(97,-55.)])
    f=c['snap']
    # Compact front and recoil, with the theatre sucked away almost immediately.
    t.strike(crack,'snap',f,'snap',10.215,.252,-6.,.91,-.02,62,15700,.00022,.056)
    t.strike(crack,'snap cable',f,'drop',28.213,.29,-10.,.57,.04,105,7100,.0004,.08,1.)
    t.strike(crack,'snap steel',f+.07,'clang',.038,.24,-14.,.59,-.13,260,14000,.0009,.072,2.3)
    t.strike(crack,'snap edge',f,'snap',20.696,.20,-13.,.82,-.03,340,14090,.00017,.06)
    t.strike(crack,'snap body',f+.03,'clunk',.310,.51,-10.,.68,-.015,35,440,.0012,.13,2.)
    layer(crack,97.1,104.4,'wire',1.481,-30.,1.1,
          line(97.1,span(97.1,104.4),[(97.1,0.),(104.4,.55)]),100,2800,.008,.12)
    crack=duck(hall(crack,.36,1.8,6350),[(97,0),(100,0),(103,-7),(106,-34),(110,-65)])
    return a,steel,crack

def flight(t):
    glass,wind,rush=stereo(),stereo(),stereo()
    c=t.markers
    # Silence after shock, then the low air column in the centre opens up.
    a,b=110,447
    n=span(a,b)
    v=t.field(a,n,'speed')
    rot=t.field(a,n,'turn')
    r=t.field(a,n,'multiplier')
    weight=t.field(a,n,'clock')
    v=np.clip(v+.36*rot,0.,4.)
    gain=db_line(a,b,[(110,-24),(142,-7),(168,-3),(222,-2),(242,0),(266,-3),(326,0),
                       (343,-3),(354,-10),(374,-3),(401,1),(435,4),(444,-2),(447,-22)])
    # Physical drop and speed of the listener shape wind, slow rushes and close lateral movement.
    pan=np.interp(a+np.arange(n)/SPF,FILM_FRAMES,t.right[:,1]).astype('f')
    for k,off,db,speed,p,lo,hi,width in [
       ('wire',25.3,-30.,.45+.24*r,-.08*pan,34,121,.42),
       ('chandelier',9.1,-35.,.37+.14*r,.12*pan,39,480,.88),
       ('debris',32.,-33.,.59+.09*v,-.23*pan,80,820,1.05),
       ('metal',54.7,-44.,.12+.13*r,.15*pan,290,1300,.72)]:
        y=clip(k,off,n,speed,lo,hi)
        place(wind,at(a),y,db,p,width,.34,.07,gain*(.47+.28*v+.18*weight))
    for start,end,off,db,p in [(123,180,.05,-36.,-.21),(154,237,.44,-34.,.23),(253,332,.84,-35.,-.35),
                                  (297,360,1.18,-33.,.28),(350,408,.3,-33.,-.16),(390,447,.02,-30.,.11)]:
        speed=t.field(start,span(start,end),'speed')
        layer(wind,start,end,'swish',off,db,.73+np.minimum(speed,3.)*.22,p,75,3200,.67,.32)
    # One undercurrent uses the actual physical clock. Separate grains retain upper partials.
    for off,k,start,end,db,p,high in [
        (.195,'lamp',134,316,-32.,-.38,1650),(.344,'glass',158,330,-33.,.23,1650),
        (1.514,'rattle',175,342,-33.,-.16,1740)]:
        layer(glass,start,end,k,off,db-6.,t.timing(start,span(start,end)),p,89,high,.58,.73,
              [(start,0),(222,-1),(230,-10),(236,-20),(254,-19),(260,-3),(266,0)])
    rng=np.random.default_rng(301219)
    pool=[('lamp',.255),('lamp',.42),('lamp',.893),('lamp',1.25),('lamp',1.414),
          ('tinkles',35.873),('rattle',5.764),('rattle',1.665),('rattle',8.423),('crystal',1.561),
          ('stem',11.587),('stem',6.797),('stem',2.166)]
    # Sample the actual visible bead field around the camera when available.
    glints=[]
    if hasattr(t,'glints'):glints=t.glints
    if not glints:
        for f in np.sort(rng.uniform(131,344,101)):
            start=max(124.,f-rng.uniform(.5,2.6))
            direction=np.sign(rng.random()-.5)
            end=direction*rng.uniform(.25,.92)
            glints.append((start,f,end*.63,end,rng.uniform(-9.,1.)))
    for j,(f,near,pl,pr,gain) in enumerate(glints):
        k,off=pool[j%len(pool)]
        duration=rng.uniform(.29,.94)
        count=ns(duration)
        speed=t.timing(f,count,rng.uniform(.63,1.54),rng.uniform(.29,.58))
        speed=np.exp(.60*np.log(speed[0])+.40*np.log(speed))
        p=line(f,count,[(f,pl),(max(f+.1,near),pr*.81),(f+duration*24,pr)],True)
        db=-28.+gain+float(np.interp(f,[125,152,209,230,243,257,283,316,334,348],[-8,-2,1,0,-6,-2,1,2,-1,-7]))
        t.strike(glass,'free glint',f,k,off,duration,db,speed,p,225,8750,.002,.12,1.45,.38,False)
    f=c['chip']
    t.strike(glass,'chipping corner',f,'crystal',.049,.82,-17.8,t.timing(f,ns(.82),1.18,.32),t.chip_pan,260,7500)
    t.strike(glass,'chipping flecks',f+.24,'shatter',.337,.78,-22.,t.timing(f+.24,ns(.78),1.6,.57),t.chip_pan*.79,480,6200)
    # Cable cutting through the window of quicker time. The spike comes from rate(), not a fixed pitch.
    a,b=c['breath'],c['breath_end']
    n=span(a,b)
    speed=t.timing(a,n)
    velocity=t.field(a,n,'speed')
    energy=1.95*(speed**.9)*(.52+.145*velocity)
    sweep=line(a,n,[(a,-.48),(242,.02),(b,.57)],True)
    for key,off,le,s,p,lo,hi in [('swish',.36,-20.,1.0+speed*2.6,sweep,42,3600),('wire',13.42,-22.,.3+speed*1.22,sweep*.61,76,4100),
         ('chandelier',11.33,-24.,.62+speed*1.42,-.43*sweep,660,11000),('lamp',.068,-25.,speed*1.08,-sweep,330,9000),
         ('metal',91.9,-36.,.19+speed*.28,sweep,290,2300),('debris',18.,-25.,.65+speed*1.35,-sweep*.7,124,5200)]:
        place(rush,at(a),clip(key,off,n,s,lo,hi),le,p,.9,.103,.142,energy)
    if 'shudder' in c:
        # A single scrape from a shaken crystal lamp pulses out of the faster air.
        f=c['shudder']
        n=ns(.37)
        t.strike(rush,'shudder',f,'rattle',5.622,.37,-11.5,
                 t.timing(f,n,1.23,.40),line(f,n,[(f,-.43),(f+7,.36)]),325,8800,.00045,.059,1.46)
    return hall(wind,.18,2.32,3750),hall(glass,.43,2.5,6450),hall(rush,.27,1.56,4100)

def score(t):
    """Original four-note figure and distant piano resonance. No repeated loop."""
    music=stereo()
    # A rising fourth, major second and a falling fifth, then the figure seems to dissolve.
    for f,key,semi,d,peak,pan,attack in [(124,'Ds4v3',-1,5.6,-23.,-.14,.036),(173,'Fs4v3',1,4.8,-21.,.085,.042),
              (212,'A4v3',0,4.9,-24.,.22,.027),(265,'Ds4v3',-1,5.,-21.,-.045,.039),
              (309,'A3v3',1,5.1,-24.,.13,.094),(350,'Fs4v3',1,4.3,-24.,-.1,.21),
              (385,'A4v3',0,2.43,-25.,.14,.32)]:
        t.strike(music,'piano',f,key,.004,d,peak,2**(semi/12.),pan,110,2040,attack,.95,0.,.75,False)
    for f,k,semi,d,peak,pan in [(119,'C2v3',2,7.9,-23.5,-.08),(150,'A2v3',0,5.7,-27.,.08),
                (255,'Ds3v3',-1,6.7,-25.5,.09),(288,'A2v3',1,5.6,-26.,-.13),(332,'Fs3v3',1,4.55,-25.,.08)]:
        t.strike(music,'felt strings',f,k,.05,d,peak,2**(semi/12.),pan,42,550,.92,1.13,0.,.62,False)
    return duck(hall(music,.80,3.3,3340,1.27),[(1,0),(405,0),(430,-8),(443,-39),(447,-70)])


def underneath(t):
    pressure,lead=stereo(),stereo()
    c=t.markers
    # Tilt through the gap. The turn controls the direction of the front air.
    a,b=329,378
    n=span(a,b)
    p=t.field(a,n,'turn')
    vel=t.field(a,n,'speed')
    gust=clip('swish',.5,n,.75+.20*p+.21*vel,45,2500)
    place(pressure,at(a),gust,-27.,line(a,n,[(329,-.34),(345,.29),(378,.05)]),.84,.23,.5,.24+.42*p)
    # Pressure under the brass. Low strings and the stay slowly form one chord.
    a,b=c['finial'],447
    n=span(a,b)
    pos=t.field(a,n,'clock')
    closing=np.clip((pos-pos[0])/(fc.T_HIT-pos[0]),0.,1.)
    shape=db_line(a,b,[(341,-19.),(358,-11.),(381,-4.),(405,-2.),(421,-.5),(441,2.),(445,1.),(447,-38.)])
    for key,off,level,speed,pan,lo,hi in [
        ('C2v3',.07,-24.,2**(2/12),-.07,38,320),('A2v3',.012,-28.,1.,.094,67,530),
        ('Ds3v3',.024,-31.,2**(-1/12),-.09,137,910),('wire',25.4,-24.,.67+closing*.48,.02,34,175),
        ('chandelier',9.3,-28.,.46+closing*.22,.08,41,355),('debris',31.7,-32.,.58+closing*.39,-.10,130,1740)]:
        y=clip(key,off,n,speed,lo,hi)
        # Keep the resonance of the held piano, leave the felt attack behind.
        place(pressure,at(a),y,level,pan,.57,.58,.068,shape)
    layer(pressure,383,447,'metal',76.,-39.,line(383,span(383,447),[(383,.104),(425,.21),(447,.36)],True),
            -.21,108,1750,.72,.11,[(383,-12),(421,-3),(442,3),(447,-12)])
    # First the overhead cable, then the visible rim of the bowl.
    f=c['power']
    source=t.evidence.get('power',(f,0.,1.))[1]
    arc=t.arc_pan
    t.strike(lead,'power cable tear',f,'arc',1.653,.57,-16.,.67,arc,650,9200,.0005,.12)
    t.strike(lead,'power snap',f,'snap',20.697,.24,-18.,.56,source,170,4800,.00045,.11)
    layer(lead,f+.1,f+18,'arc',.2,-32.,.74,line(f+.1,span(f+.1,f+18),[(f,source),(f+3,arc),(f+18,arc*.69)]),700,11000,.007,.21)
    return duck(hall(pressure,.19,2.4,3000)+hall(lead,.54,2.5,6300),
                [(1,0.),(443,0.),(446,-6.),(447,-43.),(448,-72.)])

def fracture(t):
    touch,rim,lights,hang=stereo(),stereo(),stereo(),stereo()
    c=t.markers
    # One pure, very close note. The same resonance as the first drop, a fifth higher.
    f=c['touch']
    p=t.pan(f,[0.,0.,.11])
    t.strike(touch,'touch',f,'low_crystal',0.,1.46,-9.,1.498,p,265,11090,.00008,.23)
    if 'star' in c:
        # A whisper of fracture on the attack, before the brass can obscure the clear fifth.
        t.strike(touch,'star fracture',c['star'],'shatter',.337,.34,-31.,.66,p,920,7000,.00028,.08,2.3)
    touch=hall(touch,.42,2.68,6950,1.05)
    # Start below the grain of the stage, then move up the metal. A physical-speed
    # layer is reinforced by a clearer upper register of fore- and background shards.
    a,b=451,544
    n=span(a,b)
    for k,off,lev,slope,mul,p,lo,hi in [
            ('glass',.35,-30.,1.,1.,-.13,40,2000),('shatter',.3365,-31.,1.,1.,.22,60,2800),
            ('lamp',.24,-32.,.43,1.18,.48,173,4700),('debris',15.16,-27.,.49,.93,-.36,33,5500),
            ('timber',15.55,-27.,.43,1.08,.06,32,420),('clang',.02,-35.,.26,.68,-.48,132,4880),
            ('chandelier',10.9,-28.,.32,.82,.14,35,1310)]:
        speed=t.timing(a,n,mul,slope)
        if slope<1.:speed=np.maximum(.185,speed)
        layer(rim,a,b,k,off,lev,speed,p,lo,hi,.36,.46,
              [(451,-17),(464,-5),(474,-2),(491,1),(515,-1),(526,-6),(534,-24),(540,-35)])
    t.strike(rim,'stage compression',c.get('break',452),'wood',.051,.86,-12.,.49,0.,28,640,.008,.28)
    t.strike(rim,'first crack',454,'snap',20.695,.81,-16.,.21,p,145,4800,.001,.21)
    ribs=[(f,-17.5+g*5.,p) for f,p,g,_ in t.ring_hits] or [
                    (461,-12.,-.14),(473,-14.,.15),(493,-14.,-.19),(508,-16.,.23)]
    for j,(f,db,pan) in enumerate(ribs):
        t.strike(rim,'rib buckle %d'%j,f,'clunk',.323,1.20,db,.36+.04*j,pan,34,715,.004,.30,1.)
        t.strike(rim,'ring %d'%j,f+.56,'drop',[17.714,2.423,29.257,13.059][j%4],.91,db-3,
                 .24+.022*j,pan*.9,78,1180,.001,.28,1.)
    rng=np.random.default_rng(2601)
    # Each lamp has a distinct point on screen. Lamp glass goes with the cold crack of the filament.
    for j,(f,xyz) in enumerate(t.lamps):
        p=t.pan(f,xyz,.88)
        key,offset=[('shatter',.337),('rattle',5.764),('lamp',.254),('glass',.349),('snap',2.281)][j%5]
        dur=rng.uniform(.28,.84)
        gain=rng.uniform(-34.,-23.)+np.interp(f,[452,471,490,510,520],[-3,0,1,-1,-5])
        speed=t.timing(f,ns(dur),rng.uniform(.76,1.45),rng.uniform(.43,.63))
        t.strike(lights,'lamp %02d'%j,f,key,offset,dur,gain,speed,p,240,7400,.00065,.1,1.2,.59)
        if j%6==0:t.strike(lights,'filament',f+.08,'arc',.782,.15,gain-4,.58,p,830,8200,.0005,.03,2.,.4,False)
    for j in range(85):
        f=rng.uniform(466.,535.)
        side=rng.choice([-1.,1.])
        pan=side*rng.uniform(.52,.96)
        p0=pan*rng.uniform(.06,.37)
        dur=rng.uniform(.17,.68)
        pp=line(f,ns(dur),[(f,p0),(f+24*dur,pan)],True)
        key,off=[('rattle',5.626),('lamp',.42),('glass',.619),('lamp',.251),('tinkles',35.874),('shatter',.579)][j%6]
        speed=t.timing(f,len(pp),rng.uniform(.67,1.66),rng.uniform(.24,.56))
        speed=.78*speed[0]+.22*speed
        t.strike(lights,'flying splinter',f,key,off,dur,rng.uniform(-36.,-24.),speed,pp,320,10400,.002,.09,1.18,.53,False)
    if t.envelope:
        lights[at(450):at(540)]*=envelope(t,450,540,'breaking_kg')[:,None]
    rim=hall(rim,.35,3.05,4450,1.23)
    lights=hall(lights,.43,2.67,6900,1.06)
    dip=[(1,0.),(518,0.),(527,-3.),(534,-9.),(539,-26.),(542,-47.),(556,-66.)]
    # A partial already present in the burst survives alone. Use the tail of a struck
    # glass, time-dilated from a single recorded note. No synthesized tone or noise.
    a,b=518,618
    n=span(a,b)
    y=clip('stem',6.805,n,.305,950,3900)
    filtered=signal.sosfilt(signal.butter(6,[1770,1960],fs=SR,output='sos',btype='bandpass'),y[:,0])
    y=np.repeat(filtered.astype('f')[:,None],2,axis=1)
    # Slow gain riding so the decaying overtone doesn't simply disappear in the hold.
    amp_rms=np.sqrt(np.maximum(ndimage.uniform_filter1d(np.mean(y*y,axis=1),ns(.14)),2.e-10))
    y*=np.minimum(34.,np.percentile(amp_rms,45)/np.maximum(amp_rms,1.e-6))[:,None]
    place(hang,at(a),y,-43.,line(a,n,[(518,-.16),(568,.01),(618,.14)],True),.29,.53,.36,
          db_line(a,b,[(518,-13),(535,3),(548,0),(574,-3),(597,-7),(613,-14)]))
    return touch,duck(rim,dip),duck(lights,dip),hall(hang,.15,2.67,4300,1.09)

def release(t):
    c=t.markers
    rush,mass,rain,tail=stereo(),stereo(),stereo(),stereo()
    a,b=c['resume'],640
    n=span(a,b)
    speed=t.timing(a,n)
    energy=db_line(a,b,[(a,-31.),(616,-18.),(620,-8.),(623,0.),(634,-2.),(640,-10.)])
    layer(rush,611.3,624,'debris',18.77,-24.,1.31,-.11,171,7200,.39,.076,reverse=True)
    layer(rush,612,642,'swish',.13,-22.,1.88,.04,52,930,.31,.38)
    for k,off,lev,ratio,p,lo,hi in [
        ('debris',15.17,-20.,1.,-.10,58,9500),('lamp',.249,-24.,1.,-.56,780,10800),
        ('rattle',5.57,-23.,.91,.44,580,10700),('timber',15.54,-19.,.76,.09,35,2000),
        ('glass',.306,-22.,.78,.12,71,10000),('shatter',.302,-24.,1.,-.27,86,13400)]:
        clock=speed if k in ('glass','debris','shatter') else speed**.42
        y=clip(k,off,n,clock*ratio,lo,hi)
        place(rush,at(a),y,lev,p,.86,.038,.16,energy)
    # Bass load, hard wood, then the two sides of the brass skeleton hit in succession.
    for f,name,k,off,d,gain,pitch,pan,lo,hi in [
        (c.get('debris',617),'first debris','wood',.056,.83,-12.,.59,-.14,30,1470),
        (621,'collapse','clunk',.322,1.18,-9.,.66,.025,31,720),
        (621.5,'shower','glass',.351,.93,-11.,1.,-.25,350,14400),
        (623,'burst','shatter',.336,.85,-12.,.85,.25,370,14700),
        (c['rock'],'frame rocks','drop',29.257,.86,-17. if c['rock']<620 else -12.,.55,t.evidence.get('rock',(0.,.20,0.))[1],117,5600),
        (c.get('load',c['rock']+1),'wood contact','wood',.057,.82,-9.6,.87,.06,30,1210),
        (c.get('brass',c.get('load',c['rock'])+4.3),'brass','clang',.038,.93,-15.,.82,.30,130,5500),
        (635,'counterweight','clunk',.322,.81,-14.,.77,.23,55,810),
        (636,'last ring','drop',31.743,.77,-17.,.59,-.25,95,4630)]:
        t.strike(mass,name,f,k,off,d,gain,pitch,pan,lo,hi,.00039,.19,1.)
    for j,(f,p,g,voice) in enumerate(t.clatters):
        # Early clatters sound muffled as the clock starts to move. The centre of
        # the stage gets the first strong hit, then the distant crown tips away.
        key,off=[('drop',17.714),('clang',.038),('wood',.057),('clunk',.322)][j%4]
        db=-26.+7.*g+np.interp(f,[612,620,635,648],[-9.,.0,.0,-4.])
        t.strike(mass,voice,f,key,off,.54,db,.52+.042*(j%4),p,61,3800,.00034,.126,1.45)
    if 'tip' in c:
        f,p,g=t.evidence['tip']
        t.strike(mass,'frame tips',f,'clunk',.322,.82,-19.,.64,p,39,930,.00045,.21,1.7)
    rng=np.random.default_rng(2400)
    pool=[('glass',.351),('shatter',.337),('lamp',.253),('bottles',3.841),('rattle',8.425),('rattle',5.623),('glass',.52)]
    rain_hits=t.cloud
    if not rain_hits:
        fallback=t.rain or [(rng.triangular(618.,625.,648.),rng.uniform(-.90,.90),0.) for _ in range(114)]
        rain_hits=[(f,p,.2,'rain') for f,p,_ in fallback]
    for j,(f,pan,strength,voice) in enumerate(rain_hits):
        key,off=pool[j%len(pool)]
        dur=rng.uniform(.146,.44)
        gain=rng.uniform(-32.,-25.)+np.clip(8.*np.log10(max(.01,strength)/.22),-3.,6.)
        gain+=np.interp(f,[615,624,634,648,672,690,704],[-3.,3.,2.,-6.,-10.,-18.,-22.])
        speed=t.timing(f,ns(dur),rng.uniform(.52,1.45),.62)
        t.strike(rain,voice,f,key,off,dur,gain,np.maximum(.28,speed),pan,
                 420,13300,.00045,.052,.9,.61,bool(t.cloud))
    if t.envelope:
        rain[at(620):at(685)]*=envelope(t,620,685,'landing_kg_m_s')[:,None]
    layer(rain,622,647,'debris',18.38,-25.,.88,.09,87,6900,.022,.26,[(622,-5),(626,0),(632,-1),(640,-9),(647,-18)])
    # A handful of widely spaced aftershocks on the floor. Long, receding reflections.
    aftershocks=[(640,'glass',.615,.68,.72,-23.),(644,'rattle',8.423,.81,-.65,-21.),
         (647,'lamp',.42,.96,.57,-25.),(651,'bottles',3.842,1.1,-.46,-24.),
         (655,'glass',1.35,1.07,.62,-25.),(662,'lamp',.254,.83,-.72,-25.),
         (669,'glass',.617,.89,.46,-28.),(679,'rattle',4.33,1.2,-.54,-32.)]
    for j,(f,p,g,voice) in enumerate(t.late):
        key,off=[('rattle',4.33),('lamp',.254),('glass',.617)][j%3]
        t.strike(tail,voice,f,key,off,.23,-36.+5.*g,.82+.032*j,p,510,9600,.00045,.062,1.4)
    for j,(f,k,off,pitch,pan,db) in enumerate(aftershocks if not t.events else []):
        if j<len(t.ticks):
            f,pan,offset=t.ticks[j]
            db+=offset*.45
        t.strike(tail,'settling pieces %d'%j,f,k,off,.35,db,pitch,pan,330,8250,.00046,.075,1.5,.48)
    layer(tail,632,665,'glass',1.28,-36.,.73,-.28,290,9100,.05,.32,[(632,-6),(642,0),(665,-13)])
    return hall(mass,.62,3.72,5580,1.42),hall(rush,.49,3.59,4550,1.38),hall(rain,.55,2.95,6790,1.15),hall(tail,.44,2.5,4100)

def last_drop(t):
    hero,room=stereo(),stereo()
    c=t.markers
    target=t.pan(685,np.array(t.hero['rest']))
    contacts=t.hits or [(c['bounce'],.22),(c['bounce']+3.5,.18),(c['skid'],.11)]
    motion=contacts+[(c['spin'],contacts[-1][1]*.82),(c['stop'],target)]
    t.strike(hero,'enters',c['enter'],'rattle',4.326,.22,-21.,.78,.33,610,9200,.0006,.04,1.4)
    for j,(f,p) in enumerate(contacts):
        t.strike(hero,'last drop bounce %s'%j,f,'stem',[9.596,11.586,9.596,6.797,2.166][j%5],.38,[-22.,-17.6,-17.5,-19.,-19.7][min(j,4)],.98,p,610,10300,.00032,.09,2.8,.33)
        t.strike(hero,'board',f,'wood',.056,.12,-20.-j*.87,1.5,p,117,2750,.0006,.03,1.,.64)
    a,b=c['skid'],c['stop']
    n=span(a,b)
    if t.events:t.strike(hero,'skid',a,'roll',.59,.13,-25.,1.23,contacts[-1][1],175,4300,.00061,.025,1.2)
    slope=line(a,n,[(a,1.32),(c['spin'],.95),(b,.46)],True)
    layer(hero,a,b,'roll',.59,-29.5,slope,line(a,n,motion,True),138,4800,.012,.08,
          [(a,-3),(a+2,1),(c['spin'],-2),(b,-12)])
    # The flat and the tip alternate on the scuffed board. Shorter and quieter as the
    # wobble dies, then the original pin sound, very close.
    for j,u in enumerate([0.,.22,.40,.55,.68,.79,.88,.945]):
        f=c['spin']+(c['stop']-c['spin'])*u
        p=np.interp(f,*zip(*motion))
        k,off=('rattle',4.33) if j%2==0 else ('glass',1.346)
        t.strike(hero,'spin %s'%j,f,k,off,.081,-23.-u*8.,.89+.16*u,p,600,7650,.00038,.027,1.7,.42)
    t.strike(hero,'stop',c['stop'],'low_crystal',0.,.9,-24.,1.011,target,280,7300,.00017,.26,3.7,.35)
    t.strike(hero,'tip at rest',c['stop'],'rattle',4.33,.086,-23.,.82,target,650,7400,.00042,.04,2.)
    # House already there before we notice it. Final bulb hum reuses the opening light.
    for a,b,lev in [(1,104,-47.),(108,536,-51.),(532,614,-62.),(612,721,-47.)]:
        layer(room,a,b,'buzz',10.+a*.03,lev,.5,.14,37,580,.18,.14)
        layer(room,a,b,'swish',.32,lev-3.,min(1.,3.53/(float(T(b)-T(a)))),.08,67,1340,.15,.14)
    layer(room,639,721,'transformer',3.1,-46.,1.,.39,93,1070,.84,.18)
    return hall(hero,.17,1.86,5700),room
