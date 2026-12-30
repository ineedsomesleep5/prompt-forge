"""Transport, azimuth, magnetic loss, 70V ceiling PA and torn cone models."""
from scene import *
from score import DIR, B, PICKUP

def age():
    cue=moments()
    start,sag,stop=cue['music']
    rng=np.random.default_rng(382011)
    t=length(SECONDS)
    dt=t-start
    air=lambda: rng.standard_normal(N,dtype=F)
    wow=1+.00335*np.sin(TAU*.74*dt+.54*np.sin(TAU*.117*t))+.0018*np.sin(TAU*1.81*t+.23)
    flutter=.00092*np.sin(TAU*8.52*t+.19*np.sin(TAU*3.67*t))+.00066*np.sin(TAU*13.91*t+1.5)
    drag=lambda u,w:np.exp(-.5*np.square((dt-u)/w))
    strain=.0061*drag(8.1,.15)+.0075*drag(19.4,.21)+.009*drag(36.32,.26)
    wander=np.interp(t,np.linspace(0,SECONDS,190),rng.normal(0,.00137,190))
    speed=(wow+flutter+wander-strain)*ramp(dt,0,2.36)
    speed+=.026*drag(2.24,.22)*ramp(dt,1.2,2)
    speed*=1-ramp(t,sag,stop)
    pos=np.cumsum(speed)
    x=snd(DIR/'clean.wav',True)
    assert pos.max()<len(x)-4
    # Half-erased oxide with quiet pre- and post-print, HF compression and tape bias.
    ghost=np.zeros_like(x)
    add(ghost,-1.395,filt(x,3150),.008)
    add(ghost,1.391,filt(x,2800),.004)
    x=bell(x+ghost,107,1.18,1.85)
    x=bell(x,3880,.7,2.0)
    x=filt(np.tanh(2.5*x)/2.5,11070,n=4)
    x=bell(x,3880,.7,-3.8)
    x=np.interp(pos,np.arange(len(x)),x).astype(F)
    edge=1.0-.21*(.5+.5*np.sin(TAU*.158*t+1.85*np.sin(TAU*.027*t)))
    d1,d2,d3,d4=drag(4.83,.052),drag(11.92,.017),drag(26.02,.044),drag(39.85,.098)
    azim=edge*(1-.66*d1-.76*d2-.38*d3-.53*d4)
    xlo=filt(x,1890,n=1)
    x=(xlo+(x-xlo)*azim)*(.99-.15*d1-.47*d2-.11*d3-.19*d4)
    hiss=norm(band(air(),2100,10400),-59.5)
    rustle=norm(band(air(),145,493),-64.)*(.78+.22*np.sin(4.01*t))
    # Tape output decreases at low head velocity. The supply bleeds off before the motor stops.
    gain=np.clip(speed,0,1)**.64*ramp(dt,.07,.51)*(1-ramp(t,sag+.9*(stop-sag),stop))
    tape=fade(((x+hiss+rustle)*gain).astype(F))
    # Drift flattens out while the beat still slips very slightly against mains-driven machines.
    bars=[float(np.searchsorted(pos,(PICKUP+4*i)*B*FS)/FS) for i in range(19)]
    stats={'beats':list(map(float,cue['music'])),'bar_starts':bars,
           'wide_downbeat':bars[8],'running_speed_sd_pct':float(100*np.std(speed[(t>start+3)&(t<sag)])),
           'speed_by_frame':np.round(speed[::SPF],6).tolist()}
    records=[]
    def save(name,x,desc):
        path=DIR/(name+'.wav')
        wav(path,x)
        records.append((path,'tape.py',desc))
        print(name,'rms %.2f peak %.2f'%(db(rms(x)),db(np.max(np.abs(x)))))
    save('tape',tape,'mono tape transport / drag, flutter, print, dropouts, motor rundown')
    # Parallel 70 V transformer feeds. Aged cones in cans, asymmetric soft saturation.
    for i,(low,high,mid,color) in enumerate([(142,6410,1820,1.7),(173,5280,2380,2.6),(127,7180,2210,1.5),(204,4400,1610,2.0)]):
        a=filt(tape,low,'highpass',2)
        a=bell(a,low*1.46,2.17,2.86)
        a=bell(a,675+i*95,1.32,-1.67)
        a=bell(a,mid,1.35,color)
        a=filt((np.tanh(3.07*a+.095)-np.tanh(.095))/3.07,high,n=3)
        a=filt(a,97,'highpass')
        save('pa_'+str(i),a,'ceiling PA feed '+str(i))
    # Cone rub is contact, excited on loud inward excursions only. Program modulates its chatter.
    cone=band(tape,61,325,n=2)
    deflect=norm(cone,-10)
    impact=np.maximum(0,-deflect-.31)
    edge=air()
    crack=band(edge*impact,980,4300)+.92*bell(filt(impact,740,'highpass'),1252,7,11.)
    tear=norm(crack,-43.5)+norm(band(impact,375,1710),-45.5)
    # single loose trim ring
    tear=bell(tear,2230,5.3,3.35).astype(F)
    save('torn',tear,'one loose trim ring and torn cone / PA distortion only')
    ledger(records)
    print('wide downbeat %.3f s, running drift sd %.3f%%'%(bars[8],stats['running_speed_sd_pct']))
    writejson(DIR/'transport.json',stats)
if __name__=='__main__':age()
