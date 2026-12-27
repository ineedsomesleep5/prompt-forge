"""CHESS WAR, world 5: queen (frames 1201-1500, plates 1171-1200). Builds the whole scene headless and saves worlds/queen/queen.blend"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qn_boot import *
def build(save=None):
    wipe(); s = bpy.context.scene
    import qn_kit; qn_kit.COL.clear(); qn_kit._SK.clear(); from qn_kit import key, sky, stars, moon, cloudsea, sun, liquid, MOON, look, gate, army; import qn_scene as Q; from qn_beats import camera
    sky(s); stars(); moon(); cloudsea(); Q.mountains(); sl = sun("moonlight", MOON, 4.6, (.70, .82, 1.), 6); key(sl.data, "energy", [(1320, 4.6), (1350, 3.4), (1388, 3.4), (1394, 4.6), (1436, 4.2), (1456, 1.9), (1500, 1.4)]); s2 = sun("skylight", (-.55, -.10, .83), 1.5, (.50, .68, 1.), 20); key(s2.data, "energy", [(1320, 1.5), (1350, .8), (1388, .8), (1394, 1.5), (1440, 1.3), (1458, .9), (1500, .7)]); log("sky")
    c = bpy.data.cameras.new("QN_cam"); cam = bpy.data.objects.new("QN_cam", c); s.collection.objects.link(cam); c.lens = 24; c.sensor_width = 36; c.clip_start = .5; c.clip_end = 40000; s.camera = cam; gate.bake_camera(cam, camera(), 1165, 1501)
    Q.hero(); Q.gown(liquid("gown", .55, .085, flow=.30)); log("queen"); Q.roads(); log("roads"); Q.giants(); log("giants"); Q.army_ring(); Q.horse(); log("army"); Q.explosion(); log("explosion"); Q.galaxy(); Q.court(); Q.gate_out(); Q.drift(); Q.birds(); s["cw_volume"] = "0,256,1"; gate.add_debris(cam, 1201, bpy.data.materials["QN_liquid_drops"], 9., 60, "drop"); log("galaxy, gate")
    look.apply(s, "queen"); s.frame_set(1201)
    if save: look.pack(); bpy.ops.wm.save_as_mainfile(filepath=save, compress=False); log("saved", save, "%.0f MB" % (os.path.getsize(save)/2**20))
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    if a: ramgate.enter(heavy=False); build(os.path.join(HERE, a[0]))
    elif not os.environ.get("QN_NOSAVE"): build(os.path.join(HERE, os.environ["QN_SAVE"]) if os.environ.get("QN_SAVE") else None)
