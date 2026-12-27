import os, sys
if sys.platform == "win32":
    import ctypes; k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
HERE = os.environ.get("BK_CODE", r"{{FOLDER}}\worlds\board"); sys.path[:0] = [HERE, r"{{FOLDER}}\shared"]
import bpy, bk_scene
W = os.environ.get("BK_WORLD", "board"); T = bk_scene.build(W)
if os.environ.get("BK_SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["BK_SAVE"], compress=False); print("SAVED", os.environ["BK_SAVE"])
