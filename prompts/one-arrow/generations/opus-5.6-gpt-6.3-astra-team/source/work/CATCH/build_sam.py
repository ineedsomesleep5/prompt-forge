"""publish/SAM_A_CATCH.blend: A in the catching pose with the catching hand. tools/q.py cpu -- --python work/CATCH/build_sam.py -- [nocloth]"""
import sys; sys.path.insert(0,'core'); from common import *; import samurai as S, catch as C
_take=S.take
def take(f,cn,part,c,bone=None):
    """HANDS: the right hand is ours; MASK: the macro version"""
    if part=='MASK': f=P('publish','MASK_HERO.blend')
    _take(f,cn,part,c,bone)
    if part=='MASK':
        for o in list(c.objects):
            if o.get('part')=='MASK' and ('_skin' in o.name or '_eye' in o.name): bpy.data.objects.remove(o)
        _take(P('publish','CATCH_EYE.blend'),'CATCH_EYE','EYE',c,None)
    if part=='HANDS':
        for o in list(c.objects):
            if o.get('part')=='HANDS' and o.get('hand') in ('R','L'): bpy.data.objects.remove(o)
        _take(P('publish','CATCH_HAND.blend'),'CATCH_HAND','HANDS',c,None)
S.take=take; S.grip=C.grip
sys.path.insert(0,'work/CATCH'); _pub=S.publish
def pub(name): import ice; ice.winter(bpy.data.collections[name]); return _pub(name)
S.publish=pub
import skirt; _set=skirt.settle; _cr=S.cloth_rig
def settle(c,**k):      # skirt plates and cloth lie on the legs of the waiting pose (that is where one sees them)
    rig=next(o for o in c.objects if o.type=='ARMATURE'); D=C.ready(); S.apply(rig,D); S.hang(c,rig,D,C.CATCH); _set(c,**k)
    with C.mygrip(): D1=S.solve(C.CATCH)
    S.apply(rig,D1); S.hang(c,rig,D1,C.CATCH)
def cloth_rig(c,key,rig,D,PW=None):
    cl=[o for o in c.objects if o.get('part')=='CLOTH']; up={o for o in cl if any(x in o.name for x in ('robe','collar'))}
    from mathutils import Matrix; arm=('clav','upperarm','forearm','hand','hold','thumb','index','middle','ring','pinky','finger')
    legs={b:(Matrix.Translation((0,0,20))@m if b.startswith(arm) else m) for b,m in C.ready().items()}      # the loose hand hangs beside the thigh: trousers must not find it
    for grp,base,nm in ((up,D,'catch'),(set(cl)-up,legs,'ready')):
        for o in cl: o['part']='CLOTH' if o in grp else 'CLOTHx'
        n0=set(c.objects); _cr(c,key,rig,base,PW)
        for o in set(c.objects)-n0: o['base']=nm; print('RIGC',nm,o.name,[x.name for x in grp])
    for o in cl: o['part']='CLOTH'
skirt.settle=settle; S.cloth_rig=cloth_rig
S.build('A_CATCH')
