"""dress.py -- arm : pose + armour points for the cloth sim (dressing space: origin, facing +X)      dress.py -- cloth : sim -> publish/CLOTH_A_CATCH.blend (world place of A)"""
import sys; sys.path.insert(0,'core'); sys.path.insert(0,'work/CATCH/cloth'); from common import *; import numpy as np, samurai as S, catch as C
P0=S.place_matrix(dict(place=(0,0,0))); PW=S.place_matrix(C.CATCH); T=P0@PW.inverted()
if args()[0]=='arm':
    c=append_collection('publish/SAM_A_CATCH.blend','SAM_A_CATCH')
    D=C.ready(); rig=S.rig_of(c); rig.matrix_world=PW; S.apply(rig,D); S.hang(c,rig,D,C.CATCH)
    d=dict(np.load(P('work/CATCH/cloth/data/body.npz'))); bn=[str(b) for b in d['bones']]; J={b:[list(r) for r in P0@D[b]@Matrix(d['M'][i].tolist())] for i,b in enumerate(bn) if b in D}; J['saya']=[list(r) for r in P0@D['saya']]
    json.dump(dict(bones=J,vel=[.4,0,0],wind=[.35,-1.3,0],mode='STANCE',tail=True),open(P('work/CATCH/cloth/data/pose_A_READY.json'),'w'))
    vl=bpy.context.view_layer; vl.update(); dg=bpy.context.evaluated_depsgraph_get(); V,N=[],[]
    for o in c.all_objects:
        if o.type!='MESH' or not any(x in o.name for x in ('kusazuri','haidate','suneate','_sash','_do')) or 'lacing' in o.name or 'CLOTH' in o.name: continue
        a,_=S._wm(o,dg); k=max(1,len(a)//16000); a=a[::k]; M=np.array(T); V.append(a@M[:3,:3].T+M[:3,3]); N+=[o.name]*len(a)
    V=np.concatenate(V); np.savez(P('work/CATCH/cloth/data/armp_A_READY.npz'),v=V.astype(np.float32),n=np.array(N)); print('ARM',V.shape,V.min(0),V.max(0))
else:
    import build as CB; reset(); r=CB.build('A_READY','A'); c=r[0]; M=T.inverted()
    for o in r[1]:
        if o.data.shape_keys:
            o.data.transform(M,shape_keys=True)
        else: o.data.transform(M)
        o['world']=1
    for o in list(c.objects):
        if any(x in o.name for x in ('robe','collar')): bpy.data.objects.remove(o)
        else: o.shape_key_clear() if o.data.shape_keys else None; o.name=o.name.replace('A_READY','A_CATCH')
    q=append_collection('work/CATCH/cloth/robe_catch.blend','CLOTH_A_CATCH')      # robe and collar were simulated on the catching pose
    for o in list(q.objects):
        if any(x in o.name for x in ('robe','collar')): c.objects.link(o)
        else: bpy.data.objects.remove(o)
    bpy.data.collections.remove(q); c.name='CLOTH_A_CATCH'; c['keys_ms']=[float(x) for x in c.get('keys_ms',[0])]; bpy.data.orphans_purge(do_recursive=True); [print(o.name,len(o.data.polygons)) for o in c.objects]; publish('CLOTH_A_CATCH')
