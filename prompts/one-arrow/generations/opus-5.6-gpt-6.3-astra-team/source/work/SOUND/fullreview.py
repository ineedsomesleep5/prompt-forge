"""Join the print to the preview, decode it and check the moving picture."""
import sys,subprocess,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
src=Path(sys.argv[1])
st=Path("work/SOUND/v2")
for f in ("one_arrow_mix.wav","motion.json","passes.json","edit.csv"):
    assert hashlib.sha256((st/f).read_bytes()).digest()==hashlib.sha256((Path("sound")/f).read_bytes()).digest()
subprocess.run([sys.executable,"-B","sound/mux.py",str(src),"--stage"],check=True)
subprocess.run([sys.executable,"-B","work/SOUND/colour_check.py",str(src),"--stage"],check=True)
print("Both proofs decoded. Review in work/SOUND and stills/SOUND.")
