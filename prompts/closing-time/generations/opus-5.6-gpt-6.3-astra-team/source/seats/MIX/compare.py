"""In-memory check on the dynamic range of the near bank. Does not replace a print."""
from mix import *
import contextlib

def compare():
    s=Stage()
    effects(s)
    premix=premaster(s)
    start=(s.events['COURT']['frame']-1)*SPF
    end=(s.events['WEST']['frame']-1)*SPF
    j=slice(start,end)
    section=slice((s.events['B2']['frame']-1)*SPF,end+round(FS*.72))
    original={k:y[section].copy() for k,y in premix.items()}
    template={k:y[:section.stop].copy() for k,y in premix.items()}
    def check(text,fn):
        d={k:y.copy() for k,y in template.items()}
        fn(d)
        with contextlib.redirect_stdout(io.StringIO()):
            balance(s,d)
        mix=sum(a[section] for a in d.values())
        pk=peak_envelope(mix)
        g=limiter(db(pk),5.94)
        gain=amp(5.94+g)[:,None]
        z=(start-section.start)
        b=slice(z,z+end-start)
        h=g[b]; ratio=gain[b]
        actual=mix[b]*ratio
        lens=(end-start)//10
        rms_db=db(rms(actual.reshape(10,-1),1))
        dry=d['power'][j]*ratio
        wet=d['reverb'][j]*ratio
        treble=band(actual,1270,10000)
        print('%-12s %.2f rms | %.1f peak lim | %.1f mean lim | %.1f HF | %.1f dry-room | %s'%(text,db(rms(actual)),h.min(),h.mean(),db(rms(treble)/rms(actual)),db(rms(dry)/rms(wet)),str(rms_db.round(1))))
    check('flat',lambda d:None)
    for k in (.098,.119,.135,.165,.21):
        def process(d):
            for name in ('power','fixtures'):
                x=d[name][j]
                z=signal.resample_poly(x,4,1,axis=0)
                y=z/(1+(z/k)**4)**.25
                x+=fade(signal.resample_poly(y,1,4,axis=0)-x,.012,.075)
        check('sat '+str(k),process)
    for k in (.105,.13,.16,.19,.22):
        def process(d):
            for name in ('power','fixtures'):
                x=d[name][j]
                env=ndimage.maximum_filter1d(np.max(abs(x),axis=1),192)
                gain=(1+(env/k)**4)**(-.225)
                gain=ndimage.uniform_filter1d(gain,144)
                x*=1.-fade(1.-gain,.01,.05)[:,None]
        check('env '+str(k),process)
    for k in (.56,.7,.89):
        def process(d):
            for name in ('power','fixtures'):
                x=d[name][j]
                f=ndimage.uniform_filter1d(np.max(x**2,axis=1),2400)
                adapt=np.clip((.08/np.sqrt(f+1.e-5))**k,.4,2.2)
                x*=1.+fade(adapt-1.,.009,.057)[:,None]
        check('rms '+str(k),process)
if __name__=='__main__':compare()
