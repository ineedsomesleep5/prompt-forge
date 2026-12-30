import sys, faulthandler; faulthandler.dump_traceback_later(12, exit=False); faulthandler.dump_traceback_later(12, repeat=True)
sys.argv[-3:] = ["8000", "512", "1"]; exec(open("work/ASM/t_lod.py").read())
