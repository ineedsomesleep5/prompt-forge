"""Batch small manufactured parts as a single draw, label plates and bent sections."""
from shopfloor import *
import shopfloor as sf
class Kit:
    def __init__(self):
        self.v=[];self.f=[];self.mi=[];self.m=[]
    def face(self,face,m):
        if m not in self.m:self.m.append(m)
        self.f.append(face);self.mi.append(self.m.index(m))
    def add(self,pts,m):
        i=len(self.v);self.v.extend(pts)
        self.face(tuple(range(i,i+len(pts))),m)
    def brick(self,loc,dims,m,rot=None):
        x,y,z=[d*.5 for d in dims];i=len(self.v)
        ax=Euler(rot).to_matrix() if rot else Matrix.Identity(3)
        self.v.extend(Vector(loc)+ax@Vector((a,b,c)) for a in (-x,x) for b in (-y,y) for c in (-z,z))
        for face in cube_faces:self.face(tuple(i+j for j in face),m)
    def rows(self,rows,m,loop=False,caps=False):
        n=len(rows[0]);i=len(self.v)
        for row in rows:self.v.extend(row)
        for l in range(len(rows)-1):
            a=i+n*l
            for j in range(n-int(not loop)):
                b=(j+1)%n
                self.face((a+j,a+n+j,a+n+b,a+b),m[l] if isinstance(m,list) else m)
        if caps:
            self.face(tuple(range(i,i+n)),m[0] if isinstance(m,list) else m)
            self.face(tuple(reversed(range(len(self.v)-n,len(self.v)))),m[-1] if isinstance(m,list) else m)
    def data(self,name,b=0,smooth=False,segments=2):
        return geometry(name,self.v,self.f,self.m,b,smooth,segments,self.mi)
    def emit(self,name,p=None,b=0,smooth=False,loc=(0,0,0),rot=(0,0,0),segments=2):
        return obj(name,self.data(name,b,smooth,segments),p,loc,rot)
def textplate(name,string,pt,h,mat,p=None,rot=None,wide=1,depth=.0002,tracking=1.11):
    c=bpy.data.curves.new(sf.pre+name,'FONT');c.body=string;c.align_x='CENTER';c.align_y='CENTER'
    c.size=h;c.space_character=tracking;c.extrude=depth*.5;c.resolution_u=3;c.materials.append(mat)
    o=obj(name,c,p,pt,rot)
    o.scale.x=wide
    return o
def axis_cyl(name,a,b,r,mat,p=None,n=16,bevel=0):
    a,b=Vector(a),Vector(b)
    return cylinder(name,(a+b)*.5,r,(b-a).length,mat,p,n,bevel,(b-a).to_track_quat('Z','Y').to_euler())
def marker(name,at,d,mat,ink,p=None,rot=(0,0,0),phase=0):
    q=cylinder(name,at,d,d*.33,mat,p,16,min(.00047,d*.083),rot)
    box('Drive',(0,0,d*.17),(d*1.32,d*.24,d*.026),ink,q,0,(0,0,phase))
    return q
def strip(name,pts,width,depth,mat,p=None):
    # rectangular swept section following x/z tangents
    k=Kit();rows=[]
    for i,(x,y,z) in enumerate(pts):
        a=Vector(pts[max(0,i-1)]);b=Vector(pts[min(i+1,len(pts)-1)])
        normal=(b-a).normalized().cross(Vector((0,1,0)))
        rows.append([Vector((x,y+j*width,z))+h*depth*normal for j,h in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
    k.rows(rows,mat,True,True)
    return k.emit(name,p)
