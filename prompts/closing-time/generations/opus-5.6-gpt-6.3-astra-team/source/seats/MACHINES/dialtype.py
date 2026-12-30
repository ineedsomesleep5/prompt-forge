"""Drawn numerals with sloping terminals in 60 by 100 units. No external typefaces."""
import shopfloor as sf
from shopfloor import *

def curve(path):
    out=[path[0]]
    for a in path[1:]:
        if len(a)==2:out.append(a)
        else:
            p=out[-1];q=a[:2];r=a[2:4];s=a[4:6]
            for step in range(1,13):
                t=step/12;u=1-t
                out.append(tuple(u*u*u*p[k]+3*u*u*t*q[k]+3*u*t*t*r[k]+t*t*t*s[k] for k in range(2)))
    if out[-1]==out[0]:out.pop()
    return out

def ellipse(x,y,w,h):
    return [(x+w*cos(i*tau/40),y+h*sin(i*tau/40)) for i in range(40)]

digit={}
digit[0]=[curve([(30,-1),(10,-1,1,13,1,31),(1,69),(1,87,10,101,30,101),(50,101,59,87,59,69),(59,31),(59,13,50,-1,30,-1)]),
          curve([(30,12),(40,12,43,19,43,32),(43,68),(43,81,40,88,30,88),(20,88,17,81,17,68),(17,32),(17,19,20,12,30,12)])]
digit[1]=[[(9,77),(33,100),(44,100),(44,6),(28,-1),(28,78),(15,66)]]
digit[2]=[curve([(1,0),(1,12),(32,50),(39,59,43,65,43,73),(43,84,38,88,30,88),(21,88,15,83,11,74),(0,81),(5,94,16,101,31,101),(49,101,59,91,59,74),(59,63,55,56,43,41),(20,14),(61,14),(56,0)])]
digit[3]=[curve([(1,11),(11,21),(17,14,22,12,30,12),(39,12,44,19,44,30),(44,43,36,50,21,47),(17,56),(40,86),(2,86),(8,100),(58,100),(58,88),(36,60),(51,59,60,48,60,30),(60,11,49,-1,30,-1),(16,-1,9,2,1,11)])]
digit[4]=[[(0,22),(0,35),(36,100),(51,100),(51,35),(62,35),(62,22),(51,22),(51,5),(36,-1),(36,22)],[(15,35),(36,35),(36,74)]]
digit[5]=[curve([(1,10),(10,21),(16,15,22,12,30,12),(40,12,45,20,45,32),(45,51,32,56,17,49),(8,44),(4,49),(8,100),(59,100),(53,86),(21,86),(19,64),(46,72,60,55,60,32),(60,11,49,-1,30,-1),(17,-1,9,2,1,10)])]
digit[6]=[curve([(51,99),(27,75,21,64,19,55),(24,60,31,62,38,62),(52,62,60,51,60,32),(60,10,49,-1,30,-1),(10,-1,1,13,1,35),(1,60,13,79,36,101)]),ellipse(30.5,30.75,14,18.5)]
digit[7]=[[(1,86),(6,100),(61,100),(61,89),(26,0),(9,0),(44,86)]]
digit[8]=[curve([(30,-1),(10,-1,0,10,0,29),(0,41,5,49,15,54),(-6,65,0,101,30,101),(60,101,66,65,45,54),(55,49,60,41,60,29),(60,10,50,-1,30,-1)]),ellipse(30,29,14.5,17.5),ellipse(30,74,12.25,14.5)]
digit[9]=[[(60-x,100-y) for x,y in loop] for loop in digit[6]]
def typeplate(name,strnum,at,height,mat,p,depth=.00056,width=1.0,gap=9,bevel=.00011):
    c=bpy.data.curves.new(sf.pre+name,'CURVE')
    c.dimensions='2D';c.fill_mode='BOTH';c.extrude=depth/2;c.bevel_depth=bevel;c.bevel_resolution=1
    c.materials.append(mat)
    for j,key in enumerate(str(strnum)):
        for i,poly in enumerate(digit[int(key)]):
            area=sum(a*poly[(k+1)%len(poly)][1]-b*poly[(k+1)%len(poly)][0] for k,(a,b) in enumerate(poly))
            if (area<0)!=(i>0):poly=poly[::-1]
            s=c.splines.new('POLY')
            s.points.add(len(poly)-1);s.use_cyclic_u=True
            for v,(x,y) in zip(s.points,poly):
                v.co=((x-30+(j+.5-len(str(strnum))/2)*(60+gap))*height*.01*width,(y-50)*height*.01,0,1)
    return obj(name,c,p,at)
def mark_sun(p,ink,oxide):
    # the half sun and seven rays, printed with two separate screens
    y=.094
    prism('Rising sun',[(.0203*cos(i*pi/40),y+.0203*sin(i*pi/40)) for i in range(41)],.00031,.00027,oxide,p)
    for i in range(7):
        a=(i+1)*pi/8
        prism('Ray',[(r*cos(a+d),y+r*sin(a+d)) for r,d in ((.024,-.078),(.037,-.043),(.037,.043),(.024,.078))],.0003,.00024,oxide,p)
    for side in (-1,1):
        box('Horizon',(side*.0403,y+.0009,.00026),(.031,.0021,.0002),ink,p)
    alphabet={
        'E':[[(.86,1),(0,1),(0,0),(.86,0)],[(0,.505),(.72,.505)]],
        'A':[[(0,0),(.47,1),(.57,1),(1,0)],[(.20,.34),(.82,.34)]],
        'S':[[(.84,.87),(.58,1),(.22,.99),(.044,.87),(.04,.675),(.20,.55),(.7,.47),(.86,.34),(.86,.14),(.675,.01),(.255,0),(.02,.115)]],
        'T':[[(0,1),(.96,1)],[(.48,1),(.48,0)]],
        'L':[[(0,1),(0,0),(.79,0)]],
        'I':[[(.42,1),(.42,0)]],
        'G':[[(.89,.81),(.72,.97),(.39,1),(.18,.9),(.04,.7),(.04,.31),(.2,.11),(.4,0),(.72,.022),(.93,.155),(.93,.478),(.57,.478)]],
        'H':[[(0,1),(0,0)],[(.88,1),(.88,0)],[(0,.54),(.88,.54)]]}
    for j,letter in enumerate('EASTLIGHT'):
        for stroke in alphabet[letter]:
            line('Eastlight logotype',[((j-4)*.0163+(x-.46)*.0106,.076+.0114*k,.00023) for x,k in stroke],.000971,ink,p,res=1)
