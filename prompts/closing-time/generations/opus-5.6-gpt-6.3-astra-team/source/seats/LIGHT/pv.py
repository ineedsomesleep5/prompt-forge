"""pv.py: gathers CAMERA's finished preview frames and runs the flash rule on every unbroken stretch. Prints the worst second of each"""
import glob, os, re, shutil, subprocess, sys
D = sys.argv[1] if len(sys.argv) > 1 else "master/v1c/audit/preview_30pct_16spp_e8293ee377"; O = "seats/LIGHT/test/pv"; os.makedirs(O, exist_ok=True)
for p in glob.glob(D + "/*_*/f????.png"):
    q = O + "/" + os.path.basename(p)
    if not os.path.exists(q) or os.path.getmtime(q) < os.path.getmtime(p): shutil.copy2(p, q)
F = sorted(int(re.findall(r"f(\d{4})", p)[0]) for p in glob.glob(O + "/f????.png")); R = []
for f in F:
    if R and f == R[-1][1] + 1: R[-1][1] = f
    else: R.append([f, f])
for a, b in R:
    if b - a > 24: print(a, b, subprocess.run([sys.executable, "seats/LIGHT/flash.py", O, str(a), str(b)], capture_output=True, text=True).stdout.strip().replace("\n", " | "), flush=True)
    else: print(a, b, "short")
