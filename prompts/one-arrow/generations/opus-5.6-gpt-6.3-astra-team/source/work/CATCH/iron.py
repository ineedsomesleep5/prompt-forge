"""cold black hammered iron for A's mask (after strike MASK iron: neutral base, rust only in the pits)"""
import bpy, numpy as np, armour_kit as K
NT=K.NT
def relief(k,co,pits=.5):
    """hammer facets, file marks, pitting; returns heights"""
    v=k.n('ShaderNodeTexVoronoi',feature='SMOOTH_F1'); k.set(v.inputs['Vector'],k.vm('ADD',co,k.vm('SCALE',co))); k.set(v.inputs['Scale'],62); k.set(v.inputs['Smoothness'],.35); return v.outputs['Distance']
def mapped(k,co,rot,sc):
    m=k.n('ShaderNodeMapping'); k.set(m.inputs['Vector'],co); m.inputs['Rotation'].default_value=rot; m.inputs['Scale'].default_value=sc; return m.outputs[0]
def iron(name='CATCH_iron',teeth=False,high='high',dull=False):
    """forge scale (dark, rough) broken by hammer dents, worn through to grey steel on every ridge, rust sitting in the grooves, scratches across"""
    m=bpy.data.materials.new(name); k=NT(m); co=k.attr('rco',True); cav=k.attr('cav'); hi=k.attr(high)
    big=k.noise(co,26,4,.6); n2=k.noise(co,140,5,.65); n3=k.noise(co,620,4,.68); n4=k.noise(co,2400,3,.65); n5=k.noise(co,7000,2,.6)
    # hammer dents 6-12 mm
    def dent(sc,off):
        v=k.n('ShaderNodeTexVoronoi',feature='SMOOTH_F1'); wv=k.vm('ADD',co,k.vm('MULTIPLY',k.vm('SUBTRACT',noisec(k,co,60),(.5,.5,.5)),(.006,.006,.006))); k.set(v.inputs['Vector'],k.vm('ADD',wv,off)); k.set(v.inputs['Scale'],sc); k.set(v.inputs['Smoothness'],.22); d=v.outputs['Distance']; return k.m('MULTIPLY',d,d)
    ham=k.m('ADD',dent(112.,(0,0,0)),k.m('MULTIPLY',dent(190.,(.31,.17,.07)),.55))
    def scr(rot,sc,s_,a,b): return k.ss(k.noise(mapped(k,co,rot,sc),s_,3,.6,.15),a,b)
    sc1=scr((.3,.5,.4),(1,1,.035),1500,.66,.72); sc2=scr((1.2,.2,.9),(1,.035,1),1250,.67,.73); sc3=scr((.2,1.1,.2),(.05,1,1),700,.70,.74); scm=k.m('MULTIPLY',k.m('MAXIMUM',k.m('MAXIMUM',sc1,sc2),sc3),k.ss(k.noise(co,48,3,.6),.42,.62))
    base=k.mix(k.ss(n3,.36,.66),(.0165,.0170,.0185),(.050,.0505,.053)); base=k.mix(k.m('MULTIPLY',k.ss(n2,.46,.66),.70),base,(.040,.031,.026)); base=k.mix(k.m('MULTIPLY',k.ss(big,.50,.66),.55),base,(.066,.067,.070))
    # worn steel: ridges, edges of the dents, scratches
    p=k.m('ADD',k.m('MULTIPLY',hi,.95),k.m('MULTIPLY',k.m('SUBTRACT',n2,.5),1.1)); p=k.m('ADD',p,k.m('MULTIPLY',k.m('SUBTRACT',n3,.5),1.15)); p=k.m('ADD',p,k.m('MULTIPLY',k.m('SUBTRACT',ham,.17),.8)); worn=k.ss(p,.50,.82,0,.95); worn=k.m('MAXIMUM',worn,k.m('MULTIPLY',scm,.62))
    if dull: worn=k.m('MULTIPLY',worn,.62)      # the splints of the glove: dark, blind iron, never a mirror
    c=k.mix(worn,base,k.mix(n4,(.15,.153,.158),(.25,.253,.257)) if dull else k.mix(n4,(.30,.305,.315),(.47,.475,.48)))
    r=k.m('ADD',k.m('MULTIPLY',cav,1.0),k.m('ADD',k.m('MULTIPLY',k.m('SUBTRACT',n2,.5),1.5),k.m('MULTIPLY',k.m('SUBTRACT',big,.5),.9))); rust=k.m('MULTIPLY',k.ss(r,.52,.98),k.m('SUBTRACT',1.,k.m('MULTIPLY',worn,.85))); rc=k.mix(k.ss(n3,.32,.68),(.036,.0165,.0085),(.125,.052,.022)); c=k.mix(k.m('MULTIPLY',rust,.80),c,rc); c=k.mix(k.m('MULTIPLY',k.ss(cav,.75,1.),.7),c,(.006,.005,.005))
    pit=k.ss(n3,.58,.68); pit2=k.ss(n4,.58,.70); pt=k.m('ADD',k.m('MULTIPLY',pit,k.m('SUBTRACT',1.,k.m('MULTIPLY',worn,.6))),k.m('MULTIPLY',pit2,.5)); c=k.mix(k.m('MULTIPLY',k.m('MINIMUM',pt,1.),.45),c,(.010,.009,.009))
    b0=k.bump(ham,.00110,1.); b1=k.bump(n2,.00055,.9,b0); b2=k.bump(k.m('SUBTRACT',k.m('ADD',k.m('MULTIPLY',n3,.9),k.m('MULTIPLY',k.m('MULTIPLY',rust,n4),.8)),k.m('ADD',k.m('MULTIPLY',pt,.7),k.m('MULTIPLY',scm,.45))),.00030,1.,b1); b3=k.bump(k.m('ADD',n4,k.m('MULTIPLY',n5,.6)),.00010,1.,b2)
    ro=k.m('ADD',.44,k.m('MULTIPLY',k.m('SUBTRACT',n3,.5),1.0)); ro=k.m('ADD',ro,k.m('MULTIPLY',k.m('SUBTRACT',n2,.5),.55)); ro=k.f(worn,ro,k.m('ADD',.22,k.m('MULTIPLY',n4,.22))); ro=k.f(rust,ro,.78); ro=k.m('MINIMUM',k.m('MAXIMUM',k.m('ADD',ro,.10) if dull else ro,.47 if dull else .20),.85)
    k.out(Base_Color=c,Metallic=k.f(rust,k.f(worn,.80,1.),.10),Roughness=ro,Normal=b3,Specular_IOR_Level=.5); return m
def noisec(k,co,sc): x=k.n('ShaderNodeTexNoise'); k.set(x.inputs['Vector'],co); k.set(x.inputs['Scale'],sc); x.inputs['Detail'].default_value=2; return x.outputs[1]
