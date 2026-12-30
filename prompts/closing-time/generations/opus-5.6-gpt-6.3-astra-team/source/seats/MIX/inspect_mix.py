"""Diagnostics per cue and nearby loudness dips for gain decisions."""
from mix import *
def inspect():
    manifest=readjson(QC/'last_build.json')
    out=snd(SOUND/('mix_'+manifest['version']+'.wav'))
    stems={'full':out,**{n:snd(STEMS/(n+'.wav')) for n in manifest['stems']}}
    weighted={n:weight(y) for n,y in stems.items()}
    windows=[
        (0,.47),(.5,.93),(1.,1.4),(1.41,1.53),(1.6,1.9),(2,2.145),(2.22,2.9),(3.,3.13),(3.57,4.)]
    windows+=[(i,i+.16) for i in np.arange(4.,8.,.5)]+[(4.16,4.40),(7.65,8.)]
    windows+=[(i,i+1) for i in range(8,52)]
    windows+=[(i,i+.25) for i in np.arange(52,57,.5)]
    windows+=[(i,i+.18) for i in range(57,60)]+[(i+.27,i+.94) for i in range(57,60)]
    print('Time  '+' '.join('%4s'%s[:4] for s in stems)+'   peak  mono_loss')
    for a,b in windows:
        sl=slice(int(a*FS),int(b*FS))
        current=out[sl]
        levels=[lufs(2*rms(x[sl])**2) for x in weighted.values()]
        print('%5.2f '%a+' '.join(('%4d'%round(v) if v>-61 else '    ') for v in levels)+' %6.1f    %4.1f'%(db(np.max(abs(current))),db(rms(current.mean(axis=1))/rms(current))))
    print('stem peak times')
    for n,y in stems.items():
        print(n, '%.4fs %.1f dB'%(np.argmax(abs(y))*.5/FS,db(np.max(abs(y)))))
if __name__=='__main__':inspect()
