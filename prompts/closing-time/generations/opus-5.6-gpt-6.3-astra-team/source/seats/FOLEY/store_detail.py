"""Store details, with physical motion from SHOPS record.player and props.flutter.
Everything is generated locally. No programme, copied music, singers or sampled records.
"""
from electrical import *
import csv
def controls(key,coast):
    e=ct.events(id=key)[0]
    run=e['end']-e['frame']
    t=t_((run+coast)/ct.FPS)
    return run,t
def surface():
    r=seed('vinyl_leadout')
    run,t=controls('VINYL',36)
    # SHOPS/record.py commands 200 degrees/s. The first 24 frame keys
    # integrate a rising speed, then the pivot takes twelve steps to stop.
    fr=np.r_[np.arange(25),run,run+np.arange(3,37,3)]
    speed=np.r_[np.arange(25)/24,1.,1.-np.arange(1,13)/12]
    turns=np.cumsum(np.diff(fr,prepend=0)*speed)*(200./360)/ct.FPS
    phase=np.interp(t*ct.FPS,fr,turns)
    rate=np.interp(t*ct.FPS,fr,speed)
    p=TAU*phase
    hiss=.046*air(r,t,530,5690)+.031*air(r,t,104,970)
    y=hiss*(.9+.15*np.sin(p)+.11*drift(r,t,10))
    y+=.022*air(r,t,73,311,3)*(.63+.39*np.sin(p+.53))
    def fleck(at,gain,speed):
        h=t_(.013)
        z=shift(h,3680*speed,1120*speed,.00034,r.uniform(-1.1,1.1))*decay(h,.00063,.000046)
        z+=.31*modes(r,h,[700,1245,2320,3680,6500],.0017,speed=speed)
        z+=.18*air(r,h,1700,8100)*decay(h,.0011,.000066)
        put(y,at,z,gain)
    # Small, nonrepeating flecks. A larger scratch crosses the stylus
    # once per revolution at the same phase, even when the motor slows.
    for at in r.uniform(0,t[-1],round(t[-1]*88)):
        fleck(at,min(.89,.039*r.pareto(2.1)+.027),r.uniform(.61,1.39))
    with (BASE/'checks'/'motion_vinyl.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['turns','local_sample','rounding_us'])
        for q in np.arange(.069,float(phase[-1]),1):
            at=np.interp(q,turns,fr)/ct.FPS
            s=np.interp(q,turns,speed)
            af=round(at*SR)
            writer.writerow([round(q,4),af,round(1e6*(af/SR-at),3)])
            fleck(at,r.uniform(.74,1.06),.56+.35*s)
            for dt in r.uniform(.004,.043,7):fleck(at+dt,r.uniform(.08,.35),r.uniform(.91,1.45))
    y*=np.sqrt(rate)
    # Initial mechanical engagement before the first complete turn.
    put(y,0,whack(r,[220,461,910,1870,3260],.022,1.1,.27,1070,5900,.003),.36)
    y=band(y,59,8100,3)
    out('vinyl_track',np.tanh(y*2.05))
def ribbon():
    # The free ends of three satin strips, with exactly the two-frame
    # interpolation, drift, ventilation phase and decay used by SHOPS.
    r=seed('ribbon_weight')
    run,t=controls('FASHION_RIBBON',60)
    y=np.zeros_like(t)
    knots=np.arange(0,run+60,2)
    u=knots/ct.FPS
    for i,g in enumerate([1,.39,.066]):
        env=np.minimum(1,u/1.4)*(.62+.38*np.sin(u*1.7+i+1)*np.sin(u*.63))
        env*=np.clip(1-(knots-run)/60,0,1)
        a=TAU*(2.3+.4*i)*u+.5*np.sin(u*1.1)
        yfree=env*(np.sin(9.5)*np.cos(a)+np.sin(9.5+pi/2)*np.sin(a))
        speed=np.abs(np.gradient(yfree,u))/(TAU*(2.3+.4*i))
        swell=np.interp(t,u,.09*env+.91*speed**1.36,right=0)
        cloth=.68*air(r,t,970,4110)+.22*air(r,t,4050,7810)
        cloth+=.32*air(r,t,410,1350)*(.71+.29*drift(r,t,33))
        cloth*=1+.16*drift(r,t,46)
        for at in r.uniform(.002,t[-1]-.05,round(t[-1]*39)):
            h=t_(r.uniform(.003,.021))
            put(cloth,at,air(r,h,1900,6470)*np.hanning(len(h)),r.uniform(.15,1.15))
        y+=g*cloth*swell
    put(y,0,whack(r,[582,1140,2060,3870],.013,1.2,.57,1250,5700,.003),.45)
    out('fashion_ribbon',y)
def store_detail():
    surface()
    ribbon()
if __name__=='__main__':store_detail()
