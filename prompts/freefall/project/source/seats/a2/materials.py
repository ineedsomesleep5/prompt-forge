"""FREEFALL / A2 • Lead glass, worn brass, lamps and cables. get(name) is idempotent."""
import bpy, sys, os, math
from pathlib import Path
D=Path(__file__).resolve().parent
if str(D) not in sys.path: sys.path.insert(0,str(D))
import opticmaps

class Graph:
    def __init__(self,m):
        self.m=m
        self.t=m.node_tree
        self.t.nodes.clear()
        self.dep={}
        self.row={}
    def link(self,n,i,val):
        if val is None: return
        if isinstance(val,bpy.types.NodeSocket):
            self.t.links.new(val,n.inputs[i])
        else:
            if n.inputs[i].type=='RGBA' and len(val)==3: val=(*val,1)
            n.inputs[i].default_value=val
    def node(self,typ,*args,**props):
        n=self.t.nodes.new('ShaderNode'+typ)
        for k,v in props.items():setattr(n,k,v)
        for i,v in enumerate(args):self.link(n,i,v)
        d=1+max([self.dep.get(v.node.name,0) for v in args if isinstance(v,bpy.types.NodeSocket)] or [0])
        self.dep[n.name]=d
        n.location=(d*244-1200,-self.row.get(d,0)*340)
        self.row[d]=self.row.get(d,0)+1
        return n
    def op(self,typ,*args,out=0,**props):return self.node(typ,*args,**props).outputs[out]
    def math(self,op,*args,clamp=False):return self.op('Math',*args,operation=op,use_clamp=clamp)
    def vec(self,op,*args):
        return self.op('VectorMath',*args,operation=op,out=int(op in ('DOT_PRODUCT','LENGTH','DISTANCE')))
    def mul(self,a,b,clamp=False):return self.math('MULTIPLY',a,b,clamp=clamp)
    def add(self,a,b):return self.math('ADD',a,b)
    def sub(self,a,b):return self.math('SUBTRACT',a,b)
    def scale(self,a,s):return self.vec('SCALE',a,None,None,s)
    def remap(self,x,low,high,a=0,b=1):
        return self.op('MapRange',x,low,high,a,b,clamp=True)
    def mix(self,a,b,f):return self.op('MixRGB',f,a,b)
    def mixs(self,a,b,f):return self.op('MixShader',f,a,b)
    def addsh(self,a,b):return self.op('AddShader',a,b)
    def emission(self,c,p=1):return self.op('Emission',c,p)
    def prop(self,n,props):
        for k,v in props.items():self.link(n,k,v)
        return n.outputs[0]
    def metal(self,**props):return self.prop(self.node('BsdfPrincipled'),{k.replace('_',' '):v for k,v in props.items()})
    def noise(self,xyz,scale,d=3,rough=.56):
        return self.prop(self.node('TexNoise'),{'Vector':xyz,'Scale':scale,'Detail':d,'Roughness':rough})
    def ramp(self,x,stops):
        n=self.node('ValToRGB',x)
        r=n.color_ramp; r.elements.remove(r.elements[1])
        for i,(p,c) in enumerate(stops):
            el=r.elements.new(p) if i else r.elements[0];el.position=p;el.color=(*c,1)
        return n.outputs[0]
    def image(self,img,uv,extension='EXTEND'):
        return self.op('TexImage',uv,image=img,extension=extension,interpolation='Linear')
    def env(self,img,vec):
        return self.op('TexEnvironment',vec,image=img,interpolation='Linear')
    def value(self,keys,label):
        n=self.node('Value',label=label)
        val=n.outputs[0]
        for frame,number in keys:
            val.default_value=number;val.keyframe_insert('default_value',frame=frame)
        return val
    def glass(self,ior,r,color=(.996,.999,1)):
        return self.op('BsdfGlass',color,r,ior,distribution='GGX')
    def finish(self,shader):self.node('OutputMaterial',shader)

def measured_cut(g,incident,N,close):
    """Trace the dense high-frequency part of the distant environment as radiance
    on the polished interfaces. Three correlated lookups avoid stochastic RGB noise."""
    field=opticmaps.image('practicals',opticmaps.glints)
    reflected=g.env(field,g.vec('REFLECT',incident,N))
    if close:
        # Lead flint. Refract RGB independently, preserving the far map's chroma.
        bands=[]
        for j,ior in enumerate((1.595,1.611,1.637)):
            direction=g.vec('REFRACT',incident,N,None,1.0/ior)
            sample=g.env(field,direction)
            bands.append(g.op('SeparateXYZ',sample,out=j))
        split=g.op('CombineXYZ',*bands)
        reflected=g.vec('ADD',reflected,g.scale(split,.73))
    return reflected

def plate_image(path):
    if not (D/path).exists():path='lab/house.exr'
    im=bpy.data.images.load(str(D/path),check_existing=True)
    im.colorspace_settings.name="Linear Rec.709"; return im

def portrait(g,surf,xyz,geom,ray,ball):
    """Inverted image on the table. Object-anchored aperture, camera-space lens,
    radial field curvature, vignetting and transverse chromatic aberration."""
    centre=(.5,.5,.5) if ball else (.5,.5,.34)
    offset=g.vec('SUBTRACT',xyz,centre)
    mm=g.vec('MULTIPLY',offset,(1.,1.,1.) if ball else (1.,.615,1.73))
    screen=g.op('VectorTransform',mm,vector_type='VECTOR',convert_from='OBJECT',convert_to='CAMERA')
    screen=g.vec('MULTIPLY',screen,(1,1,0))
    rsq=g.vec('DOT_PRODUCT',screen,screen)
    # A longer vertical field on the pear-shaped cut.
    aperture=g.remap(rsq,.224 if ball else .205,.143 if ball else .142)
    curvature=g.add(1.,g.mul(rsq,1.45 if ball else 2.6))
    basis=g.vec('MULTIPLY',screen,(-.96,-1.24,0) if ball else (-1.72,-1.46,0))
    dist=g.scale(basis,curvature)
    if ball:
        # Stage grows as the descent accelerates. Use true scene framing on
        # each facet, with curved fall-off toward the peripheral facets.
        size=g.value([(1,1.27),(302,1.27),(322,1.41),(342,1.179),(356,.79),(380,.74)],'Stage fills the ball')
        dist=g.scale(dist,size)
    image=plate_image('stage.exr' if ball else 'house.exr')
    rgb=[]
    for idx,f in enumerate((.993,1,1.009)):
        coord=g.vec('ADD',(.5,.5,0),g.scale(dist,f))
        rgb.append(g.op('SeparateXYZ',g.image(image,coord,'MIRROR'),out=idx))
    col=g.op('CombineXYZ',*rgb)
    if not ball and (D/'wreck.exr').exists():
        final_uv=g.vec('ADD',(.507,.653,0),g.vec('MULTIPLY',dist,(.547,.853,0)))
        ps=g.image(plate_image('wreck.exr'),final_uv,'MIRROR')
        ps=g.scale(ps,2.74)
        col=g.mix(col,ps,g.value([(1,0),(420,0),(605,1)],'The house after impact'))
    cosine=g.vec('DOT_PRODUCT',geom['Normal'],geom['Incoming'])
    fres=g.remap(cosine,.55,.89)
    edge=g.mul(aperture,fres)
    if not ball:
        # Preserve natural reflections outside the table.
        normal=g.op('VectorTransform',geom['Normal'],vector_type='NORMAL',convert_from='WORLD',convert_to='OBJECT')
        fac=g.math('ABSOLUTE',g.op('SeparateXYZ',normal,out=1))
        edge=g.mul(edge,g.remap(fac,.84,.99))
    near=g.remap(ray['Ray Length'],1.6 if ball else .63,.44 if ball else .32)
    mask=g.mul(g.mul(ray['Is Camera Ray'],near),g.mul(.984,edge))
    lens=g.addsh(g.emission(col,g.value([(1,3.57),(290,3.57),(325,5.17),(350,5.21),(383,3.57)],'Light on the stage') if ball else 1.03),g.op('BsdfAnisotropic',(.026,.025,.024),.046))
    return g.mixs(surf,lens,mask)

def backlight(g,geom):
    """Broad source acceptance for subpixel edges. Follow the actual spot in world
    space and preserve small, sharp white flashes in the undersampled shard field."""
    from lighting import SOURCE, FOCUS
    tolight=g.vec('NORMALIZE',g.vec('SUBTRACT',SOURCE,geom['Position']))
    axis=g.vec('NORMALIZE',g.vec('SUBTRACT',SOURCE,FOCUS))
    angle=g.vec('DOT_PRODUCT',tolight,axis)
    beam=g.remap(angle,.99271,.99745)
    # The low mass of fragments should have deep gaps below the centre of the spot.
    height=g.remap(g.op('SeparateXYZ',geom['Position'],out=2),.065,1.25,.23,1.)
    beam=g.mul(height,beam)
    n=geom['Normal'];view=geom['Incoming']
    r=g.vec('REFLECT',g.scale(view,-1),n)
    phase=g.vec('DOT_PRODUCT',tolight,r)
    f=g.remap(phase,.933,.998)
    glint=g.mul(17.7,g.mul(f,f))
    grazing=g.remap(g.vec('DOT_PRODUCT',n,view),.296,.029)
    scatter=g.math('ABSOLUTE',g.vec('DOT_PRODUCT',n,tolight))
    rim=g.mul(4.1,g.mul(grazing,g.remap(scatter,.406,.849)))
    # Approximate Fresnel return under an intense, hard back light. Colour
    # appears only on occasional well-oriented cuts, and follows their rotation.
    seed=g.op('Attribute',attribute_type='INSTANCER',attribute_name='seed',out='Factor')
    rare=g.math('GREATER_THAN',seed,.965)
    # Shadowing from the upper cage breaks the lower reflections into small groups.
    gap=g.remap(seed,.31,.57,.098,1.)
    beam=g.mul(beam,g.add(gap,g.mul(g.sub(1.,gap),height)))
    band=g.remap(g.vec('DOT_PRODUCT',r,(.27,.42,.856)),-.7,.59)
    spectral=g.ramp(band,[(.04,(1,.039,.018)),(.23,(1,.19,.011)),(.38,(1,.845,.093)),(.57,(.079,1.,.396)),(.78,(.041,.659,1.)),(.97,(.362,.129,1.))])
    white=g.add(glint,rim)
    # Only the bright facet can split light. A constant tint would turn a
    # long spear into an incandescent rod while it rotates past the lens.
    accepted=g.remap(phase,.44,.953)
    flare=g.mul(g.mul(accepted,accepted),g.add(3.73,g.mul(.4,white)))
    split=g.scale(spectral,g.mul(rare,g.add(.083,g.add(flare,g.mul(rim,.613)))))
    highlights=g.vec('ADD',g.scale((.485,.755,1.),white),split)
    return g.scale(highlights,g.add(.019,g.mul(2.51,beam))),beam

def crystal(g,kind):
    hero=kind=='crystal_hero'; ball=kind=='crystal_finial'
    near=hero or ball or kind=='crystal_near'
    broken=kind=='crystal_break'
    geom=g.node('NewGeometry').outputs; ray=g.node('LightPath').outputs
    xyz=g.op('TexCoord',out='Generated')
    r=.018 if not broken else .042
    dust=oil=None
    if hero:
        x,y,z=g.node('SeparateXYZ',xyz).outputs[:]
        trace=g.node('SeparateXYZ',g.image(opticmaps.image('oil',opticmaps.fingerprint),g.op('CombineXYZ',x,z,0))).outputs
        oil=g.add(trace[0],trace[2]);dust=trace[1]
        r=g.add(.012,g.add(g.mul(oil,.32),g.mul(dust,.31)))
    # A sharp white-light ray continues through every interface. For the main two cuts
    # add narrow bands on the first interface only, never spawn another colour lottery.
    if broken:
        # Interrupted conchoidal ribs spread out from a fracture origin. The cut
        # remains glossy even on the new faces, with narrow shell-like furrows.
        at=g.vec('SUBTRACT',g.op('TexCoord',out='Object'),(.0021,.0003,-.0013))
        ribs=g.op('TexWave',at,87.,1.36,1.,.52,.58,.22,wave_type='RINGS',rings_direction='SPHERICAL',out='Factor')
        ridges=g.mul(ribs,ribs)
        power=g.remap(ray['Ray Length'],3.,.32,.052,.36)
        normal=g.prop(g.node('Bump'),{'Height':ridges,'Strength':power,'Distance':.000089})
        base=g.op('BsdfGlass',(.994,.998,1.),g.remap(ridges,0,1,.031,.087),1.613,normal,distribution='GGX')
    else:
        base=g.glass(1.613,r)
    if kind in ('crystal','crystal_near','crystal_cup'):
        # Reflections of the broad black drapes between gallery lights.
        v=g.vec('REFLECT',g.scale(geom['Incoming'],-1),geom['Normal'])
        sector=g.math('ABSOLUTE',g.vec('DOT_PRODUCT',v,(.822,.349,.449)))
        flag=g.remap(sector,.365,.593)
        flank=g.math('ABSOLUTE',g.vec('DOT_PRODUCT',v,(-.246,.847,-.468)))
        back=g.value([(1,0),(156,0),(191,.68),(304,.622),(334,0)],'Dark returns between the arms')
        outer=g.vec('LENGTH',g.vec('MULTIPLY',geom['Position'],(1.,1.,0.)))
        tier=g.remap(outer,.87,1.37)
        vertical=g.remap(g.math('ABSOLUTE',g.op('SeparateXYZ',geom['Normal'],out=2)),.52,.11)
        drapes=g.mul(g.mul(tier,vertical),back)
        flag=g.math('MAXIMUM',flag,g.mul(drapes,g.remap(flank,.495,.785)))
        wide=g.value([(1,.12),(101,.14),(144,.74),(176,.962),(193,.982),(300,.978),(323,.934),(385,.86),(450,.23),(513,.61),(615,.61),(642,.14)],'Dark drapes')
        transmit=g.sub(1.,g.mul(ray['Is Camera Ray'],g.mul(flag,wide)))
        shade=g.value([(1,0.),(149,0.),(184,.273),(247,.312),(300,.243),(334,0.)],'Shadow of the next tier')
        transmit=g.mul(transmit,g.sub(1.,g.mul(ray['Is Camera Ray'],shade)))
        base=g.glass(1.613,.011,g.scale((.986,.993,.998),transmit))
    if hero or ball:
        spectral=None
        for eta,c in ((1.595,(.995,0,0)),(1.611,(0,.999,0)),(1.637,(0,0,1.))):
            channel=g.glass(eta,r,c)
            spectral=g.addsh(spectral,channel) if spectral else channel
        base=g.mixs(base,spectral,g.mul(.32,ray['Is Camera Ray']))
    if kind!='crystal_far':
        cut=measured_cut(g,g.scale(geom['Incoming'],-1),geom['Normal'],near)
        # Warm reflections recede as practicals die. A pale gallery wash remains.
        dim=g.value([(1,1),(450,1),(480,.87),(520,.42),(615,.43),(649,.18),(720,.16)],'Practical reflections')
        cool=g.value([(1,0),(452,0),(523,.72),(612,.72),(685,.34)],'Follow spot')
        cut=g.mix(cut,g.op('RGBToBW',cut),cool)
        gain=g.mul(dim,.29 if near else .318)
        if kind in ('crystal','crystal_near','crystal_cup'):
            dive=g.value([(1,1.),(148,1.),(183,.564),(240,.511),(300,.632),(317,.764),(337,1.)],'Exposure between tiers')
            gain=g.mul(gain,g.mul(dive,g.sub(1.,g.mul(drapes,.789))))
            target=bpy.data.objects.get('A2_Lens target')
            if target:
                # At each focus pull only the narrow subject recovers full white.
                loc=g.op('TexCoord',out='Object',object=target)
                dist=g.vec('LENGTH',g.vec('MULTIPLY',loc,(1.,1.,.30)))
                gate=g.value([(1,0),(160,0),(172,.56),(186,.64),(192,0),(235,0),(256,0),(292,0),(306,.87),(319,.42),(330,0)],'Candle, spear and pear')
                special=g.mul(gate,g.remap(dist,.101,.034))
                gain=g.mul(gain,g.add(1.,g.mul(special,1.417)))
        cold=g.value([(1,.002),(246,.003),(330,.006),(403,.018),(448,.026),(478,.066),(514,.51),(542,1.),(607,1.),(621,.91),(640,.23),(673,.038),(720,.024)],'Cold edge')
        follow,beam=backlight(g,geom)
        spark=g.value([(1,1.),(477,1.),(510,1.14),(538,1.187),(601,1.19),(627,2.27),(639,2.98),(659,2.36),(675,1.45),(688,1.)],'Beam on the falling fragments')
        silver=g.scale(follow,g.mul(cold,spark))
        if kind in ('crystal','crystal_near','crystal_cup'):
            # Narrow the response to the hottest contacts to keep midtones out
            # of the small glass, leaving clear edges between bright and black.
            point=g.remap(g.op('RGBToBW',cut),.86,3.62,.22,2.91)
            gain=g.mul(gain,g.add(1.,g.mul(wide,g.sub(point,1.))))
        if kind in ('crystal','crystal_near','crystal_cup'):
            fire=g.value([(1,0),(342,0),(367,.84),(383,1.),(401,.92),(424,0)],'Prisms alight')
            narrow=g.remap(g.op('RGBToBW',cut),2.88,7.1,.105,.706)
            gain=g.mul(gain,g.add(1.,g.mul(g.sub(narrow,1.),fire)))
            cut=g.vec('MULTIPLY',cut,g.mix((1.,1.,1.),(1.,.793,.462),fire))
            clear=g.value([(1,0),(337,0),(350,.564),(485,.564),(520,0)],'White glass against lit gold')
            cut=g.mix(cut,g.op('RGBToBW',cut),clear)
            # The 12 buried lamps lift the bottom bowl, leaving the main hoop dark.
            import freefall_common as fc
            ref=g.value([(f,float(fc.fall_z(f))) for f in range(338,443,4)],'Centre of the falling bowl')
            altitude=g.sub(g.op('SeparateXYZ',geom['Position'],out=2),ref)
            bowl=g.remap(altitude,1.153,.72)
            lamp=g.value([(1,0),(350,0),(370,.52),(388,1.),(401,.93),(412,0)],'Light caught inside the bowl')
            gain=g.mul(gain,g.add(1.,g.mul(1.82,g.mul(lamp,bowl))))
            # Preserve the colour separation at the reveal while retaining detail
            # in the inner tiers. No lamp, metal, hero or finial exposure change.
            reveal=g.value([(1,1.),(340,1.),(351,2**(-.30)),(485,2**(-.30)),(520,1.)],'Reveal glass exposure')
            gain=g.mul(gain,reveal)
        gain=g.mul(gain,g.sub(1.,g.mul(.831,cold)))
        glimmer=g.mul(.084,g.mul(beam,cold))
        bright=g.vec('ADD',silver,g.scale(cut,g.add(gain,glimmer)))
        visible=ray['Is Camera Ray']
        if hero or ball:
            # A first-surface specular image on A1's polished black boards.
            secondary=g.mul(ray['Is Glossy Ray'],g.math('LESS_THAN',ray['Ray Depth'],1.5))
            floor=g.value([(1,0),(408,0),(433,.58),(448,.62),(503,.11),(625,.16),(685,.489),(720,.53)],'Floor mirror')
            visible=g.add(visible,g.mul(secondary,floor))
        if broken or kind in ('crystal','crystal_near','crystal_cup'):
            # Flag indirect room light in the unlit half of the ice field.
            grey=g.mul(ray['Is Camera Ray'],g.mul(cold,g.remap(beam,.091,.584,.457,0.)))
            base=g.mixs(base,g.emission((.0008,.0009,.0011)),grey)
        if kind=='crystal_near':
            # On the floating pears close to the front element only. A narrow reflection
            # of a lit rail, split into bands on a few properly oriented facets.
            approach=g.value([(1,0),(177,0),(191,.82),(204,1.),(220,.92),(229,0)],'The pair')
            close=g.mul(approach,g.remap(ray['Ray Length'],.447,.274))
            angle=g.vec('DOT_PRODUCT',v,(.514,-.348,.784))
            band=g.mul(g.remap(angle,.776,.804),g.remap(angle,.914,.889))
            hue=g.ramp(g.remap(angle,.79,.905),[(.02,(.372,.058,1.)),(.279,(.037,.571,1.)),(.481,(.076,1.,.372)),(.624,(.98,.923,.043)),(.87,(1.,.278,.014)),(.991,(1.,.03,.021))])
            spectral=g.scale(hue,g.mul(band,1.49))
            rim=g.remap(g.vec('DOT_PRODUCT',geom['Normal'],geom['Incoming']),.32,.074)
            fine=g.scale((.69,.859,1.),g.mul(1.67,g.mul(rim,rim)))
            bright=g.vec('ADD',bright,g.scale(g.vec('ADD',fine,spectral),close))
        base=g.addsh(base,g.emission(bright,visible))
    if hero or ball:base=portrait(g,base,xyz,geom,ray,ball)
    if kind=='crystal_cup':
        up=g.remap(g.op('SeparateXYZ',g.op('TexCoord',out='Normal'),out=2),.62,.956)
        dust=g.metal(Base_Color=(.222,.203,.18),Roughness=.63)
        base=g.mixs(base,dust,g.mul(up,.071))
        # Backlit glass trays conduct the lamp into the rosette and down its stem.
        level=g.op('Attribute',attribute_type='INSTANCER',attribute_name='lamp_level',out='Factor')
        p=g.op('TexCoord',out='Object')
        rad=g.vec('LENGTH',g.vec('MULTIPLY',p,(1.,1.,0.)))
        band=g.add(g.remap(rad,.079,.024,.024,1.36),g.remap(rad,.041,.016,0.,4.82))
        strength=g.value([(1,.4),(272,.4),(340,.55),(364,2.85),(388,4.73),(400,4.49),(407,2.99),(435,.62)],'Light through the tray')
        hot=g.mul(g.mul(level,band),strength)
        base=g.addsh(base,g.emission(g.op('Blackbody',2300.),hot))
    if hero:
        residue=g.add(g.mul(oil,.149),g.mul(dust,.82))
        film=g.metal(Base_Color=(.32,.256,.181),Roughness=.46,IOR=1.41)
        base=g.mixs(base,film,residue)
        # A fine broken return from the cold footlight marks the tip as it skids
        # and as it comes to rest, following the facet rather than the camera gate.
        late=g.value([(1,0),(631,0),(653,.78),(685,1.),(720,1.18)],'Upper edge of the resting pear')
        end=g.remap(z,.817,.987)
        rim=g.remap(g.vec('DOT_PRODUCT',geom['Normal'],geom['Incoming']),.49,.105,.067,1.34)
        tip=g.mul(g.mul(g.mul(late,ray['Is Camera Ray']),end),rim)
        base=g.addsh(base,g.emission((.708,.842,1.),g.mul(tip,2.47)))
        # The steep crown facets flash as the drop rolls within sight of the lens.
        late=g.value([(1,0),(635,0),(643,.22),(650,.79),(653,1.),(662,.83),(669,.49),(674,.24),(678,0)],'Leading crystal')
        grazing=g.remap(g.vec('DOT_PRODUCT',geom['Normal'],geom['Incoming']),.55,.095)
        lobe=g.mul(grazing,grazing)
        glint=g.add(g.mul(6.14,lobe),g.mul(.574,g.remap(z,.615,.921)))
        flash=g.mul(late,g.add(ray['Is Camera Ray'],g.mul(.31,ray['Is Glossy Ray'])))
        base=g.addsh(base,g.emission((.783,.911,1.),g.mul(flash,glint)))
    # No expensive glass caustic paths from diffuse bounces. Keep coloured shadows.
    pass_through=g.op('BsdfTransparent',(.889,.897,.915))
    return g.mixs(base,pass_through,g.math('MAXIMUM',ray['Is Shadow Ray'],ray['Is Diffuse Ray']))

def metal(g,steel=False):
    geom=g.node('NewGeometry').outputs
    xyz=g.op('TexCoord',out='Object')
    patina=g.noise(xyz,94 if not steel else 210,5,.67)
    fine=g.noise(xyz,2250 if not steel else 3900,2,.58)
    wear=g.remap(geom['Pointiness'],.42,.58,-.125,.172)
    if not steel:patina=g.remap(patina,0,1,.221,.70)
    tone=g.add(g.add(patina,wear),g.mul(g.sub(fine,.5),.4 if steel else .184))
    if steel:
        stops=[(.27,(.028,.009,.003)),(.389,(.163,.041,.007)),(.427,(.057,.021,.008)),(.476,(.092,.09,.088)),(.58,(.33,.329,.326)),(.78,(.55,.563,.596))]
    else:
        stops=[(.255,(.023,.014,.008)),(.348,(.061,.042,.025)),(.410,(.154,.089,.036)),(.49,(.383,.242,.083)),(.61,(.789,.576,.238)),(.72,(.953,.805,.505))]
    color=g.ramp(tone,stops)
    metalness=g.remap(tone,.35,.51,.21 if steel else .735,1.)
    rough=g.add(g.remap(tone,.36,.65,.49,.161),g.mul(g.sub(fine,.5),.19))
    if not steel:
        up=g.remap(g.op('SeparateXYZ',g.op('TexCoord',out='Normal'),out=2),.61,.965)
        has_ao=any('ao' in me.attributes for me in bpy.data.meshes if me.name.startswith('O3'))
        if not has_ao:has_ao=any('ao' in me.attributes for me in bpy.data.meshes if any(m and m.name.split('.')[0]=='brass' for m in me.materials))
        ao=g.op('Attribute',attribute_type='GEOMETRY',attribute_name='ao',out='Factor') if has_ao else 1.
        print('[A2] brass ambient occlusion',has_ao,flush=True)
        clean=g.remap(ao,.49,.896,.046,1.)
        # The thin annuli and cone at the foot of the stem catch a polished
        # reflection when the camera drops into the bowl.
        phase=g.value([(1,0.),(242,0.),(263,1.),(304,1.),(327,0.)],'Polish on bowl and stem')
        radius=g.vec('LENGTH',g.vec('MULTIPLY',geom['Position'],(1.,1.,0.)))
        bowl=g.mul(phase,g.remap(radius,1.54,1.18))
        opened=g.remap(ao,.30,.75,.046,1.)
        clean=g.add(clean,g.mul(g.sub(opened,clean),bowl))
        edge=g.mul(g.remap(geom['Pointiness'],.533,.575),clean)
        color=g.mix((.030,.016,.007),color,clean)
        color=g.mix(color,(.961,.787,.439),g.mul(edge,.81))
        rough=g.sub(g.add(.603,g.mul(clean,g.sub(rough,.603))),g.mul(edge,.084))
        polish=g.mul(bowl,g.remap(clean,.565,.79))
        target=g.remap(fine,.18,.84,.214,.274)
        rough=g.add(rough,g.mul(g.sub(g.math('MINIMUM',target,rough),rough),polish))
        deposit=g.mul(up,g.remap(fine,.2,.73,.026,.122))
        color=g.mix(color,(.25,.222,.19),deposit)
        rough=g.add(g.mul(.922,rough),g.mul(.72,deposit))
        metalness=g.sub(metalness,g.mul(.79,deposit))
    n=g.prop(g.node('Bump'),{'Strength':.24 if steel else .132,'Distance':.000042,'Height':fine})
    return g.metal(Base_Color=color,Metallic=metalness,Roughness=rough,Normal=n,Coat_Weight=.16 if steel else .084,Coat_Roughness=.154,Anisotropic=.27)

def cable(g):
    xyz=g.op('TexCoord',out='Object')
    grit=g.noise(xyz,660,4)
    fine=g.noise(xyz,5250,2)
    c=g.mix((.007,.004,.002),(.054,.029,.012),g.remap(grit,.32,.685))
    norm=g.prop(g.node('Bump'),{'Height':fine,'Strength':.47,'Distance':.000096})
    return g.metal(Base_Color=c,Roughness=.69,Sheen_Weight=.145,Normal=norm)

def pupil(g,cam):
    """Estimate the pupil hit from the ray's true origin. Weight its rim, leaving
    reflections alone. Radius follows animated lens and iris, in metres."""
    if not cam:return 1.
    geo=g.node('NewGeometry').outputs
    p=g.op('VectorTransform',geo['Position'],convert_from='WORLD',convert_to='CAMERA',vector_type='POINT')
    v=g.op('VectorTransform',geo['Incoming'],convert_from='WORLD',convert_to='CAMERA',vector_type='VECTOR')
    t=g.math('DIVIDE',g.op('SeparateXYZ',p,out=2),g.op('SeparateXYZ',v,out=2))
    rho=g.vec('LENGTH',g.vec('SUBTRACT',p,g.scale(v,t)))
    pupil=g.node('Value',label='Entrance pupil radius').outputs[0]
    pupil.default_value=cam.lens/(2000.*cam.dof.aperture_fstop)
    driver=pupil.driver_add('default_value').driver
    for k,data in [('lens','lens'),('iris','dof.aperture_fstop')]:
        var=driver.variables.new();var.name=k;target=var.targets[0]
        target.id_type='CAMERA';target.id=cam;target.data_path=data
    driver.expression='lens/(2000.0*iris)'
    rad=g.math('DIVIDE',rho,pupil)
    weight=g.remap(rad,.862,.959,-.112,.68)
    return g.add(1,g.mul(weight,g.op('LightPath',out='Is Camera Ray')))

def lamp(g,glow):
    level=g.op('Attribute',attribute_type='INSTANCER',attribute_name='lamp_level',out='Factor')
    from lighting import BREATH
    level=g.mul(level,g.value(BREATH,'Contact flutter'))
    color=g.op('Blackbody',2300.)
    cam=bpy.context.scene.camera
    iris=pupil(g,cam.data) if cam else 1.
    if glow:
        hot=g.emission(color,g.mul(52.,g.mul(level,iris)))
        off=g.metal(Base_Color=(.082,.042,.016),Metallic=.7,Roughness=.27)
        return g.addsh(off,hot)
    # Thin blown flame envelope. One surface for shadow and light transmission.
    path=g.node('LightPath').outputs
    fr=g.op('Fresnel',1.47)
    thin=g.op('BsdfTransparent',(.998,.995,.99))
    spec=g.op('BsdfAnisotropic',(.989,.98,.955),.088)
    shell=g.mixs(thin,spec,g.mul(fr,g.sub(1.,path['Is Shadow Ray'])))
    xyz=g.op('TexCoord',out='Generated')
    x,y,z=g.node('SeparateXYZ',xyz).outputs[:]
    height=g.math('ABSOLUTE',g.sub(z,.389))
    scatter=g.remap(height,.56,.04,.018,.87)
    # Clear at the pointed neck, softly luminous around the tungsten helix.
    power=g.mul(g.mul(scatter,scatter),g.mul(level,iris))
    power=g.mul(power,g.sub(1.,g.op('NewGeometry',out='Backfacing')))
    return g.addsh(shell,g.emission(color,g.mul(power,g.value([(1,1.61),(328,1.61),(375,18.94),(403,15.1),(434,1.61)],'Hot opal'))))

def get(name):
    name={'hero_drop':'crystal_hero','crystal_close':'crystal_near','crystal_hero_drop':'crystal_hero','finial':'crystal_finial'}.get(name,name)
    key='A2_'+name
    m=bpy.data.materials.get(key)
    if m and m.get('A2_ready'):return m
    if m is None:m=bpy.data.materials.new(key)
    if not m.node_tree:m.use_nodes=True
    m.cycles.emission_sampling='NONE'
    g=Graph(m)
    if name.startswith('crystal'):sh=crystal(g,name)
    elif name in ('brass','steel'):sh=metal(g,name=='steel')
    elif name=='cloth_cable':sh=cable(g)
    elif name=='sleeve':
        x=g.op('TexCoord',out='Object')
        sh=g.metal(Base_Color=g.mix((.311,.204,.071),(.741,.573,.26),g.noise(x,96,4)),Roughness=.38,Coat_Weight=.14,Coat_Roughness=.25)
    elif name in ('lamp_glass','lamp_glow'):sh=lamp(g,name=='lamp_glow')
    else:raise KeyError('A2 unknown material '+name)
    g.finish(sh)
    m['A2_ready']=1
    return m

