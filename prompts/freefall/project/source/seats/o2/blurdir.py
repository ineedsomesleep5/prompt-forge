"""does the blur point the way the pieces travel, and is it as long as the shutter? compares the motion vectors that build.py hands to Cycles with the true path. blender -b --factory-startup -P blurdir.py"""
import sys, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; __file__ = str(H / "clay.py"); sys.argv = sys.argv[:1] + ["--", "bd", "w=640"]
exec(compile((H / "clay.py").read_text().split("for f in fs:")[0], "clay_head", "exec"))
import motion
print("ATTR", [a.name + ":" + a.data_type for a in build._obs["rows"].data.attributes], "shutter", s.render.motion_blur_shutter, s.render.motion_blur_position, s.render.use_motion_blur, s.render.fps)
