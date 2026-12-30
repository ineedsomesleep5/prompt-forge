"""Music perspective and the step down in level at the cup."""
from space import *
from scipy import ndimage

def broad_energy(x,seconds=.38):
    p=np.mean(x.reshape(ct.F_END,SPF,-1).astype(float)**2,axis=(1,2))
    return np.sqrt(1.e-15+gaussian_filter1d(p,ct.FPS*seconds))

def bloom(y,s):
    a,b=s.cue['hero']
    # When the camera opens out onto the void, hear the smaller, brighter
    # compression drivers above the dull return from the gallery undersides.
    focus=ride([(a-2.15,0.),(a-.19,1.),(b+.83,1.),(b+2.03,.0)])
    horn=filt(y,242,'highpass',n=2)
    horn=filt(horn,5480,n=2)
    horn=bell(horn,414,.98,-2.45)
    horn=bell(horn,2180,.63,9.7)
    horn=bell(horn,3560,.79,3.4)
    # An answering phrase starts below the chimes. Soften the attack octave
    # once the answering notes reach the ceiling speakers.
    extra=bell(horn,2880,.87,5.5)
    soft=bell(horn,2700,.82,-2.2)
    tilt=ride([(a-.41,.75),(a+.47,.91),(a+.87,-.27),(a+1.57,-.98),
               (a+2.57,-.61),(a+3.1,.14),(b+.63,.23)])
    horn+=(extra-horn)*ampframes(np.maximum(tilt,0))[:,None]+(soft-horn)*ampframes(np.maximum(-tilt,0))[:,None]
    # Keep the image centre intact. Widen only the real reflections and
    # independently delayed PA copies, with no phase inversion or comb splitter.
    m=(horn[:,0]+horn[:,1])*.5
    d=(horn[:,0]-horn[:,1])*.5
    width=db(broad_energy(d,.28)/broad_energy(m,.28))
    d*=ampframes(amp(np.clip(-3.4-width+.83*ramp(FRAME_SEC,a+2.68,b+.16),-2.,5.3)))
    horn=np.stack((m+d,m-d),axis=1)
    delta=db(broad_energy(y)/broad_energy(horn))
    horn*=ampframes(amp(np.clip(delta,-6.,9.)))[:,None]
    return y+(horn-y)*ampframes(focus)[:,None]

def shade(x):
    return bell(x,249,.93,-3.6)

def late(direct,s):
    # As we pass the last live counter the music recedes and leaves space for
    # the drip, the lamp and the slight electrical sound near the table.
    e=s.events; b=s.cue
    timeline=lambda key:ct.t(e[key]['frame'])
    drip=timeline('DRIP_11'); table=b['table'][0]; shut=b['shutdown'][0]
    approach=shut-4.
    def shape(name,curve):direct[name]*=ampframes(amp(ride(curve)))[:,None]
    for k in ('music','machines','atmosphere','plant'):
        depth={'music':-8.5,'machines':-6.7,'atmosphere':-3.2,'plant':-2.1}[k]
        shape(k,[(table-2.65,0),(table-.21,depth*.36),(drip-.09,depth*.53),
               (drip+.98,depth*.32),(approach+.62,depth*.61),(shut-.28,depth),
               (shut+1.63,depth*.58),(b['shutdown'][1]-.89,depth*.29),
               (b['music'][2],0)])
    shape('detail',[(drip-.38,0),(drip-.04,2.46),(drip+.28,1.94),(drip+.72,.0)])
    # Cool-down creaks recede behind the pendant and the last note of the tape.
    shape('atmosphere',[(drip+.16,0.),(drip+.64,-3.8),(approach+.55,-3.8),(shut-.78,0.)])
    shape('cup',[(approach-.22,0.),(approach+.88,1.7),(shut-1.2,2.4),(shut-.11,3.95),(shut+.15,0.)])
    sag=b['music'][1]
    shape('music',[(sag-.29,0.),(sag-.089,-2.0),(sag+.05,-1.65),(sag+.38,.0)])
    # All bank feeds are physically switched off by the cue list. Here each
    # group gets one exposure, including the last two circuits wired together.
    frames=sorted({v['frame'] for v in e.values() if v['type']=='bank_off'})
    on=np.array([(f-1)*SPF for f in frames])
    stride=on[1]-on[0]
    assert np.all(np.diff(on)==stride)
    start=on[0]-FS; end=on[-1]+stride+FS
    region=slice(start,end)
    off=direct['drop'][region]
    tails=direct['drop_return'][region]
    base=sum(y[region] for key,y in direct.items() if key not in ('drop','drop_return'))
    t=np.arange(end-start)
    points=on-start
    offmix=off+tails
    # Keep a conscious pause after the first 80ms of each breaker. The close
    # rings and motor sag remain audible between the knocks.
    attack=round(.08*FS); nominal=6.73
    rel=lambda y:float(db(rms(y)))+nominal
    head=np.array([rel(offmix[f:f+attack]) for f in points])
    floor=np.array([rel(base[f+round(.16*FS):f+stride-round(.05*FS)]) for f in points])
    target=np.linspace(-23.0,-36.0,len(points))
    gains=np.clip(target+4.9-head,-10.,21.)
    ambient=np.clip(target-4.35-floor,-18.,4.)
    def contour(levels,knots):
        knots=np.array([(j+a*FS,j+b*FS) for j,(a,b) in zip(points,knots)]).ravel()
        knots=np.r_[knots,points[-1]+stride-.123*FS,points[-1]+stride-.008*FS]
        values=np.repeat(np.r_[0.,levels,0.],2)[1:-1]
        return amp(np.interp(t,knots,values)).astype(F)
    # A relay drives the click, then releases as soon as its body rings.
    # Distance still controls the direct-to-room ratio at each onset.
    offset=t%stride
    gate=1.-.48*ramp(offset,.061*FS,.17*FS)*(1-ramp(offset,.37*FS,.49*FS))
    # Controls for OFF and the background return smoothly at the last tick.
    for n in range(9):
        g=contour(gains,[(-.083,-.007)]*len(points))*gate
        h=contour(ambient,[(.003,.111)]*len(points))
        combined=base*h[:,None]+offmix*g[:,None]
        measured=np.array([rel(combined[f:f+stride]) for f in points])
        peak=np.array([rel(combined[f:f+attack]) for f in points])
        rest=np.array([rel(combined[f+round(.21*FS):f+stride-round(.03*FS)]) for f in points])
        err=target-measured
        emphasis=9.45-(peak-rest)
        gains=np.clip(gains+err*.8+emphasis*.21,-11.,24.)
        ambient=np.clip(ambient+err*.8-emphasis*.60,-21.,5.)
    print('Shutdown half-seconds',measured.round(1),'attack over following bed',(peak-rest).round(1))
    for k,y in direct.items():
        y[region]*=(g if k in ('drop','drop_return') else h)[:,None]
    direct['power']+=direct.pop('drop')
    direct['reverb']+=direct.pop('drop_return')


def clear_beds(direct,s):
    # Give the music and the machinery short, separate foregrounds. Preserve
    # bands below 100 Hz and above 400 Hz with gentle, minimum-phase slopes.
    onset=s.cue['vents']+1
    end=s.cue['table'][0]+1
    amount=ampframes(ramp(FRAME_SEC,onset-.46,onset+.22)*ramp(FRAME_SEC,end+.37,end-.15))[:,None]
    for name in ('plant','music','reverb','atmosphere'):
        x=direct[name]
        filtered=bell(x,197.,.48,-6.42)
        x+=amount*(filtered-x)
    # Under bright cabinets and the folding grilles, sustained machine
    # resonances need less room than their short contacts.
    x=direct['machines']
    x+=amount*(bell(x,186.,.68,-3.7)-x)

def open_hall(direct,s):
    # Use the court return on the other side of the wing, with a realistic
    # extra path length and a lower top octave. The dry melody stays centred.
    a,b=s.cue['hero']
    begin=round((a-1.85)*FS);end=round((b+1.1)*FS)
    pa=direct['music'][begin:end]
    t=np.arange(begin,end)/FS
    window=ramp(t,a-.13,a+.27)*ramp(t,b+.55,b-.08)
    ir=snd(SOUND/'ir'/'court.wav')
    feed=band(pa.mean(axis=1),370,3900,n=1)
    receiver=s.xyz[ct.f(a)-1]
    path_length=np.linalg.norm(receiver-np.array([*ct.COURT_C,ct.CEIL]))*2
    echo=np.zeros_like(pa)
    for ch in range(2):
        offset=int(FS*(path_length/C+.006*ch))
        wet=signal.oaconvolve(feed,ir[:,ch])
        echo[offset:,ch]=wet[:len(pa)-offset]
    body=(a<=t)&(t<=b)
    echo*=amp(-13.4)*rms(pa[body])/max(1e-8,rms(echo[body]))
    m=pa.mean(axis=1)
    side=(pa[:,0]-pa[:,1])*.5
    # Retain the real, uncorrelated channels of the ceiling and its echo.
    # Steer just the width of exposed chords. The phone downmix keeps the
    # unmodified centre, with width returning in gaps between the chords.
    def local_power(x):
        return ndimage.uniform_filter1d(x*x,int(.34*FS),mode='nearest')
    width=np.clip(.90*np.sqrt(np.maximum(1.e-9,local_power(m))/np.maximum(1.e-9,local_power(side))),.82,1.18)
    width=ndimage.uniform_filter1d(width,int(.16*FS),mode='nearest')
    adjusted=np.column_stack((m+side*width,m-side*width))+echo
    pa+=(adjusted-pa)*window[:,None]
    # Calibrate the stereo level of the wide including the escalator and
    # other returns, retaining the phrase envelope and the short lead-in.
    composite=sum(y[begin:end] for y in direct.values())
    predicted=db(rms(composite[body]))+6.73
    ride_db=float(np.clip(-16.35-predicted,-6.,1.))
    gain=amp(ride_db*ramp(t,a-.086,a+.055)*ramp(t,b+.35,b-.05))[:,None]
    for y in direct.values():y[begin:end]*=gain
    print('Wide return %.1f ms, level %.2f dB, calibration %.2f dB'%(1000*path_length/C,db(rms(echo[body])/rms(pa[body])),ride_db))
