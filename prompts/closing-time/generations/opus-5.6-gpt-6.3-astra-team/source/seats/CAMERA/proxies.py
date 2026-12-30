"""Simple stand-ins for timing and silhouettes only. Never used for masters."""
import sys,os,math,bpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/'common'),str(root/'seats/SHELL')]
import ct as c,power
from geo import MB,simple_mat
def place(s):
    col=c.coll('CAMERA_PREVIS')
    # SHELL grey predates the moved palm. Shift that one planter and its foliage in preview only.
    plants=s.objects['GREY_plants']
    for v in plants.data.vertices:
        if 32.36<v.co.x<34.67 and v.co.y>3.35:
            v.co.x+=c.PALMS[4][0]-33.5; v.co.y+=c.PALMS[4][1]-4.7
    # Fill on the underside of the practical, a proxy so the hero cup reads in clay.
    d=bpy.data.lights.new('CAMERA_pendant_preview','SPOT');ob=bpy.data.objects.new('CAMERA_pendant_preview',d);col.objects.link(ob)
    ob.location=Vector(c.PENDANT)+Vector((-.21,0,-.12));d.energy=4;d.color=(1,.64,.36);d.spot_size=1.41;d.spot_blend=.79
    def m(name,rgb,emit=0): return simple_mat('CAMERA_'+name,rgb,.55,emit)
    def box(name,p,d,mat,ev=None,kind='neon',strength=1.0):
        x,y,z=p;w,h,l=[v/2 for v in d]
        ob=c.box('CAMERA_'+name,(x-w,x+w),(y-h,y+h),(z-l,z+l),col,mat)
        if ev:c.tag_lamp(ob,ev,kind,strength)
        return ob
    def stroke(name,pts,mat,ev,r=.045):
        b=MB();b.tube(pts,r,mat,n=7);o=b.obj('CAMERA_'+name,col)
        c.tag_lamp(o,ev,'neon');return o
    dark=m('indigo',(.13,.16,.19))
    red=m('curtain',(.49,.08,.17))
    mint=m('cyan',(.18,.96,.78),4); pink=m('rose',(1,.12,.45),4)
    leaf=m('palmgreen',(.14,.98,.42),5);gold=m('gold',(1,.69,.21),3)
    blue=m('video',(.24,.69,1),2.15); violet=m('arcade',(.75,.14,1),3)
    cream=m('cream',(.88,.83,.7))
    for e in c.events():
        k=e['id'];x,y,z=e['pos']
        if e['type']=='crt':
            box(k+'_case',(x,y,z),(.68,.52,.50),dark)
            ob=box(k+'_tv',(x,y-.276,z),(.52,.024,.397),blue,k,'crt')
            ob['ct_rgb']=(.12,.42,1.)
        if e['type'] in ('cabinet','claw'):
            box(k+'_case',(x,y,.94),(.71,.78,1.88),dark)
            ob=box(k+'_cab',(x,y-.405,z),(.55,.03,.48),[blue,mint,violet][int(round(x))%3],k,'crt')
            ob['ct_rgb']=(.21,.31,1.)
        if k.startswith('ARCADE_TUNNEL_'):
            p=stroke(k,[(x-1,y,0),(x-1,y,2.54),(x+1,y,2.54),(x+1,y,.02)],mint if k[-1] in '24' else violet,k,.037)
            p['ct_rgb']=(.135,1,.69) if k[-1] in '24' else (.65,.1,1.)
        if k=='RECORD_DISC':
            ob=stroke(k,[(x+.67*math.cos(a*math.pi/20),y,z+.67*math.sin(a*math.pi/20)) for a in range(41)],pink,k);ob['ct_rgb']=(1,.04,.35)
            ob=stroke('note',[(x-.3,y-.1,z-.25),(x-.1,y-.1,z-.25),(x-.1,y-.1,z+.35),(x+.24,y-.1,z+.2)],mint,'RECORD_NOTE');ob['ct_rgb']=(.05,1,.7)
        if k.startswith('MENU_'):
            box(k,(x,y,z),(.15,4.4,.71) if x>c.FOOD_X[1]-1 else (4.3,.16,.71),gold,k,'sign')
    for i in range(7):
        x=18.99+i*.801;y=-c.STORE_Y-.92-(i%2)*.75
        box('mannequin',(x,y,1.17),(.46,.29,.65),cream)
        box('head',(x,y,1.68),(.23,.22,.32),cream)
        for d in (-.1,.1):box('leg',(x+d,y,.48),(.14,.16,.91),cream)
    for j in range(6):box('rack',(9.37+j*.84,-c.STORE_Y-2.14,.61),(.57,2.04,1.22),red if j%2 else dark)
    for name,(_,sg,x0,x1) in c.STORES.items():
        if name not in ('RECORD','TV','FASHION','ARCADE'):continue
        co=[pink,blue,gold,violet][('RECORD','TV','FASHION','ARCADE').index(name)]
        box('blade_'+name,(x0+.47,sg*(c.STORE_Y-.82),2.75),(.13,1.15,.69),co,name+'_BLADE')
    x,y=c.PHOTOBOOTH
    box('booth',(x,y+.5,1.07),(1.71,.12,2.14),dark)
    for sg in (-1,1): box('side',(x+.81*sg,y,1.07),(.1,1.1,2.14),dark)
    box('fixed',(x+.55,y-.49,1.07),(.41,.07,2.14),cream)
    box('awning',(x,y-.50,2.04),(1.7,.14,.31),gold,'ESC','sign')
    box('red',(x-.57,y-.48,1.11),(.54,.11,1.48),red)
    box('cap',(x,y,2.17),(1.7,1.15,.04),dark)
    box('seat',(x,y,.56),(.55,.52,.09),red)
    box('pole',(x,y,.27),(.1,.1,.52),dark)
    # An exact single-frame discharge in the mock booth to evaluate synchronization.
    d=bpy.data.lights.new('CAMERA_flash','POINT');ob=bpy.data.objects.new('CAMERA_flash',d);col.objects.link(ob);ob.location=(x,y-.42,1.48)
    d.shadow_soft_size=.13;d.color=(.66,.86,1)
    for e in c.events(type='flash'):
        for off,v in ((-1,0),(0,183),(1,0)):
            d.energy=v;d.keyframe_insert('energy',frame=e['frame']+off)
    x,y=c.PALM
    ob=stroke('trunk',[(x,y,c.Z1),(x+.24,y,c.Z1+1.07),(x+.31,y,c.Z1+1.93),(x+.02,y,c.Z1+2.55)],pink,'PALM',.085);ob['ct_rgb']=(1,.08,.4)
    for i in range(8):
        a=math.pi*i/4
        p=stroke('frond',[(x+.02+math.sin(a)*j*.19,y+math.cos(a)*j*.19,c.Z1+2.55+.36*j-.042*j*j) for j in range(9)],leaf,'FROND_%02d'%(i+1),.052)
        p['ct_rgb']=(.11,1,.38)
    # Inverted chairs just outside the tracking envelope. Proxies only.
    path=c.load('camera.json')['frames']
    for i,sec in enumerate((42.39,43.33,44.32,45.63)):
        f=c.f(sec)-1; cen=Vector(path[f]['pos']);direction=Vector(path[f+3]['pos'])-Vector(path[f-3]['pos']);direction.z=0;direction.normalize()
        side=Vector((-direction.y,direction.x,0))*(1 if i%2 else -1)
        p=cen+.825*side
        if min(math.dist(r['pos'][:2],p[:2]) for r in path[c.f(39):c.f(50)])<.71:continue
        box('edge',(p.x,p.y,c.Z1+.722),(.72,.72,.041),cream)
        box('stand',(p.x,p.y,c.Z1+.35),(.07,.07,.7),dark)
        for k in (-1,1):
            for j in (-1,1):
                a=p+side*k*.29+direction*j*.28
                box('leg',(a.x,a.y,c.Z1+1.024),(.024,.024,.474),dark)
        box('seat',(p.x,p.y,c.Z1+.769),(.61,.61,.045),red)
    # Grey railing solids otherwise hide the booth right through the turn.
    glass=bpy.data.materials.get('GREY_smoked')
    if glass:
        nt=glass.node_tree; o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        tr=nt.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.78,.88,.88,1)
        nt.links.new(tr.outputs[0],o.inputs[0])
    # Grey clock is replaced upstream. Grey TV/shops are open backed. Faded banner faces do not emit.
    if 'GREY_banners' in s.objects: s.objects['GREY_banners']['lit']=0.
