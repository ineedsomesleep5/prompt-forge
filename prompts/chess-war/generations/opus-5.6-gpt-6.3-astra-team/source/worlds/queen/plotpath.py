"""speed / turn rate of the lens per frame from geo/cam.npz"""
import numpy as np; d=np.load("geo/cam.npz"); F,P=d["F"],d["P"]; v=np.linalg.norm(np.diff(P,axis=0),axis=1); print(" ".join("%d:%.0f"%(f,x) for f,x in zip(F,v) if f%3==0))
