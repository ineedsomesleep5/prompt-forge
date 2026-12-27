"""king: the scene lives in worlds/board/pub/bk_*.py (one scene for board and king). Builds worlds/king/king.blend"""
import os, runpy
os.environ["BK_WORLD"] = "king"; os.environ["BK_CODE"] = r"{{FOLDER}}\worlds\board\pub"; os.environ.setdefault("BK_SAVE", r"{{FOLDER}}\worlds\king\king.blend")
runpy.run_path(r"{{FOLDER}}\worlds\board\pub\build_dev.py", run_name="__main__")
