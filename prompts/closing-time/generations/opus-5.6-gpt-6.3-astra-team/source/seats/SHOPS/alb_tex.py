"""linear brightness of my print sheets: share of pixels brighter than .80 or darker than .02"""
from PIL import Image; import numpy as np, os
D="{{FOLDER}}/seats/SHOPS/tex/"
for n in ("covers","vhs","posters","small","signs","booth","fab_floral","fab_hounds","fab_plaid"):
    p=D+n+"_names.png"; p=p if os.path.exists(p) else D+n+".png"
    if not os.path.exists(p): print("missing",n); continue
    a=np.asarray(Image.open(p).convert("RGB").reduce(2),np.float32)/255; l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); y=l@np.array([.2126,.7152,.0722],np.float32)
    print("TEX %-11s max %.2f  p99 %.2f  median %.2f  over .80: %.2f %%  under .02: %.1f %%"%(n,y.max(),np.percentile(y,99),np.median(y),100*(y>.8).mean(),100*(y<.02).mean()))
