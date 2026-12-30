"""copy LIGHT's modules only if they compile, so a test render never meets a half-saved file"""
import shutil, os, py_compile, sys
C=r"{{FOLDER}}/common/"; D=r"{{FOLDER}}/seats/SHOPS/snap/"
try:
    for n in ("rig.py","power.py"): shutil.copy2(C+n,D+n+".new"); py_compile.compile(D+n+".new",cfile=D+"x.pyc",doraise=True)
    for n in ("rig.py","power.py"): os.replace(D+n+".new",D+n)
    print("light modules fresh")
except Exception as e: print("keeping the last good light modules:",str(e)[:120])
sys.exit(0 if os.path.exists(D+"rig.py") else 1)
