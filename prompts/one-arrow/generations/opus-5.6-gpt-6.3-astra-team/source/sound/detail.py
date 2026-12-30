"""The far roof, and two quiet details of the same arrow throughout the flight."""
from edit import np,sample,clip,cut,place,cloud,drift,line,EV,SPF

def roof(turret):
    # Start the sound after light. This is the 24 fps screen-time delay for
    # the roughly 90 m trip across the field, without stretching it twice.
    frames,elapsed,distance,pan=np.array(turret).T
    heard=frames+distance*24/343
    def mark(t): return round(float(np.interp(t,elapsed,heard)),4)
    a,b=mark(0),mark(.325)
    stereo=list(zip(heard,pan))
    # Low, uneven groans from the timber as the rafters fold inward.
    bend=[(a,0),(mark(.063),.47),(mark(.187),.97),(b,1),
          (mark(.4),.79),(mark(.51),.27),(mark(.56),0)]
    clip("weather","wooden",a,.59,2.43,.507,-33.2,stereo,
         lo=55,hi=716,attack=.17,tail=.67,room=.37,curve=bend)
    clip("weather","rope",a,20.17,21.551,.392,-34.2,stereo,
         lo=143,hi=1340,attack=.38,tail=.75,room=.44,curve=bend)
    # The flare reaches maximum at .30 s on FIRE's clock. Small breaks
    # in the roof precede a dull roll and then disappear under the whistle.
    clip("weather","split",b-9,26.321,26.972,.303,-37.7,stereo,
         lo=136,hi=1740,attack=.18,tail=.54,room=.57,curve=bend,align_peak=b)
    fold=[(mark(.13),0),(mark(.25),.33),(b,.8),(mark(.365),1),
          (mark(.464),.51),(mark(.53),.23),(595,0)]
    clip("weather","storm",mark(.13),12.65,14.795,.746,-45.2,stereo,avg=True,
         lo=43,hi=229,attack=.38,tail=.83,room=.13,curve=fold)

def shaft(motion):
    # Keep the familiar vibration of the nock and the fletching. Small
    # changes of slipstream follow the arrow's own rate of spin. Avoid a
    # second whistle competing with the incoming point or with the steel.
    start=EV["nock_leaves_string"]
    stop=motion["glove"]["hit"]
    n=sample(stop)-sample(start)
    t=EV["release"]+np.arange(len(motion["roll"]))
    turn=line(start,n,list(zip(t,np.sin(motion["roll"]))))
    speed=line(start,n,list(zip(t,np.clip(np.array(motion["speed"])/.068,.1,1.2))))
    env=line(start,n,[(start,0),(124,.28),(140,.83),(158,1),(178,.4),(198,.63),
        (222,.29),(241,.42),(260,.27),(288,.85),(312,.96),(341,.54),
        (358,.7),(376,.39),(385,.04),(394,.22),(408,.83),(434,1.04),
        (467,.64),(477,.29),(493,.16),(507,.52),(524,.37),(552,.10),
        (572,.04),(602,0),(614,.34),(632,.78),(651,.46),(663,.64),
        (681,.75),(702,.39),(719,.22),(738,.61),(751,.76),(759,.84),
        (765,.47),(stop,0)])
    # These are extended tails of the recorded bowstring and arrow flyby.
    # Independent windows keep the existing reflections and other cues fixed.
    rng=np.random.default_rng(118)
    body=cloud(cut("twang",.109,.216,.92),n,4096,rng)
    body=drift(body,[.97,1.04,.98,1.07,1.02,1.075,.94,1.015,1.12],n)
    place("flight",start,body,-37.7,turn*.126,lo=260,hi=1410,avg=True,attack=.13,
          shape=env*(.78+.24*speed+.134*turn),tail=.061,room=.033,tag="nock wake")
    edge=cloud(cut("whip",.067,.208,.57),n,6144,rng)
    edge=drift(edge,[.81,.94,.965,.86,1.0,.83,.792,.9,1.02],n)
    place("flight",start,edge,-44.1,-turn*.18,lo=677,hi=3520,avg=True,attack=.21,
          shape=env*(.82+.24*speed-.196*turn),tail=.075,room=.027,tag="fletching wake")
