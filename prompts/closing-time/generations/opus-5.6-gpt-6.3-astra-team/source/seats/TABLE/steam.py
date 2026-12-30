"""Puts the baked steam into the scene: an upright card through the cup axis that turns with the camera, and a thin mist disc on the coffee."""
from herolib import *
import json
K=dict(gain=.050,disc=.014,bright=.125,base=.075,sharp=.30)
def _tex(m,info,uv,fr):
    """value of one atlas at uv (0..1) for film frame fr (V). three frames per texel"""
    i=(fr-info['f0']+.01).floor().max(0.0).min(float(info['n']-1)); t=(i/3+.0001).floor(); ch=i-t*3; row=(t/info['cols']+.0001).floor(); col=t-row*info['cols']
    U,V_,_=uv; u=(U+col)/info['cols']; v=(V_+row)/info['rows']; s=m.n('SeparateColor'); m.L.new(m.img(f"{TEX}/{info['name']}.png",v=m.vec(u,v,0.0),data=True,interp='Linear',ext='CLIP'),s.inputs[0]); r,gg,b=[V(m.nt,o) for o in s.outputs]
    return r*ch.lt(.5)+gg*(ch.gt(.5)*ch.lt(1.5))+b*ch.gt(1.5)
def _mat(name,J,parts,gain,frameval):
    m=Mat(name); fr=m.n('Value',name='FRAME'); fr.outputs[0].default_value=1;
    for f in (1,1440): fr.outputs[0].default_value=float(f); fr.outputs[0].keyframe_insert('default_value',frame=f)
    for lay in m.nt.animation_data.action.layers:
        for st in lay.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'
    f=V(m.nt,fr.outputs[0]); uv=m.xyz(m.co('UV')); q=0
    if len(parts)==2: s=f.gt(J['split']-.5); q=_tex(m,J[parts[0]],uv,f)*(1-s)+_tex(m,J[parts[1]],uv,f)*s
    else: q=_tex(m,J[parts[0]],uv,f)
    d=q*q*J['code']; d=d*(d/11+.02).max(.0001)**K['sharp']; a=1-(d*-gain).exp(); a=a*(uv[1].ss(.0,K['base'])*(1-uv[1].ss(.55,1.0)*.45) if len(parts)==2 else 1.0); a=a*f.gt(J['f0']-.5)
    import power; k=power.kelvin(3600); k=k/k.max(); c=tuple(.70*k+.30)+(1,)
    e=m.n('Emission'); e.inputs[0].default_value=c; m.set(e.inputs[1],a*K['bright']); t=m.n('BsdfTransparent'); m.set(t.inputs[0],m.vec(1-a*.45,1-a*.45,1-a*.45)); return m.done(m.adds(e,t))
def add_steam(col):
    J=json.load(open(TEX+'/steam.json')); base=np.array(ct.CUP)+np.array([.0045*g.LEVEL*M,-.003*g.LEVEL*M,g.LEVEL*M]); have=[p for p in ('wide','near') if p in J]
    w,h=.17,.17/640*896; me=mesh('TABLE_steam',[(0,-w/2,0),(0,w/2,0),(0,w/2,h),(0,-w/2,h)],np.array([[0,1,2,3]]),[_mat('TABLE_steam',J,have,K['gain'],0)],uv=[(0,0),(1,0),(1,1),(0,1)]); o=obj('TABLE_steam',me,col,loc=base)
    az=np.unwrap(J['az'])
    for i in range(0,len(az)):
        if i%4==0 or i==len(az)-1: o.rotation_euler[2]=float(az[i]); o.keyframe_insert('rotation_euler',index=2,frame=J['f0']+i)
    n=48; a=np.arange(n)*2*np.pi/n; R=.0376; v=np.concatenate([[[0,0,0]],np.stack([R*np.cos(a),R*np.sin(a),0*a],-1)]); f=np.stack([np.zeros(n,int),1+np.arange(n),1+(np.arange(n)+1)%n],1); d=obj('TABLE_mist',mesh('TABLE_mist',v,f,[_mat('TABLE_mist',J,['disc'],K['disc'],0)],uv=v[:,:2]/.080+.5),col,loc=base+np.array([0,0,.0024]))
    for x in (o,d): x.visible_shadow=False; x.visible_diffuse=False; x.visible_volume_scatter=False
    d.visible_glossy=False
