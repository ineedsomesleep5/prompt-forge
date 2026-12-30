"""how tall is one text line of SHELL's mall directory on screen, per frame"""
import sys; sys.path[:0]=[r"{{FOLDER}}/common"]
import bpy, ct
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W
s=ct.reset(); ct.append(ct.ROOT+"/seats/SHELL/out/shell.blend","SHELL"); cam=ct.film_camera(s); s.render.resolution_x,s.render.resolution_y=1920,1080; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
Q=[]
for o in bpy.data.objects:
    if o.type!="MESH" or not o.data.uv_layers: continue
    I=[i for i,m in enumerate(o.data.materials) if m and m.node_tree and any(n.type=="TEX_IMAGE" and n.image and n.image.name.startswith("directory") for n in m.node_tree.nodes)]
    if not I: continue
    for p in o.data.polygons:
        if p.material_index in I and p.area>.2:
            uv=o.data.uv_layers.active.data; Q.append((o.name,[(uv[l].uv[:],o.matrix_world@o.data.vertices[o.data.loops[l].vertex_index].co) for l in p.loop_indices],(o.matrix_world.to_3x3()@p.normal).normalized()))
print("PANELS",len(Q),[(n,[round(x,2) for x in c[0][1]],[round(x,1) for x in nr]) for n,c,nr in Q])
def at(c,u,v):
    # affine from three corners
    (u0,p0),(u1,p1),(u2,p2)=c[0],c[1],c[2]; a,b,e,f=u1[0]-u0[0],u2[0]-u0[0],u1[1]-u0[1],u2[1]-u0[1]; D=a*f-b*e; x,y=u-u0[0],v-u0[1]; return p0+(p1-p0)*((x*f-b*y)/D)+(p2-p0)*((a*y-x*e)/D)
for f in range(*map(int,sys.argv[-1].split(","))):
    s.frame_set(f); o=cam.matrix_world.translation.copy(); r=[]
    for n,c,nr in Q:
        A,B,C=at(c,.11,1-783/1100),at(c,.33,1-783/1100),at(c,.11,1-800/1100)
        if (o-A).dot(nr)<=0: continue
        a,b,e=(W(s,cam,x) for x in (A,B,C))
        if min(a.z,b.z)<=0 or not (0<a.x<1 and 0<a.y<1): continue
        d=A-o; h,loc,_,_,ob,_=s.ray_cast(dg,o,d.normalized()); r.append("%s line 2: %.0f px long, letters %.1f px high%s"%(n,((a.x-b.x)**2*1920**2+(a.y-b.y)**2*1080**2)**.5,((a.x-e.x)**2*1920**2+(a.y-e.y)**2*1080**2)**.5*.7,"" if not h or (loc-o).length>d.length-.05 else " HIDDEN by "+ob.name))
    if r: print("D",f,r)
