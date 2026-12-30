"""Stage and inspect the print in one queue ticket. This never publishes it."""
import sys,subprocess
from pathlib import Path
def run(*args): subprocess.run([sys.executable,"-B",*args],check=True)
run("sound/build.py",*sys.argv[1:])
if "--preview" in sys.argv:
    run("work/SOUND/sync_view.py","--stage")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i","work/SOUND/stage/preview_v1.mp4",
                    "-map","0:a:0","-acodec","pcm_s24le","work/SOUND/decoded.wav"],check=True)
