import glob,OpenEXR,numpy as np
def rd(p):
    f=OpenEXR.File(p); return {k:v.pixels for part in f.parts for k,v in part.channels.items()}
a=rd(glob.glob('render/frames/_old/R02_r2_*/0177.exr')[0]); b=rd('render/frames/R02/0177.exr')
for k in a:
    if k in b and a[k].shape==b[k].shape:
        x=np.nan_to_num(a[k].astype('f')); y=np.nan_to_num(b[k].astype('f')); d=np.abs(x-y); print(k,x.shape,'mean %.5f'%d.mean(),'p99.9 %.4f'%np.quantile(d[::3,::3],.999),'max %.3f'%d.max(),'level %.4f / %.4f'%(np.abs(x).mean(),np.abs(y).mean()))
