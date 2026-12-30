"""Program feed and the anonymous background of the wet building."""
from space import *
from score import DIR as MUSIC
from scipy import ndimage

def play(stage):
    e=stage.events
    rng=np.random.default_rng(200683)
    first,sag,stop=stage.cue['music']
    a,b=stage.cue['hero']
    esc=stage.cue['escalator'][0]
    close=stage.cue['table'][0]
    shutdown=stage.cue['shutdown'][0]
    # Make space for the shop reveals, jam, and secondary breaker.
    cues=lambda name:ct.t(e[name]['frame'])
    tv=cues('TV')
    opening=[(first,.8),(first+2.9,1.65),(cues('RECORD')-.1,-.2),
        (tv-.24,-2.2),(tv+.99,-2.8),(stage.cue['fashion'][0],-.6),
        (cues('ARCADE')+.33,-3.1),(esc-.75,-3.6)]
    shape=ride(opening+[(esc+.14,-6.4),(cues('ESC_JAM'),-8.3),(cues('ESC_RUN')+.83,-7.8),
        (a-2.10,-5.7),(a-.8,.0),(a+.36,5.8),(b-.74,5.6),(b+.14,.1),
        (b+2.4,-1.9),(close-2,-4.7),(close+1.1,-6.8),(shutdown-.34,-8.8),
        (shutdown+.48,-10),(sag-.57,-9.5),(sag+.49,-7.8),(stop,-14.5)])
    speakers=stage.raw['speakers']
    feeds=[snd(MUSIC/f'pa_{i}.wav') for i in range(4)]
    torn=snd(MUSIC/'torn.wav')
    bad=stage.raw.get('blown_speaker',speakers[min(3,len(speakers)-1)])
    if isinstance(bad,int):bad=speakers[bad]
    for i,pos in enumerate(speakers):
        wall=pos[0]>=ct.FOOD_X[0]
        broken=np.linalg.norm(np.asarray(bad)-pos)<.11
        idx=3 if wall else (1 if broken else [0,2,1,0,1,2,0][i%7])
        src=feeds[idx]
        level=rng.uniform(-2.1,1.8)+(-3.65 if wall else 0.)
        if broken:
            d=np.linalg.norm(stage.xyz-np.asarray(pos),axis=1)
            # Only the loose corner of one cone is audibly damaged.
            chafe=.64*(1-ramp(d,5.,10.7))
            src=src+ampframes(chafe)*torn
        begin=e['MUSIC_START']['frame']
        end=e['MUSIC_STOP']['frame']
        stage.route('MUSIC_START','pa',src[(begin-1)*SPF:(end-1)*SPF],begin,pos,
            level=level+shape,room=.70,radius=1.76,pa=True,ceiling=not wall,
            extra_ms=.15+rng.uniform(.0,.85),reference='music/pa_'+str(idx)+'.wav'+(' + torn.wav' if broken else ''),
            lane='pa')
    early=stage.direct['pa']
    wet=stage.convolve('pa')
    # The high shelves open with the full perspective. In the food court what
    # survives of the distant speakers is predominantly midband and reflected.
    wide=ride([(a-2,0),(a+.40,1),(b-.4,1),(b+2,0)])
    narrow=ride([(b,0),(b+3,.48),(close,1)])
    y=early+wet*ampframes(.96+.40*wide+.18*narrow)[:,None]
    # Slow distance trim preserves local rises under individual speakers and
    # never normalises silence or a power-down.
    en=np.sqrt(np.mean(y.reshape(ct.F_END,SPF,2).astype(float)**2,axis=(1,2)))
    active=(FRAME_SEC>first+2.5)&(FRAME_SEC<sag-.25)
    levels=db(en)-shape
    target=np.interp(FRAME_SEC,FRAME_SEC[active],levels[active])
    trim=np.clip(-25.-gaussian_filter1d(target,ct.FPS*1.14),-8.6,9.5)
    y*=ampframes(amp(trim))[:,None]
    dark=filt(y,1740,n=1)
    dull=ampframes(.03+.54*narrow-.135*wide)
    y=dark+(y-dark)*(1-dull[:,None])
    # Very weak reflective return from either side of the upper void.
    rear=band(y,302,4460)
    add(y[:,0],.0515,rear[:,1]*ampframes(.078+.102*wide))
    add(y[:,1],.0689,rear[:,0]*ampframes(.085+.095*wide))
    return y

def environment(stage):
    rng=np.random.default_rng(862865)
    t=length(SECONDS)
    def noise(n=N):return rng.standard_normal(n,dtype=F)
    def mod(seconds,scale=1.):
        steps=int(np.ceil(SECONDS/seconds))
        xx=np.linspace(0,SECONDS,steps+1)
        return np.interp(t,xx,rng.uniform(-scale,scale,steps+1)).astype(F)
    a,b=stage.cue['hero']
    close=stage.cue['table'][0]
    shut=stage.cue['shutdown'][0]
    start,sag,stop=stage.cue['music']
    # No tonal drone under the clock. Wide correlated pressure fluctuation
    # plus two independent bands of light, uneven upper ventilation noise.
    shared=norm(band(noise(),44,193),-48.7)*(1+mod(2.1,.16))
    side=norm(band(noise(),122,630),-55.9)*(1+mod(1.62,.17))
    bed=np.zeros((N,2),F)
    for i in range(2):
        bed[:,i]=shared+(side if i==0 else -side)
        bed[:,i]+=norm(band(noise(),72,337),-55.8)
        bed[:,i]+=norm(band(noise(),284,2320),-64.6)*(1+mod(.54,.16))
    # Distant, slowly passing tyre wash, never a recognisable vehicle.
    for idx in range(4):
        center=rng.uniform(-6,SECONDS+6)
        radius=rng.uniform(3.1,7.7)
        u=(t-center)/radius
        path=1/(1+u*u)
        z=norm(band(noise(),71,205),-54)+norm(band(noise(),408,1190),-65.6)
        z+=norm(band(noise(),147,161),-62.7)
        pan=np.tanh(u)*rng.uniform(-.65,.65)
        bed[:,0]+=z*path*np.sqrt(1-pan)
        bed[:,1]+=z*path*np.sqrt(1+pan)
    # Roof gusts over holes plus occasional edge resonance, completely
    # independent between panes, strongest at the court and the cup.
    holes=stage.raw.get('roof_holes',[])
    for i,p in enumerate(holes):
        vel=.54+mod(1.49,.31)+mod(.23,.055)
        swish=norm(band(noise(),257,1300),-40.2)*vel
        swish+=norm(band(noise(),1110,4760),-49.7)*vel**2
        f=rng.uniform(507,1350)
        resonance=signal.iirpeak(f,18,fs=FS)
        edge=signal.lfilter(*resonance,noise())
        swish+=norm(edge,-49.3)*ramp(vel,.59,.83)
        stage.route('ROOF_WIND','air',fade(swish,.11,.24),1,p,room=.86,reference='building.py')
    # Timber and the skylight frame cool down unevenly. Place quiet stress
    # releases in the gaps after existing drip tails, never on a hero hit.
    if holes:
        for i,key in enumerate(('DRIP_03','DRIP_07','DRIP_11')):
            t0=stage.events[key]['frame']+round(ct.FPS*rng.uniform(.45,.99))
            dt=length(1.1); x=np.zeros_like(dt)
            for pulse in np.sort(rng.uniform(0,.4,rng.integers(6,13))):
                k=length(.40); f=rng.uniform(159,326)
                flex=sum((1./(j+1))*np.sin(TAU*f*r*k)*np.exp(-k*(10+9*j)) for j,r in enumerate([1.,1.84,3.12,4.97]))
                knot=flex+band(noise(len(k)),641,3140)*np.exp(-k*74)
                add(x,pulse,fade(knot,.001,.07),rng.uniform(.12,1.))
            p=holes[0 if i==0 else -1]
            stage.route('BUILDING_SETTLE','air',norm(x,-34),t0,p,room=1.2,reference='building.py')
    # The handler and local diffusers spin up unevenly across the building.
    for i,key in enumerate(['HVAC']+[k for k in stage.events if k.startswith('VENT_')]):
        event=stage.events[key]
        begin=ct.t(event['frame']); end=ct.t(event['end'])
        t0=t-begin
        power=ramp(t0,0,rng.uniform(2.88,5.33))*(1-ramp(t,end,end+rng.uniform(1.1,1.79)))
        flow=power*(1.+mod(1.46,.052))
        shaft=rng.uniform(9.1,13.9)
        phase=TAU*(np.cumsum(power*(1+mod(.38,.0019)))*shaft/FS)
        low=norm(band(noise(),54,226),-39.9)
        duct=norm(band(noise(),186,855),-43.6)
        air=norm(band(noise(),675,3320),-52.)
        ripple=(.991+.047*np.sin(phase)+.018*np.sin(phase*5))
        rotor=.0036*np.sin(phase*6)+.00131*np.sin(phase*12+.6)+.001*np.sin(phase*18-.4)
        source=((low+duct+air)*ripple+rotor)*flow
        stage.route(key,'air',source[(event['frame']-1)*SPF:round(min(SECONDS,end+1.93)*FS)],
            event['frame'],event['pos'],level=(2.5 if key=='HVAC' else -.73),room=.67,ceiling=True,reference='building.py')
    # Keep a small air pocket before the contractor, the first strike and shutdown.
    start_b=stage.cue['strike'][0]; main=ct.t(stage.events['CONTACTOR']['frame'])
    env=ride([(0,-.5),(main-.32,-.8),(main-.06,-3.7),(main+.36,-1.5),
        (start_b-.51,-1.5),(start_b-.1,-6.4),(start_b+.36,.0),(start,1.6),
        (a-1,.7),(a+.63,1.8),(b+1,1.1),(close,1.9),(shut,1.3),(stop,-.4),(SECONDS,-1.6)])
    bed+=stage.direct.pop('air')
    return fade(bed*ampframes(amp(env))[:,None],.07,.34)
