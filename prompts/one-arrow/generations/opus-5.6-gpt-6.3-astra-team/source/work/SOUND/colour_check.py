"""Watch both local proofs in film order. Inspect sampled motion at every camera key.
Only the review sheets, never the export, have labels or meters.
"""
import sys,csv,json,math,subprocess
sys.dont_write_bytecode=True
from pathlib import Path
import numpy as np, soundfile as sf, cv2 as cv
cv.setNumThreads(1)
sys.path.insert(0,'core')
import path
dst=Path("stills/SOUND")
work=Path("work/SOUND")
folder=work/"v2" if "--stage" in sys.argv else Path("sound")
preview=folder/"preview_v2.mp4"
ref=Path(sys.argv[1])
srcdir=Path("render/preview")/ref.stem[len("preview_"):]
step=1 if (srcdir/"F_0002.png").exists() else 2
refcaps=[]
def read(src):
    cap=cv.VideoCapture(str(src))
    assert cap.isOpened(),src
    print(src, "fps",cap.get(cv.CAP_PROP_FPS),"length",cap.get(cv.CAP_PROP_FRAME_COUNT))
    while True:
        ok,img=cap.read()
        if not ok: break
        yield img
    cap.release()
def lum(img):
    return cv.cvtColor(cv.resize(img,(96,54),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
def error(x,y): return float(cv.absdiff(x,y).mean())
with_sound=ref.with_name(ref.stem+"_sound.mp4")
source=with_sound if with_sound.is_file() else ref
for img in read(source):refcaps.append(lum(img))
if with_sound.is_file():
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",str(source),"-map","0:a:0",
                    "-c:a","pcm_s24le",str(work/"decoded_asm.wav")],check=True)
assert len(refcaps)>=840
watched={}
full={}
Y=[]
motion=[]
stereo=sf.read(folder/"one_arrow_mix.wav")[0]
def db(x):return np.maximum(-100,10*np.log10(np.maximum(x,1.e-10)))
L,R=db((stereo.reshape(864,2000,2)**2).mean(axis=1)).T
rms=db((stereo.reshape(864,2000,2)**2).mean(axis=(1,2)))
anchors=[
[1,31,71,95,97,101,109,113,129,165],
[185,205,215,223,231,239,245,255,263,267],
[273,281,293,305,315,329,341,349,363,379],
[383,385,387,389,393,399,407,417,425,433],
[449,463,469,471,477,481,485,493,499,511],
[545,557,575,593,601,603,607,615,633,653],
[685,723,745,755,763,767,769,773,775,777],
[787,805,815,817,825,833,835,841,845,847]]
chosen=set(f for row in anchors for f in row)
old=None
for f,img in enumerate(read(preview),1):
    g=lum(img)
    Y.append(g)
    if f in chosen:full[f]=cv.resize(img,(320,180),interpolation=cv.INTER_AREA)
    if (f-1)%step==0: watched[f]=cv.resize(img,(192,108),interpolation=cv.INTER_AREA)
    m=error(g,old) if old is not None else 0.
    old=g
    if f>=847:assert g.max()<=2,(f,g.max())
    motion.append([f,round(float(g.mean()),2),round(m,3),round(L[f-1],2),round(R[f-1],2),round(rms[f-1],2)])
assert len(Y)==864
Y=np.array(Y)
refcaps=np.array(refcaps)
# Find the corresponding reference frame for each sampled image. Any isolated
# change in the concat preview is recorded instead of slipping the audio.
refs=[]
pixel=[]
for f in range(1,847,step):
    g=Y[f-1]
    possible=range(max(0,f-4),min(len(refcaps),f+2))
    err,lag,j=min((error(g,refcaps[t]),abs(t+1-f),t) for t in possible)
    refs.append([f,j+1,j+1-f,round(err,3)])
    png=srcdir/f"F_{f:04d}.png"
    if png.is_file():
        x=lum(cv.imread(str(png)))
        pixel.append([f,round(error(x,g),3)])
print("Proof to ASM best luma match p50, p95, max, worst frame",np.percentile(np.array(refs)[:,3],[50,95,100]),max(refs,key=lambda s:s[-1]))
if pixel:
    print("Graded PNGs to proof",len(pixel),"worst match",max(pixel,key=lambda s:s[1]))
    assert len(pixel)==846//step
with (work/"motion_v2.csv").open("w",newline="") as fp:
    out=csv.writer(fp)
    out.writerow(["frame","luma","mean_delta","left_db","right_db","rms_db"])
    out.writerows(motion)
with (work/"ref_v2.csv").open("w",newline="") as fp:
    out=csv.writer(fp)
    out.writerow(["frame","nearest_asm","delta","luma_error"])
    out.writerows(refs)
def tile(f,img):
    h,w=img.shape[:2]
    b=np.zeros((h+22,w,3),np.uint8)
    b[:h]=img
    near=min(abs(f-q) for q in [97,112.5,214.5,230.25,244.375,263.25,266.375,385,393,470,476.9,484,494,500,602,766.4,769,771.18,772,817,834,840,847])
    color=(126,218,255) if near<1.1 else (201,201,201)
    cv.putText(b,f"{f:03d}  {rms[f-1]:.1f} dB",(6,h+15),cv.FONT_HERSHEY_SIMPLEX,.41,color,1,cv.LINE_AA)
    for i,chan in enumerate([L,R]):
        x=107+int(np.clip((chan[f-1]+55)/55,0,1)*(w-114))
        cv.line(b,(107,h+7+i*6),(x,h+7+i*6),[(227,158,88),(111,184,223)][i],3)
    return b
def sheet(seq,cols,file,data):
    a=[tile(f,data[f]) for f in seq]
    while len(a)%cols:a.append(np.zeros_like(a[0]))
    m=np.vstack([np.hstack(a[i:i+cols]) for i in range(0,len(a),cols)])
    assert cv.imwrite(str(file),m,[cv.IMWRITE_JPEG_QUALITY,93])
for name,(start,end) in path.BEATS.items():
    keys=[f for f in sorted(watched) if start<=f<=end]
    sheet(keys,8,work/(name+"_motion.jpg"),watched)
    k=np.argmax([motion[f-1][2] for f in keys]);print(name,len(keys),"largest change at",keys[k],motion[keys[k]-1][2])
for i in range(2):
    sheet(sum(anchors[4*i:4*i+4],[]),5,dst/f"colour_sync_{i+1}.jpg",full)
# Decode the complete review copy for listening. Leave the production files alone.
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",str(preview),"-map","0:a:0",
                "-c:a","pcm_s24le",str(work/"decoded_v2.wav")],check=True)
