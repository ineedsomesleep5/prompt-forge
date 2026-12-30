"""Final audio review on the 864-frame local picture. Writes no production media."""
from frozen import cv, np, sf, work, Path, get, sheet, subprocess
import csv,sys
folder=work/"v2" if "--stage" in sys.argv else Path("sound")
preview=folder/"preview_final.mp4"
stills=Path("stills/SOUND")
pcm=sf.read(folder/"one_arrow_mix.wav")[0]
def lum(x):return cv.cvtColor(cv.resize(x,(96,54),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
cap=cv.VideoCapture(str(preview));assert cap.isOpened()
archive=[];holds=0
prior=None
for i in range(1,865):
    ok,frame=cap.read();assert ok
    im=lum(frame)
    if i>=847:
        assert im.max()<3
        ref=np.zeros_like(im)
    elif i==1 or get(i)!=get(i-1):
        ref=lum(cv.imread(str(get(i))))
    else:holds+=1
    delta=cv.absdiff(im,prior).mean() if prior is not None else 0.
    err=float(cv.absdiff(ref,im).mean())
    assert err<4.0,(i,err)
    left,right=10*np.log10(1.e-12+(pcm[(i-1)*2000:i*2000]**2).mean(0))
    archive.append([i,get(i).name if i<847 else "black",round(err,4),round(delta,4),
                    round(left,2),round(right,2)])
    prior=im
assert not cap.read()[0]
cap.release()
assert holds==846-(120+127+26+295),holds
print("Verified",len(archive),"frames including",holds,"holds, 18 black. Worst luma",max(archive,key=lambda r:r[2]))
with (work/"final_review.csv").open("w",newline="") as fp:
    w=csv.writer(fp);w.writerow(["frame","picture","luma_difference","motion","L_dBFS","R_dBFS"])
    w.writerows(archive)
for i,frames in enumerate((
    [1,17,28,51,76,94,97,105,112,115,121,145,166,181,184,187,205,208,211,214,
     223,229,235,244,253,262,265,268,289,304,322,334,343,352,364,379,385,391,400,406],
    [460,469,478,490,499,505,529,549,555,575,595,601,603,613,631,645,653,657,659,691,
     713,719,729,751,757,761,765,767,769,771,773,809,817,821,827,831,834,836,840,846]),1):
    sheet(stills/f"final_sync_{i}.jpg",frames,300,5,pcm)
subprocess.run(["ffmpeg","-v","error","-y","-i",str(preview),"-vn","-c:a","pcm_s24le",
                "-ar","48000","-t","36",str(work/"decoded_final.wav")],check=True)
assert sf.info(work/"decoded_final.wav").frames==1728000
