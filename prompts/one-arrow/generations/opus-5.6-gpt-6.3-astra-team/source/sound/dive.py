"""Lower pass between soldiers, for CAM's post-rough B3 curve.
These accents are omitted when printing against the original client picture.
"""
from edit import clip,hold,bed,line,mix,sends,sample

def ride(bus,points):
    a,b=points[0][0],points[-1][0]
    sel=slice(sample(a),sample(b))
    gain=line(a,sample(b)-sample(a),points)
    mix[bus][sel]*=gain[:,None]
    sends[bus][sel]*=gain

def lower_pass(actors,shoulders):
    listen,turn,lower=(actors[n] for n in ("LISTEN","TURNER","LOWER"))
    near=listen["hat"][0]
    far=turn["hat"][0]
    breath=turn["mouth"][0]
    point=lower["point"][0]
    cross=lower["shaft"][0]
    pan=lower["shaft"][4]
    # The crowd shuts off the distant wash. Near cloth, wet straw and breath
    # occupy the sides, with only a short reflection from the shoulder pieces.
    ride("battle",[(183,1),(204,.75),(215,.36),(238,.25),(254,.39),(263,.5),
                   (274,.79),(284,.52),(302,.63),(325,1)])
    ride("weather",[(185,1),(217,.39),(244,.35),(259,.64),(276,.56),(304,1.04),(318,1)])
    ride("flight",[(192,1),(210,.84),(234,.76),(251,.86),(255,.73),
                   (261,.53),(266,.43),(270,.64),(275,.89),(279,.97),
                   (288,.72),(306,.66),(319,1)])
    # The tighter early dive passes two neck wraps in quick succession.
    # Align the recording peaks, leaving their soft lead-ins intact.
    if "right" in shoulders and "left" in shoulders:
        r,rd,rp=shoulders["right"]
        l,ld,lp=shoulders["left"]
        clip("close","cloth",r-6.432,2.081,2.551,.578,-18.1-9*(rd-.25),(.21,.93*rp),
             lo=177,hi=4650,attack=.14,tail=.25,room=.069)
        clip("close","hide",l-4.8875,6.398,6.843,.442,-19.9-9*(ld-.4),(-.47,.91*lp),
             lo=92,hi=3830,attack=.063,tail=.257,room=.09)
        # Two curtains of powder leave the hats. They begin in the distance
        # at 205 and 236, reaching the lens at 234.25 and 270.375 (B3 slide).
        # Fine air carries the hiss. Ice gives it irregular grain, very low.
        for start,nearby,pan,src,grain,level in [
                (205,234.25,-.86,27.02,2.9,-40),(236,270.375,.81,40.73,4.2,-42)]:
            shape=[(start,0),(start+5,.08),(nearby-10,.32),(nearby-2,.92),
                   (nearby,1),(nearby+3,.7),(nearby+9,0)]
            clip("weather","air",start,src,src+2.1,.91,level,(.23*pan,pan),
                 curve=shape,avg=True,lo=1820,hi=9900,attack=.12,tail=.1,room=.08)
            clip("weather","ice",start,grain,grain+1.31,.697,level+7,(.42*pan,pan),
                 curve=shape,lo=2810,hi=9400,attack=.11,tail=.12,room=.055)
    else:
        clip("close","cloth",202,2.081,2.551,.578,-21,(.16,.85),lo=177,hi=4650,attack=.14,tail=.25,room=.12)
        clip("close","hide",209,6.398,6.843,.442,-20,(.52,.83),lo=92,hi=3830,attack=.063,tail=.257,room=.11)
    clip("close","bamboo",near-16.8,3.52,3.996,.636,-23,(.47,.81),lo=362,hi=5700,attack=.125,tail=.136,room=.11)
    # A man at the right glances up. The man at left turns, then follows us.
    clip("close","cloth",near-10.334,7.23,7.78,.614,-18,(.35,.91),lo=190,hi=5300,attack=.24,tail=.15,room=.082)
    clip("close","leather",far-10.1,15.71,16.225,.792,-19,(-.46,-.86),lo=86,hi=3300,attack=.115,tail=.12,room=.09)
    clip("close","breath2",breath-11.015,14.32,15.026,.651,-19.6,(-.52,-.91),lo=128,hi=4100,attack=.18,tail=.44,room=.25)
    clip("close","blade2",far-1.87,.025,.349,.439,-25,-.72,lo=381,hi=3400,room=.17,attack=.022,tail=.47)
    clip("close","cloth",lower["hat"][0]-14,1.39,1.942,.719,-21,(.23,.8),lo=147,hi=6400,attack=.115,tail=.18,room=.08)
    # A moving spear passes under the point, then under us a few frames later.
    # Its bindings creak on the right. Only air crosses the centre.
    clip("flight","staff",cross-4.28,.019,.251,.46,-14,[(cross-4,.31),(cross,pan),(cross+6,-.38)],lo=57,hi=3120,attack=.089,tail=.16,room=.11)
    clip("flight","swish",point-6.81,.177,.547,.584,-16.5,(.32,-.17),lo=330,hi=7500,attack=.138,tail=.156,room=.18)
    clip("close","rope",lower["grip"][0]-4.9,4.521,4.793,.626,-24,(.61,.42),lo=138,hi=2470,attack=.086,tail=.075,room=.09)
    # Unmask the distance after the front row. Different air on either side
    # and a receding voice mark the sudden scale change without another hit.
    opening=[(267,0),(278,.19),(289,1.07),(307,.96),(317,.73),(336,0)]
    bed("weather","air",267,336,32.14,.84,-32,opening,184,7710,1.52)
    clip("battle","horde",267,13.35,14.93,.56,-23,(-.89,-.63),lo=147,hi=2100,curve=opening,room=.61,tail=.74)
    clip("battle","horde",267,7.03,8.76,.472,-24,(.93,.66),lo=91,hi=1640,curve=opening,room=.66,tail=.76)
    hold("battle","iron",269,324,.19,.64,.378,-33,(.29,-.4),lo=55,hi=610,room=.41,
         curve=opening,attack=.57,tail=.76,warp=[1.05,1,.913,.87])
    # The spear at the parry comes up on the left before the brighter
    # metal. A thin pass keeps the right side clear for the powder.
    clip("flight","fly",340.8,12.687,12.97,.71,-20,(-.48,-.89),lo=360,hi=5400,
         attack=.088,tail=.145,room=.14)
    # Past the front rank, the man thrown backwards on camera right is
    # suspended above a cloud of slush. Pass through its edge, no new hit.
    clip("weather","step",328,.304,.648,.34,-21,(.38,.88),lo=240,hi=4700,
         attack=.27,tail=.32,room=.16)
    clip("weather","crust",336,.057,.239,.39,-23,(.47,.93),lo=610,hi=7900,
         attack=.094,tail=.19,room=.09)
    clip("weather","ice",340,6.109,6.359,.51,-26,(.34,.81),lo=1120,hi=8100,
         attack=.06,tail=.19,room=.07)
