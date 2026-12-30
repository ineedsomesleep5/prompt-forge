"""ONE ARROW spot sheet. Times are film frames. Source trims are seconds.
The two fighters keep their breath and tension recordings from ONE STRIKE.
"""
from edit import (ROOT,EV,path,rng,np,SPF,FPS,sample,secs,cut,line,cloud,drift,
                  clip,bed,place,hold,log)
import json


R,NK,S,T,B,M,H,Z,A,E,O=[EV[k] for k in ("release","nock_leaves_string","swords",
    "banner_touch","banner_through","points_meet","hand_shut","arrow_stopped",
    "real_time","blink","black")]

def mask(k,f,a,b,v,d,p,curve=None,label=""):
    x=cut(k,a,b,v)
    resonant=x.copy()
    for delay,weight in [(1.21,.31),(2.55,.32),(3.52,.19),(7.15,.10)]:
        offset=secs(delay*.001)
        resonant[offset:]+=weight*x[:-offset]
    place("close",f,resonant,d,p,lo=94,hi=6400,drive=1.35,attack=.05,tail=.15,room=.055,curve=curve,tag=label+k+" mask")
    place("close",f+.18,x,d-7,p,lo=180,hi=1200,attack=.1,tail=.14,room=.04,curve=curve,tag=label+k+" mouth")

def crystal(f,p,d,v,i):
    k,a,b=[("ice",3.258,3.379),("crust",.159,.229),("ice",6.102,6.23),
           ("crust",.204,.274),("crust",.045,.086),("ice",1.77,1.896)][i%6]
    clip("weather",k,f,a,b,v,d,p,lo=1150,hi=12800,room=.18,tail=.045)
def draw():
    # A tightly enclosed face over a low, unfocused exterior.
    bed("weather","branch",1,R,16,.79,-32,[(1,.83),(44,1),(75,.7),(R-2,.12)],42,1340,.83)
    bed("weather","bonfire",1,R-1,11.85,.54,-41,[(1,1),(51,.6),(82,.44),(92,0)],150,3500,1.23,drive=6.4)
    bed("battle","horde",1,R-2,9.16,.54,-35,[(1,1),(24,.97),(66,.36),(87,.04)],85,580,1)
    clip("battle","blade3",7.4,.0001,.94,.5,-30,.57,lo=240,hi=1360,room=.65,tail=.61)
    hold("battle","blade",1,51,.028,.13,.61,-40,(.24,-.17),lo=610,hi=3800,
         warp=[1.14,1,.89],attack=.13,tail=1.08,room=.42)
    clip("battle","blade",32,0,.57,.41,-31,-.58,lo=320,hi=1410,room=.8)
    # Settle the arrow in the crook of the glove. Rub, stress, breathe, hold.
    clip("close","nock",1.4,.339,.51,.47,-24,.03,lo=200,hi=4800,room=.076,attack=.005)
    clip("close","cloth",1.4,1.28,1.93,.681,-19,.25,lo=150,hi=5400,room=.06,attack=.055)
    clip("close","hide",6.4,6.11,6.81,.61,-16,.12,lo=88,hi=4600,room=.06,attack=.04)
    clip("close","wooden",8,.57,1.59,.73,-23,.12,lo=68,hi=1410,room=.1,attack=.173,tail=.232)
    mask("breath2",11,15.261,16.69,.61,-18.3,(-.19,-.08))
    clip("close","cloth",54,7.29,7.79,.628,-25,(-.18,-.47),lo=170,hi=3860,attack=.187,tail=.24,room=.052)
    clip("close","rope",40,31.63,32.54,.51,-23,(-.18,-.42),lo=260,hi=4200,room=.083,attack=.16,tail=.14)
    clip("close","leather",56,14.23,15.19,.811,-25,-.25,lo=85,hi=3900,room=.06,attack=.082,tail=.125)
    clip("close","rope",66,4.48,4.941,.45,-19,-.18,lo=89,hi=2600,room=.078,attack=.176,tail=.12)
    clip("close","bamboo",65,3.68,4.204,.575,-22,.25,lo=106,hi=5100,room=.076,attack=.13,tail=.11)
    clip("close","hide",R-15,7.51,7.93,.78,-16,-.33,lo=189,hi=6200,room=.042)
    clip("close","snap",R-6.4,6.137,6.187,.56,-22,-.33,lo=190,hi=6100,room=.08)
    for i,(f,p,d) in enumerate([(5,.62,-31),(17.4,-.42,-29),(35,.27,-31),(58,-.66,-36),(75,.51,-33),(88,.17,-34)]):
        crystal(f,p,d,[.74,.87,1.16,.69,.92,.83][i],i)

def release(motion):
    # Trim the exterior bow launch before its downrange impact. Use the
    # filtered wooden thump separately as a short, close-bodied resonance.
    clip("impacts","bow",R,.251,.488,.79,-13,-.09,lo=76,room=.26,drive=1.72)
    clip("impacts","longbow",R,.071,.457,.46,-13,.13,lo=50,hi=7100,room=.18,drive=2.1)
    clip("impacts","snap",R,.393,.51,.92,-13,.02,lo=420,room=.10,drive=1.1)
    clip("impacts","wood",R+.04,12.255,12.353,.32,-15,.02,lo=92,room=.19,tail=.104)
    clip("impacts","bow",R+.06,.519,.999,.468,-13,0,lo=58,hi=622,drive=1.49,room=.33,tail=.49)
    clip("impacts","mitt",R+.27,.23,.469,.254,-18,0,lo=44,hi=225,drive=1.72,room=.12,tail=.43)
    # Short different returns off the cedar edge, without a second sharp attack.
    clip("impacts","bow",R+1.93,.253,.46,.628,-24,.77,lo=90,hi=2900,attack=.021,tail=.178,room=.64)
    clip("impacts","longbow",R+3.38,.071,.45,.391,-26,-.82,lo=125,hi=1840,attack=.028,tail=.286,room=.56)
    clip("impacts","iron",R+.51,.015,.463,.365,-17,0,lo=41,hi=129,attack=.033,tail=.88,room=.06)
    clip("impacts","storm",R+.01,1.01,2.28,.68,-14,0,lo=32,hi=236,room=.35,drive=2,tail=1.21)
    clip("impacts","iron",R+.02,.001,.497,.48,-15,0,lo=34,hi=185,room=.13,tail=.73)
    hold("flight","bow",R+.08,134,.267,.39,.624,-31,(-.07,-.73),lo=86,hi=4700,
         warp=[1.14,1.01,.85],curve=[(R,1),(105,.64),(123,.2),(133,0)],attack=.03,tail=.35)
    # The second cloud of breath slips past the left edge in R01.
    mask("breath2",R+2,17.579,18.568,1.045,-20.5,[(99,-.24),(105,-.46),(111,-.80),(120,-.94)],
         curve=[(99,0),(102,.39),(105,.91),(108,1.05),(110,.86),(112,.52),(116,.18),(121,0)],label="release ")
    # A separate, smaller sound at the moment the nock comes free.
    string_stop=NK
    clip("flight","twang",string_stop,.096,.233,.67,-18,-.54,lo=100,hi=5200,room=.34)
    hold("flight","longbow",string_stop,168,.114,.215,.68,-28,(-.44,-.64),
         curve=[(string_stop,1.16),(124,.71),(141,.33),(168,0)],lo=181,hi=1960,
         attack=.014,tail=.51,room=.36,warp=[1.14,.96,.86,.82])
    clip("flight","whip",string_stop-4,.043,.409,.68,-24,(-.54,.31),lo=250,hi=5400,room=.16)
    clip("weather","crust",R+.47,.041,.39,.39,-20,(-.26,.84),lo=670,hi=8300,room=.22)
    clip("weather","ice",R+1.74,3.55,4.92,.79,-34,(.15,-.67),lo=2200,room=.25)
    clip("weather","air",R+.56,17.55,18.79,.65,-21,(-.27,.68),lo=520,hi=10200,
         room=.21,attack=.15,tail=1.27)
    clip("flight","swish",R-1,.068,.491,.415,-15,(-.68,.26),lo=241,hi=5800,
         attack=.17,tail=.57,room=.31)
    for i in range(11):
        f=R+1+42*(i/16)**1.7
        crystal(f,(-1)**i*rng.uniform(.23,.96),rng.uniform(-36,-30),rng.uniform(.55,1.29),i)
    # Flutter amplitude and direction follow the arrow's first bending mode.
    # Use measured geometry, not an unsynchronised audio oscillator.
    f0=R+1
    f1=196
    angles=np.arange(f0,f1+.25,.25)
    bends=np.array(motion["bend"])
    wing=line(f0,(f1-f0)*SPF,list(zip(angles,bends)))/.0314
    x=cloud(cut("fly",20.544,20.646,.64),len(wing),4096)
    x=drift(x,[.78,1.12,1.2,1.27,1.32],len(x))
    place("flight",f0,x,-29,-wing*.54,lo=79,hi=810,attack=.09,tail=.95,avg=True,
          shape=.22+.96*abs(wing)**1.17,room=.06,tag="fly, scaled by flex")
    x=cloud(cut("swish",.189,.439,.56),len(wing),4096)
    place("flight",f0,x,-30,wing*.53,lo=420,hi=5200,attack=.14,tail=1.15,avg=True,
          shape=.20+.8*abs(wing)**1.36,room=.045,tag="fletching")

def slipstream(profile):
    # One continuous rush follows the physics clock. The field around it follows
    # a different curve, opening in B3 and dropping away behind the fire.
    frames=np.arange(R,H+1)
    motion=np.array(profile["speed"])
    if not np.all(np.isfinite(motion) & (motion>=0)):
        raise ValueError("Invalid arrow travel at frame "+str(frames[np.argmin(motion)]))
    speed=np.clip((motion/.063)**.68,.045,1.24)
    L=(H-R)*SPF
    level=line(R,L,list(zip(frames,speed)))
    gust=cloud(cut("staff",.046,.204,.55),L,4096)
    air=cloud(cut("swish",.134,.511,1.04),L,4096)
    ridge=line(R,L,[(R,0),(111,1.2),(158,.59),(207,.95),(264,.72),(306,1.18),
                     (339,.56),(370,.38),(S,.2),(424,1.08),(T,.52),(B,.18),
                     (506,.52),(540,.24),(565,.03),(M,.025),(648,.12),(673,.82),
                     (712,1.46),(745,1.62),(759,2.96),(H,0)])
    shape=level*ridge
    spin=np.array(profile["roll"])
    turn=line(R,L,list(zip(frames,np.sin(spin))))
    place("flight",R,gust,-28,turn*.17,lo=61,hi=530,avg=True,shape=shape*(.94+.15*turn),
          attack=.06,tail=.1,room=.04,tag="shaft air")
    place("flight",R,air,-31,-turn*.31,lo=480,hi=7700,avg=True,shape=shape*(.9+.26*turn),
          attack=.08,tail=.07,room=.06,tag="feather air")
    bed("weather","air",R+1,H,4,.77,-34.5,[(R,0),(125,.75),(165,.49),(212,.73),
        (305,1),(368,.33),(415,.84),(T,.3),(B,.12),(507,.83),(526,.62),(559,.27),
        (M,.11),(640,.08),(685,.47),(719,.76),(737,.49),(760,.24),(H,.06)],130,8400,1.28)
    bed("weather","branch",113,449,22,.53,-31,[(113,.19),(235,.85),(321,1.24),
        (S,.45),(430,.71),(448,0)],36,1320,1.16)
    # The horizon comes into view as the camera swings behind the shaft.
    # The massive fire is distant. Individual close crackles wait for the cart.
    bed("weather","flames",128,452,17.47,.316,-39,
        [(128,0),(180,.74),(221,.38),(277,1.05),(314,1.22),(361,.7),
         (S,.12),(420,.55),(449,.04)],61,1070,.83,attack=.76,tail=.61,drive=2.3)
    # The mass below the arrow is heard at a fraction of its usual speed.
    war=[(132,0),(172,.36),(218,.72),(270,.6),(308,.98),(345,1.13),(361,.62),
         (S,.16),(404,.49),(427,.85),(451,.52),(T,.11),(B,0)]
    bed("battle","horde",132,B,10.25,.35,-33,war,76,1090,1.39)
    bed("battle","storm",152,T,5.91,.405,-32,war,30,189,.51)
    hold("battle","cry",204,345,.51,1.6,.375,-32,(.5,-.58),lo=78,hi=1770,
         attack=1.61,tail=1.24,room=.54,warp=[1.08,1,.87,.68])

def spear_data(file=None):
    file=file or ROOT/"work"/"ARMY"/"data"/"passes.json"
    return json.loads(file.read_text()) if file.is_file() else []
def spears(passes,layout,matches):
    # All camera minima supplied by ARMY. The centre of each rush maps to
    # the closest approach, including the change of camera side.
    if not passes: raise ValueError("ARMY passes.json not found")
    markers=[]
    # The layout sheet is rounded to integer frames. Use the animated
    # camera and pole minima for the edit, with a half-frame bound against
    # the layout marks. Each match must agree on world X and passing side.
    targets={}
    for cue,dist,side,x in layout:
        f=min((r for r in passes if r[2]==side and abs(x-r[3])<.09 and r[0] not in targets),
              key=lambda r:abs(r[0]-cue)+2*abs(r[1]-dist))[0]
        assert abs(f-cue)<=1 and f not in targets,(cue,f,x)
        targets[f]=cue
    takes=[("poles",3.72),("staff",.101),("fly",1.949),("swish",.343),("poles",7.738),
           ("fly",3.091),("poles",10.114),("poles",12.392),("fly",20.584),
           ("poles",14.349),("fly",22.489),("poles",15.449),("poles",16.629)]
    for i,(f,dist,side,x) in enumerate(passes):
        k,c=takes[i%len(takes)]
        v=[.48,.78,.42,.62,.86,.55,.73,.65][i%8]
        # At the three slowest speeds the later lobe of this rush is louder.
        if k=="swish" and v<.6: c=.3681
        p=(1 if side=="right" else -1)*np.clip(1.06-.38*dist,.54,.92)
        duration=.18 if k!="swish" else .287
        pre=min(c-.001,duration)*.96
        # Keep distinct close passes in a cluster. The rest become a whisper.
        near=sum(1 for q,t,s,_ in passes if abs(q-f)<4 and t<dist+.0001 and s==side)
        bodies=sum(max(0,1-abs(q-f)/6)*max(0,1.2-t) for q,t,_,_ in passes)
        d=-14.2-17*(dist-.34)-min(8,4*(near-1))-max(0,bodies-1.6)*1.55
        # A pole and a quieter high-frequency wake, both on the passing side.
        ref=targets.get(f,f)
        peak_frame=float(np.clip(f,ref-.5,ref+.5)) if layout else None
        clip("flight",k,f-pre/v*FPS,c-pre,c+duration,v,d,
             [(f-7,p*.43),(f,p),(f+3,p*.93),(f+9,p*.26)],lo=58,hi=5800,
             attack=.09,tail=.11,room=.16,align_peak=peak_frame)
        markers.append([f,k,log[-1][-1]])
        if f in targets:
            matches.append([ref,side,x,dist,f,k,log[-1][-1]])
        if dist<.76:
            # The narrow wake of the leading edge is distinct from the broad
            # displacement of the pole. Stagger the width in the thickest rows.
            top,tc,w=[("swish",.343,.18),("staff",.101,.089),
                      ("fly",12.811,.102),("poles",.214,.153),
                      ("cloth",2.235,.131)][i%5]
            rate=v*(1.06+.11*(i%4))
            clip("flight",top,f-w*FPS/rate,tc-w,tc+1.24*w,rate,d-5.2,
                 (p*.45,p),lo=480 if top!="cloth" else 930,hi=6900,attack=w*.5,tail=w*.58,room=.14)
    for i,(f,g,p) in enumerate([(178,-31,.62),(195,-28,-.82),(227,-29,.42),
                              (260,-25,-.61),(263,-32,-.74),(291,-30,.71),(307,-30,-.6)]):
        crystal(f,p,g,.79+.22*(i%3),i)
    clip("battle","blade3",193,.088,.541,.447,-27,-.71,lo=224,hi=2040,attack=.065,tail=.34,room=.5)
    clip("battle","iron",255,.02,.705,.766,-25,.66,lo=160,hi=1790,attack=.032,tail=.53,room=.39)
    clip("battle","blade2",282,.025,.665,.478,-24,-.54,lo=214,hi=2810,tail=.42,room=.58)
    clip("battle","cloth",203,2.1,2.46,.49,-24,(.36,.81),lo=130,hi=2060,attack=.11,tail=.3)
    clip("battle","hide",270,6.19,6.67,.36,-24,(-.27,-.71),lo=80,hi=2200,attack=.19,tail=.32)
    clip("battle","banner",222,6.03,7.41,.49,-24,-.85,lo=85,hi=1830,attack=.65,tail=.74,room=.17)
    return markers

def swords():
    # Two long, falling voices heard through the wall of slowed air.
    clip("battle","horde",270,1.42,3.84,.477,-27,(-.83,-.62),lo=210,hi=1850,
         attack=1.45,tail=1.196,room=.63,curve=[(270,.15),(315,.76),(351,1),(375,.1)])
    clip("battle","roar",299,3.52,5.18,.374,-28,(.89,.39),lo=180,hi=1320,
         attack=1.22,tail=1.65,room=.61,curve=[(299,.15),(351,.9),(374,.17)])
    clip("battle","yell",301,.425,2.389,.437,-18.5,(-.42,-.81),lo=87,hi=1750,attack=.58,tail=1.62,room=.39,
         curve=[(305,.31),(330,.83),(350,.95),(S-3,.16),(403,.42)])
    hold("battle","cry",327,449,.494,1.809,.334,-28.5,(.64,-.33),lo=72,hi=1570,
         attack=.45,tail=.81,room=.6,warp=[.97,1.15,.91,.68],
         curve=[(328,1),(360,1.07),(S,.11),(408,.61),(446,.03)])
    # Stagger steel, wet footfalls and fabric in depth as the camera descends.
    for f,p,v,k in [(316,-.48,.52,"blade"),(348,.61,.36,"blade3"),(410,-.69,.72,"blade2")]:
        clip("battle",k,f,0,.65,v,-22,p,lo=182,hi=3800,room=.42,tail=.69)
        clip("battle","iron",f,.001,.57,v,-22,p*.55,lo=48,hi=816,room=.41,tail=.79)
    for f,p,v,g in [(321,.62,.47,-21),(333,-.49,.36,-20),(410,-.72,.45,-20)]:
        clip("battle","mud",f,0,.192,v,g-2,p,lo=79,hi=3800,room=.19)
        clip("battle","step",f+.1,.195,.562,v,g+1,p*.47,lo=40,hi=1180,room=.22,tail=.29)
    clip("battle","swish",335,.07,.695,.42,-17,(.7,-.3),lo=94,hi=2810,attack=.16,tail=.25)
    # No right-hand ground burst at 364 in the frozen picture. The next
    # visible motion is the sword lifted to camera left, without a hit.
    clip("battle","cloth",395.3,17.955,18.511,.739,-22,(-.21,-.61),lo=124,hi=3630,attack=.146,tail=.22)
    clip("battle","knife",386.1,.18,.471,.351,-25,(-.18,-.72),lo=560,hi=5500,
         attack=.19,tail=.145,room=.16,align_peak=402.25)
    clip("battle","fly",387,26.633,27.081,.519,-23,(-.18,-.67),
         lo=135,hi=3600,attack=.31,tail=.32,room=.19,align_peak=398.75)
    # The bell is the tail of a metal strike across the lane.
    clip("battle","blade2",S-34,.023,.683,.36,-18,-.58,lo=123,hi=3400,room=.3,tail=.72)
    clip("battle","ring",S-34,.053,.891,.355,-17.5,-.29,lo=119,hi=2800,room=.43,tail=.81)
    hold("battle","ring",S-33,424,.13,.65,.334,-30,(-.36,.16),lo=94,hi=2150,room=.53,
         attack=.16,tail=.95,warp=[1.06,.99,.95,.84],curve=[(S-33,.4),(S-19,1),(S,.22),(408,.43)])
    # The crossing throws a fan of sparks as we approach it. A soft prelap
    # follows the visible spark stream, keeping the near scrape isolated.
    clip("battle","weld",S-20,.183,.44,.34,-27,(.22,-.23),lo=1340,hi=7340,attack=.125,room=.38)
    clip("battle","sparks",S-13,5.62,6.29,.72,-29,(-.37,.38),lo=2350,hi=9100,attack=.17,tail=.43,room=.39)
    # Point at the gap, then the lens between the blades eight frames later.
    clip("battle","knife",S-10,.37,.61,-.58,-25,(-.21,-.6),lo=870,hi=6900,attack=.19,room=.23)
    clip("impacts","blade2",S,.026,.925,.49,-14,-.12,lo=208,hi=6800,drive=1.46,room=.34,tail=.58)
    clip("impacts","blade",S,0,.421,.54,-16,.11,lo=430,hi=6300,room=.38,drive=1.32)
    clip("impacts","iron",S,0,.75,.48,-15,.05,lo=44,hi=815,tail=.81,room=.34)
    clip("impacts","longbow",S+.22,.072,.342,.295,-19,.01,lo=71,hi=391,room=.21,tail=.42)
    for f,k,a,v,p in [(S-.04,"sheath",.3,.585,-.89),(S+2.5,"saber",.32,.63,.91)]:
        clip("impacts",k,f,a,1.32,v,-17,[(S,p*.25),(S+8,p),(S+21,p*.77),(S+34,p*.43)],
            lo=420,hi=9600,room=.37,tail=.37)
    clip("flight","swish",S+8-9.7,.062,.674,.68,-18,(-.68,.74),lo=80,hi=4070,room=.11)
    clip("battle","weld",S+.41,.196,.476,.36,-24,(-.47,.67),lo=1160,hi=6900,room=.32)
    clip("battle","sparks",S+5,4.21,4.793,.58,-25,(.59,-.53),lo=1710,hi=9300,room=.22)
    hold("impacts","blade",S,440,.032,.282,.42,-32,(.46,-.37),attack=.19,tail=.95,
         lo=280,hi=3710,room=.32,warp=[.97,1,.87,.79])

def banner():
    # Fire reaches us from the cart on the left and then the stakes on the right.
    bed("weather","bonfire",414,B+13,16.25,.71,-32,
        [(414,.01),(437,.38),(453,.89),(T,.31),(B-6,1.16),(B+2,.67),(B+7,0)],110,8200,1.41,drive=4.1)
    clip("weather","flames",418,20.22,22.142,.643,-21,(-.09,-.87),lo=63,hi=2800,
         attack=.93,tail=.64,room=.17)
    clip("weather","flames",435,51.26,52.519,.69,-22,(.23,.92),lo=96,hi=3620,
         attack=.73,tail=.55,room=.23)
    clip("close","banner",432,6.2,6.915,.49,-15.5,(-.42,.15),lo=76,hi=3130,
         attack=.57,tail=.22,room=.19)
    # Impact of taut cloth, stretching, stitches letting go at different speeds.
    clip("impacts","banner",T,6.854,7.181,.388,-15,.08,lo=44,hi=2600,room=.21,drive=1.7,tail=.32)
    clip("impacts","mitt",T,.23,.38,.42,-16,-.09,lo=62,hi=2950,room=.14,drive=1.36)
    clip("impacts","bow",T,.52,.839,.587,-16,0,lo=78,hi=570,drive=1.7,room=.23,tail=.32)
    clip("impacts","step",T,.195,.42,.41,-15,0,lo=39,hi=241,room=.19,drive=2,tail=.34)
    clip("impacts","cloth",T+.52,2.12,2.492,.54,-18,(-.09,.49),lo=180,hi=3700,attack=.03,tail=.19)
    clip("impacts","rip",T+1.99,1.16,1.478,.383,-15,(-.17,-.61),lo=120,hi=4900,room=.12,drive=1.46)
    clip("impacts","rip",T+6.88,1.713,2.01,.427,-15,(.34,.76),lo=260,hi=5480,room=.22)
    for i,(a,b) in enumerate([(11.54,11.71),(12.65,12.89),(13.88,14.13),(16.14,16.32)]):
        p=(-1)**i*(.29+.17*i)
        f=T+(B-T)*[.19,.45,.68,.87][i]
        clip("impacts","bedsheet",f,a,b,[.73,.54,.65,.83][i],-19,p,lo=310,hi=8800,room=.12)
    clip("impacts","banner",B-5.5,25.471,25.86,.64,-18,(-.58,.71),lo=90,hi=4970,
         room=.18,attack=.076,tail=.14)
    # The split canvas opens. The fire front wraps round both ears, then falls
    # away in less than two frames, leaving isolated cold grains.
    # Cloth simulation begins splitting at 476.9. The camera brushes flames
    # at 480-484. The feathers finally clear the far edge at frame 494.
    flame=[(T+3,0),(T+7,.16),(T+11,.89),(T+13,1.08),(B-6,.89),
           (B,.86),(B+3,.55),(B+5,.36),(B+6,0)]
    clip("weather","flare",T+8.47,.063,.562,.914,-16,(-.63,.32),
         lo=81,hi=6320,attack=.071,tail=.31,room=.061)
    bed("weather","flames",T+3,B+11,52.5,.69,-28,flame,47,5620,attack=.04,tail=.013,drive=1.1)
    bed("weather","storm",T+3,B+11,6.89,.79,-28,flame,33,231,.55,tail=.018,drive=1.3)
    # Different swaths of the same recorded flame front approach from each side.
    for pan,src,v in [(-.91,.014,.942),(.91,.98,1.15)]:
        x=cut("flare",src,src+1.74*v,v)
        place("weather",B-24,x,-29,pan,lo=76,hi=9400,avg=True,curve=flame,room=.03,tag="flare")
    for i,(a,v) in enumerate([(5.81,.81),(9.97,1.08)]):
        p=(-1)**i
        clip("weather","bonfire",T+4,a,a+2,v,-16,(.31*p,.93*p),lo=430,hi=10500,
             curve=flame,attack=.12,tail=.02,room=.04)
    clip("weather","sparks",T+7.65,3.88,4.49,.684,-19,(.86,-.71),lo=1300,hi=9530,curve=flame,room=.065)
    clip("flight","swish",B-2.9,.095,.732,.598,-15,(.54,-.41),lo=65,hi=6900,
         attack=.18,tail=.34,room=.07,curve=[(B,.96),(B+5,1.08),(B+7,.3),(B+12,0)])
    for f,p,a in [(B+12,-.77,4.29),(B+16,.4,5.43),(B+23,-.38,6.01),(B+32,.67,8.18)]:
        clip("weather","sparks",f,a,a+.136,.75,-29,p,lo=2270,hi=9750,room=.18)

def split(motion):
    def fibre_frame(m):
        """Frame when the point is m metres inside the opposing shaft."""
        return float(np.interp(m,motion["split"],np.arange(M,674,.125)))
    # The only high note out here is air leaking through a crack.
    bed("weather","air",B+8,M,23.44,.65,-40,
       [(B+8,0),(514,1.18),(546,.71),(575,.41),(M,.13)],178,6800,1.18)
    bed("weather","draft",B+10,M,43.19,.482,-36,
       [(B+10,0),(519,.68),(538,1),(559,.51),(587,.25),(M,.015)],112,1090,.94,tail=.13)
    clip("flight","fly",542,9.751,10.025,.49,-30,-.53,lo=163,hi=3500,room=.24)
    crystal(561,.51,-29,1.2,3)
    # Narrow to the centre as the foe comes into profile at the point.
    rise=[(551,0),(567,.11),(582,.28),(593,.52),(M-2,1),(M-.3,.86),(M,0)]
    # Keep the rising part of the recorded whistle. The collision pre-empts
    # the audible Doppler drop. The narrow source comes in from camera right.
    clip("flight","keening",555,.203,2.162,1,-15.2,[(555,.7),(579,.46),(594,.21),(602,0)],
         lo=1250,hi=5200,attack=.17,tail=.009,room=.093,
         curve=[(555,.2),(566,1.44),(584,1.35),(595,1.12),(602,1.05)])
    hold("flight","whip",551,M,.061,.23,.76,-33,[(551,.71),(586,.26),(M,.07)],
         window=4096,lo=500,hi=6500,room=.16,attack=.43,tail=.012,
         warp=[.72,.82,.94,1.09,1.19],curve=rise)
    clip("flight","swish",M-14.12,.067,.528,.46,-18,(.56,-.06),lo=83,hi=5300,room=.11,
         attack=.17,tail=.26,curve=rise)
    clip("flight","fly",M-4.38,20.487,20.721,.565,-17,.15,lo=94,hi=2660,curve=rise)
    # First the sharp chip, then the weight, then two small remnants of steel.
    clip("impacts","blade",M,0,.58,1.16,-14,-.07,lo=710,hi=14000,room=.47,drive=1.5,attack=.00006)
    clip("impacts","ring",M,.053,1.86,.833,-17,.06,lo=315,hi=6910,room=.46,tail=.86,drive=1.5)
    clip("impacts","blade3",M+.017,0,.085,.344,-16,.18,lo=281,hi=5200,room=.44,drive=1.36)
    clip("impacts","iron",M+.13,0,.854,.656,-15,.01,lo=42,hi=888,room=.47,tail=1.03)
    clip("impacts","mitt",M+.81,.231,.356,.18,-16,0,lo=35,hi=138,attack=.029,tail=.43,room=.11)
    clip("impacts","bow",M+.12,.523,.963,.367,-16,0,lo=42,hi=434,room=.28,tail=.71)
    clip("impacts","wood",M+.29,12.254,12.486,.214,-18,-.07,lo=78,hi=740,room=.24,tail=.63)
    # The first ring travels out across open ground.
    clip("impacts","ring",M+3.94,.056,.885,.69,-24,-.82,lo=421,hi=3800,room=.47,attack=.12,tail=.62)
    clip("impacts","blade",M+5.28,.003,.562,.446,-25,.78,lo=181,hi=3210,room=.55,attack=.084,tail=.68)
    clip("impacts","storm",M+.045,1.009,1.87,.73,-14,-.05,lo=33,hi=254,tail=.93,room=.31,drive=1.85)
    clip("impacts","step",M+.04,.195,.315,.42,-14,0,lo=38,hi=631,room=.25,tail=.17)
    hold("impacts","ring",M+1,662,.067,.394,.728,-33,(.09,-.72),lo=420,hi=3720,
         attack=.09,tail=1.24,warp=[1.09,.98,.94,.89],room=.49)
    clip("impacts","weld",M+.68,.187,.344,.71,-24,(.17,.79),lo=2300,hi=13800,room=.34)
    clip("impacts","saber",M+1.5,.935,1.67,.81,-29,(.39,.93),lo=1330,hi=7850,room=.29)
    # Split along the grain. The stringy fragments and heavier breaks separate.
    for i,(dx,k,a,b,v,g) in enumerate([
        (.077,"wood",12.255,12.495,.33,-15),
        (.108,"split",1.351,1.709,.46,-17),
        (.16,"snap",5.834,6.352,.35,-19),
        (.241,"split",26.28,26.844,.47,-15),
        (.289,"wood",6.155,6.33,.51,-18),
        (.389,"snap",8.411,8.666,.52,-19),
        (.478,"split",2.47,2.89,.57,-18),
        (.54,"wood",8.81,8.97,.46,-17),
        (.633,"wood",3.646,3.85,.58,-19),
        (.781,"split",.366,.658,.403,-16),
        (.881,"rip",.736,.931,.68,-20),
        (.99,"wood",14.614,14.84,.76,-19)]):
        f=fibre_frame(dx)
        p=(-1)**i*(.41+.53*dx)
        clip("impacts",k,f,a,b,v,g,(.55*p,p),lo=65,hi=7820,room=.19,tail=.126,drive=1.45)
    # Hollow, broad, low components of the three bamboo nodes.
    for q,a,p,v in [(.285,12.254,-.29,.218),(.53,6.151,.38,.262),(.775,8.805,-.43,.281)]:
        clip("impacts","wood",fibre_frame(q),a,a+.123,v,-20,p,lo=71,hi=416,room=.27,drive=2.13,tail=.24)
    # The last fibres clear the camera at 658. Let their air continue,
    # while the two slowed-up bamboo reports taper off around the last node.
    fall=[(616,1),(645,1),(652,.91),(657,.52),(661,.14),(665,0)]
    clip("impacts","bamboo",fibre_frame(.17),10.68,11.316,.257,-15,(-.15,-.91),
         lo=65,hi=3740,attack=.105,tail=.317,drive=2.1,room=.23,curve=fall)
    clip("impacts","break",fibre_frame(.249),6.624,7.44,.347,-15,(.16,.86),
         lo=88,hi=4910,attack=.043,tail=.32,drive=1.9,room=.18,curve=fall)
    clip("impacts","bamboo",fibre_frame(.54),13.03,13.633,.554,-18,(.18,-.86),
         lo=131,hi=6450,attack=.014,tail=.18,drive=1.4,room=.23)
    for i in range(25):
        dx=rng.uniform(.134,1.24)
        f=fibre_frame(dx)+rng.uniform(.12,4.1)
        a=[.375,1.414,1.61,2.726,26.348,26.751][i%6]
        p=(-1)**i*rng.uniform(.57,.98)
        clip("close","split",f,a,a+rng.uniform(.044,.14),rng.uniform(.45,1.33),
             rng.uniform(-30,-21),(p*.65,p),lo=650,hi=11700,room=.21)
    clip("close","rope",611,32.01,32.796,.394,-22,(-.28,.4),lo=210,hi=5100,attack=.31,tail=.49)
    clip("close","fibres",646,18.425,18.971,.68,-32,(-.76,.32),lo=480,hi=6600,attack=.18,tail=.26)
    clip("flight","cloth",650.1,23.218,23.63,.86,-21.5,(.74,-.73),lo=330,hi=8200,
         attack=.12,tail=.15,align_peak=657.375)
    clip("flight","staff",655.4,.013,.274,.72,-20,(-.85,.38),lo=123,hi=4760,room=.23,align_peak=658.5)
    clip("weather","branch",623,24.62,26.89,.61,-20,(.41,-.34),lo=40,hi=650,room=.33,
         attack=1.24,tail=1.41)

def catch(motion):
    glove=motion.get("glove")
    H=(glove or {}).get("hit",EV["hand_shut"])
    fast=Z-H<=3.5
    # Physical heartbeat, slightly accelerated by the quickening approach.
    for i,(f,a,v,d) in enumerate([(673,4.05,.63,-20),(703,4.76,.73,-17),
                                  (728,5.546,.81,-15),(748,6.531,.91,-14)]):
        clip("close","heart",f-1.6,a-v*1.6/FPS,a+.59,v,d+2,0,lo=33,hi=530,room=.05,drive=1.9)
        clip("close","heart",f-1.6,a-v*1.6/FPS,a+.59,v,d-1,0,lo=203,hi=736,room=.065,drive=2.25)
        clip("close","step",f,.195,.357,v,d-3,0,lo=143,hi=610,room=.04,drive=2,tail=.153)
        clip("close","mitt",f+5.6,.229,.389,v*.83,d-6,.04,lo=93,hi=531,
             room=.04,drive=2.5,attack=.009,tail=.153)
    bed("weather","branch",668,H,9,.744,-35,
        [(668,0),(693,.41),(718,.98),(745,1.29),(764,1.54),(H,0)],40,1120,.79,tail=.053)
    hold("flight","fly",691,H,22.431,22.56,.87,-26,(.26,0),lo=84,hi=2930,room=.045,
         curve=[(691,0),(719,.31),(740,.53),(759,.94),(H-1,1.43),(H,0)],
         warp=[.8,.91,.97,1.14,1.2],attack=.6,tail=.016)
    if glove:
        # He lets out one short breath and holds. The new exhale is a
        # separate take from the sound of the archer and the last breath.
        if "waiting" in glove:
            mask("breath2",glove["waiting"]-1.5,19.804,20.63,.946,-24.5,(.065,.002),
                 curve=[(711.5,.36),(713.8,.87),(718,1.05),(723,.93),(727,.58),(731,.08),(732.3,0)],
                 label="waiting ")
        clip("close","cloth",glove["lift"],10.616,11.083,.87,-22,(-.76,-.45),lo=181,hi=3490,
             attack=.084,tail=.139,room=.08)
        # First brush of the glove, before the weight hits the palm.
        clip("close","leather",glove["contact"],15.009,15.136,.91,-19,(-.31,-.14),
             lo=227,hi=5480,room=.035,tail=.106)
        rime=[(H+.13,.53,-24),(H+.95,-.43,-22),(H+1.8,.61,-23)] if fast else [
            (H+.21,.53,-24),(H+2.68,-.43,-23),(H+4.19,.61,-26)]
        for i,(f,p,d) in enumerate(rime):
            crystal(f,p,d,.73+.045*i,i+1)
    else:
        clip("close","cloth",737,1.335,1.915,.67,-21,(-.68,-.41),lo=181,hi=3120,
             attack=.22,tail=.17,room=.08)
    rush=glove["whip"] if glove else H-6
    clip("close","cloth",755,14.249,14.764,.861,-20,(-.81,-.19),lo=122,hi=4630,attack=.09,
         room=.11,align_peak=rush-.18,tail=.085)
    clip("close","swish",755,.14,.493,.786,-17.7,(-.7,.015),lo=97,hi=3820,
         attack=.075,tail=.079,room=.05,align_peak=rush)
    if glove and "wrap" in glove:
        clip("close","hide",766.5,16.56,16.751,1.11,-22,-.143,lo=158,hi=4700,room=.04,
             tail=.052,attack=.012,align_peak=glove["wrap"])
    # Catch left of centre. Leather closes hard, fingers tighten, shaft skids.
    clip("impacts","iron",H+.41,.02,.204,.411,-18,0,lo=42,hi=154,attack=.024,tail=.315,room=.08)
    clip("impacts","bow",H+.12,.52,.79,.49,-14,-.04,lo=61,hi=589,room=.072,drive=1.73,tail=.19)
    clip("impacts","mitt",H,.23,.516,.72,-12,-.11,lo=72,hi=11600,room=.12,drive=1.66)
    clip("impacts","longbow",H,.072,.206,.54,-13,-.1,lo=53,hi=3120,room=.16,drive=1.7)
    clip("impacts","step",H,.195,.36,.507,-13,0,lo=33,hi=352,room=.12,drive=2.06,tail=.17)
    clip("impacts","wood",H+.04,12.255,12.368,.64,-16,.12,lo=180,hi=7200,room=.13)
    clip("close","hide",H+.35 if fast else H+.44,7.751 if fast else 7.678,7.914,
         .96 if fast else .794,-15,-.09,lo=138,hi=6700,room=.08)
    clip("close","leather",H+1.15,15.009,15.211,.793,-17,(-.15,.14),lo=95,hi=5430,room=.12)
    clip("impacts","bamboo",H+.24,5.28,5.451,.591,-16,(-.21,.28),lo=146,hi=5220,
         room=.11,drive=1.27,tail=.035)
    clip("impacts","rope",H+.48 if fast else H+.65,6.885 if fast else 6.849,7.024,
         1.08 if fast else .625,-17 if fast else -18,(-.16,.09),lo=170,hi=4170,
         room=.075,attack=.021,tail=.035)
    clip("impacts","fibres",H+.19,19.87,20.042,.684,-28,(-.12,.15),lo=420,hi=6210,
         attack=.056,tail=.049,room=.07)
    close=glove["closed"]-.16 if glove else Z-1.61
    clip("impacts","snap",close,.394,.477,.78,-16,-.12,lo=118,hi=4410,room=.09)
    clip("impacts","mitt",Z-.97 if fast else Z-1.54,.23,.38,.41,-16 if fast else -14,0,lo=43,hi=740,room=.045,drive=1.4)

def real_time(motion):
    # The two clocks meet. Full-rate walla, a foreground exhale and individual
    # weapon impacts. Hollow out a few frames for the lid without losing space.
    lens=E+6
    deck=[(A,1.12),(A+3,.94),(A+11,1.11),(E-2,.66),(E,.47),(E+2,.58),
          (lens-1,.24),(lens,.17),(lens+1.3,.34),(lens+4,1),(O,1.06)]
    bed("battle","horde",A,O+3,14.64,.965,-22,deck,101,10700,1.28,attack=.0013)
    bed("battle","roar",A,O+3,5.32,.861,-26,deck,92,6400,1.37,attack=.002)
    bed("weather","flames",A,O+2,49.98,1,-26,deck,41,6300,attack=.001)
    bed("weather","bonfire",A,O+1,3.25,1,-30,deck,230,11700,1.19,attack=.003)
    clip("battle","cry",A+2.38,.487,1.86,.97,-16,-.71,lo=127,hi=6210,room=.42,curve=deck)
    clip("battle","yell",A,.85,2.28,1.1,-22,.62,lo=180,hi=5780,room=.41,curve=deck)
    for i,(f,p,g) in enumerate([(A,-.28,-14),(A+3.6,.81,-18),(A+8.6,-.72,-16),
                               (A+13.4,.48,-21),(lens+2.6,.69,-19),(lens+4.81,-.55,-17)]):
        k=["blade","blade2","blade3"][i%3]
        clip("battle",k,f,.024 if k=="blade2" else 0,.697,[.77,1.03,.86,.69,1.11,.965][i],
             g,p,lo=157,hi=9500,tail=.29,room=.41,drive=1.52)
    clip("battle","iron",A,0,1.16,.87,-19,.16,lo=55,hi=2400,tail=.49,room=.41)
    clip("battle","step",A+.05,.195,.754,.84,-15,-.38,lo=43,hi=3900,room=.22)
    clip("battle","staff",A+6.2,.017,.245,.88,-17,(.75,-.69),lo=107,hi=6800,room=.26)
    clip("battle","mud",E+3.26,.01,.28,1,-21,.72,lo=133,hi=5400,room=.31)
    clip("battle","saber",lens+.62,.303,1.16,.94,-18,(.65,-.41),lo=450,hi=8860,room=.48)
    # The last exhale catches the light from 820 to 831. Keep its weight
    # and onset, then leave the lid by itself in the close stem at 834.
    grow=[(A,0),(819,0),(821,.4),(827,.94),(830,1.12),(831,.94),(833,0)] if motion.get("glove") else None
    mask("breath2",A+.33,15.32,16.34,1.11,-15,.21,curve=grow)
    # B8 quiver uses the actual post-catch flex.
    f=np.arange(A,O,.1)
    wiggle=np.array(motion["quiver"])
    L=(O-A)*SPF
    x=cloud(cut("twang",.102,.219,.69),L,4096)
    place("flight",A,x,-23,-.22,lo=121,hi=2890,avg=True,room=.09,shape=line(A,L,list(zip(f,wiggle))),
          attack=.005,tail=.17,tag="fist quiver")
    # Small, close, dry lid and glistening edge, with a soft return.
    clip("close","cloth",E-.57,.551,.812,1.41,-19,.1,lo=420,hi=5400,room=.023,attack=.009)
    clip("close","bead",E,.061,.13,.91,-16,.08,lo=410,hi=8320,room=.024,tail=.03)
    # A leather tick by the cheek as he reopens the eye and finds the lens.
    clip("close","hide",lens-.92,6.44,6.59,1.23,-13.7,.13,lo=249,hi=6480,room=.012)

def design(passes,motion):
    draw()
    release(motion)
    slipstream(motion)
    # Some spears are held by animated soldiers. The lowered one
    # crosses underneath the lens and has its own near-field pass in dive.
    moving=[a["shaft"][:4] for name,a in motion.get("actors",{}).items()
            if name!="LOWER" and a["shaft"][1]<1.1]
    motion["army_matches"]=[]
    motion["spear_cues"]=spears(sorted(passes+moving),motion.get("layout_marks",[]),motion["army_matches"])
    swords()
    banner()
    split(motion)
    catch(motion)
    real_time(motion)
    if motion["style"]=="dive":
        from dive import lower_pass
        lower_pass(motion["actors"],motion.get("shoulders",{}))
        if motion.get("turret"):
            from detail import roof,shaft
            roof(motion["turret"])
            shaft(motion)
