"""Escalator centres on a chain, rolling round a matched pair of circular transitions."""
from pathlib import Path
from math import pi, cos, sin, floor, hypot, exp
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'common'))
import ct
pitch=.4 # chain centres in metres
theta=pi/6
arc=.62
radius=arc/theta
xarc=radius*sin(theta)
zarc=radius*(1-cos(theta))
rise=ct.Z1-ct.Z0
slope=(rise-2*zarc)/sin(theta)
flat=(ct.ESC_X1-ct.ESC_X0-2*xarc-slope*cos(theta))/2
length=2*flat+2*arc+slope
events={e['id']:e for e in ct.events()}
begin,jam,slip,run=[events['ESC_'+name]['frame'] for name in ('START','JAM','SLIP','RUN')]
stop=events['ESC_RUN']['end']

def offset(s):
    if s<flat:return s,0.,0.
    if s<flat+arc:
        a=(s-flat)/radius
        return flat+radius*sin(a),radius*(1-cos(a)),a
    if s<flat+arc+slope:
        d=s-(flat+arc)
        return flat+xarc+d*cos(theta),zarc+d*sin(theta),theta
    x,z,a=offset(length-s)
    return ct.ESC_X1-ct.ESC_X0-x,rise-z,a
def track(s):
    x,z,a=offset(s)
    return ct.ESC_X0+x,ct.Z0+z,a
def elevation(x):
    x=x-ct.ESC_X0
    span=ct.ESC_X1-ct.ESC_X0
    if x<=flat:return ct.Z0
    if x<flat+xarc:return ct.Z0+radius-(radius*radius-(x-flat)**2)**.5
    if x<=span-flat-xarc:return ct.Z0+zarc+(x-flat-xarc)*sin(theta)/cos(theta)
    return ct.Z1-elevation(ct.ESC_X0+span-x)+ct.Z0
def motion(fr):
    if fr<begin:return 0.
    if fr<jam:
        d=(fr-begin)/(jam-begin)
        return .193*d*d*(2-d)+.008*sin(d*5*pi)*(1-d)
    if fr<slip:
        d=(fr-jam)
        return .174+.019*exp(-.68*d)*cos(1.7*d)+.0015*sin(d*2.8)
    if fr<run:
        d=(fr-slip)/(run-slip)
        # The brake loses its hold at the click. A weighted ramp prevents a fake
        # forward bounce at release or an early minimum just before reengagement.
        return .174-.061*(.785*d+.215*(3-2*d)*d*d)-.00059*sin(4*pi*d)
    t=(min(fr,stop)-run)/ct.FPS
    # A bad chain link on the upper sprocket. Slack taken up on the restart.
    d=ct.ESC_SPEED*(t-.104*(1-exp(-t/.104)))+.113
    d+=.0064*sin(2*pi*.31*t)+.0019*sin(2*pi*1.25*t)
    if fr>stop:d+=.121*(1-exp(-(fr-stop)/6.2))
    return d
if __name__=='__main__':
    assert motion(slip)-motion(slip+1)>.005
    assert all(motion(i)>motion(i+1) for i in range(slip,run))
    assert motion(run)<motion(run+1)
    pt=[(i/2000*length) for i in range(2001)]
    assert abs(track(length)[0]-ct.ESC_X1)<1e-6
    assert abs(track(length)[1]-ct.Z1)<1e-6
    for s in pt:
        x,z,a=track(s)
        assert abs(elevation(x)-z)<1e-5
    spacing=[hypot(track(s)[0]-track(s-pitch)[0],track(s)[1]-track(s-pitch)[1]) for s in pt]
    print('Track',length,'m, flats',flat,'m, maximum link error',pitch-min(spacing))
    print([(f, round(motion(f),4)) for f in (1,begin,begin+4,jam,jam+2,slip,run,run+16,stop,ct.F_END)])
