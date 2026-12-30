"""Cup, coffee, bubbles, drip. All builders return data in metres, origin = base centre."""
import numpy as np, bpy, math
import cupgeo as g
from tb import *
M=.001
def cup_mesh(name,mats,na=300,nz=64,crush=0,seed=0,simple=False):
    """one skin: outer foot -> outer wall -> rolled rim -> inner wall -> floor. mats: outer paper, rim, inner, """
    # angles: even, plus a tight cluster at the lap edge
    a=np.linspace(0,1,na,endpoint=False)
    if not simple: a=np.unique(np.concatenate([a,np.linspace(0,.0016,7),1-np.linspace(.00002,.0016,7),1-g.LAP/213-np.linspace(-.004,.004,6)]))
    n=len(a); th=g.SEAM+2*np.pi*a
    s=(1-a)*213.0                                             # mm before the lap edge
    lap=g.STEP*np.where(s<g.LAP+1.5,1-np.clip((s-g.LAP+1.5)/3,0,1)**2*(3-2*np.clip((s-g.LAP+1.5)/3,0,1)),0)
    lap=np.where(a<.0012,g.STEP*(1-np.clip(a/.0012,0,1))**2,lap)   # tiny fillet so the edge catches light
    zs=np.concatenate([np.linspace(0,1,nz)*(g.HW-.6)+.15]); ro=g.router(zs)
    prof=[(g.R0-.36,.0,0,1,0)]+[(r,z,0,1,0) for r,z in zip(ro,zs)]                       # r,z,mat,lapweight,rimflag
    c=np.radians(np.linspace(-128,196,22)); prof+=[(g.RIM_C[0]+(g.RIM_R+.04*np.sin(3*q))*np.cos(q),g.RIM_C[1]+g.RIM_R*np.sin(q)*.97,1,.55,1) for q in c]
    zi=np.concatenate([np.linspace(87.6,g.LEVEL+2.5,12),np.linspace(g.LEVEL+2.2,g.LEVEL-2.5,12),np.linspace(g.LEVEL-5,7.5,14)]); prof+=[(g.rinner(z),z,2,-.5,0) for z in zi]
    prof+=[(g.rinner(7)-.9,6.6,2,0,0),(g.rinner(7)-2.2,6.4,2,0,0),(16,6.3,2,0,0),(0.01,6.25,2,0,0)]
    P=np.array(prof); m=len(P)
    r=P[None,:,0]+lap[:,None]*P[None,:,3]
    rng=np.random.default_rng(seed+5)
    # rim: the roll is never perfect; it swells and pinches a little, and is lumpy where it runs over the lap
    rimw=sum(rng.normal(0,.045)*np.cos(k*th+rng.uniform(0,6.28)) for k in range(2,15)); r=r+rimw[:,None]*P[None,:,4]; z=np.broadcast_to(P[None,:,1],r.shape)+(rimw*.8+.25*np.exp(-((s-3)/4)**2))[:,None]*P[None,:,4]
    x,y=r*np.cos(th)[:,None],r*np.sin(th)[:,None]; x,y,z=g.deform(x,y,z)
    v=np.stack([x,y,z],-1).reshape(-1,3)
    f=grid_faces(n,m,True); mi=np.tile(P[1:,2].astype(int),n).reshape(n,m-1).ravel()
    # uv per corner so the seam does not smear
    ua=np.concatenate([a,[1.0]]); vv=np.clip(P[:,1]/88.0,0,1); I=np.repeat(np.arange(n),m-1); J=np.tile(np.arange(m-1),n)
    uv=np.stack([np.stack([ua[I],vv[J]],-1),np.stack([ua[I+1],vv[J]],-1),np.stack([ua[I+1],vv[J+1]],-1),np.stack([ua[I],vv[J+1]],-1)],1).reshape(-1,2)
    if crush: v=crushed(v,seed)
    me=mesh(name,v*M,f,mats,uv=uv,mi=mi); return me
def crushed(v,seed):
    """stepped on and thirty years flat: rim folded to a slot, wall in broken facets, base disc still stiff"""
    rng=np.random.default_rng(seed); x,y,z=v.T.copy(); a=np.arctan2(y,x); r=np.hypot(x,y); t=np.clip((z-6)/70,0,1); t=t*t*(3-2*t); a0=rng.uniform(0,6.28)
    tri=lambda q:np.abs((q/np.pi)%2-1)*2-1
    fac=0
    for k in range(7):
        n=rng.integers(2,6); fac=fac+rng.uniform(.5,1.0)*tri(n*a+rng.uniform(-.11,.11)*z+rng.uniform(0,6.28))/(1+k*.35)
    wall=np.clip(r/26,0,1)**3
    r=r*(1+t*.10*fac*wall)-3.2*wall*np.clip(tri(z*.13+2*a+rng.uniform(0,6))-.2,0,1)*(.3+t)
    X=r*np.cos(a-a0); Y=r*np.sin(a-a0); sq=1-.80*t; Y2=Y*sq+3.0*t*tri(X*.10+z*.05+1)*(.4+.6*t); X2=X*(1+.30*t)
    z2=z*(1-.12*t)-4*t*np.abs(X2/45); Y2=Y2+z*.34*t                      # keels over to one side
    return np.stack([X2,Y2,z2],-1)
def paper_mats(kind='hero'):
    old=kind!='hero'
    P={}
    for part in ('wall','rim','inner'):
        m=Mat(f'TABLE_cup_{kind}_{part}'); X,Y,Z=m.xyz(); nt=m.nt
        fib=m.noise(5200,3,.62); lump=m.noise(620,2,.5); cloud=m.noise(95,3,.5)
        h=fib*.35+lump*.65
        if part=='wall':
            col=m.img(TEX+('/cup_col_1k.png' if old else '/cup_col_hero.png')); ink=m.v(m.img(TEX+('/cup_ink_1k.png' if old else '/cup_ink.png'),data=True)); rough=.56-ink*.13+fib*.10-.05
        else:
            col=m.mix(cloud*.6,lin('F3EEE2'),lin('EAE3D3')); rough=(fib*.08+(.33 if part=='inner' else .50))
        if part=='rim':
            u=m.noise(1.0,2,.5,v=m.mapv(m.vec(Y.atan2(X)*30.0,Z*60,0.0),(1,1,1))); h=h+u*.8
        if part=='inner' and not old:
            # coffee has been a little higher: a tide mark, a soaked band just above the surface, and one sip track
            n1=m.noise(70,3,.6); lv=(Z*1000-g.LEVEL-(n1-.45)*3.0); band=1-lv.ss(.35,1.5); tide=((lv-2.6)/.32); tide=(-(tide*tide)).exp()*.55; sip=Y.atan2(X); sip=(-(((sip-g.DRIP_T)/.10)*((sip-g.DRIP_T)/.10))).exp()*.5
            st=band.max(tide*n1.ss(.35,.6)).max(sip*(.7+n1*.4)); col=m.mix((st*.78).clip(),col,lin('A87B4B'),'MIX'); rough=rough-band*.16
        if old:
            col=m.mix(.34,col,lin('C9BB9C')); w=m.noise(38,4,.6); col=m.mix(w.ss(.52,.72)*.45,col,lin('8E744E'),'MULTIPLY');
            hs=m.n('HueSaturation'); hs.inputs['Saturation'].default_value=.62; m.L.new(col,hs.inputs['Color']); col=hs.outputs[0]
            ge=m.n('NewGeometry'); up=m.v(m.xyz(ge.outputs['Normal'])[2].k); d=up.ss(.12,.75)*(.62+m.noise(300,4,.6)*.7); d=(d*(1.0 if kind=='dusty' else .75)+m.noise(60,3,.6)*.22).clip()
            col=m.mix(d,col,m.mix(m.noise(900,2,.6),lin('8B8172'),lin('A89D8C'))); rough=.62+d*.3; h=h+d*m.noise(1500,3,.7)*2.2
        n=m.bump(h,.00006 if not old else .00012,.55)
        b=m.bsdf(Base_Color=col,Roughness=rough,Normal=n,IOR=1.46)
        if not old:
            b.inputs['Subsurface Weight'].default_value=.55; b.inputs['Subsurface Radius'].default_value=(1.0,.78,.52); b.inputs['Subsurface Scale'].default_value=.0009
        P[part]=m.done(b)
    return [P['wall'],P['rim'],P['inner']]
def coffee_mat():
    m=Mat('TABLE_coffee'); X,Y,Z=m.xyz(); r=(X*X+Y*Y).sqrt()*1000; edge=m.attr('wall_mm')          # mm from the paper
    th=m.attr('thin'); amb=(-(edge/1.1)).exp()
    ox=m.noise(42,4,.62,dist=1.6); oil=ox.ss(.55,.63)*(1-ox.ss(.66,.76)); oil2=m.noise(260,2,.5).ss(.66,.70)*.7; oil=(oil+oil2).clip()*edge.ss(.8,3.5)
    deep=m.mix(m.noise(30,2)*.5,(.0042,.0016,.0008,1),(.0075,.0030,.0013,1))
    col=m.mix((amb*.62+th*.28).clip(),deep,(.105,.034,.0085,1)); col=m.mix(oil*.06,col,(.10,.062,.030,1))
    b=m.bsdf(Base_Color=col,Roughness=.012+oil*.05,IOR=1.34)
    b.inputs['Thin Film Thickness'].default_value=0; m.set(b.inputs['Thin Film Thickness'],oil*(260+ox*380)); b.inputs['Thin Film IOR'].default_value=1.47
    b.inputs['Specular IOR Level'].default_value=.5
    return m.done(b)
def bubble_mat():
    m=Mat('TABLE_bubble'); fr=m.n('Fresnel'); fr.inputs[0].default_value=1.33; f=m.v(fr.outputs[0]); f=(f*1.9).clip()
    gl=m.bsdf(Base_Color=(0,0,0,1),Roughness=.0,IOR=1.33); gl.inputs['Specular IOR Level'].default_value=.5
    m.set(gl.inputs['Thin Film Thickness'],250+m.noise(500,2)*420); gl.inputs['Thin Film IOR'].default_value=1.33
    gs=m.n('BsdfGlossy'); gs.inputs['Roughness'].default_value=.0; m.set(gs.inputs[0],m.mix(.35,(1,1,1,1),m.node('Tangent') if 0 else (.95,.9,1,1)))
    tr=m.n('BsdfTransparent'); tr.inputs[0].default_value=(.97,.93,.88,1)
    return m.done(m.mixs(f,tr,gs))
def bubbles(seed=4):
    """clusters pulled to the wall, big ones first, small ones filling in. returns list of (x,y,r) mm"""
    rng=np.random.default_rng(seed); out=[]
    def ok(x,y,r): return all(math.hypot(x-a,y-b)>(r+c)*.93 for a,b,c in out)
    Rw=g.rinner(g.LEVEL)
    for cen,wid,num,rm in ((np.radians(171),.30,46,1.75),(np.radians(208),.12,16,1.0),(np.radians(128),.10,13,.95),(np.radians(262),.16,18,1.2),(np.radians(20),.25,16,1.0),(np.radians(300),.05,5,.6),(np.radians(95),.05,6,.8)):
        for k in range(num*14):
            if num<=0: break
            r=rm*rng.uniform(.13,1)**1.7+.13; th=cen+rng.normal(0,wid); lay=abs(rng.normal(0,.9))*rm if rng.random()<.45 else 0
            rr=wall_r(th)-r*.98-lay; x,y=rr*np.cos(th),rr*np.sin(th)
            if ok(x,y,r): out.append((x,y,r)); num-=1
    for x,y,r in ((-11,9,.55),(-10.1,9.6,.35),(6,-17,.4),(-21,-14,.3),(-20.2,-14.4,.45),(-20.6,-13.4,.22)): out.append((x,y,r))
    return out
def wall_r(th):
    """radius of the deformed inner wall at coffee level"""
    r=g.rinner(g.LEVEL); x,y,_=g.deform(r*np.cos(th),r*np.sin(th),np.full_like(np.asarray(th,float),g.LEVEL)); return np.hypot(x-.0045*g.LEVEL,y+.003*g.LEVEL)
def coffee_data(bub,nr=170,na=420):
    """polar height field: meniscus at the wall and around each bubble. metres, z relative to LEVEL"""
    th=np.arange(na)*2*np.pi/na; q=np.linspace(0,1,nr)**.85; Rw=wall_r(th)+.12
    r=Rw[:,None]*q[None]; x=r*np.cos(th)[:,None]+.0045*g.LEVEL; y=r*np.sin(th)[:,None]-.003*g.LEVEL; ed=Rw[:,None]-r
    h=1.15*np.exp(-ed/1.45); thin=np.zeros_like(h)
    for bx,by,br in bub:
        d=np.hypot(x-bx-.0045*g.LEVEL,y-by+.003*g.LEVEL); o=np.clip(d-br,0,9); h=np.maximum(h,0)+np.where(d>=br,.26*br**.6*np.exp(-o/(.45+.25*br)),.26*br**.6*np.clip(d/br,0,1)**6-.05); thin=np.maximum(thin,np.where(d<br,.35,.5*np.exp(-o/.35)))
    v=np.stack([x,y,h],-1).reshape(-1,3)*M; return v,grid_faces(na,nr,True),ed.ravel(),thin.ravel()
def bubble_mesh(bub):
    parts=[]; n=28;
    for bx,by,br in bub:
        lat=np.linspace(-.12,1,11)*np.pi/2; pr=np.stack([br*np.cos(lat),br*np.sin(lat)*.86],1); pr[-1,0]=.001*br; v,f=lathe(pr,n)
        w=1.15*np.exp(-(g.rinner(g.LEVEL)-math.hypot(bx,by))/1.45)
        parts.append((v+np.array([bx+.0045*g.LEVEL,by-.003*g.LEVEL,.10+.22*br**.6+w*.5]),f))
    v,f=join(parts); return v*M,f
def drip_data():
    """a run of coffee down the wall ending in a bead, sitting on the paper"""
    zc=np.linspace(87.0,g.DRIP_END-3.0,150); w=np.interp(zc,[g.DRIP_END-3,g.DRIP_END-1.2,g.DRIP_END+1.4,g.DRIP_END+5,g.DRIP_END+14,72,80,86],[.05,1.30,1.78,1.05,.48,.55,.46,.95]); w=w*(1+.10*np.sin(zc*1.7)+.08*np.sin(zc*.83+1))
    hh=np.interp(zc,[g.DRIP_END-3,g.DRIP_END-1.4,g.DRIP_END+.8,g.DRIP_END+5,g.DRIP_END+14,78,84.5,87],[.02,.95,1.30,.50,.12,.12,.55,.30])
    k=np.linspace(-1,1,17); cx=g.drip_x(zc)
    arc=cx[:,None]+w[:,None]*k[None]*1.06; prof=hh[:,None]*np.clip(1-(k[None]*1.06)**2,-.2,1)**.6 if 0 else hh[:,None]*(1-(np.abs(k[None]))**2.4)-.05
    R=g.router(zc)[:,None]; th=g.DRIP_T+arc/R; z=np.broadcast_to(zc[:,None],arc.shape)
    x,y,z=g.deform((R+prof)*np.cos(th),(R+prof)*np.sin(th),z); return np.stack([x,y,z],-1).reshape(-1,3)*M,grid_faces(len(zc),len(k))
def liquid_mat():
    m=Mat('TABLE_drip'); lw=m.n('LayerWeight'); lw.inputs[0].default_value=.35
    b=m.bsdf(Base_Color=m.mix(m.v(lw.outputs[1]),lin('5A2C10'),lin('2A1207')),Roughness=.03,IOR=1.34); b.inputs['Transmission Weight'].default_value=0
    b.inputs['Alpha'].default_value=.86
    return m.done(b)
