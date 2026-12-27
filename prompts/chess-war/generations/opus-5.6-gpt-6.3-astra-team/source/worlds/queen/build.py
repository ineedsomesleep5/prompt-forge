"""CHESS WAR world 5 queen: builds worlds/queen/queen.blend from the published modules in pub/"""
import os, runpy, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.argv = ["build_dev.py", "--", os.path.join("..", "queen.blend")]
sys.path.insert(0, os.path.join(H, "pub")); runpy.run_path(os.path.join(H, "pub", "build_dev.py"), run_name="__main__")
