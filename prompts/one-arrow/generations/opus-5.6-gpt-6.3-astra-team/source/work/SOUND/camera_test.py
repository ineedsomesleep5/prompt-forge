"""Construct a private timing check from the currently available camera takes."""
from pathlib import Path
import cv2
import numpy as np
import subprocess,sys
cv2.setNumThreads(1)
root=Path("stills/CAM")
out=Path("work/SOUND")
frames={}
for pattern in ("m[1-6]","k[1-9]"):
    for d in sorted(root.glob(pattern)):
        if d.is_dir():
            for p in d.glob("F_[0-9][0-9][0-9][0-9].png"):
                f=int(p.stem.split('_')[-1])
                frames[f]=p
                if f>750: print(f,p)
movie=out/"temporary_picture.mp4"
proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgr24",
    "-video_size","480x270","-framerate","24","-i","-","-an","-c:v","libx264","-threads","2",
    "-crf","16","-preset","veryfast","-pix_fmt","yuv420p",str(movie)],stdin=subprocess.PIPE)
for f in range(1,865):
    if f in frames:
        y=cv2.resize(cv2.imread(str(frames[f])),(480,270),interpolation=cv2.INTER_AREA)
    if f>=847:y=np.zeros_like(y)
    proc.stdin.write(y.tobytes())
proc.stdin.close()
assert proc.wait()==0
subprocess.run([sys.executable,"sound/mux.py",str(movie),"--stage"],check=True)
