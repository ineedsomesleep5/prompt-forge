"""Native, untouched detail strips for the denoise, grain and material review."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
def strip(tag,start,points,count=3,w=396,h=176,source='frames/final',out='board/render_tests'):
    frames=[read(framefile(local(source),f)) for f in range(start,start+count)]
    cols=[]
    for i,img in enumerate(frames):
        parts=[]
        title=np.full((29,w,3),19,dtype=np.uint8)
        cv2.putText(title,f'{tag}   /   f{start+i:04d}    1:1',(10,20),cv2.FONT_HERSHEY_DUPLEX,.48,(214,214,214),1,cv2.LINE_AA)
        for x,y in points:
            t=img[y:y+h,x:x+w]
            assert t.shape==(h,w,3)
            parts.append(t)
        cols.append(np.vstack([title,*parts]))
    png(local(out)/f'{tag}_consecutive.png',np.hstack(cols))
if __name__=='__main__':
    pts=[tuple(map(int,q.split(','))) for q in sys.argv[3:]]
    strip(sys.argv[1],int(sys.argv[2]),pts)
