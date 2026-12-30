"""Local offline picture check. Streams the preview in order, never re-encodes it.
The labels and levels live on contact sheets only, outside the production image.
"""
from pathlib import Path
import sys,json,math,csv
sys.dont_write_bytecode=True
import cv2 as cv
import numpy as np
import soundfile as sf
sys.path.insert(0,"core")
import path
cv.setNumThreads(1)
work=Path("work/SOUND")
target=Path("stills/SOUND")
master=Path("sound")
if "--stage" in sys.argv: master=work/"stage"
src=master/"preview_v1.mp4"
if "--file" in sys.argv: src=Path(sys.argv[sys.argv.index("--file")+1])
cap=cv.VideoCapture(str(src))
assert cap.isOpened()
fps=cap.get(cv.CAP_PROP_FPS)
print("fps",fps,"frames",cap.get(cv.CAP_PROP_FRAME_COUNT))
assert abs(cap.get(cv.CAP_PROP_FRAME_COUNT)/fps-36)<1e-4
E=path.EV
passes=json.loads((master/"passes.json").read_text())
beats=[
    [1,8,17,33,48,60,73,80,89,96],
    [96,97,98,100,104,108,112,113,117,126],
    sorted([round(row[0]) for row in sorted(passes,key=lambda r:r[1])[:10]]),
    [315,341,366,381,384,385,386,390,393,396],
    [445,453,461,E["banner_touch"]-1,E["banner_touch"],477,484,489,E["banner_through"],503],
    [537,573,595,601,602,603,607,616,634,652],
    [696,742,755,764,767,768,769,772,775,776],
    [816,817,818,831,833,834,837,840,846,847]
]
want={f for row in beats for f in row}
want.update(range(90,119))
for k in E:
    want.update(range(math.floor(E[k])-4,math.ceil(E[k])+8))
imgs={}
def db(x):return 20*np.log10(np.maximum(x,1.e-5))
audio=sf.read(master/"one_arrow_mix.wav")[0]
level=db(np.sqrt((audio.reshape(-1,2000,2)**2).mean(axis=(1,2))))
record=[]
prev=None
last=None
for f in range(1,865):
    i=math.floor((f-1)*fps/24)
    if i!=last:
        ok,x=cap.read()
        assert ok,f
        last=i
        gray=cv.cvtColor(cv.resize(x,(320,180),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
    if f in want:imgs[f]=cv.resize(x,(320,180),interpolation=cv.INTER_AREA)
    motion=cv.absdiff(gray,prev).mean() if prev is not None else 0
    prev=gray
    record.append([f,round(float(gray.mean()),3),round(float(motion),3),int(gray.max()),round(float(level[f-1]),3)])
cap.release()
with (work/"motion.csv").open("w",newline="") as fp:
    w=csv.writer(fp)
    w.writerow(["film_frame","luma","mean_change","brightest","rms_dbfs"])
    w.writerows(record)
def sheet(rows,name):
    tiles=[]
    for row in rows:
        group=[]
        for f in row:
            tile=np.zeros((206,320,3),np.uint8)
            tile[:180]=imgs[f]
            txt=f"F{f}    {level[f-1]:.1f} dB    delta {record[f-1][2]:.1f}"
            cv.putText(tile,txt,(6,197),cv.FONT_HERSHEY_SIMPLEX,.46,(125,219,255) if f in E.values() else (203,203,203),1,cv.LINE_AA)
            group.append(tile)
        tiles.extend([np.hstack(group[i:i+5]) for i in (0,5)])
    cv.imwrite(str(target/(name+".jpg")),np.vstack(tiles),[cv.IMWRITE_JPEG_QUALITY,94])
sheet(beats[:4],"rough_sync_1")
sheet(beats[4:],"rough_sync_2")
for k,f in E.items():
    v=round(f)-1
    print(k,"Luma, mean picture change, max pixel, dBFS on frame",f,record[v][1:],
          "peak image change within 3f",max(record[v-3:v+4],key=lambda r:r[2])[:3])
print("tail max",max(row[3] for row in record[E['black']-1:]))
