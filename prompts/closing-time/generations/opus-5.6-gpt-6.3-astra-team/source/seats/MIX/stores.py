"""Shift listener attention between four stores and back into the hall."""
from space import *
from meter import weight

def perspective(s,r,e,config):
    name=r['id']; typ=e['type']
    level=config['level']; room=config['room']
    start=lambda tag:ct.t(s.events[tag]['frame'])
    tv,fash,arc=[start(k) for k in ('TV','FASHION','ARCADE')]
    if name=='VINYL' or typ=='vinyl':
        level+=ride([(tv-1.8,5.7),(tv-.88,5.2),(tv-.59,-12.),(tv+.84,-21.),(fash,-29.)])
        config.update(air=.265,radius=2.82)
        room=.20
    elif name=='FASHION_RIBBON' or typ=='ribbon':
        level+=ride([(fash+.61,2.4),(arc-1.,3.1),(arc-.5,-11.),(arc+.91,-22.)])
        room=.29
        config.update(air=.24,radius=2.19)
    elif name.startswith('RECORD') or name in ('SPINNER','LISTEN','RECEIPT'):
        # Damped carpet and LP bins under the grille.
        room*=.46
        level+=ride([(tv-1.31,.3),(tv-.6,-2.),(tv+.43,-13.),(fash-1.3,-18.)])
        config['air']=.115
    elif name.startswith('TV') or typ=='crt':
        # Glass, degauss and static without the store speaker in the foreground.
        level+=ride([(fash-1.32,.25),(fash-.73,-1.75),(fash-.40,-12.),(fash+.36,-18.)])
        config['air']=.103
        room*=.83
    elif name.startswith('FASHION') or name=='TURNTABLE':
        room*=.43
        level+=ride([(fash-.04,-3.8 if name=='TURNTABLE' else -6.4),
            (arc-.89,-3.8 if name=='TURNTABLE' else -7.2),(arc-.53,-13.),(arc+.42,-19.)])
    elif name.startswith(('CAB_','ARCADE','ROCKET','CLAW')):
        level+=.66
        config['air']=.09
    config.update(level=level,room=room)
    return config

def openings(s,direct):
    def start(key):return ct.t(s.events[key]['frame'])
    a,b,c,d=[start(k) for k in ('RECORD','TV','FASHION','ARCADE')]
    end=s.cue['escalator'][0]
    # Quiet between fields of view. Window edges fall before the first relay
    # so that the next head is never softened by the preceding pocket.
    time=FRAME_SEC
    threshold=np.zeros_like(time)
    for nxt in (b,c,d):
        threshold+=ramp(time,nxt-.798,nxt-.606)*(1-ramp(time,nxt-.13,nxt-.016))
    record=ramp(time,a-.32,a+.15)*(1-ramp(time,b-.62,b-.13))
    glass=ramp(time,b-.29,b+.044)*(1-ramp(time,c-.57,c-.16))
    fashion=ramp(time,c-.39,c-.065)*(1-ramp(time,d-.62,d-.13))
    arcade=ramp(time,d-.21,d+.24)*(1-ramp(time,end-.56,end+.11))
    for key,y in direct.items():
        if key in ('cup','power','drop','drop_return'):continue
        g=np.zeros_like(time)
        if key=='music':g+=-2.3*record-3.1*glass-8.2*fashion-.48*arcade
        elif key=='reverb':g+=-3.2*record-.66*glass-5.75*fashion
        elif key in ('atmosphere','plant'):g+=-1.4*record-3.55*fashion
        elif key=='detail':g+=-1.73*record
        if key in ('machines','fixtures','detail','reverb','plant','clock'):g-=threshold*16.
        if key in ('music','atmosphere'):g-=threshold*.84
        lo=round(FS*(a-1.05)); hi=round(FS*(end+.27))
        y[lo:hi]*=np.interp(np.arange(lo,hi),FRAMES*SPF-SPF,amp(g)).astype(F)[:,None]
    # Reshape the top end of the PA through each shop aperture. The side
    # returns through the display glazing are thinner and less upholstered.
    y=direct['music']
    high=y-filt(y,1310,n=1)
    y+=high*ampframes(-.28*record+.082*glass-.37*fashion)[:,None]

def finish(s,direct):
    b,c,d=[ct.t(s.events[k]['frame']) for k in ('TV','FASHION','ARCADE')]
    # A small trim on the remaining music and air for each gap. Measure a
    # half-second just before the turn and leave each bed alive between beats.
    for nxt in (b,c,d):
        lo=int((nxt-1.74)*FS)
        hi=int((nxt+.17)*FS)
        y=sum(part[lo:hi] for part in direct.values())
        def sample(a,b):
            return db(rms(y[round((nxt+a)*FS)-lo:round((nxt+b)*FS)-lo]))
        prev=sample(-1.39,-.86)
        in_gap=sample(-.607,-.126)
        factor=float(np.clip(prev-in_gap-5.66,-7.5,6.0))
        t=np.arange(lo,hi)/FS-nxt
        env=amp(factor*ramp(t,-.798,-.609)*(1-ramp(t,-.128,-.015))).astype(F)
        for y in direct.values():y[lo:hi]*=env[:,None]
        print('shop approach %.2f -> %.2f dBFS, shift %.2f dB'%(prev,in_gap+factor,in_gap+factor-prev))
