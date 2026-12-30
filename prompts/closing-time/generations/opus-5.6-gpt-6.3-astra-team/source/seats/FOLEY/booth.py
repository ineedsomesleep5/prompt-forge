"""The booth's xenon flash, inverter recovery and paper carriage. No samples."""
from details import *
def inverter(r,d):
    t=t_(d)
    # Fast form of the measured external flash's saturating rising saw.
    rate=2180+5490*(1-np.exp(-t/(d*.24)))+.9*tone(120,t)
    rate*=r.uniform(.951,1.02)+.0018*drift(r,t,65)
    p=TAU*np.cumsum(rate)/SR
    y=.154*(np.sin(p)+.14*np.sin(2*p))
    y*=.35+.51*np.exp(-t/(d*.60))+.05*drift(r,t,21)
    y+=.028*air(r,t,1030,3260)+.031*tone(240,t)
    return fade(y,.008,.017)
def booth():
    flashes=sorted(ct.events(type='flash'),key=lambda e:e['frame'])
    if not flashes:return
    r=seed('booth')
    y=inverter(r,span('BOOTH_CHARGE'))
    relay(r,y,0,1.17,.62)
    out('booth_charge',y)
    for i,e in enumerate(flashes):
        s=r.uniform(.94,1.08)
        d=(flashes[i+1]['frame']-e['frame'])/ct.FPS if i+1<len(flashes) else .27
        t=t_(d)
        # Short xenon crack is on frame. Steel shutter return arrives a fraction later.
        y=.66*air(r,t,590,12534)*decay(t,.003,.00017)
        y+=.29*air(r,t,195,1500)*decay(t,.013,.0003)
        y+=.38*shift(t,527,166,.008)*decay(t,.021,.00036)
        put(y,.002,whack(r,[317,529,1176,1643,1947,4117],.032,s,.59,1190,7460,.0018),1.13)
        relay(r,y,r.uniform(.031,.043),1.09,.69)
        put(y,.056,whack(r,[431,713,1072,3140],.022,s,.34),.29)
        grains(r,y,.003,.023,7,2630,11780,.00084,.17)
        if i+1<len(flashes):put(y,.089,inverter(r,d-.089),.54)
        out(f'booth_flash_{i:02d}',np.tanh(y))
    d=span('BOOTH_STRIP');t=t_(d)
    u=t/d; travel=smooth(u,0,.085)*(1-smooth(u,.54,.64))
    p=TAU*np.cumsum((1+.014*drift(r,t,19))*travel)/SR
    y=(.19*np.sin(284*p)+.089*np.sin(573*p)+.052*np.sin(857*p)+.039*np.sin(1468*p))*travel
    y+=.18*air(r,t,670,3100)*(.67+.32*np.sin(49*p))*travel
    y+=scratch(r,d)*(.35+.47*travel)
    relay(r,y,0,1.12,.85)
    put(y,.56*d,whack(r,[194,373,651,1246],.024,1,.62,570,4190,.006),.57)
    put(y,.80*d,whack(r,[402,751,1242,1860],.017,1,.93,820,5860,.004),.39)
    put(y,.91*d,whack(r,[658,1067,2749],.008,1,.73),.14)
    out('booth_strip',y)
