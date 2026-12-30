"""Compare matching decoded frames against their native graded RGB sources.
Report recovered luma texture and color error, with full-size A/B crops.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
def measure(orig,encoded):
    result={'rgb_mae':round(float(cv2.absdiff(orig,encoded).mean()),3)}
    y,y2=[cv2.transform(im.astype(np.float32),np.float32([[.2126,.7152,.0722]])) for im in (orig,encoded)]
    bias=y2-y
    residuals=[x-cv2.GaussianBlur(x,(5,5),1) for x in (y,y2)]
    # Identify flat shadows on the original only, so flattening from the codec is measurable.
    low=cv2.GaussianBlur(y,(7,7),2)
    flat=(cv2.dilate(low,np.ones((9,9),np.uint8))-cv2.erode(low,np.ones((9,9),np.uint8)))<3
    shadow=(low>=6)&(low<=49)&flat
    result.update(y_bias=round(float(bias.mean()),3),y_abs_p99=round(float(np.percentile(np.abs(bias),99)),3),shadow_pix=int(shadow.sum()))
    if shadow.sum()>2048:
        result.update(flat_shadow_rms=[round(float(np.std(res[shadow])),3) for res in residuals],
                      flat_bias=round(float(bias[shadow].mean()),3))
    return result
def compare(dest,src,out):
    rows={}
    keys=json.loads((dest/'decoded.json').read_text('utf8'))['still_frames']
    for f in keys:
        orig=read(framefile(src,f));decoded=read(framefile(dest/'review',f))
        rows[f]=measure(orig,decoded);print(f,rows[f])
    jsonfile(out/'codec.json',{'source':str(src.relative_to(ROOT)),'decoded':str(dest.relative_to(ROOT)),'rows':rows})
def strip(dest,src,out,f,points):
    parts=[]
    for folder,name in ((src,'Graded'),(dest/'review','Decoded AVC')):
        im=read(framefile(folder,f))
        w,h=624,182
        crops=[]
        for x,y in points:
            c=im[y:y+h,x:x+w]
            assert c.shape==(h,w,3)
            crops.append(c)
        banner=np.full((32,w,3),18,np.uint8)
        cv2.putText(banner,f'{name}    f{f:04d}     1:1',(10,22),cv2.FONT_HERSHEY_DUPLEX,.52,(220,220,220),1,cv2.LINE_AA)
        parts.append(np.vstack([banner,*crops]))
    png(out/f'codec_{f:04d}.png',np.hstack(parts))
if __name__=='__main__':
    dest=local(sys.argv[1]);src=local('frames/final');out=dest/'review'
    if len(sys.argv)>2:
        strip(dest,src,out,int(sys.argv[2]),[tuple(map(int,q.split(','))) for q in sys.argv[3:]])
    else:
        compare(dest,src,out)
