"""Image comparison for device matching, sample tuning and denoiser tests."""
from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'farm'))
from imaging import *
def diff(a,b):
    assert a.shape==b.shape and a.dtype==b.dtype
    d=cv2.absdiff(a,b);ae=d.astype('float32').mean(axis=2)
    return {'mean_abs_rgb':round(float(d.mean()),4),'rmse_rgb':round(float(np.sqrt((d.astype('float32')**2).mean())),4),
            'p99_abs':round(float(np.percentile(ae,99)),2),'worst_channel':int(d.max()),
            'pixels_over_20':int(np.count_nonzero(ae>20)),'pixels_over_50':int(np.count_nonzero(ae>50))}
def main():
    p=argparse.ArgumentParser();p.add_argument('dirs',nargs='+');p.add_argument('--frames',default='1,313,793');p.add_argument('--name',default='fixture_comparison')
    z=p.parse_args()
    crops={1:(927,210),2:(927,210),3:(927,210),313:(847,351),793:(690,640)}
    sheet=[];report={}
    for f in frange(z.frames):
        x,y=crops.get(f,(700,300))
        ref=read(framefile(local(z.dirs[0]),f))
        row=[];report[f]={}
        for folder in z.dirs:
            m=read(framefile(local(folder),f));name=Path(folder).name
            d=diff(ref,m);report[f][name]=d
            row.append(m[y:y+300,x:x+420])
            if folder!=z.dirs[0]:print(f,name,d)
        sheet.append(np.hstack(row))
    png(ROOT/'bench'/(z.name+'.png'),np.vstack(sheet))
    jsonfile(ROOT/'bench'/(z.name+'.json'),report)
if __name__=='__main__':main()
