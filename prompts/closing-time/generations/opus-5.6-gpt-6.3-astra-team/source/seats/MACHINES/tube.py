"""Shadow-mask tubes with event-timed collapse, warm-up, RF noise, sync faults and score pages."""
from shopfloor import *
from workshop import *
import shopfloor as sf
R=random.Random(881)
snow_ids=(3,6,9,14,17,23,26)
# The order follows the shop risers, from bottom left upward.
tv_sets=[13,13,-1,15,13,-1,12,    12,-1,13,14,13,13,-1,
         13,13,-1,12,15,13,13,    14,-1,13,13,-1,14,13]
def keyvalue(nt,caption,pairs):
    n=node(nt,'Value')
    n.label=caption
    for frame,value in pairs:
        n.outputs[0].default_value=value
        n.outputs[0].keyframe_insert('default_value',frame=frame)
    action=nt.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(nt.animation_data.action_slot)
            if not bag:continue
            for fc in bag.fcurves:
                if fc.data_path==n.outputs[0].path_from_id('default_value'):
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
                    fc.update()
    return n.outputs[0]
def uvpair(nt,a,b,z=0):
    n=node(nt,'CombineXYZ')
    for i,q in enumerate((a,b,z)):connect(nt,n.inputs[i],q)
    return n.outputs[0]
def flatprint(img,name,dims,index,emission=0):
    m,nt,bs=base(name,'222222',.316,.08)
    x,y=dims
    v=node(nt,'TexCoord').outputs['UV']
    t=node(nt,'VectorMath',operation='MULTIPLY_ADD')
    connect(nt,t.inputs[0],v);t.inputs[1].default_value=(.998/x,.998/y,1)
    t.inputs[2].default_value=((index%x+.001)/x,(y-1-index//x+.001)/y,0.)
    art=tex(nt,img,False,t.outputs[0])
    connect(nt,bs.inputs['Base Color'],art)
    if emission:
        connect(nt,bs.inputs['Emission Color'],art)
        connect(nt,bs.inputs['Emission Strength'],mathn(nt,'MULTIPLY',ct.lit_node(nt).outputs['Fac'],emission))
    return m
def crt(cue,n,arcade=False):
    e=ev[cue];start=e['frame'];end=e['end']
    mat,nt,bs=base(cue+' tube','343c3b',.174,.081)
    bs.inputs['Coat Weight'].default_value=.43;bs.inputs['Coat Roughness'].default_value=.142
    bs.inputs['IOR'].default_value=1.49
    bs.inputs['Specular IOR Level'].default_value=.44
    plus=lambda a,b:mathn(nt,'ADD',a,b)
    mul=lambda a,b:mathn(nt,'MULTIPLY',a,b)
    mod=lambda a:mathn(nt,'FRACT',a)
    inv=lambda a:mathn(nt,'SUBTRACT',1.,a)
    frame=keyvalue(nt,'Film frame',[(1,1),(ct.F_END,ct.F_END)])
    uv=node(nt,'TexCoord').outputs['UV']
    xy=node(nt,'SeparateXYZ');connect(nt,xy.inputs[0],uv)
    x,y=xy.outputs[:2]
    absx=mathn(nt,'ABSOLUTE',plus(mul(x,2.),-1.))
    absy=mathn(nt,'ABSOLUTE',plus(mul(y,2.),-1.))
    r2=plus(mul(absx,absx),mul(absy,absy))
    corners=ramp(nt,r2,[(.05,1.),(.8,.89),(.978,.75)])
    # The socket expands from a dot to a horizontal line as deflection locks, collapses on outage.
    sx=keyvalue(nt,'Horizontal sweep',[(start-1,0),(start,.025),(start+1,.047),(start+2,.294),(start+3,.972),(start+4,1.07),(end-1,1.07),(end,.07),(end+2,0)])
    sy=keyvalue(nt,'Vertical sweep',[(start-1,0),(start,.021),(start+1,.037),(start+3,.027),(start+4,.188),(start+5,.741),(start+6,1.1),(start+7,.966),(start+9,1.07),(end-1,1.07),(end,.021),(end+2,0)])
    failed=not arcade and n in (2,13)
    if failed:
        sag=10 if n==2 else 14
        collapse=keyvalue(nt,'Burnt deflection coil',[(start+sag,0.),(start+sag+2,.37),(start+sag+3,.972),(start+sag+5,.93),(start+sag+7,1.)])
        sy=plus(mul(sy,inv(collapse)),mul(.024 if n==2 else .02,collapse))
    def cutoff(t,b):
        return mathn(nt,'MINIMUM',1.,mathn(nt,'MAXIMUM',0.,plus(.5,mul(mathn(nt,'SUBTRACT',t,b),65. if failed else 18.))))
    iris=mul(cutoff(sx,absx),cutoff(sy,absy))
    fade=keyvalue(nt,'Sync lock',[(start,.0),(start+4,.016),(start+5,.488),(start+8,.95),(start+17,1.)])
    boost=keyvalue(nt,'Anode',[(start,.0),(start+1,22.),(start+3,18.1),(start+4,3.75),(start+7,1.),(end,1.)])
    tab=2*(n-1) if arcade else tv_sets[n-1]
    # line scan drift, unstable first lines and one rolling test card
    wob=keyvalue(nt,'Vertical hold',[(start-1,.0),(start+3,.4),(start+5,.125),(start+9,-.04),(start+14,.0)])
    ylive=mod(plus(y,wob))
    if n==11 and not arcade:ylive=mod(plus(ylive,mul(plus(frame,-start),.0378)))
    if n==27 and not arcade:ylive=mod(plus(ylive,mul(plus(frame,-start),-.0194)))
    snow=tab<0
    if snow:
        # Grade the luminance before the phosphor mask, then move the aerial interference down-screen
        vector=uvpair(nt,mathn(nt,'FLOOR',mul(x,96+n%5*5)),mathn(nt,'FLOOR',mul(y,72+n%5*4)),mathn(nt,'FLOOR',plus(mul(frame,1.001),n*72.)))
        static=node(nt,'TexWhiteNoise');connect(nt,static.inputs['Vector'],vector)
        band=mod(plus(y,mul(frame,.021+n*.00061)))
        carrier=ramp(nt,band,[(.0,.14),(.061,.18),(.137,1.),(.91,.97),(.985,.22)])
        pic=mix(nt,'080916','f7f8ff',mul(mathn(nt,'POWER',static.outputs[0],2.49),carrier))
    else:
        tx=plus(x,tab%4)
        if arcade:
            # Alternate fully formed title and high score pages. A relay holds each page for over a second.
            travel=plus(frame,-start)
            page=mathn(nt,'MODULO',mathn(nt,'FLOOR',mul(travel,1/((48 if n%2 else 30)+n%3))),2)
            tx=plus(tx,page)
        v=uvpair(nt,mul(tx,.25),mul(plus(ylive,3-tab//4),.25))
        pic=tex(nt,'atlas',False,v)
    if arcade:
        tint=['ebfaff','ffe8c6','fcffd0','f6caff','e2f8ff','ffd8ab'][n-1]
        gain=R.uniform(2.72,3.68)
    else:
        tint=R.choice(['dbfbff','ffefe1','e5e7ff','ceeaff','ffd5d8','eeffe1'])
        gain=R.uniform(1.31,2.24)
        if tab==13:
            gain*=(1.93,.79,1.35,2.03,1.79,1.1,1.64)[n%7]
            tint=('eee3a3','efd1fb','94ffb0','b2edf9','bad6ff','eacffe','eeeeee')[n%7]
        if n==27:gain*=.61
        if n==22:tint='ffb188'
    if not arcade and n in (5,21):
        # two washed-out service replacements with failing chroma
        bw=node(nt,'RGBToBW');connect(nt,bw.inputs[0],pic)
        pic=mix(nt,pic,bw.outputs[0],.72)
    phosphor=mix(nt,pic,tint,1.,'MULTIPLY')
    flash=mix(nt,'ebffff',phosphor,fade)
    if failed:
        flash=mix(nt,flash,'91d9ff' if n==2 else 'ffe3cd',collapse)
        boost=plus(boost,mul(collapse,2.04))
    # Extremely fine scanline and triad modulation, low enough not to strobe in the wide
    lines=plus(.924,mul(mathn(nt,'SINE',mul(y,tau*(205 if arcade else 239))),.072))
    triad=ramp(nt,mod(mul(x,261)),[(0.,'fff0f1'),(.32,'edffed'),(.66,'e9f1ff'),(.998,'fff0f1')])
    ghost=ramp(nt,absy,[(.698,0.),(.75,.08),(.81,0.)])
    patina=noise(nt,31,2.3,uv)
    connect(nt,bs.inputs['Roughness'],ramp(nt,patina,[(.19,.291),(.53,.148),(.8,.234)]))
    coating=mix(nt,'282d2e','434946',patina)
    connect(nt,bs.inputs['Base Color'],mix(nt,coating,'596353',ghost))
    connect(nt,bs.inputs['Emission Color'],mix(nt,flash,triad,1.,'MULTIPLY'))
    light=mul(ct.lit_node(nt).outputs['Fac'],mul(gain,boost))
    connect(nt,bs.inputs['Emission Strength'],mul(mul(light,iris),mul(lines,corners)))
    return mat
def tube_mesh(name,p,cue,n,centre,wide,high,soft,lining,arcade=False):
    # Shallow convex glass with softened corners. Both inner and outer frame sweeps follow its perimeter.
    nx,ny=32,24
    def point(i,j):
        u=i/nx*2-1;v=j/ny*2-1
        a=wide*.5*u*(1-.012*v*v-.037*abs(v)**14*abs(u)**5)
        b=high*.5*v*(1-.019*u*u-.047*abs(u)**15*abs(v)**6)
        return ((.025 if not arcade else .032)*(1-.57*u*u-.43*v*v),a,b)
    verts=[point(i,j) for j in range(ny+1) for i in range(nx+1)]
    faces=[]
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i
            faces.append((k,k+1,k+nx+2,k+nx+1))
    mat=crt(cue,n,arcade)
    o=mesh(name,verts,faces,mat,p,loc=centre,smooth=True)
    uvs=o.data.uv_layers.new(name='Raster')
    for loop in o.data.loops:
        v=loop.vertex_index
        uvs.data[loop.index].uv=(.004+.992*(v%(nx+1))/nx,.004+.992*(v//(nx+1))/ny)
    mark(o,cue,'crt',1.0 if not arcade else .57)
    if arcade:
        o['ct_rgb']=[(.22,.63,1),(.96,.28,.09),(.38,.89,.29),(.99,.13,.5),(.23,.94,.67),(.99,.39,.18)][n-1]
    else:
        mode=tv_sets[n-1]
        o['ct_rgb']={12:(.76,.76,.7),13:(.076,.246,1.),14:(.74,.847,1.),15:(.68,.63,.52),-1:(.54,.69,.92)}[mode]
        if n in (2,13):o['ct_power']=.24
    if arcade or n in (1,6,9):
        print('tube',cue,'bounds',centre,'on',ev[cue]['frame'])
    perimeter=[point(i,0) for i in range(nx)]+[point(nx,j) for j in range(ny)]+[point(i,ny) for i in range(nx,0,-1)]+[point(0,j) for j in range(ny,0,-1)]
    # The bezel holds a dark return, a reveal and a bevel, in front of the cut edge of the tube.
    if not hasattr(tube_mesh,'frames'):tube_mesh.frames={}
    key_=(wide,high,soft,lining)
    if key_ not in tube_mesh.frames:
        k=Kit()
        bands=[(-.007,.992),(.004,.991),(.009,.997),(.021,1.039),(.026,1.057),(.026,1.091),(-.026,1.105)]
        k.rows([[(x*g+dx,a*r,b*r) for x,a,b in perimeter] for (dx,r),g in zip(bands,(1.,1.,.98,.36,.03,0,0))],[lining,lining,soft,soft,soft,soft],True)
        tube_mesh.frames[key_]=k.data('Funnel')
    obj('Tube rebate',tube_mesh.frames[key_],p,centre)
    return o
