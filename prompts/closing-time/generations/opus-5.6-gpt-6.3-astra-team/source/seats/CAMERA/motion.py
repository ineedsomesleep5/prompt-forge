"""Numerical audit of actual exported camera data, deliberately independent of path generator."""
from pathlib import Path
import sys,os,json
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
root=here.parents[1]; out=root/'board/preview'
sys.path.insert(0,str(root/'common'))
import ct as c
def read(fn):
    data=json.loads(Path(fn).read_text(encoding='utf8')); rows=data['frames']
    arr={k:np.array([r[k] for r in rows]) for k in rows[0]}
    rot=Rotation.from_quat(arr['quat'],scalar_first=True)
    P=arr['pos']; t=c.t(arr['f']); dt=1/c.FPS
    assert np.all(arr['f']==np.arange(c.F_START,c.F_END+1))
    assert np.max(abs(np.linalg.norm(arr['quat'],axis=1)-1))<2e-6
    assert np.min(np.sum(arr['quat'][1:]*arr['quat'][:-1],axis=1))>.999
    vel=np.diff(P,axis=0)/dt
    speed=np.linalg.norm(vel,axis=1)
    turn=(rot[1:]*rot[:-1].inv()).magnitude()*180/np.pi/dt
    yr=np.diff(arr['yaw'])/dt; pr=np.diff(arr['pitch'])/dt
    rotacc=np.sqrt(np.diff(yr)**2+np.diff(pr)**2)/dt
    snap=dict(version=data['version'],fps=c.FPS,n=len(t),vmax=float(speed.max()),omax=float(turn.max()),
              rmax=float(abs(arr['roll']).max()),angular_accel=float(rotacc.max()))
    for title,x,y in [('record',12.50,13.30),('tv',15.50,16.30),('fashion',18.5,19.3),('arcade',21.5,22.3),('hero',31.76,33.76),('hold',57.6,59.96)]:
        sl=slice(c.f(x)-1,c.f(y)-1)
        snap[title]=dict(time=[x,y],mean_vel=float(np.mean(speed[sl])),max_vel=float(speed[sl].max()),mean_deg=float(np.mean(turn[sl])),max_deg=float(turn[sl].max()))
    snap['clockwise_after_wide']=bool(np.max(yr[c.f(33):c.f(37.7)])<0)
    def xp(ti,p):
        dv=rot[ti].inv().apply(np.asarray(p)-P[ti])
        return .5+dv[:,:2]*np.array([-1,c.RES[0]/c.RES[1]])*arr['lens'][ti,None]/36/dv[:,2,None]
    for name,p in [('thread',(-c.CLOCK_HALF-.025,.15,c.CLOCK[2]+.3)),('pendant',c.PENDANT),('exit',c.EXIT_SIGNS[0])]:
        uv=xp(slice(0,c.f(4)),p)
        snap[name]=[uv.min(0).tolist(),uv.max(0).tolist()]
    rad=.0419
    allrim=np.concatenate([xp(slice(c.f(48)-1,None),np.array(c.CUP)+[rad*np.cos(a),rad*np.sin(a),.0895]) for a in np.arange(0,2*np.pi,.03)])
    snap['rim_48_end']=[allrim.min(0).tolist(),allrim.max(0).tolist()]
    assert np.all((allrim>=0)&(allrim<=1))
    print(json.dumps(snap,indent=1))
    (out/'camera_metrics.json').write_text(json.dumps(snap,indent=2),encoding='utf8')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':'#385059','text.color':'#e6e6df','xtick.color':'#bac7ca','ytick.color':'#dcded9','axes.labelcolor':'#dcded9','figure.facecolor':'#122029','axes.facecolor':'#142630'})
    fig,A=plt.subplots(6,1,figsize=(17,9),sharex=True,gridspec_kw=dict(height_ratios=(1,1.25,1,.7,1,.9)))
    hi='#ecb86c';cold='#69cbc6';rose='#de929a'
    def line(ax,y,name,color=cold):
        ax.plot(t[:len(y)],y,color=color,lw=1.6,label=name)
        ax.set_xlim(0,c.t(c.F_END+1))
    line(A[0],speed,'speed')
    A[0].axhline(2.4,color=rose,lw=.9,ls='--');A[0].set_ylabel('m/s');A[0].set_ylim(-.1,2.7)
    line(A[1],turn,'Net angular speed',hi); line(A[1],yr,'Yaw velocity')
    A[1].axhline(45,color=rose,lw=.8,ls='--'); A[1].axhline(-45,color=rose,lw=.8,ls='--')
    A[1].set_ylabel('degrees/s'); A[1].set_yticks([-45,0,45]);A[1].legend(loc='lower right',frameon=False,ncol=2,fontsize=8)
    line(A[2],arr['yaw'],'yaw');A[2].set_ylabel('Yaw (°)');A[2].set_yticks([-180,-90,0,90,180])
    line(A[3],arr['pitch'],'pitch',hi);A[3].set_ylabel('Pitch (°)')
    line(A[4],arr['lens'],'lens',cold);A[4].set_ylabel('Lens (mm)');A[4].set_yticks([24,28,32])
    ax=A[4].twinx();line(ax,arr['fstop'],'f-stop',rose);ax.set_ylabel('f-stop',color=rose)
    line(A[5],arr['focus'],'focus');A[5].set_ylabel('Focus (m)');A[5].set_yscale('log')
    ax=A[5].twinx();line(ax,arr['exposure'],'EV',hi);ax.set_ylabel('EV',color=hi)
    for ax in A:
        ax.grid(axis='y',c='#2a404c',lw=.5);ax.set_xticks(np.arange(0,61,2))
        for i,(name,(a,b)) in enumerate({'clock':(0,4),**c.BEATS}.items()):
            if not i%2:ax.axvspan(a,b,color='white',alpha=.034)
            ax.axvline(a,color='#385059',lw=.5)
            if ax is A[0]:ax.text((a+b)/2,2.93,name.upper(),ha='center',fontsize=8,color=hi if name in ('hero','clock','last') else '#cdd8db')
    A[5].set_xlabel('Film time (seconds)')
    fig.subplots_adjust(left=.067,right=.955,top=.89,bottom=.079,hspace=.22)
    fig.text(.067,.963,'CLOSING TIME    /    CAMERA     '+str(data['version']),weight='bold',fontsize=18)
    fig.text(.955,.963,f"{len(t)} FRAMES AT {c.FPS} FPS      MAX {speed.max():.2f} m/s      {turn.max():.2f} °/s      {snap['rmax']:.2f}° ROLL",ha='right',fontsize=12,color=hi)
    fig.savefig(out/'camera_speed.png',dpi=107)
    plt.close(fig)
if __name__=='__main__': read(sys.argv[1] if len(sys.argv)>1 else root/'common/camera.json')
