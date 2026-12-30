"""SHELL materials. All world space, textures from tex.py."""
import sys; sys.path.insert(0, r"{{FOLDER}}/common")
import bpy, math, ct, decay as dk, field as FL
from decay import G, V
TX=r"{{FOLDER}}/seats/SHELL/tex/"; PH=r"{{FOLDER}}/assets/"
def hx(h,k=1.0):
    h=h.lstrip("#"); return tuple((lambda v: v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)(int(h[i:i+2],16)/255)*k for i in (0,2,4))
PEACH,ROSE,MAUVE,TURQ,TEAL,TERRA,CREAM,OAK,BRASS=[hx(c) for c in ("#E3B79B","#C98F8C","#8E6C8A","#4FA6A0","#1F5C5E","#B4593C","#D9CDB8","#9A6B3F","#A98544")]
def img(g,path,vec,color=False,ext="REPEAT",interp="Linear"):
    n=g.node("ShaderNodeTexImage",interpolation=interp,extension=ext); im=bpy.data.images.load(path,check_existing=True)
    if not color: im.colorspace_settings.name="Non-Color"
    n.image=im; g.put(n.inputs[0],vec); return V(g,n.outputs[0])
def rgb(g,c):
    s=g.node("ShaderNodeSeparateColor"); g.put(s.inputs[0],c); return tuple(V(g,o) for o in s.outputs)
def at(g,name): n=g.node("ShaderNodeAttribute",attribute_name=name); return V(g,n.outputs["Fac"])
def uvm(g,name): n=g.node("ShaderNodeUVMap",uv_map=name); return V(g,n.outputs[0])
def ramp(g,f,stops,mode="CONSTANT"):
    n=g.node("ShaderNodeValToRGB"); r=n.color_ramp; r.interpolation=mode
    while len(r.elements)<len(stops): r.elements.new(.5)
    for e,(p,c) in zip(r.elements,stops): e.position=p; e.color=(*c,1)
    g.put(n.inputs[0],f); return V(g,n.outputs[0])
def new(name):
    m=bpy.data.materials.new(name); t=dk._nodes(m); t.nodes.clear(); g=G(t); return m,g
def done(g,sh):
    o=g.node("ShaderNodeOutputMaterial"); g.put(o.inputs["Surface"],sh)
def pbr(g,col,rough,metal=0.0,normal=None,spec=.5,coat=0.0,**kw):
    p=g.node("ShaderNodeBsdfPrincipled"); g.put(p.inputs["Base Color"],col); g.put(p.inputs["Roughness"],rough); g.put(p.inputs["Metallic"],metal); g.put(p.inputs["Specular IOR Level"],spec)
    if normal is not None: g.put(p.inputs["Normal"],normal)
    if coat: p.inputs["Coat Weight"].default_value=coat; p.inputs["Coat Roughness"].default_value=.12
    return V(g,p.outputs[0])
def hsv(g,c,h=.5,s=1.0,v=1.0):
    n=g.node("ShaderNodeHueSaturation"); g.put(n.inputs["Hue"],h); g.put(n.inputs["Saturation"],s); g.put(n.inputs["Value"],v); g.put(n.inputs["Color"],c); return V(g,n.outputs[0])
def wallco(g):
    """(along, z) in metres for vertical faces, (x,y) for flat ones"""
    P=g.geo("Position"); N=g.geo("True Normal"); x,y,z=g.sep(P); nx,ny,nz=g.sep(N); s=y*nx-x*ny; fl=g.sst(.68,.72,g.abs(nz)); return P,N,s*(1-fl)+x*fl,z*(1-fl)+y*fl,fl
def damage(g,P):
    x,y,z=g.sep(P); return rgb(g,img(g,TX+"damage.png",g.com((x-FL.X0)/(FL.X1-FL.X0),(y-FL.Y0)/(FL.Y1-FL.Y0),0.0),ext="EXTEND"))

# ------------------------------------------------------------------ terrazzo
CR=[(0,(.82,.81,.78)),(.20,(.60,.52,.41)),(.34,(.66,.655,.635)),(.50,(.27,.275,.275)),(.62,(.47,.27,.225)),(.74,(.88,.87,.84)),(.84,(.125,.135,.145)),(.92,(.030,.030,.032))]
RO=[(0,(.70,.62,.55)),(.25,(.52,.285,.255)),(.48,(.74,.70,.64)),(.62,(.36,.155,.14)),(.78,(.48,.40,.34)),(.92,(.085,.065,.065))]
TE=[(0,(.62,.63,.57)),(.28,(.115,.255,.255)),(.52,(.045,.125,.130)),(.70,(.32,.42,.39)),(.86,(.018,.030,.034)),(.95,(.72,.69,.62))]
TC=[(0,(.62,.50,.38)),(.25,(.42,.155,.085)),(.55,(.25,.080,.048)),(.74,(.68,.60,.50)),(.90,(.07,.045,.04))]
DRY=.60                                                        # FROZEN 23:49 by the director with DECAY's w5: do not touch
def terrazzo(name="SHELL_terrazzo", which="ground"):
    m,g=new(name); P=g.geo("Position"); x,y,z=g.sep(P); q=g.com(x,y,0.0); rnd=at(g,"rnd"); cls=at(g,"cls")
    uv=g.com(x/1.2+rnd*17.13,y/1.2+rnd*29.71,0.0); chip,tone,grain=rgb(g,img(g,TX+"terrazzo.png",uv))
    wear,drift,scuff=rgb(g,img(g,TX+"floorwear.png",g.com((x+21)/63,(y+9.4)/18.8,0.0),ext="EXTEND"))
    def is_(k): return g.m("COMPARE",cls,float(k),.4)
    r=g.m("FRACT",rnd*7.77)
    cem=g.mixc((.37,.355,.322),(.31,.150,.132),is_(1)); cem=g.mixc(cem,(.060,.150,.150),is_(2)); cem=g.mixc(cem,(.330,.120,.062),is_(3))
    st=ramp(g,tone,CR); st=g.mixc(st,ramp(g,tone,RO),is_(1)); st=g.mixc(st,ramp(g,tone,TE),is_(2)); st=g.mixc(st,ramp(g,tone,TC),is_(3))
    cem=g.mixc(cem,g.mixc(cem,(.50,.46,.39),.28),is_(7)); st=g.mixc(st,hsv(g,st,.5,.62,1.02),is_(7))
    cem=g.mixc(cem,(.10,.092,.080),wear*.34+g.sst(.35,.0,grain)*.22)                 # dirt sits in the cement, not on the stone
    col=g.mixc(cem,hsv(g,st,.5,1.0,.74+grain*.24),chip)
    col=hsv(g,col,.5,.94,.53+r*.25+drift*.14)                                       # panels poured on different days
    col=g.mixc(col,g.mixc(col,(.80,.72,.58),.7,"MULTIPLY"),g.sat(.10+drift*.35))      # old wax, yellow
    gn=g.noise(q,.85,4,.64); gm=g.noise(q,5.5,4,.66); film=g.sst(.34,.70,gn*.55+drift*.25+gm*.25)                    # walked-in grey film, never washed again
    col=g.mixc(col,g.mixc(col,(.40,.385,.355),.94,"MULTIPLY"),film*.80)
    ed,ec=g.voro(q,.62); er,ek,_e=rgb(g,ec); rr_=(.05+er*.16); ring=g.exp(-(((ed/.62-rr_+(gm-.5)*.05)/.010)**2.0))*.55+g.sst(rr_,rr_*.55,ed/.62+(gm-.5)*.05)*.30; col=g.mixc(col,g.mixc(col,(.42,.30,.18),.9,"MULTIPLY"),ring*g.sst(.50,.56,ek))     # dried spills, darker at the rim
    gd,gc=g.voro(q,3.1); g1_,g2_,_g=rgb(g,gc); gr_=.007+g1_*.010; gum=g.sst(gr_,gr_*.72,gd/3.1+(g.noise(q,70,2)-.5)*.006)*g.sst(.60,.62,g2_); col=g.mixc(col,(.050,.048,.045),gum*.80)          # chewing gum of forty years
    col=g.mixc(col,(.025,.022,.02),scuff*.75)
    inl=g.sat(is_(2)+is_(3)); col=hsv(g,col,.5,.74+inl*.24,DRY+inl*(.86-DRY))                                      # director 23:44: dry floor one stop darker and greyer, inlays stay readable
    pc=g.noise(q,34,4,.7); patch=g.mixc((.30,.295,.285),(.19,.186,.178),pc); col=g.mixc(col,patch,is_(6))
    far=None
    if which=="ground":                                                                                          # director round 16: from DECAY's floor swap on (hero wide) the near half is a third of a stop darker, with traffic dirt. 0 before the swap, so C and D do not change
        far=g.node("ShaderNodeValue"); far.name=far.label="SHELL_far"; far.outputs[0].default_value=0.0; FA=V(g,far.outputs[0])*g.sst(12.5,20.5,x)*g.sst(29.5,27.6,x)      # beyond x 29.4 the floor is in view while the state changes (f0630): nothing changes there
        dmk=rgb(g,img(g,TX+"dust_ground.png",g.com((x+21)/63,(y+9.5)/19,0.0),ext="EXTEND"))[0]; lane=g.sst(.46,.12,dmk+(gm-.5)*.22); t1=g.noise(q,1.7,5,.70); t2=g.noise(g.com(x*.45,y*1.6,0.0),2.4,4,.66)
        dirt=g.sat(.95-lane*(.06+.17*g.sst(.36,.62,t1))-.12*g.sst(.42,.66,t2)); col=g.mixc(col,g.mixc(col,(.97,.90,.80),1.0,"MULTIPLY"),FA*(1-dirt)*2.2); col=hsv(g,col,.5,1.0,1-FA*(1-dirt))
    side=None
    if which=="ground":                                                                                          # round 13/14: the bare floor beside the escalators. Comes in softly from f0577 (section E) to f0612, so D and its seam stay exactly as they are
        side=g.node("ShaderNodeValue"); side.name=side.label="SHELL_side"; so_=side.outputs[0]
        for v_,f_ in ((0.0,577),(1.0,612)): so_.default_value=v_; so_.keyframe_insert("default_value",frame=f_)
        fp,gm_,sc_=rgb(g,img(g,TX+"tracks.png",g.com((x-29)/13,(y+6.5)/13,0.0),ext="EXTEND")); SD=V(g,so_)*g.sst(29.4,30.4,x)
        k_=g.mn(gm_*.88+fp*.70+sc_*.28,.45);                                 # 00:32: the first version (.40/.34/.24) could not be seen in the f0600 proof
        col=g.mixc(col,g.mixc(col,(.96,.88,.77),1.0,"MULTIPLY"),SD*k_*1.6); col=hsv(g,col,.5,1.0,1-SD*k_)
    bn=g.noise(q,9,3,.6); brass=g.mixc((.36,.235,.085),(.085,.055,.028),g.sst(.36,.62,bn+wear*-.12)); col=g.mixc(col,brass,is_(4)); col=g.mixc(col,(.022,.018,.015),is_(5))
    ro=.13+film*.13+gum*.25+wear*.24+(1-drift)*.05+(grain-.5)*.05-chip*.03+scuff*.15+(r-.5)*.05
    ro=ro+is_(6)*.45+is_(5)*.6+is_(4)*.14
    h=chip*wear*.55+grain*.2; nr=g.bump(h,.00025,.55); nr=g.bump(g.noise(q,1.35,2,.5),.0025,.55,nr)       # ground flat by hand: long soft waves in reflections
    done(g,pbr(g,col,g.sat(ro),is_(4)*.9,nr,.5));
    if which:
        nd=dk.wet_floor(m,which)[0]; s=nd.inputs["Dust"]; old=V(g,s.links[0].from_socket)                    # draughts and drips kept some of the stone bare
        dm=rgb(g,img(g,TX+"dust_ground.png",g.com((x+21)/63,(y+9.5)/19,0.0),ext="EXTEND"))[0]; g.put(s,dm*(.55+old*.45)*((1-FA*.32)*(1-SD*g.sat(fp*.80+gm_*.80)) if far else 1.0))
        sw=m.node_tree.nodes.get("DK_Swap")
        if far and sw:
            for l in list(far.outputs[0].links): m.node_tree.links.new(sw.outputs[0],l.to_socket)
        print("SHELL_far",which,"linked to DK_Swap" if far and sw else "stays 0 (no swap in DECAY's code)")
    return m

def ceramic(name="SHELL_foodtile",s=.2):
    """food court: 20 cm quarry tile, cream field, rose and teal pattern by tile index"""
    m,g=new(name); P=g.geo("Position"); x,y,z=g.sep(P); q=g.com(x,y,0.0); ux,uy=x/s,y/s; ix,iy=g.m("FLOOR",ux),g.m("FLOOR",uy); fx,fy=ux-ix,uy-iy
    n=g.node("ShaderNodeTexWhiteNoise",noise_dimensions="2D"); g.put(n.inputs[0],g.com(ix,iy,0.0)); r,r2,r3=rgb(g,V(g,n.outputs[1]))
    e=g.mn(g.mn(fx,1-fx),g.mn(fy,1-fy))+(g.noise(q,60,2)-.5)*.010; gr=g.sst(.031,.021,e); arr=g.sst(.070,.03,e)
    mx=g.m("PINGPONG",ix+.0,6.0); my=g.m("PINGPONG",iy+2.0,6.0); band=g.m("COMPARE",mx,6.0,.3); band2=g.m("COMPARE",my,6.0,.3); cross=band*band2; band=g.mx(band,band2)
    a=g.noise(q,2.2,4,.62); b=g.noise(q,42,4,.65)
    col=g.mixc((.60,.585,.545),(.40,.215,.185),band); col=g.mixc(col,(.055,.150,.145),cross); col=hsv(g,col,.5,.95,.66+r*.42)
    col=g.mixc(col,g.mixc(col,(.62,.55,.44),.8,"MULTIPLY"),g.sat(a*.9-.05)); col=g.mixc(col,(.045,.036,.028),gr*(.75+b*.25)); col=g.mixc(col,(.26,.22,.17),g.sst(.965,.97,r2)*.8)
    ro=.24+a*.22+r3*.10+gr*.5; nr=g.bump((1-gr)*1.0-arr*.25+b*.05,.0012,.8); tl=g.com((r-.5)*.012,(r3-.5)*.012,0.0); nr=g.vm("NORMALIZE",g.vm("ADD",nr,tl))
    done(g,pbr(g,col,g.sat(ro),0.0,nr)); nd=dk.wet_floor(m,"food")[0]; s=nd.inputs["Dust"]; old=V(g,s.links[0].from_socket)
    dm=rgb(g,img(g,TX+"dust_food.png",g.com((x-41.5)/24,(y+12)/24,0.0),ext="EXTEND"))[0]; g.put(s,dm*(.55+old*.45)*(.8+r3*.4)); return m

# ------------------------------------------------------------------ painted walls
def paint(name,color,z_top=None,low=False,amount=1.0,under=(.52,.505,.475),gloss=.42,dirty=0.0,leak=0.0):
    """emulsion on plasterboard: roller texture, hand grime, plates off where water came in, long tea-coloured runs"""
    m,g=new(name); P,N,s,v,fl=wallco(g); x,y,z=g.sep(P); D=damage(g,P); d=(D[1] if low else D[0])*(1-fl*.35); drift=D[2]
    if leak: d=g.mx(d,g.sst(.50,.70,g.noise(g.vm("MULTIPLY",P,(1,1,.12)),.36,3,.5))*leak)                     # roof gutters that gave up: whole bays are wet, others stayed clean
    hp,crq,rr=rgb(g,img(g,TX+"walls.png",g.com(s/2.6,v/2.6,0.0))); pv,lip,crk=rgb(g,img(g,TX+"peel.png",g.com(s/2.9+.37,v/2.9+.11,0.0)))
    b,st,sp=rgb(g,img(g,TX+"grime.png",g.com(s/3.3,v/3.3,0.0))); top=9.4 if z_top is None else (z_top(x) if callable(z_top) else z_top)
    dz=g.m("MULTIPLY",top-z,1.0); near=g.sst(3.2,.0,dz); dm=g.sat(d*(.35+near*.75))*amount
    c=hsv(g,color,.5,.90+drift*.2,.84+hp*.22+(b-.5)*.12); c=g.mixc(c,g.mixc(c,(.86,.80,.70),.8,"MULTIPLY"),g.sat(.10+b*.40))
    runs=None; wb=(g.noise(g.vm("MULTIPLY",P,(1,1,.5)),1.7,3,.55)-.5)*.10                     # single runs from single points, clean wall between
    for sp,w0,w1,sd in ((.95,.018,.055,3.1),(2.7,.05,.11,17.7)):
        dd,cc=g.voro(None,1.0,dims="1D",w=(s+wb)/sp+sd); q1,q2,q3=rgb(g,cc); dist=dd*sp; L=.25+q1*q1*(1.0+d*2.6); f=dz/L; ww=(w0+q2*w1)*(1-g.sat(f)*.45); on=g.sst(.0,.06,q3+d*.75-(.66-dirty*.22))
        body=g.sst(ww,ww*.45,dist); rim=g.exp(-(((dist-ww*.80)/(ww*.16))**2.0)); v_=(body*(.30+st*.35)+rim*.42)*g.sst(1.0,.25,f)*g.sst(-.02,.01,dz)*on; runs=v_ if runs is None else g.mx(runs,v_)
    c=g.mixc(c,(.130,.082,.046),g.sat(runs*(.55+d*.5)))
    soak=g.sst(.30,.8,d+(b-.5)*.5)*g.sst(1.5,.0,dz+b*.9); c=g.mixc(c,g.mixc(c,(.34,.23,.13),.85,"MULTIPLY"),soak)
    soot=g.sst(1.3,.0,dz+(b-.5)*1.9)*.50+g.sst(.55,.95,b+.12)*.30; c=g.mixc(c,g.mixc(c,(.40,.385,.355),.9,"MULTIPLY"),g.sat(soot))
    if dirty:                                                              # the gallery edge: grime under the top lip, grey hand-height film, rubber scuffs, drips caught on the bottom reveal
        lo=g.sst(.10,.0,g.abs(z-4.485)+(b-.5)*.10)*.5+g.sst(.07,.0,4.80-z+(b-.5)*.08)*.6; mott=g.sst(.42,.74,g.noise(P,2.3,4,.62)*.6+b*.4)*.45
        c=g.mixc(c,g.mixc(c,(.40,.36,.30),.92,"MULTIPLY"),g.sat((lo+mott)*dirty)); sc=g.sst(.70,.76,g.noise(g.vm("MULTIPLY",P,(1.3,1.3,9)),3.1,4,.7)); c=g.mixc(c,(.07,.06,.052),sc*.42*dirty)
    gone=g.sst(.0,.03,pv+dm*.80-1.10); edge=g.sst(-.16,.0,pv+dm*.80-1.10)*(1-gone)
    crack=g.sat(crq*g.sst(.25,.6,dm)*.85+crk*g.sst(.35,.7,dm)*.7); pl=g.mixc(under,g.mixc(under,(.24,.18,.12),.75),g.sat(runs+b*.45)); pl=hsv(g,pl,.5,1.0,.75+hp*.5)
    c=g.mixc(c,(.05,.04,.033),crack*.8); c=g.mixc(c,g.mixc(c,(1,1,1),.25),edge*lip); c=g.mixc(c,pl,gone); c=g.mixc(c,(.04,.034,.028),gone*lip*g.sst(.06,.0,pv+dm*.80-1.10)*.75)
    ro=g.sat(gloss+rr*.22+gone*.4+b*.08); nr=g.bump(hp*.35+edge*lip*3.2-gone*2.6-crack*1.2,.0011,.85)
    done(g,pbr(g,c,ro,0.0,nr,.4)); return m

def tile(name,base,rough=.12,vr=.12,grout=False):
    """one glazed tile per part ('rnd'): shade differs per tile, crazed, dirt creeping in from the edge via DUST"""
    m,g=new(name); P=g.geo("Position"); r=at(g,"rnd"); r2=g.m("FRACT",r*13.7); a=g.noise(P,3.1,4,.6); b=g.noise(P,38,3,.65)
    c=hsv(g,base,.5,.9,1-vr+r*vr*1.6); c=g.mixc(c,g.mixc(c,(.78,.71,.58),.85,"MULTIPLY"),g.sat(a*.75-.1+r2*.15)); e=g.voro(P,46,"DISTANCE_TO_EDGE"); cz=g.sst(.035,.0,e)*g.sst(.55,.75,r2); c=g.mixc(c,(.15,.10,.06),cz*.35)
    z=g.sep(P)[2]; zz=z-g.m("GREATER_THAN",z,4.7)*4.8; lo=g.sst(.62,.0,zz+(a-.5)*.62)*.62+g.sst(.17,.12,zz+(b-.5)*.05)*.30                 # splash and mop line, kicked dirt
    c=g.mixc(c,g.mixc(c,(.36,.32,.26),.94,"MULTIPLY"),g.sat(lo*(.55+b*.8))); rough=rough+lo*.30
    done(g,pbr(g,c,g.sat(rough+a*.16+b*.06),0.0,g.bump(a*.3+b*.05,.0012,.35),.5)); return m

def metal_paint(name,color,rough=.42,rust=.35,chalk=.5,dmg_low=False):
    m,g=new(name); P,N,s,v,fl=wallco(g); D=damage(g,P); d=D[1] if dmg_low else D[0]; b,st,sp=rgb(g,img(g,TX+"grime.png",g.com(s/1.9,v/1.9,0.0))); n=g.noise(P,7.0,5,.68); f=g.noise(P,58,3,.7); nz=g.sep(N)[2]
    c=hsv(g,color,.5,1.0,.82+b*.3); c=g.mixc(c,g.mixc(c,(.62,.62,.58),.6),g.sat(chalk*g.sst(.35,.8,b+nz*.25)*.5)); c=g.mixc(c,(.06,.05,.04),st*.25)
    k=g.sst(.0,.035,n*.72+f*.28+d*.26*1.0-(.90-rust*.42)); halo=g.sst(-.09,.0,n*.72+f*.28+d*.26-(.90-rust*.42)); rc=g.mixc((.035,.017,.011),(.150,.060,.026),g.sst(.35,.72,f)); rc=g.mixc(rc,(.25,.11,.045),g.sst(.62,.85,f*.7+n*.3)*.5)
    c=g.mixc(c,g.mixc(c,(.17,.075,.035),.7),halo*.6); c=g.mixc(c,rc,k); done(g,pbr(g,c,g.sat(rough+b*.18+k*.4),0.0,g.bump(k*1.0+f*k*.8+n*.1,.0008,.7),.45)); return m
def metal(name,color,rough=.3,tarn=(.05,.035,.02),amt=.5,scale=6.0,bump=.0):
    m,g=new(name); P=g.geo("Position"); n=g.noise(P,scale,5,.66); f=g.noise(P,90,2,.6); k=g.sst(.62-amt*.3,.80-amt*.2,n*.8+f*.2); c=g.mixc(hsv(g,color,.5,1,.8+f*.3),tarn,k*.8)
    done(g,pbr(g,c,g.sat(rough+k*.35+f*.10),1.0-k*.55,g.bump(f*.4+k*.4,.0003,.4),.5)); return m
def oak(name="SHELL_oak"):
    """uses UV 'uv' in metres, grain along U. Varnish worn off on top by hands, black where water got in"""
    m,g=new(name); P=g.geo("Position"); r=at(g,"rnd"); u,v,_=g.sep(uvm(g,"uv")); t=img(g,PH+"ph_oak_veneer_01/Diffuse.jpg",g.com(v/.55+r*7.3,u/1.4+r*3.1,0.0),True); D=damage(g,P); n=g.noise(P,5,4,.65); f=g.noise(P,60,3,.7); nz=g.sep(g.geo("Normal"))[2]
    c=hsv(g,t,.485,1.05,.42+r*.20); c=g.mixc(c,g.mixc(c,(.42,.17,.085),.75,"MULTIPLY"),.55); worn=g.sst(.4,.68,n*.6+f*.2+nz*.22); c=g.mixc(c,hsv(g,t,.5,.45,.62),worn*.6); wet=g.sst(.45,.8,D[0]*.7+n*.5); c=g.mixc(c,(.022,.016,.012),wet*.8)
    done(g,pbr(g,c,g.sat(.22+worn*.36+wet*.2+f*.1),0.0,g.bump(f*.5+worn*.5,.0004,.5),.5)); return m
def glass_thin(name,tint=(.9,.95,.93),dirt=.3,refl=1.0,run=True):
    """window glass without refraction: tinted see-through + Fresnel mirror + a dirt film. Lets light through"""
    m,g=new(name); P,N,s,v,fl=wallco(g); r=at(g,"rnd"); b,st,sp=rgb(g,img(g,TX+"grime.png",g.com(s/2.1+r*5.3,v/2.1+r*2.7,0.0))); n=g.noise(P,18,3,.65)
    nr=g.bump(g.noise(P,1.7,1),.004,.25); F=g.fresnel(1.5,nr)
    tr=g.node("ShaderNodeBsdfTransparent"); g.put(tr.inputs[0],tint); a=V(g,tr.outputs[0]); a=g.mixs(g.sat(F*1.9*refl),a,g.glossy((1,1,1),.015+b*.03,nr))
    k=g.sat((g.sst(.35,.9,b*.55+n*.25+st*.35)*1.1+.10)*dirt); done(g,g.mixs(k,a,g.diffuse(g.mixc((.30,.265,.21),(.12,.10,.07),st)))); return m
def skyglass(name="SHELL_skyglass"):
    """thirty years of dirt: lets the moon through dimly and in streaks, holes make the real shafts"""
    m,g=new(name); P=g.geo("Position"); r=at(g,"rnd"); a=g.noise(P,1.1,4,.62); b=g.noise(g.vm("MULTIPLY",P,(3.0,3.0,.8)),2.6,4,.68); k=g.sst(.30,.74,a*.45+b*.55+(r-.5)*.22)
    tr=g.node("ShaderNodeBsdfTransparent"); g.put(tr.inputs[0],g.mixc((.30,.36,.33),(.045,.055,.045),k)); sh=g.mixs(.14+k*.20,V(g,tr.outputs[0]),g.diffuse((.13,.125,.095))); done(g,g.mixs(g.sat(g.fresnel(1.5)*.8),sh,g.glossy((1,1,1),.05))); return m
def pool(name="SHELL_pool",t=.055):
    m,g=new(name); P=g.geo("Position"); x,y,z=g.sep(P); ux,uy=x/t,y/t; ix,iy=g.m("FLOOR",ux),g.m("FLOOR",uy); fx,fy=ux-ix,uy-iy; n=g.node("ShaderNodeTexWhiteNoise",noise_dimensions="2D"); g.put(n.inputs[0],g.com(ix,iy,0.0)); r,r2,r3=rgb(g,V(g,n.outputs[1])); e=g.mn(g.mn(fx,1-fx),g.mn(fy,1-fy)); gr=g.sst(.045,.025,e); a=g.noise(P,4,4,.65)
    c=hsv(g,hx("#6DB0A8"),.5,.9,.55+r*.5); c=g.mixc(c,(.5,.48,.42),g.sst(.9,.91,r2)); c=g.mixc(c,(.06,.06,.045),gr*.8); c=g.mixc(c,(.075,.060,.038),g.sst(.38,.72,a)*.8); done(g,pbr(g,c,.3+a*.4,0.0,g.bump((1-gr)*1.0,.0008,.7))); return m
def poolglow(name,c,k):
    """light hanging in dirty water round a drowned lamp: adds light, hides nothing. Object origin = lamp. Follows the lamp's own 'lit'"""
    m,g=new(name); o=V(g,g.node("ShaderNodeTexCoord").outputs["Object"]); x,y,z=g.sep(o); r=g.m("SQRT",x*x+y*y); n=g.noise(g.geo("Position"),5.5,4,.62); L=V(g,ct.lit_node(g.t).outputs["Fac"])
    e=(g.exp(-(r/.55))*1.0+g.exp(-(r/.075))*2.0)*g.sst(1.45,.95,r)*(.45+n*1.1); em=g.node("ShaderNodeEmission"); g.put(em.inputs[0],c); g.put(em.inputs[1],e*L*k); tr=g.node("ShaderNodeBsdfTransparent"); ad=g.node("ShaderNodeAddShader"); g.put(ad.inputs[0],V(g,tr.outputs[0])); g.put(ad.inputs[1],V(g,em.outputs[0])); done(g,V(g,ad.outputs[0])); return m
def bowlwater(name="SHELL_bowlwater"):
    """old rain in the bowl: you see lamps and coins through it, dust skin on top in torn mats"""
    m,g=new(name); P=g.geo("Position"); q=g.vm("MULTIPLY",P,(1.0,1.5,0.0)); f1=g.noise(q,2.3,5,.66,.9); f2=g.noise(q,30,3,.7); k=g.sst(.50,.60,f1+(f2-.5)*.22); nr=g.bump(f1*.3+k*.6,.0012,.6)
    tr=g.node("ShaderNodeBsdfTransparent"); g.put(tr.inputs[0],(.50,.53,.36)); sh=g.mixs(g.fresnel(1.333,nr),V(g,tr.outputs[0]),g.glossy((1,1,1),.012,nr)); done(g,g.mixs(k*.82,sh,g.diffuse(g.mixc((.17,.15,.115),(.085,.072,.05),f2)))); return m
def vinyl(name="SHELL_vinyl",t=.305):
    m,g=new(name); P=g.geo("Position"); x,y,z=g.sep(P); ix,iy=g.m("FLOOR",x/t),g.m("FLOOR",y/t); ch=g.m("PINGPONG",ix+iy,1.0); a=g.noise(P,3,4,.65); c=g.mixc((.36,.32,.25),(.10,.17,.165),ch); c=g.mixc(c,(.10,.08,.055),g.sst(.4,.8,a)*.6); done(g,pbr(g,c,.35+a*.3)); return m
def gum(name="SHELL_gum"):
    m,g=new(name); r=at(g,"rnd"); N=g.geo("Normal"); c=ramp(g,r,[(0,(.45,.04,.03)),(.2,(.55,.33,.03)),(.4,(.05,.22,.08)),(.6,(.05,.10,.35)),(.8,(.55,.50,.42))]); f=g.sst(-.3,.7,g.dot(N,(-.6,-.5,.6))); done(g,pbr(g,g.mixc(c,(.50,.47,.40),.35+f*.6),.4)); return m
def crazed(name="SHELL_crazed"):
    m,g=new(name); P=g.geo("Position"); e=g.voro(P,78,"DISTANCE_TO_EDGE"); e2=g.voro(P,13,"DISTANCE_TO_EDGE"); k=g.mx(g.sst(.075,.02,e)*.5,g.sst(.022,.008,e2)); c=g.voro(P,78)[1]
    tr=g.node("ShaderNodeBsdfTransparent"); g.put(tr.inputs[0],(.60,.62,.57)); n=g.vm("NORMALIZE",g.vm("ADD",g.geo("Normal"),g.vm("SCALE",g.vm("SUBTRACT",c,(.5,.5,.5)),scale=.035))); sh=g.mixs(g.sat(g.fresnel(1.5,n)*2),V(g,tr.outputs[0]),g.glossy((1,1,1),.05,n)); done(g,g.mixs(k*.34,sh,g.diffuse((.40,.44,.42)))); return m
def mirror(name="SHELL_mirror"):
    """silvered glass 40 years on: uv 0..1 per pane, black creeping from the edges"""
    m,g=new(name); u,v,_=g.sep(uvm(g,"uv")); P=g.geo("Position"); r=at(g,"rnd"); n=g.noise(P,8,5,.68); f=g.noise(P,70,3,.7); z=g.sep(P)[2]
    e=g.mn(g.mn(u,1-u)*.30,g.mn(v*2.6,(1-v)*2.6)); k=g.sst(.034,.0,e-(n-.5)*.10+g.sst(.6,.1,z)*-.020-r*.008); sp=g.sst(.26,.12,g.voro(P,42)[0])*g.sst(.52,.66,n)
    sh=g.mixs(g.sst(.3,.9,n*.6+f*.4)*.14,g.glossy((.74,.76,.72),.025+n*.03),g.diffuse((.28,.25,.20))); sh=g.mixs(sp*.85,sh,g.diffuse((.09,.055,.03))); sh=g.mixs(k*.95,sh,g.diffuse(g.mixc((.012,.010,.009),(.085,.060,.035),g.sst(.5,.8,f)))); done(g,sh); return m
def acoustic(name="SHELL_ctile"):
    """uv: 0..1 on the tile, st: place in the stain atlas, attributes stain, rnd, wet"""
    m,g=new(name); P=g.geo("Position"); r=at(g,"rnd"); sa=at(g,"stain"); u,v,_=g.sep(uvm(g,"uv")); h,tv,_=rgb(g,img(g,TX+"acoustic.png",g.com(u+r*3.7,v+r*9.1,0.0))); br,ri,mo=rgb(g,img(g,TX+"stains.png",uvm(g,"st")))
    c=hsv(g,(.66,.645,.60),.5,.75+r*.5,.74+g.m("FRACT",r*5.1)*.24+(tv-.5)*.08); c=g.mixc(c,(.10,.08,.06),(1-h)*.75); e=g.mn(g.mn(u,1-u),g.mn(v,1-v)); c=g.mixc(c,(.17,.14,.11),g.sst(.05,.0,e)*.45)
    c=g.mixc(c,(.40,.255,.115),g.sat(br*sa*1.15)); c=g.mixc(c,(.105,.048,.018),g.sat(ri*sa*1.05)); c=g.mixc(c,(.03,.028,.022),g.sat(mo*sa*.9)); c=g.mixc(c,(.155,.090,.045),g.sat(sa-1.0)*(.5+br*.5))
    done(g,pbr(g,c,.95,0.0,g.bump(h,.0016,.8),.2)); return m
def plain(name,color,rough=.7,metal=0.0,var=.25,scale=6.0,bump=.0004,spec=.4):
    m,g=new(name); P=g.geo("Position"); r=at(g,"rnd"); n=g.noise(P,scale,4,.62); f=g.noise(P,scale*9,2,.6); done(g,pbr(g,hsv(g,color,.5,1.0,1-var+n*var*1.3+(r-.5)*var+(f-.5)*var*.5),g.sat(rough+(n-.5)*.2),metal,g.bump(f*.5+n,bump,.6),spec)); return m
def photo(name,folder,size,tint=None,rough=.7,scale_v=1.0,bump=.0,use_uv=False):
    m,g=new(name); P,N,s,v,fl=wallco(g); r=at(g,"rnd"); uv=g.com(s/size+r*3.1,v/size*scale_v+r*5.7,0.0); c=img(g,f"{PH}{folder}/Diffuse.jpg",uv,True)
    if tint: c=g.mixc(c,tint,1.0,"MULTIPLY")
    done(g,pbr(g,c,rough,0.0,None,.3)); return m
def emit(name,color,strength,body=None,lens=False):
    """glows with ob['lit']; when off it looks like the body colour"""
    m,g=new(name); L=V(g,ct.lit_node(g.t).outputs["Fac"]); e=g.node("ShaderNodeEmission"); r=at(g,"rnd"); P=g.geo("Position")
    c=g.mixc(color,(1.0,.72,.80),g.sst(.80,.82,r)*.35); c=g.mixc(c,(.80,1.0,.80),g.sst(.18,.16,r)*.30); k=1.0
    if lens:
        u,v,_=g.sep(uvm(g,"uv")); ex=g.mn(u,1-u); bug=g.sst(.44,.36,g.noise(P,26,3,.7)+g.sst(.30,.0,ex)*-.16); tb=g.exp(-(((g.abs(u-.5)-.21)/.13)**2.0))*.75+.35; k=tb*(1-bug*.72)
        c=g.mixc(c,(1.0,.80,.50),.42+.25*g.noise(P,1.3,2))
    g.put(e.inputs[0],c); g.put(e.inputs[1],L*strength*k); b=pbr(g,body or (.62,.60,.54),.25,0.0,g.bump(g.voro(P,95)[0],.0015,.7) if lens else None); a=g.node("ShaderNodeAddShader"); g.put(a.inputs[0],V(g,e.outputs[0])); g.put(a.inputs[1],b); done(g,V(g,a.outputs[0])); return m
def art(name,path,rough=.35,emit_k=0.0,fade=.35,dirt=.6):
    """printed panel, uv 0..1"""
    m,g=new(name); P=g.geo("Position"); c=img(g,path,uvm(g,"uv"),True,"EXTEND"); n=g.noise(P,4,4,.6); c=hsv(g,c,.5,1-fade,.82+n*.2); c=g.mixc(c,g.mixc(c,(.80,.72,.58),.8,"MULTIPLY"),.4); c=g.mixc(c,(.12,.11,.095),g.sst(.42,.80,g.noise(P,9,5,.7)*.6+n*.4)*dirt)
    if emit_k:
        L=V(g,ct.lit_node(g.t).outputs["Fac"]); p=g.node("ShaderNodeBsdfPrincipled"); g.put(p.inputs["Base Color"],c); g.put(p.inputs["Roughness"],rough); g.put(p.inputs["Emission Color"],c); g.put(p.inputs["Emission Strength"],L*emit_k); done(g,V(g,p.outputs[0]))
    else: done(g,pbr(g,c,rough+n*.15))
    return m

M={}
def build_all():
    A=M.__setitem__
    A("floor",terrazzo()); A("floor_up",terrazzo("SHELL_terrazzo_up",None)); A("food",ceramic())
    PEA=hx("#DCC9B9"); A("peach",paint("SHELL_peach",PEA)); A("peach_lo",paint("SHELL_peach_lo",PEA,4.2,True)); A("peach_f",paint("SHELL_peach_food",hx("#B0A096"),lambda x:(x-41.5)*.125+9.62,leak=.95,dirty=.30)); [A(k_,paint("SHELL_"+k_,hx(h_),lambda x:(x-41.5)*.125+9.62,leak=.95,dirty=.30,amount=1.15)) for k_,h_ in (("sun_f","#96583E"),("ray_f","#A56E52"))]; A("rose_lo",paint("SHELL_rose_lo",hx("#C4A29D"),4.2,True)); A("cream",paint("SHELL_cream",hx("#DBD5C8"))); A("cream_lo",paint("SHELL_cream_lo",hx("#DBD5C8"),4.2,True)); A("mauve",paint("SHELL_mauve",MAUVE,9.4)); A("fascia",paint("SHELL_fascia",PEA,4.95,False,1.25,dirty=.9)); A("turq",paint("SHELL_turq",hx("#5E9A95"),9.4))
    A("tile_w",tile("SHELL_tile_white",(.80,.775,.70))); A("tile_t",tile("SHELL_tile_teal",hx("#2F7472"))); A("tile_r",tile("SHELL_tile_rose",hx("#B9736A"))); A("tile_pool",tile("SHELL_tile_pool",hx("#6DB0A8"),.16,.3)); A("grout",plain("SHELL_grout",(.24,.23,.21),.95,var=.4,scale=20))
    A("teal",metal_paint("SHELL_teal",TEAL)); A("teal_lo",metal_paint("SHELL_teal_lo",TEAL,dmg_low=True)); A("tbar",metal_paint("SHELL_tbar",(.60,.59,.555),.45,.42,.1)); A("whitemetal",metal_paint("SHELL_whitemetal",(.56,.55,.515),.4,.25,.1)); A("reflector",plain("SHELL_reflector",(.62,.59,.52),.35,scale=3))
    A("brass",metal("SHELL_brass",(.52,.345,.135),.28,(.055,.036,.018),.62)); A("alu",metal("SHELL_alu",(.50,.48,.45),.34,(.09,.08,.07),.4)); A("bronze",metal("SHELL_bronze",(.17,.125,.085),.36,(.03,.024,.02),.4)); A("galv",metal("SHELL_galv",(.40,.41,.41),.48,(.13,.085,.055),.45,3.0)); A("steelrust",metal_paint("SHELL_steelrust",(.20,.085,.06),.6,.55,.2))
    A("oak",oak()); A("smoked",glass_thin("SHELL_smoked",(.40,.35,.30),.55,.9)); A("skyglass",skyglass()); A("shopglass",glass_thin("SHELL_shopglass",(.84,.88,.86),.42)); A("mirror",mirror()); A("ctile",acoustic())
    A("awn_r",plain("SHELL_awn_r",(.27,.075,.065),.9,var=.5,scale=9)); A("awn_c",plain("SHELL_awn_c",(.46,.42,.34),.9,var=.5,scale=9)); A("fibre",plain("SHELL_fibre",(.21,.175,.125),.95,var=.5,scale=30)); A("dark",plain("SHELL_dark",(.022,.021,.021),.85)); A("black",plain("SHELL_blackplastic",(.022,.022,.023),.42,scale=12)); A("conc",photo("SHELL_conc","ph_concrete_wall_006",3.0,(.95,.9,.85),.9)); A("deck",plain("SHELL_deck",(.12,.115,.11),.7,.3,scale=2)); A("insul",plain("SHELL_insul",(.42,.27,.13),1.0,var=.5,scale=14,bump=.01)); A("foil",metal("SHELL_foil",(.55,.56,.57),.32,(.2,.16,.12),.35,3)); A("redpipe",metal_paint("SHELL_redpipe",(.26,.035,.022),.45,.3)); A("wire",plain("SHELL_wire",(.16,.15,.14),.5,.6)); A("cable",plain("SHELL_cable",(.40,.37,.30),.5,scale=3)); A("gyp",plain("SHELL_gypsum",(.52,.49,.43),.95,var=.35,scale=20))
    A("sand",plain("SHELL_sand",(.36,.29,.20),1.0,scale=60,bump=.003)); A("rubber",plain("SHELL_rubber",(.028,.026,.025),.75)); A("caulk",plain("SHELL_caulk",(.30,.26,.21),.7)); A("tar",plain("SHELL_tar",(.05,.05,.052),.9,scale=2)); A("stone",plain("SHELL_precast",(.44,.425,.395),.72,var=.4,scale=26))
    import lampmat as LM
    A("pool",pool()); A("bowlwater",bowlwater()); A("soil",plain("SHELL_soil",(.055,.038,.024),1.0,var=.7,scale=30,bump=.006)); A("copper",metal("SHELL_copper",(.36,.17,.075),.42,(.05,.06,.045),.6,60)); A("nickel",metal("SHELL_nickel",(.46,.45,.42),.36,(.09,.08,.06),.45,60)); A("filter",plain("SHELL_filter",(.42,.28,.13),.9)); A("hosec",plain("SHELL_hose",(.36,.31,.22),.95,scale=40)); A("smokedpanel",plain("SHELL_smokedpanel",(.03,.027,.025),.18)); A("terra",paint("SHELL_terra",hx("#A8644B"),4.2,True)); A("palepatch",paint("SHELL_palepatch",hx("#E6D6C6"),9.4,amount=.6)); A("vinyl",vinyl())
    A("vend1",art("SHELL_vend1",TX+"vend1.png",.28,0,.30)); A("vend2",art("SHELL_vend2",TX+"vend2.png",.28,0,.30)); A("binpaint",metal_paint("SHELL_binpaint",hx("#2B5F5E"),.4,.62,.9,dmg_low=True)); A("gum",gum()); A("arrow",LM.signbox(image=bpy.data.images.load(TX+"arrow.png",check_existing=True))); A("dirlit",LM.signbox(image=bpy.data.images.load(TX+"directory_lit.png",check_existing=True))); A("phones",LM.signbox(image=bpy.data.images.load(TX+"phones.png",check_existing=True)))
    A("crazed",crazed()); A("glassedge",plain("SHELL_glassedge",(.10,.17,.14),.15)); A("tape",plain("SHELL_tape",(.62,.42,.05),.45,scale=9)); A("kraft",plain("SHELL_kraft",(.30,.205,.125),.85,var=.45,scale=3,bump=.004)); A("oakframe",plain("SHELL_oakframe",(.13,.065,.028),.4,scale=9)); A("stone2",photo("SHELL_stone2","ph_painted_plaster_wall",2.2,(.96,.92,.84),.55)); A("letter",metal("SHELL_letter",(.40,.29,.15),.32,(.05,.035,.02),.5))
    A("tube",LM.tube(axis="Y")); A("tubex",LM.tube(axis="X")); A("lens",LM.diffuser(axis="X")); A("merc",LM.mercury()); A("tubeend",plain("SHELL_tube_end",(.05,.045,.042),.4)); A("tubedead",plain("SHELL_tube_dead",(.50,.50,.47),.2,scale=4))
    A("poolglow",poolglow("SHELL_poolglow",(1.0,.66,.27),.80)); A("poolglow_g",poolglow("SHELL_poolglow_g",(.10,.85,.30),.70)); A("poollamp",emit("SHELL_poollamp",(1.0,.82,.55),5.0,(.4,.4,.35))); A("poolgreen",emit("SHELL_poolgreen",(.12,1.0,.30),4.0,(.1,.35,.2))); A("exit",art("SHELL_exit",TX+"exit.png",.3,2.6,.05,.25)); A("led",emit("SHELL_led",(1,.05,.03),3.0,(.2,.02,.02)))
    A("directory",art("SHELL_directory",TX+"directory.png",.22,0,.42)); [A(f"banner{i_}",art(f"SHELL_banner{i_}",TX+f"banner{i_}.jpg",.93,0,.10,.35)) for i_ in range(3)]; A("signs",art("SHELL_signs",TX+"signs.png",.4,0,.35)); A("notes",art("SHELL_notes",TX+"notes.png",.6,fade=.30,dirt=.45)); A("mural",paint("SHELL_mural",(1,1,1),9.4,amount=1.1)); mural_tex(M["mural"])
    return M
def mural_tex(m):
    """paint() with a picture instead of one colour"""
    t=m.node_tree; g=G(t); im=img(g,TX+"mural.png",uvm(g,"uv"),True,"EXTEND"); old=[l.to_socket for n in t.nodes if n.type=="HUE_SAT" for l in ()]
    first=[n for n in t.nodes if n.type=="HUE_SAT"][0]; faded=g.mixc(hsv(g,im,.5,.62,.92),(.55,.47,.38),.22); g.put(first.inputs["Color"],faded)
def dress():
    """dust as the last layer. Call when the geometry is finished"""
    d=lambda k,a,**kw: dk.dust(M[k],a,**kw)
    d("floor_up",.13,drips=True,color=(.235,.222,.200))
    for k,a in (("sun_f",.5),("ray_f",.5),("peach",.5),("peach_f",.5),("peach_lo",.5),("rose_lo",.5),("cream",.5),("cream_lo",.5),("fascia",.6),("mauve",.5),("turq",.5)): d(k,a*.75,side=0.0,color=(.255,.242,.218))     # no film on upright walls: its fine noise reads as leopard skin once it is darker than the paint
    for k,a in (("tile_w",.7),("tile_t",.7),("tile_r",.7),("grout",.7),("teal",.6),("teal_lo",.6),("whitemetal",.8),("alu",.7),("bronze",.7),("stone",.55),("black",.8),("rubber",.7),("galv",.95),("redpipe",.9),("awn_r",.36),("awn_c",.32),("brass",.35),("oak",.11)): d(k,a,side=.0 if k in ("tile_w","tile_r","whitemetal","stone","brass","oak","awn_r","awn_c","alu") else .05,color=(.235,.222,.200))
