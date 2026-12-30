"""Exercise the read-only delivery checks without modifying any master."""
from pathlib import Path
import sys,subprocess,hashlib
sys.dont_write_bytecode=True
sys.path.insert(0,"sound")
import mux
p=mux.OUT
stage=mux.STAGE
source=(stage if "--stage" in sys.argv else p)
movie=source/"preview_final.mp4"
def check(path,alternate):
    digest=hashlib.sha256(path.read_bytes()).digest()
    mux.check_result(path,source,"test",no_score=alternate)
    assert digest==hashlib.sha256(path.read_bytes()).digest()
    print("VERIFIED",path.name,"alternate" if alternate else "main",flush=True)
check(movie,False)
try: mux.check_result(movie,source,"wrong print",no_score=True)
except AssertionError as exc: print("VERIFIED mismatch detected",exc,flush=True)
else: raise RuntimeError("Scored print was accepted for the alternate")
for k,codec,suffix in (("mix","pcm_s24le","mov"),("no_score","aac","mp4"),("no_score","pcm_s24le","mov")):
    file=stage/("test_delivery."+suffix)
    extra=["-b:a","384k"] if codec=="aac" else []
    try:
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(movie),"-i",str(source/("one_arrow_"+k+".wav")),
            "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a",codec,*extra,str(file)],check=True)
        check(file,k=="no_score")
    finally:file.unlink(missing_ok=True)
