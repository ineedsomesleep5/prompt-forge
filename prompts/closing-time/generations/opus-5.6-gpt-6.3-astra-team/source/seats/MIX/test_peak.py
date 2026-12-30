"""Evaluate the current dynamic treatment without replacing published audio."""
from check import *
import contextlib
def test():
    s=Stage()
    with contextlib.redirect_stdout(io.StringIO()):
        effects(s,polish=True)
        direct=balance(s,premaster(s))
    z=sum(direct.values())
    y,g,stats=finish(s,z)
    print('integrated and peak momentary',measure(y,True))
    print(stats)
    phone=simulate(y,'phone')
    print('phone max %.3f dB @%.6fs'%(db(abs(phone).max()),abs(phone).argmax()/FS))
    xx=y.reshape((-1,FS//2,2))
    print('Worst corr',min(np.corrcoef(z.T)[0,1] for z in xx))
    a,b=s.cue['hero']
    wide=window(y,a,b)
    print('wide RMS, side',db(rms(wide)),db(rms(wide[:,0]-wide[:,1])/rms(wide[:,0]+wide[:,1])))
    for key in ('TV','FASHION','ARCADE'):
        t=ct.t(s.events[key]['frame'])
        print(key,'threshold',round(float(db(rms(window(y,t-.607,t-.126))/rms(window(y,t-1.39,t-.86)))),3))
    print('RMS',db(rms(y.reshape((-1,FS//2,2)),axis=(1,2)))[7:16].round(2))
    reduction=stats['trim']-db(g)
    for i in np.flatnonzero(np.max(reduction.reshape(-1,FS//4),1)>2.08):
        ix=i*FS//4+np.argmax(np.max(abs(z[i*FS//4:(i+1)*FS//4]),axis=1))
        v=sorted(((max(abs(y[ix])),name) for name,y in direct.items()),reverse=True)
        print('%6.3fs total %.2f   lim %.1f'%(ix/FS,max(abs(z[ix])),reduction[ix]),' '.join('%s %.2f'%(n,x) for x,n in v[:3]))
if __name__=='__main__':test()
