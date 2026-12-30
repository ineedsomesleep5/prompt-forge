"""Measure the story arc with event-locked half-second windows."""
from check import *
def arc(name):
    s=Stage()
    y=snd(SOUND/('mix_'+name+'.wav'))
    bright=band(y,1270,10000)
    low=band(y,40,225)
    details=[]
    def interval(label,t,d=.5):
        x=window(y,t,t+d)
        r=lambda v:round(float(db(rms(v))),2)
        level=r(x)
        b=r(window(bright,t,t+d))
        bass=r(window(low,t,t+d))
        lr=np.corrcoef(x.T)[0,1]
        details.append(dict(id=label,t=round(float(t),4),duration=d,rms=level,high_db=b,low_db=bass,
            treble_rel=round(b-level,1),lr=round(float(lr),3)))
        print('%-14s %6.3f  rms %6.2f  highs %5.1f  lows %5.1f  treble %5.1f   LR %.2f'%(label,t,level,b,bass,b-level,lr))
    i=s.events
    t=lambda k:ct.t(i[k]['frame'])
    interval('air',0)
    interval('contactor',np.ceil(t('CONTACTOR')*2)*.5)
    interval('tick',t('TICK_03'))
    interval('space',t('ESC')-.5)
    for key in ('ESC','B5','B4','B3','B2','B1','COURT','WEST'):interval(key,t(key))
    start=s.cue['hero'][0]
    interval('strip',start-1.5)
    interval('before hole',start-1.18,.34)
    interval('breath',start-.5)
    interval('wide',start)
    interval('bloom',start+.5)
    for k in ('TICK_57','TICK_58','TICK_59'):
        interval(k,t(k));interval('air',t(k)+.5)
    writejson(QC/(name+'_arc.json'),details)
if __name__=='__main__':arc(sys.argv[1])
