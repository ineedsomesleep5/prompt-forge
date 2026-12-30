"""Plug-in turntable and cassette-rack motion for SHOPS.
After creating an empty with a zero rest yaw: animate(ob, 'TURNTABLE') or animate(ob,'SPINNER').
Fcurves are baked. No callbacks, live drivers or runs of this helper in the master."""
from math import pi, tau, sin, exp, radians, atan2
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'common'))
import ct

def angle(event,f,x,y):
    start,stop=event['frame'],event['end']
    t=max(0,min(f,stop)-start)/ct.FPS
    coast=max(0,(f-stop)/ct.FPS)
    if event['id']=='SPINNER':
        # a brief take-up of slack, then an eccentric rubbing disk
        return tau/4.6*(t-.149*(1-exp(-8*t))+.28*(1-exp(-coast/.28)))+radians(3.2*sin(45*t)*exp(-4.0*t)+1.29*sin(3*t))
    assert event['id']=='TURNTABLE'
    # The ratchet sticks twice on the first drive. It briefly catches up under load.
    hit=ct.f(ct.BEATS['fashion'][1]-.20)
    px,py,_=ct.cam_rough(hit)[0]
    target=atan2(x-px,py-y)
    def turn(t):
        u=max(0,t-.25)
        return tau/7.8*(u-.12*(1-exp(-u/.12)))+radians(44)*(1-exp(-(u/.86)**2))+radians((1.63*sin(41*t)+.45*sin(83*t))*exp(-4.25*t)+.54*sin(7.1*t)*exp(-t*.34))
    return target+turn((hit-start)/ct.FPS)-turn(t)-tau/7.8*.19*(1-exp(-coast/.19))

def animate(ob,event_id):
    event=ct.events(id=event_id)[0]
    start=event['frame'];end=event['end']
    for frame in sorted({ct.F_START,start-1,*range(start,start+60),*range(start+60,end,4),end,*range(end+1,min(end+28,ct.F_END+1),2),ct.F_END}):
        ob.rotation_euler.z=angle(event,frame,*ob.location[:2])
        ob.keyframe_insert('rotation_euler',frame=frame,index=2)
    a=ob.animation_data.action
    for layer in a.layers:
        for strip in layer.strips:
            bag=strip.channelbag(ob.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:
                    if fc.data_path=='rotation_euler' and fc.array_index==2:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
    ob['machine_cue']=event_id
    return ob
