"""open a saved section the way the farm does and check every outside path; compare evaluated men with frame play"""
import bpy,sys,os,time; f=os.path.abspath(sys.argv[sys.argv.index('--')+1]); t=time.time(); bpy.ops.wm.open_mainfile(filepath=f); s=bpy.context.scene; print(f'OPEN {time.time()-t:.1f} s')
R=os.path.abspath('render').lower(); n=0
for l in bpy.data.libraries:
    p=os.path.abspath(bpy.path.abspath(l.filepath)); ok=os.path.exists(p) and p.lower().startswith(R); n+=ok
    if not ok: print('BAD LIB',l.filepath,p)
print('LIBS',len(bpy.data.libraries),'good',n, 'missing data',sum(getattr(i,'is_missing',False) for i in bpy.data.user_map()))
chk=[(i,i.filepath,i.library) for c in (bpy.data.images,bpy.data.volumes,bpy.data.cache_files) for i in c if getattr(i,'filepath','') and not getattr(i,'packed_file',None) and getattr(i,'source','FILE')!='GENERATED']+[(o,m.filepath,o.library) for o in bpy.data.objects for m in o.modifiers if m.type=='MESH_CACHE']
for i,p,l in chk:
    q=os.path.abspath(bpy.path.abspath(p,library=l)); ok=(os.path.exists(q) or getattr(i,'source','')=='SEQUENCE' and os.path.isdir(os.path.dirname(q))) and q.lower().startswith(R)
    print('FILE','ok ' if ok else 'BAD',i.name,p)
t=time.time(); import json; K=sorted(int(k) for k in json.loads(s.get('shutter','{"322":0}'))); F=K[::10]; 
for g in F: s.frame_set(g)
dg=bpy.context.evaluated_depsgraph_get(); print(f'PLAY {(time.time()-t)/len(F):.2f} s a frame;',sum(len(i.object.data.polygons) for i in dg.object_instances if i.object.type=="MESH")/1e6,'M faces incl. instances; shutter',str(s.get('shutter'))[:40])
