"""Versioned post-load scene fixes authorized after a section was sealed.
Never modifies the sealed blend, driver or original pre. Generates an audited composite pre script.
"""
from imaging import *
import argparse
home=ROOT/'frames'/'patches'
H_SHA='148d17a0132e0a1786351ec8b77728a6993a66d18b97be86162f51960e001ee2'
H_DIAGNOSTIC='PRE LIGHT h_zero 57 lamps, last zero f1358 clamp 4 to 40 N [(1344, 73), (1345, 36), (1350, 28), (1358, 8)]'
def h_clamp(f):
    return 4.*10**max(0.,min(1.,(f-1106.)/94.))
def add(path,key,zones,authority,entry=None):
    source=local(path);sha=digest(source)
    target=home/(key+'_'+sha[:16]+'.py')
    if not target.exists():write(target,source.read_bytes())
    assert digest(target)==sha
    row={'key':key,'path':str(target.relative_to(ROOT)),'source':str(source.relative_to(ROOT)),'sha256':sha,
         'authority':authority,'sealed':utc(),'entry':entry}
    if key=='headless':
        lib=ROOT/'seats'/'SHOPS'/'out'/'headless.blend'
        hx=digest(lib)
        if not hx.startswith('66141dd71bdd') or not sha.startswith('a71eadeb23ac'):raise ValueError('headless package differs from SHOPS release')
        asset=home/('headless_'+hx[:16]+'.blend')
        if not asset.exists():write(asset,lib.read_bytes())
        assert digest(asset)==hx
        row['library']={'key':'HEADLESS_BLEND','name':asset.name,'sha256':hx}
    for z in zones:
        doc=home/(z+'.json')
        rows=json.loads(doc.read_text('utf8')) if doc.exists() else []
        prior=next((r for r in rows if r['key']==key),None)
        if prior and prior['sha256']!=sha:raise ValueError('Use a separate correction for changed patch')
        if not prior:jsonfile(doc,rows+[row])
    print('PATCH',key,zones,sha)
def resolve(zone,pre):
    doc=home/(zone+'.json')
    entries=json.loads(doc.read_text('utf8')) if doc.is_file() else []
    # The H key changes active lamps and indirect clamp on the beauty pass only.
    # Native air removes all of those lamps and keeps its independent settings.
    if zone=='H' and pre.parent.name.endswith('_air'):
        entries=[row for row in entries if row['key']!='h_zero']
    if not entries:return pre,[]
    script=[]
    for row in entries:
        path=local(row['path']);sha=digest(path)
        if sha!=row['sha256']:raise ValueError('Patch checksum mismatch')
        src=path.read_text('utf-8-sig')
        ident=row['key']+'.py'
        env="{'__name__':'pre','__file__':"+repr(ident)+",'bpy':bpy,'ARGS':ARGS}"
        if 'library' in row:
            lib=row['library']
            original=home/lib['name'];dst=pre.parent/'overrides'/lib['name'];dst.parent.mkdir(exist_ok=True)
            if not dst.exists():os.link(original,dst)
            if digest(dst)!=lib['sha256']:raise ValueError('changed patch library')
            env=env[:-1]+','+repr(lib['key'])+':__import__("os").path.join(__import__("os").path.dirname(ARGS["pre"]),'+repr(lib["name"])+')}'
            script+=["print('PRE LIB',"+repr(lib['sha256'])+",flush=True)"]
        script += ["_fix="+env,
                  'exec(compile('+repr(src)+','+repr(ident)+',\'exec\'),_fix)']
        if row['entry']:script+=["exec("+repr(row['entry'])+",_fix)"]
        script += ["print('PRE PATCH',"+repr(row['key'])+','+repr(sha)+",flush=True)"]
    original=pre.read_text('utf-8-sig')
    composite='\n'.join(script)+'\n'+original
    if zone=='H' and any(row['key']=='h_zero' for row in entries):
        # Apply after the fixed clamp in quality.py, before the first production frame_set.
        assert [row['key'] for row in entries]==['h_zero'] and entries[0]['sha256']==H_SHA
        composite=original+'\n'+'\n'.join(script)+"""
def _record_h_key(scene,*_):
    print("H CLAMP", scene.frame_current, scene.cycles.sample_clamp_indirect, flush=True)
bpy.app.handlers.render_pre.append(_record_h_key)
"""
    sha=hashlib.sha256(composite.encode('utf8')).hexdigest()
    path=pre.parent/'overrides'/(sha+'.py')
    if not path.exists():write(path,composite.encode('utf8'))
    if digest(path)!=sha:raise ValueError('Composite pre mismatch')
    compile(composite,str(path),'exec')
    return path,entries
def retained(r,fixes):
    return (r['tag']=='D_v2f' and 574<=r['frame']<=576 and
            [x['key'] for x in fixes]==['headless','arcade'] and r.get('visibility_retained',{}).get('visible') is True and
            r['patch_ids']==[fixes[0]['sha256']] and r.get('pre_sha256')=='ebb42e56925728afa8ad17a9ad8b3567d4004020b2657f16b760d8159c4b63be')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file');p.add_argument('key');p.add_argument('zones');p.add_argument('authority');p.add_argument('--entry')
    a=p.parse_args()
    assert re.fullmatch('[a-z0-9_]+',a.key) and re.fullmatch('[A-H]+',a.zones)
    assert a.entry is None or re.fullmatch(r'[a-zA-Z0-9_]+\((bpy(\.context\.scene)?)?\)',a.entry)
    add(a.file,a.key,a.zones,a.authority,a.entry)
