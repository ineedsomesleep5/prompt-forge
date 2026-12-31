import bpy, numpy as np, os
with bpy.data.libraries.load(os.path.join(os.path.dirname(__file__),'stage/parts.blend')) as (a,b): b.meshes=[n for n in a.meshes if n[3:] in ('ringD','ringC','armA_1','armC_1','twig','plume','bowl2','stem_05','boss','bracket_0','canopy')]
for m in b.meshes:
    if 'ao' not in m.attributes: print(m.name,'none'); continue
    at=m.attributes['ao']; v=np.empty(len(at.data),np.float32); at.data.foreach_get('value',v); n=len(m.polygons); ar=np.empty(n); m.polygons.foreach_get('area',ar); mi=np.empty(n,int); m.polygons.foreach_get('material_index',mi); slot=[s.name.split('.')[0] for s in m.materials].index('brass')
    if at.domain=='POINT': fa=np.array([v[list(p.vertices)].mean() for p in m.polygons])
    elif at.domain=='CORNER': fa=np.array([v[p.loop_start:p.loop_start+p.loop_total].mean() for p in m.polygons])
    k=mi==slot; c=np.clip((fa-.49)/(.896-.49),0,1); w=ar*k; print('AO %-11s %s mean by area %.2f | A2 clean factor by area %.2f | area with clean<.5: %.0f%%'%(m.name,at.domain,(fa*w).sum()/w.sum(),(c*w).sum()/w.sum(),100*(w*(c<.5)).sum()/w.sum()))
