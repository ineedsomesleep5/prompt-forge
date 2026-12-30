"""Opening roll-up and closing roll-down. Measures the printed WAV only."""
from check import *
def changes(version):
    x=snd(SOUND/('mix_'+version+'.wav'))
    ev=ct.events()
    by={r['id']:r for r in ev}
    after=sorted({e['frame'] for e in ev if e['type']=='bank_off'})
    rows=[]
    for f in after:
        ids=[e['id'] for e in ev if e['frame']==f and e['type']=='bank_off']
        t=ct.t(f)
        def raw(a,b):return round(float(db(rms(window(x,t+a,t+b)))),2)
        attack=raw(0,.08); rest=raw(.21,.47); pre=raw(-.10,0)
        rows.append(dict(frame=f,ids=ids,rms=raw(0,.5),attack_db=attack,pre_db=pre,bed_db=rest,
            attack_vs_pre=round(attack-pre,2),attack_vs_bed=round(attack-rest,2)))
    print('f   Half   80ms    Before   After    Lift vs pre/post')
    for r in rows:print(*(v for k,v in r.items() if k!='ids'))
    writejson(QC/(version+'_shutdown.json'),rows)
if __name__=='__main__':changes(sys.argv[1])
