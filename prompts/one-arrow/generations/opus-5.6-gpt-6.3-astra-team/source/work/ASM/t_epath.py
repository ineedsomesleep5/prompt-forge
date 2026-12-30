import bpy,sys,os,json; from bpy_extras.object_utils import world_to_camera_view as W
s=bpy.context.scene; o=bpy.data.objects["CATCH_ember"]; SH=json.loads(s["shutter"]); a=sys.argv[sys.argv.index("--")+1:]
for f in range(int(a[0]),int(a[1])+1):
    h=SH.get(str(f),.5)/2; P=[]
    for t in (f-h,f,f+h): s.frame_set(int(t//1),subframe=t%1); P.append((W(s,s.camera,o.matrix_world.translation),o.matrix_world.translation.copy()))
    c=[(p[0].x*1920,(1-p[0].y)*1080,p[0].z) for p in P]; s.frame_set(f); q=W(s,s.camera,P[0][1]); r=W(s,s.camera,P[2][1])
    print("EP",f,*[round(v,4) for v in c[1]],"streak",round(c[2][0]-c[0][0],1),round(c[2][1]-c[0][1],1),"own",round((r.x-q.x)*1920,1),round((q.y-r.y)*1080,1),"hide",o.hide_render,"lens",round(s.camera.data.lens,1),"foc",round(s.camera.data.dof.focus_distance,4),"fst",round(s.camera.data.dof.aperture_fstop,2))
