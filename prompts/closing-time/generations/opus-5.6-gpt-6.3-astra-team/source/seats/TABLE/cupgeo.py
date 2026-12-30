"""Shared cup geometry facts, millimetres, numpy only. Origin = centre of the base, +X faces the film camera."""
import numpy as np
R0,R1,HW=28.0,39.2,87.0       # outer wall radius at base / under the rim, height of the wall
WALL=.42; RIM_R=1.55; RIM_C=(R1+1.15,87.95); TOPZ=RIM_C[1]+RIM_R   # 89.5
LEVEL=TOPZ-7.0                # coffee surface
SEAM=np.radians(58.0)         # angle of the seam; the sun motif then sits at -14 deg
LAP=8.0; STEP=.36
DRIP_T=np.radians(27.0)
def router(z): return R0+(R1-R0)*np.asarray(z)/HW
def rinner(z): return router(z)-WALL
def deform(x,y,z):
    """out of round, finger dents, slight lean. In and out in mm"""
    a=np.arctan2(y,x); r=np.hypot(x,y); t=np.clip(z/90,0,1)
    k=1+t**2*.0085*np.cos(2*(a-.9))+t*.0025*np.cos(3*a+1.1)+.0016*t*np.cos(5*a+.3)
    d=0
    for a0,z0,sa,sz,dp in ((np.radians(97),47,.20,9,.95),(np.radians(74),30,.17,8,.55),(np.radians(-104),44,.25,11,1.15),(np.radians(112),64,.18,8,.45)):
        da=(a-a0+np.pi)%(2*np.pi)-np.pi; d=d+dp*np.exp(-(da/sa)**2-((z-z0)/sz)**2)
    r2=r*k-d*np.clip(r/20,0,1)
    return r2*np.cos(a)+.0045*z, r2*np.sin(a)-.003*z, z
def drip_x(z):
    """sideways wander of the drip centre line, mm of arc"""
    z=np.asarray(z,float); return .9*np.sin((87-z)/9.0)*np.clip((87-z)/20,0,1)+.35*np.sin((87-z)/3.1+1)
DRIP_END=50.0
