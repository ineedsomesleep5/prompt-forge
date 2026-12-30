import numpy as np, json
a=np.load('core/army_layout.npz'); b=np.load('work/ARMY/stage/army_layout.npz'); ma,mb=a['men'],b['men']; n=int((ma[:,0]<60).sum()); m=int((mb[:,0]<60).sum()); print("front half men", n, m, "same", n==m and np.abs(ma[ma[:,0]<60]-mb[mb[:,0]<60]).max())
sa,sb=a['spears'],b['spears']; sa,sb=sa[sa[:,0]<60],sb[sb[:,0]<60]; print("spears", len(sa),len(sb), len(sa)==len(sb) and np.abs(sa-sb).max()); fa,fb=a['flags'],b['flags']; fa,fb=fa[fa[:,0]<60],fb[fb[:,0]<60]; print("flags", len(fa),len(fb), len(fa)==len(fb) and np.abs(fa-fb).max())
