"""SHELL geometry helpers + the exact building outlines, all derived from common/ct.py"""
import sys, math, random
sys.path.insert(0, r"{{FOLDER}}/common")
import ct, bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt

T8 = math.tan(math.radians(22.5)); CX = ct.COURT_C[0]
def octo(ap, cx=CX, cy=0.0):
    """octagon, flats facing +-X and +-Y, CCW from the east flat's -Y end"""
    h = ap * T8
    return [(cx+ap,cy-h),(cx+ap,cy+h),(cx+h,cy+ap),(cx-h,cy+ap),(cx-ap,cy+h),(cx-ap,cy-h),(cx-h,cy-ap),(cx+h,cy-ap)]
_a = ct.COURT_AP; _h = _a*T8; SY, UY, VY = ct.STORE_Y, ct.UPPER_Y, ct.VOID_Y
WEST_Y = _h                                   # west wing half width 3.73
NICHE_X = (CX+_a+_h-UY, 8.0)                   # recessed ground wall at y=+-7 between court diagonal and first store
XE = ct.CONC_X[1]
def _mir(p): return p + [(x,-y) for x,y in reversed(p)]
# ground floor outline (CCW when read -Y side first)
_low = [(ct.ANCHOR_X,-WEST_Y),(CX-_a,-WEST_Y),(CX-_h,-_a),(CX+_h,-_a),(NICHE_X[0],-UY),(NICHE_X[1],-UY),(NICHE_X[1],-SY),(XE,-SY)]
GROUND = _mir(_low)
# upper slab outer outline and the void in it
_up = [(CX-_a,-WEST_Y),(CX-_h,-_a),(CX+_h,-_a),(NICHE_X[0],-UY),(XE,-UY)]
UPPER = _mir(_up)
_v = ct.COURT_VOID_AP; _vh = _v*T8
_vo = [(CX-_v,-_vh),(CX-_vh,-_v),(CX+_vh,-_v),(CX+_v+_vh-VY,-VY),(ct.LANDING_X[0],-VY)]
VOID = _mir(_vo)
SKY = octo(ct.SKY_BASE_AP)
CEILING = _mir([(ct.ANCHOR_X,-WEST_Y),(CX-_a,-WEST_Y),(CX-_h,-_a),(CX+_h,-_a),(NICHE_X[0],-UY),(XE,-UY)])
OPEN_H = 2.9                                  # ground storefront opening height; sign fascia 3.0-3.9; soffit 4.2
UP_OPEN = (ct.Z1, ct.Z1+2.7)

class MB:
    """mesh builder: many parts -> one mesh. Faces carry a material index and a random value 'rnd' per part."""
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.r=[]; s.mats=[]; s.sm=[]
    def mi(s, mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def add(s, v, f, mat, rnd=None, smooth=False):
        o=len(s.v); s.v += [tuple(p) for p in v]; m=s.mi(mat); r=random.random() if rnd is None else rnd
        for q in f: s.f.append(tuple(i+o for i in q)); s.m.append(m); s.r.append(r); s.sm.append(smooth)
    def box(s, x, y, z, mat, ch=0.0, M=None, rnd=None):
        X,Y,Z=sorted(x),sorted(y),sorted(z)
        if ch<=0:
            v=[(a,b,c) for a in X for b in Y for c in Z]; f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        else:
            ch=min(ch,0.45*min(X[1]-X[0],Y[1]-Y[0],Z[1]-Z[0])); v=[]; f=[]; idx={}
            for i in (0,1):
                for j in (0,1):
                    for k in (0,1):
                        p=[X[i],Y[j],Z[k]]; sg=[1-2*i,1-2*j,1-2*k]
                        for a in range(3):
                            q=list(p)
                            for b in range(3):
                                if b!=a: q[b]+=sg[b]*ch
                            idx[(i,j,k,a)]=len(v); v.append(tuple(q))
            for a in range(3):
                b,c=(a+1)%3,(a+2)%3
                for e in (0,1):
                    q=[]
                    for (u,w) in ((0,0),(1,0),(1,1),(0,1)):
                        t=[0,0,0]; t[a]=e; t[b]=u; t[c]=w; q.append(idx[(*t,a)])
                    f.append(tuple(q if e else q[::-1]))
                for u in (0,1):
                    for w in (0,1):
                        t0=[0,0,0]; t0[a]=0; t0[b]=u; t0[c]=w; t1=list(t0); t1[a]=1
                        q=[idx[(*t0,b)],idx[(*t1,b)],idx[(*t1,c)],idx[(*t0,c)]]; f.append(tuple(q if (u==w) else q[::-1]))
            for i in (0,1):
                for j in (0,1):
                    for k in (0,1):
                        q=[idx[(i,j,k,a)] for a in range(3)]; f.append(tuple(q if (i+j+k)%2==1 else q[::-1]))
        if M is not None: v=[M@Vector(p) for p in v]
        s.add(v,f,mat,rnd)
    def beam(s, p0, p1, w, h, mat, up=(0,0,1), ch=0.0, rnd=None):
        """box of width w (sideways) and height h (along up), centred on the line p0-p1"""
        p0,p1=Vector(p0),Vector(p1); d=p1-p0; L=d.length
        if L<1e-6: return
        d.normalize(); u=Vector(up)
        if abs(d.dot(u))>0.999: u=Vector((1,0,0))
        sd=u.cross(d).normalized(); u=d.cross(sd); M=Matrix((( d.x,sd.x,u.x,p0.x),(d.y,sd.y,u.y,p0.y),(d.z,sd.z,u.z,p0.z),(0,0,0,1)))
        s.box((0,L),(-w/2,w/2),(-h/2,h/2),mat,ch,M,rnd)
    def tube(s, pts, r, mat, n=10, cap=True, rnd=None):
        pts=[Vector(p) for p in pts]; v=[]; f=[]; N=len(pts); ref=None
        for i,p in enumerate(pts):
            d=((pts[min(i+1,N-1)]-p).normalized()+(p-pts[max(i-1,0)]).normalized()); d.normalize()
            if ref is None: ref=Vector((0,0,1)) if abs(d.z)<0.9 else Vector((1,0,0))
            a=(ref-d*ref.dot(d)).normalized(); b=d.cross(a); ref=a; rr=r[i] if hasattr(r,'__len__') else r
            v+=[p+(a*math.cos(2*math.pi*k/n)+b*math.sin(2*math.pi*k/n))*rr for k in range(n)]
        for i in range(N-1):
            for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
        s.add(v,f,mat,rnd,True)
        if cap: s.add(v[:n],[tuple(range(n))[::-1]],mat,rnd); s.add(v[-n:],[tuple(range(n))],mat,rnd)
    def lathe(s, prof, c, mat, n=32, a0=0.0, a1=2*math.pi, smooth=True, rnd=None, M=None):
        """profile [(r,z)] outside upward, about vertical axis at c=(x,y,z)"""
        full=abs(a1-a0-2*math.pi)<1e-6; k=n if full else n+1; v=[]; f=[]
        for r,z in prof:
            for i in range(k):
                a=a0+(a1-a0)*i/n; v.append((c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]+z))
        for j in range(len(prof)-1):
            for i in range(n): f.append((j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i))
        if M is not None: v=[M@Vector(p) for p in v]
        s.add(v,f,mat,rnd,smooth)
    def poly(s, outline, z, mat, holes=(), up=True, rnd=None):
        """flat polygon with holes at height z"""
        loops=[[Vector((x,y,0)) for x,y in outline]]+[[Vector((x,y,0)) for x,y in h] for h in holes]
        tr=tessellate_polygon(loops); v=[(p.x,p.y,z) for l in loops for p in l]; f=[]
        for a,b,c in tr:
            cr=(v[b][0]-v[a][0])*(v[c][1]-v[a][1])-(v[b][1]-v[a][1])*(v[c][0]-v[a][0])
            if abs(cr)<1e-9: continue
            f.append((a,b,c) if (cr>0)==up else (a,c,b))
        s.add(v,f,mat,rnd)
    def ribbon(s, pts, z0, z1, mat, closed=True, flip=False, rnd=None):
        """vertical wall sheet along a 2D path"""
        n=len(pts); m=n if closed else n-1; v=[]; f=[]
        for i in range(m):
            a,b=pts[i],pts[(i+1)%n]; o=len(v); v+=[(a[0],a[1],z0),(b[0],b[1],z0),(b[0],b[1],z1),(a[0],a[1],z1)]; q=(o,o+1,o+2,o+3); f.append(q[::-1] if flip else q)
        s.add(v,f,mat,rnd)
    def wall(s, p0, p1, z0, z1, th, mat, openings=(), side=1, ch=0.0):
        """wall slab from p0 to p1 with rectangular openings (s0,s1,zb,zt). Face on the line, thickness to 'side' (left of travel = +1)"""
        p0,p1=Vector((*p0,0)),Vector((*p1,0)); d=(p1-p0); L=d.length; d.normalize(); nrm=Vector((-d.y,d.x,0)); M=Matrix(((d.x,nrm.x,0,p0.x),(d.y,nrm.y,0,p0.y),(0,0,1,0),(0,0,0,1)))
        Y=(0,th) if side>0 else (-th,0); cur=0.0
        for (a,b,zb,zt) in sorted(openings):
            if a>cur+1e-4: s.box((cur,a),Y,(z0,z1),mat,ch,M)
            if zb>z0+1e-4: s.box((a,b),Y,(z0,zb),mat,ch,M)
            if zt<z1-1e-4: s.box((a,b),Y,(zt,z1),mat,ch,M)
            cur=b
        if cur<L-1e-4: s.box((cur,L),Y,(z0,z1),mat,ch,M)
    def mesh(s, name):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for m in s.mats: me.materials.append(m if not isinstance(m,str) else (bpy.data.materials.get(m) or bpy.data.materials.new(m)))
        me.polygons.foreach_set("material_index",np.array(s.m,np.int32)); me.polygons.foreach_set("use_smooth",np.array(s.sm,bool))
        a=me.attributes.new("rnd","FLOAT","FACE"); a.data.foreach_set("value",np.array(s.r,np.float32)); me.update(); return me
    def obj(s, name, col):
        ob=bpy.data.objects.new(name,s.mesh(name)); col.objects.link(ob); return ob

def simple_mat(name, rgb, rough=0.6, emit=0.0, metal=0.0):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name)
    try: m.use_nodes=True
    except Exception: pass
    nt=m.node_tree; b=nt.nodes.get("Principled BSDF"); c=(*[srgb(v) for v in rgb],1); b.inputs["Base Color"].default_value=c; b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    if emit:
        l=ct.lit_node(nt); mu=nt.nodes.new("ShaderNodeMath"); mu.operation="MULTIPLY"; mu.inputs[1].default_value=emit; nt.links.new(l.outputs["Fac"],mu.inputs[0]); nt.links.new(mu.outputs[0],b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value=c
    m.diffuse_color=c; return m
def srgb(v): return v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4
def hexc(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
