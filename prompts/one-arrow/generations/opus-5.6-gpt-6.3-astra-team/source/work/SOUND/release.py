"""Publish an auditioned v2 after the queue has printed and measured it."""
import sys,json
sys.path.insert(0,"sound")
sys.dont_write_bytecode=True
from build import STAGE,OUT,ROOT,STEMS,EV,safe_copy
names=["one_arrow_"+k+".wav" for k in (*STEMS,"no_score","mix")]+["motion.json","passes.json","edit.csv"]
assert json.loads((STAGE/"motion.json").read_text(encoding="utf8"))["events"]==EV
assert (STAGE/"QC.md").stat().st_mtime_ns>=max((STAGE/k).stat().st_mtime_ns for k in names)
assert (STAGE/"AAC.md").stat().st_mtime_ns>=(STAGE/"one_arrow_mix.wav").stat().st_mtime_ns
names+=["QC.md","AAC.md"]
if "--preview" in sys.argv:
    assert (STAGE/"preview_final_QC.md").stat().st_mtime_ns>=(STAGE/"one_arrow_mix.wav").stat().st_mtime_ns
    assert "ASM" in (STAGE/"preview_final_QC.md").read_text(encoding="utf8")
    names+=["preview_final.mp4","preview_final_QC.md"]
for file in names:safe_copy(STAGE/file,OUT/file)
safe_copy(STAGE/"CREDITS_SOUND.md",ROOT/"assets/CREDITS_SOUND.md")
print("Published",len(names),"files and register")
