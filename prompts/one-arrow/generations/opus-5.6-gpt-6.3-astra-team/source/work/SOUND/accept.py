"""Accept an auditioned, checked staging pass without printing the audio again."""
import sys,json,shutil
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,"sound")
from build import STAGE,OUT,ROOT,STEMS,safe_copy
wave=[f"one_arrow_{s}.wav" for s in (*STEMS,"mix")]
files=wave+["edit.csv","passes.json","motion.json","QC.md"]
timing=json.loads((STAGE/"motion.json").read_text(encoding="utf8"))
assert (STAGE/"QC.md").stat().st_mtime>=max((STAGE/f).stat().st_mtime for f in wave)
if sys.argv[1]=="rough" and timing["style"]=="rough":
    dest=OUT
    files.extend(["preview_v1.mp4","preview_QC.md"])
    assert (STAGE/"preview_QC.md").stat().st_mtime>=(STAGE/"one_arrow_mix.wav").stat().st_mtime
    assert (STAGE/"preview_v1.mp4").stat().st_mtime>=(ROOT/"stills/CAM/roughcut.mp4").stat().st_mtime
    safe_copy(STAGE/"CREDITS_SOUND.md",ROOT/"assets"/"CREDITS_SOUND.md")
elif sys.argv[1]=="next" and timing["style"]=="dive":
    dest=ROOT/"work"/"SOUND"/"next"
    dest.mkdir(exist_ok=True)
    files.extend(["phone.wav","CREDITS_SOUND.md"])
else:
    raise ValueError("Review the requested version and staged motion")
for f in files: safe_copy(STAGE/f,dest/f)
print("Accepted",len(files),"files into",dest.relative_to(ROOT))
