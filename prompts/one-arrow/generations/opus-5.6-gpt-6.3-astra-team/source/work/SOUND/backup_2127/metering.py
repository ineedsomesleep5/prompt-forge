"""Half-second impacts, spectrum and mono compatibility in the delivered film."""
import sys
sys.dont_write_bytecode=True
from edit import sf,np,sample,filterband,rms,db,RATE,EV,SPF,peak,ROOT
windows=[("Bow",97,109),("Spears",169,313),("Melee",313,368),("Blades",385,397),
         ("Banner",470,501),("Flame",480,495),("Cold",508,550),("Whistle",555,602),
         ("Points",602,614),("Fibres",614,658),("Catch",769 if EV["arrow_stopped"]==772 else EV["hand_shut"],EV["arrow_stopped"]),("Hold",EV["arrow_stopped"],817),
         ("Battle",817,829),("Return",817,847),("Ring",847,865)]
columns=["Moment","Frames","RMS","Mid","Side","S/M","Corr.","40–120 Hz","Below 90 Hz","Phone","Peak"]
def sections(y):
    mid=y.mean(axis=1)
    side=(y[:,0]-y[:,1])*.5
    chest=filterband(mid,40,120,4)
    sub=filterband(mid,0,90,4)
    phone=filterband(mid,285,5300,4)
    rows=[]
    for name,a,b in windows:
        s=slice(sample(a),sample(b))
        mm=db(rms(mid[s]))
        ss=db(rms(side[s]))
        r=np.corrcoef(y[s].T)[0,1] if peak(y[s])>0 else 0.
        rows.append([name,f"{a}–{b-1}",db(rms(y[s])),mm,ss,ss-mm,r,
                     db(rms(chest[s])),db(rms(sub[s])),db(rms(phone[s])),db(peak(y[s]))])
    return rows
def max_window(y,frames=12,first=1,end=865):
    E=np.r_[0,np.cumsum(np.mean(y[sample(first):sample(end)]**2,axis=1))]
    p=frames*SPF
    energy=(E[p:]-E[:-p])/p
    return first+np.argmax(energy)/SPF,db(np.sqrt(np.max(energy)))
def describe(rows):
    fmt=["{}","{}","{:.1f}","{:.1f}","{:.1f}","{:+.1f}","{:.2f}","{:.1f}","{:.1f}","{:.1f}","{:.1f}"]
    return ["| "+" | ".join(columns)+" |","|---|---|"+"---:|"*(len(columns)-2)]+[
        "| "+" | ".join(f.format(v) for f,v in zip(fmt,row))+" |" for row in rows]
if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    for file in sys.argv[1:]:
        y=sf.read(file)[0]
        print(file, "loudest 500ms", max_window(y))
        print("\n".join(describe(sections(y))))
