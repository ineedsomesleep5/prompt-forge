"""Verify complete WAV prints without modifying production files."""
import sys,subprocess,hashlib
from pathlib import Path
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def prove(folder,script,tmp,*args):
    p=Path(folder)
    subprocess.run([sys.executable,"-B",script,*args],check=True)
    files=[*p.glob("*.wav"),p/"motion.json",p/"passes.json",p/"edit.csv",p/"QC.md"]
    if p==Path("sound"):files.append(p/"AAC.md")
    if "--preview" in args: files.extend([p/"preview_final.mp4",p/"preview_final_QC.md"])
    for f in files:
        assert sha(f)==sha(Path(tmp)/f.name),f
    print("VERIFIED",folder,len(files),"files",flush=True)
if "--archive" in sys.argv:
    prove("sound/v1","sound/v1/build.py","work/SOUND/v1_rebuild")
    prove("work/SOUND/next","sound/v1/build.py","work/SOUND/v1_rebuild","--motion","work/SOUND/next/motion.json")
else:
    opts=["--preview",sys.argv[sys.argv.index("--preview")+1]] if "--preview" in sys.argv else []
    prove("sound","sound/build.py","work/SOUND/v2",*opts)
    assert sha(Path("assets/CREDITS_SOUND.md"))==sha(Path("work/SOUND/v2/CREDITS_SOUND.md"))
    print("VERIFIED source register",flush=True)
