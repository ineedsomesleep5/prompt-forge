"""Rank proposed section-local changes. Names refer to v2. Packed RGBA and mesh bytes are not render RSS."""
from pathlib import Path
import json,collections,math
HERE=Path(__file__).resolve().parent
TEST=HERE/'tests'
def read(fn):return json.loads(fn.read_text(encoding='utf-8-sig'))
def write(fn,data):fn.write_text(json.dumps(data,indent=1,ensure_ascii=True))
def sizes(group):
    def dim(name,j=0):return max((o[name][j] for o in group),default=0)
    return dict(direct_px=dim('direct'),without_handles_px=dim('direct',1),wet_floor_px=dim('wet'),glass_px=max(dim('north'),dim('south')))
def analyse(k):
    r=read(TEST/('pix_'+k+'.json'));s=read(TEST/('fit1_'+k+'.json'))
    removed=set(read(HERE.parents[1]/'master/fit1'/('sec_'+k+'.json'))['removed'])
    img=r['images'];obj=r['objects'];mesh=r['meshes']
    byimage=collections.defaultdict(list);byobj=collections.defaultdict(list)
    for o in obj:
        byobj[o['name']].append(o)
        for name in set(i for m in o['mats'] for i in r['tex'].get(m,[])):byimage[name].append(o)
    actions={};details={}
    occ=read(TEST/('occ_'+k+'.json'))['objects']
    # Keep the sparse visibility measurements separate from the conservative full projected bound.
    def evidence(names):
        probes=[occ[n] for n in names if n in occ]
        if not probes:return {}
        result={}
        for key in ['direct','floor','window+','window-']:
            obs=[r for q in probes for r in q.get(key,[])]
            if obs:result[key]=dict(first=min(r[0] for r in obs),last=max(r[0] for r in obs),sampled_span_px=max(r[2] for r in obs))
        return dict(probes=result)
    for name,info in img.items():
        group=byimage[name];w,h=info['w'],info['h']
        limit=max(w,h);why='preserve sharp surfaces, hero text and shared reflections'
        stem=name.removeprefix('LOD_')
        if stem in ['food.exr','dust_food.png']:
            limit=0;why='omit SHELL_floor_food only, upstairs top concealed by landing from below. Keep opaque underside and shell.'
        elif stem.startswith('wheelchair_01') or k=='D' and stem.startswith(('plastic_broom','WetFloorSign_01')):
            limit=0;why='omit with off-camera prop'
        elif stem.startswith(('plastic_broom','WetFloorSign_01')):limit=512;why='retain prop, cap maps above visible projection'
        elif stem.startswith('round_spectacles'):limit=128;why='64 px maximum with handles, retain visible silhouette'
        elif stem.startswith('trashbag'):limit=256 if k=='D' else 128;why='background behind escalators'
        elif stem.startswith('ladder_sectioned'):limit=512 if k=='D' else 384;why='upright near closed store'
        elif stem.startswith('banner'):limit=512;why='upper banners, preserve geometry and lettering'
        elif stem in ('directory_lit.png','directory.png','booth.png','mural.png','acoustic.png'):limit=512;why='retain light output, use fit1 limits'
        elif stem=='covers.png' and k=='D':limit=0;why='only if both SHOPS_RECORD_spinner and dressing are culled'
        elif stem in ('posters.png','vhs.png','covers.png'):why='restore full master density in fit1 for legible print'
        limit=min(limit,max(w,h))
        reduction=info['decoded']*(1-(limit/max(w,h))**2)
        line=dict(action=('unlink with owner' if not limit else 'cap longest side at '+str(limit) if reduction>0 else 'keep'),reason=why,save_MiB=round(reduction,3),**sizes(group),decoded_MiB=round(info['decoded'],3),shape=[w,h,info['ch'],info['bits']],owners=sorted(set(o['name'] for o in group)))
        line.update(evidence(line['owners']))
        details[name]=line
        if reduction>0:actions[name]=line
    for name,group in byobj.items():
        uid=group[0]['uid'];n,verts,edges,loops,faces,base,dataname=mesh[uid]
        dims=sizes(group);action='keep';why='visible or shared, avoid any change in nearby detail';factor=0
        off=max(dims.values())==0
        if name in ('DECAY_trashbag','DECAY_trashbag2'):
            action='render_levels=1';why='render-only SUBSURF is level 2 on a distant prop';factor=.75
        elif name=='SHELL_floor_food':
            action='omit surface';why='upstairs, occluded by landing, keep underside and building';factor=1.
        elif name=='SHELL_fountain':
            if k=='D':action='omit';why='behind camera';factor=1.
            else:why='handle-only f265, use a cheaper silhouette if needed. Do not cut a visible handle.'
        elif off and (name in ('DECAY_wheelchair_01','DECAY_plastic_broom','DECAY_WetFloorSign_01','SHELL_BANNER_3','SHELL_BANNER_2') or (k=='D' and name.startswith(('SHOPS_RECORD_','SHOPS_UP_TOYS_store','SHOPS_PRETZEL_front')) and not name.endswith('_light'))):
            action='omit non-emitting geometry';why='no direct or mirror projection including handles. Retain any light driver, shadow or skylight blocker.';factor=1.
        elif name=='MACHINES_ESC_Eastlight crushed' and k=='C':
            action='use a 10 percent silhouette mesh';why='white fleck at 14 direct pixels, keep silhouette';factor=.9
        elif name.startswith('SHOPS_FASHION_mann_') and k=='C':
            action='retain B, use silhouettes for hidden rack positions';why='mannequin enters at edge by f422, retain first model, wall and reflection. Do not remove from D.'
        elif name in ('DECAY_palms_ESC','SHELL_planters','MACHINES_ESC_Eastlight crushed'):
            why='visible near section join. Preserve for D and E.'
        elif name=='SHELL_ledge':
            action='use a simple fascia only if matched across joins';why='long visible upper edge, repeated small hardware may be simplified, preserve silhouette'
        elif all(o['hidden'] for o in group):action='inspect dependency only';why='unlinked data or hidden object. No saving counted for shared data.'
        row=dict(action=action,reason=why,save_MiB=round(factor*base,3),**dims,triangles=n,base_MiB=base,instances=len(group),hidden=all(o['hidden'] for o in group),fit1_cut=name in removed,collection=group[0]['group'])
        row.update(evidence([name]))
        if n>5000 or name in actions or factor>0 or action!='keep':details[name]=row
        if factor>0 or (n>25000 and action!='keep'):actions[name]=row
    def metrics(v):
        return dict(loaded_objects=v['nAll'],scene_objects=v['nScene'],instances=sum(o['instance'] for o in v['objects']),hidden_or_detached=sum(o['hidden'] for o in v['objects']),unique_render_triangles=sum(v['geo'].values()),mesh_base_MiB=round(sum(a[5] for a in v['meshes'].values()),3),images=len(v['images']),decoded_MiB=round(sum(im['decoded'] for im in v['images'].values()),3),packed_MiB=round(sum(im['packed'] for im in v['images'].values()),3),render_stack_overrides=v['modMismatch'],group_triangles=v['geo'])
    sorting=lambda x:dict(sorted(x.items(),key=lambda a:-a[1]['save_MiB']))
    write(HERE/('trim_'+k+'.json'),sorting(actions))
    stats={'v2':metrics(r),'fit1':metrics(s),'v2b':metrics(read(TEST/('v2b_'+k+'.json')))}
    write(TEST/('audit_'+k+'.json'),dict(summary=stats,frames=[265,432] if k=='C' else [409,588],notes='Direct, wet and glass values are upper bounds, largest side in pixels, before occlusion. Optional probes are sparse, occlusion-tested samples at the listed frames using static positions and ideal mirrors. Empty probes do not prove invisibility. Each image uses the maximum of owner bounds. Savings are decoded image buffer bytes or base mesh storage only, never RSS.',items=sorting(details)))
    print(k,[(p,d['loaded_objects'],d['scene_objects'],d['instances'],d['unique_render_triangles'],d['mesh_base_MiB'],d['decoded_MiB']) for p,d in stats.items()])
    print([(a,x['save_MiB']) for a,x in sorting(actions).items()][:24])
for k in 'CD':analyse(k)
