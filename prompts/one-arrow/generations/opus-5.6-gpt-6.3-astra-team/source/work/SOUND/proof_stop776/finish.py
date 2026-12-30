"""V2 perspective and dynamics, after the frame-based Foley edit.
All score material is edited from two finished Sound recordings. There is
no procedural instrument, oscillator, sequencer or external fetch here.
"""
from edit import (np,EV,STEMS,RATE,SPF,sample,line,filterband,rms,amp,db,peak,
                  mix,sends,clip,cut,bed,place,trim)
H=EV["hand_shut"]
Z=EV["arrow_stopped"]
A=EV["real_time"]
O=EV["black"]

def depth():
    """A dark reflection from behind camera left. A second, clearer flame
    overtakes the first from the right just before we escape the cloth.
    """
    clip("weather","bonfire",469,14.03,15.11,.71,-21,(-.75,-.97),lo=79,hi=2950,room=.41,
         attack=.12,tail=.22,avg=True,curve=[(469,0),(475,.15),(480,.62),(485,.34),(493,.03),(500,0)])
    clip("weather","flames",474,38.31,39.37,.84,-24,(.35,.96),lo=99,hi=10400,room=.067,
         attack=.16,tail=.068,avg=True,curve=[(474,0),(480,.09),(486,.65),(494,1),(498,.42),(500,0)])
    clip("weather","flare",473,.196,1.091,.76,-18,
         [(473,-.93),(482,-.75),(487,.07),(492,.81),(499,.96)],lo=100,hi=7100,
         attack=.19,tail=.16,room=.095,curve=[(473,.32),(485,1),(497,.61),(500,0)])

def return_layers():
    """Return to full speed. Keep the floor of the impact down the centre.
    The crowd has different people, horses and a rolling fire at the sides.
    """
    swell=[(A,1.09),(820,1.07),(825,.94),(829,.83),(832,.47),(834,.3),
           (839,.10),(841,.18),(844,.93),(O,.79)]
    # An abrupt low-end onset, from actual iron and close thunder.
    clip("impacts","storm",A,1.005,2.41,.82,-17.8,0,lo=34,hi=118,avg=True,
         attack=.0007,tail=.21,room=.047,drive=3.25,curve=swell)
    clip("impacts","iron",A,.011,.646,.428,-18.5,0,lo=46,hi=142,avg=True,
         attack=.0018,tail=.16,room=.09,drive=2.28,curve=swell)
    clip("impacts","mitt",A,.232,.338,.297,-13,0,lo=50,hi=242,attack=.0003,
         drive=2.16,tail=.25,room=.1)
    clip("impacts","bow",A+.06,.52,.94,.638,-18,.07,lo=69,hi=1190,drive=2.35,tail=.37,room=.24)
    clip("battle","horse",A+.14,.757,1.837,1.01,-11.2,(.8,.46),lo=228,hi=5600,
         attack=.011,tail=.16,room=.22,curve=swell)
    clip("battle","horse",A+12,2.33,2.965,1,-23,-.62,lo=138,hi=3250,
         attack=.05,tail=.25,room=.13,curve=swell)
    clip("battle","roar",A,1.95,3.33,1.025,-23,-.92,lo=154,hi=7600,
         attack=.001,tail=.064,room=.18,avg=True,curve=swell)
    clip("battle","horde",A,9.2,10.76,1.05,-23,.87,lo=109,hi=8650,
         attack=.002,tail=.15,room=.19,avg=True,curve=swell)
    clip("weather","flare",A,.067,1.487,1.073,-28,-.52,lo=103,hi=6610,
         attack=.002,tail=.06,room=.04,avg=True,curve=swell)
    bed("weather","air",A,O,13.8,1,-28,swell,136,7800,1.72,attack=.002,tail=.01)

def spread(bus,knots):
    # Widen only the difference signal above the physical weight of the hit.
    # Mid remains exactly as cut, including the whistle and centred transients.
    y=mix[bus]
    s=filterband((y[:,0]-y[:,1])*.5,135,None,2)
    w=line(1,len(y),knots)
    delta=s*(w-1.)
    y[:,0]+=delta
    y[:,1]-=delta

def ride(bus,knots):
    y=mix[bus]
    y*=amp(line(1,len(y),knots))[:,None]

def room():
    spread("flight",[(1,1),(128,1),(171,1.45),(215,1.75),(294,1.73),(323,1.3),
                     (379,1),(454,1.3),(490,1.5),(510,1),(603,1),(625,1.89),
                     (653,1.9),(684,1),(817,1),(846,1.1)])
    spread("battle",[(1,1.16),(114,1.1),(172,1.63),(289,1.62),(351,1.7),
                     (377,1.39),(408,1.44),(478,1.3),(621,1),(817,1.12),(847,1.18)])
    spread("weather",[(1,1.04),(169,1.23),(309,1.53),(389,1.27),(452,1.34),
                      (474,1.74),(495,1.82),(509,1.16),(675,1.07),(817,1.24),(846,1.31)])
    spread("close",[(1,1),(164,1),(200,1.37),(266,1.53),(291,1.06),(602,1),(617,1.84),
                    (654,1.91),(679,1),(847,1)])
    spread("impacts",[(1,1),(378,1),(385,.81),(393,1.26),(412,1.16),(461,1.12),
                      (475,1.61),(494,1.64),(518,1),(602,.9),(607,1),(615,2.21),
                      (657,2.16),(681,1),(766,.97),(790,1)])
    for k in STEMS:
        if k=="score": continue
        ride(k,[(1,.85),(93,.83),(97,.08),(117,.62),(171,.21),(268,.1),(309,-.73),
                (335,-1.73),(355,-1.3),(376,.1),(385,.25),(410,.35),(448,.22),
                (463,.55),(470,4.8),(478,5.1),(495,5.35),(501,-1.3),(516,-.44),
                (549,.06),(590,1.3),(602,.13),(611,.19),(621,.87),(654,.83),
                (673,.45),(755,.89),(768,.49),(776,0),(817,0),(846,0)])
        # Remove any filter residue from the two deliberate dropouts.
        mix[k][sample(Z):sample(A)]=0
        mix[k][sample(O):]=0

    # Preserve the crack at the cloth, let the roar fill the moment behind
    # it, then make room for the cold field. The soft knee affects this
    # passage only and shares gain across the additive tracks.
    start=EV["banner_touch"]
    s=slice(sample(start),sample(501))
    y=sum(mix[k][s] for k in STEMS)
    strength=line(start,len(y),[(470,0),(473,.38),(478,.65),(482,1),(495,1),(499,0)])
    ratio=abs(y)*strength[:,None]/.765
    smooth=np.tanh(ratio)/np.maximum(1e-12,ratio)
    for k in STEMS: mix[k][s]*=np.where(ratio<1e-9,1.,smooth)

def suspended():
    # The close hand terminates all music and all reflection. What remains
    # is recorded air, a single double-pulse, tiny tightening and an ember.
    a,b=sample(Z),sample(A)
    x=cut("air",32.7,34.8,.82,True)[:b-a]
    place("weather",Z,x,-64.2,lo=148,hi=5150,avg=True,width=1.21,room=0,
          attack=.077,tail=.054,tag="air behind mask")
    clip("close","heart",781.3,4.0,4.738,.543,-36,0,lo=29,hi=295,
         room=0,drive=1.8,attack=.012,tail=.21)
    clip("close","heart",781.3,4.0,4.738,.543,-43,.08,lo=144,hi=558,
         room=0,drive=2.14,attack=.013,tail=.21)
    clip("close","leather",787.2,15.84,16.133,.601,-41,(-.38,-.21),lo=201,hi=3510,
         room=0,attack=.08,tail=.153)
    clip("weather","sparks",807.1,4.271,4.45,.81,-43,.38,lo=1200,hi=8240,
         room=0,attack=.005,tail=.113)
    # Only one struck ring survives the cut to black.
    clip("flight","ring",844.6,.055,.751,.87,-25,.06,lo=402,hi=5100,attack=.0016,
         room=0,tail=.327,curve=[(844.6,1),(847,1),(853,.64),(864,0)])
    for k in ("close","weather"):
        trim(mix[k][a:b],.007,.021)

def score():
    # Direct trims of the two original instrumental takes. The three edits
    # of the same hit are aligned to the picture, at native speed.
    for frame,level in [(EV["release"],-14.1),(EV["swords"],-15.6),(EV["points_meet"],-15)]:
        x=cut("odaiko",.281,3.79,1,True)
        place("score",frame,x,level,lo=31,hi=3300,room=0,attack=.0004,
              width=.71,tail=.58,tag="odaiko")
    n=sample(Z)-sample(640)
    x=cut("bowed",2.28,7.99,1,True)[:n]
    place("score",640,x,-37.4,lo=45,hi=2800,room=0,avg=True,attack=.43,
          tail=.013,width=.91,tag="bowed")
    mix["score"][sample(Z):]=0

def shape_return():
    # Let bass carry the first half second. Leave enough headroom for the
    # same passage on an inexpensive mono speaker.
    for k in ("battle","weather"):
        ride(k,[(816.99,0),(817,-2),(824,-2),(829,-1.9),(833,0)])
    # Control the exceptional half-second with a local soft knee ahead of
    # the full-program linked true-peak limiter, leaving the blink untouched.
    s=slice(sample(A),sample(834))
    y=sum(mix[k][s] for k in STEMS)
    gain=line(A,len(y),[(A,1.39),(822,1.45),(829,1.46),(834,1)])
    knee=line(A,len(y),[(A,.363),(829,.363),(834,4)])
    ratio=abs(y)*gain[:,None]/knee[:,None]
    scale=gain[:,None]*np.tanh(ratio)/np.maximum(ratio,1e-12)
    level=amp(line(A,len(y),[(A,-1.30),(829,-1.30),(834,0)]))
    for k in STEMS: mix[k][s]*=scale*level[:,None]
