"""Sample the film's two clocks once and keep the values with the print.
The snapshot lets a later camera be auditioned without losing a previous mix.
"""
import json
from edit import path,EV,np,FPS

def capture(style,actors=None,shoulders=None):
    import arrow
    release=EV["release"]
    frames=np.arange(release,EV["hand_shut"]+1)
    middle=np.arange(EV["points_meet"],674,.125)
    # CAM revised the B3 arc AFTER the 19:40 client picture. Retain that
    # picture's distances in the rush and rotation for rough-cut comparisons.
    def point_x(f): return path.tip(f)[0]
    if style=="rough":
        keys=[(112,1.55),(130,3.0),(168,6.4),(200,10.2),(250,16.4),(290,21.6),
              (312,25),(335,30),(355,34.4),(372,36.9),(385,37.95)]
        curve=path._pchip(keys)
        def point_x(f): return curve(f) if 130<=f<=372 else path.tip(f)[0]
    def clock(f):
        if style=="rough" and 130<=f<=372: return (point_x(f)-.85)/55
        return path.ta(f)
    if style=="dive":
        if actors is None:
            import passes
            actors=passes.actors()
        if not actors: raise ValueError("The moving soldiers are missing from the lower B3 layout")
        if shoulders is None:
            import passes
            shoulders=passes.shoulders()
    else: actors={}
    # The first grey cut predates the faster hand. For the later camera
    # CATCH gives the four distinct moments in the revised B7 action.
    glove=dict(lift=748,whip=763.75,contact=766.4,closed=773) if style=="dive" else {}
    if glove and EV["arrow_stopped"]==772:
        glove.update(hit=769,closed=771.18)
    def tremor(f):
        state=arrow.flex(f)
        # At real speed the nock has settled. Follow the much smaller
        # remaining point motion, which is visible in the macro shot.
        return max(abs(state["c1"])/.021,abs(state["oz"])/.0003)
    stop=EV["arrow_stopped"]
    handle=[dict(frame=float(f),x=path.tip(f)[0],tail_mm=1000*arrow.flex(f)["c2"])
            for f in np.arange(stop-6,stop+5.1,.25)]
    return dict(events=EV,style=style,actors=actors,glove=glove,handle=handle,shoulders=shoulders or {},
        bend=[arrow.flex(f)["y1"] for f in np.arange(release+1,196.25,.25)],
        speed=[(clock(f+.5)-clock(f-.5))*FPS for f in frames],
        roll=[max(0,point_x(f)-1.6)*1.9 if style=="rough" and 130<=f<=372 else path.spin(f) for f in frames],
        split=[path.tip(f)[0]-arrow.foe_tip(f)[0] for f in middle],
        quiver=[tremor(f) for f in np.arange(EV["real_time"],EV["black"],.1)])
def choose(style,snapshot):
    if snapshot is None: return capture(style)
    data=json.loads(snapshot.read_text(encoding="utf-8"))
    if data["events"]!=EV: raise ValueError("Event markers changed. Rebuild without --motion to follow the new edit.")
    return data
