"""B7 THE EYE + the body of A for B8. Owner: CATCH. Motion: core/catch.py. A: publish/SAM_A_CATCH.blend (work/CATCH/build_sam.py)."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core'))
from common import *
import samurai as SM, catch as C, path as PT_
RANGE = (433, 864)
HERO = 655      # full A from here on, before that the far version
def frames(S, a=HERO):
    return [f for f in S.span() if f >= a - 2] or [a]
def rig_keys(S, c, rig, fr):
    pr = bpy.context.preferences.edit; old = pr.keyframe_new_interpolation_type; pr.keyframe_new_interpolation_type = 'LINEAR'
    rig.rotation_mode = 'XYZ'
    D0 = SM._D0['A_CATCH'] = C.ready()      # cloth and skirt plates were laid on this pose
    for f in fr:
        p, D = C.solve(f); SM.apply(rig, D, f); C.apply_cloth(c, D, f); SM.follow_thigh(c, D, D0, f)
        if f % 4 == 0 or f in (fr[0], fr[-1]) or 766 <= f <= 790 and f % 2 == 0: SM.hang(c, rig, D, p, f, sway=lambda o, k, f=f: SWAY(k, f))
    pr.keyframe_new_interpolation_type = old
def SWAY(k, f):
    """plates and cords breathe in the wind while he waits (slow, cheated against the slow clock); a hard swing when the arm stops the arrow"""
    h = sum(map(ord, k)) % 97 / 97 * 6.28; w = 1 - C.ss(745, 760, f); q = max(0., f - 767.); hit = math.exp(-q / 9.) * math.sin(q * .62) if f >= 767 else 0.
    return .052 * w * math.sin(f * .085 + h) + .020 * w * math.sin(f * .21 + 2 * h) + .15 * hit * (.6 + .4 * math.sin(h)) + (.022 * math.sin((PT_.tw(f) - PT_.tw(816)) * 9 + h) if f > 816 else 0.)
def bake_key(S, me, name, fn):
    k = me.shape_keys.key_blocks[name]
    for f in S.span(): k.value = fn(f); k.keyframe_insert('value', frame=f)
    for fc in S_fc(me.shape_keys):
        if f'"{name}"' in fc.data_path:
            for q in fc.keyframe_points: q.interpolation = 'LINEAR'
def hand_keys(S, objs, KF, fr):
    """one glove shape per film frame (KF), linear between; after the last one the base (closed, squeezed) shape"""
    import numpy as np
    for o in objs:
        kb = o.data.shape_keys.key_blocks; n = len(KF)
        for j in range(n):
            k = kb[f'k{j + 1}']; T = list(KF) + [773.]
            def w(f, j=j):
                i = int(np.searchsorted(T, f, 'right')) - 1
                if i < 0: return 1. if j == 0 else 0.
                if i >= n: return 0.
                u = (f - T[i]) / (T[i + 1] - T[i]); return 1 - u if j == i else u if j == i + 1 else 0.
            bake_key(S, o.data, k.name, w)
def eyes(S, objs, rig, fr):
    """the balls turn in the world frame, whatever the head does"""
    for o in objs:
        p = Vector(o['pivot'])
        if not o.get('centred'): o.data = o.data.copy(); o.data.transform(Matrix.Translation(-p), shape_keys=True); o['centred'] = 1
        o.parent = None; o.rotation_mode = 'QUATERNION'
        for f in fr:
            q, D = SOLVED(f); W = SM.place_matrix(q) @ D['head']; y, pt = C.gaze(f); R = Matrix.Rotation(-math.pi / 2, 3, 'Z') @ Matrix.Rotation(y, 3, 'Z') @ Matrix.Rotation(-pt, 3, 'X')
            o.location = W @ p; o.rotation_quaternion = R.to_quaternion(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
        for fc in S_fc(o): [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
def lidkeys(S, c):
    for o in list(c.all_objects):
        sk = o.type in ('MESH', 'CURVES') and getattr(o.data, 'shape_keys', None)
        if not sk: continue
        if 'c2' in sk.key_blocks:
            for j in range(len(C.CS)):
                if j != 1: bake_key(S, o.data, f'c{j}', lambda f, j=j: C.lid_weight(j, C.closure(f)))
        if 'small' in sk.key_blocks: bake_key(S, o.data, 'small', lambda f: max(0., min(1., (1.02 - C.pupil(f)) / .40)))
def wind(S, c):
    """torn coat tails: a slow wave runs down the cloth (two relative shapes, sine and cosine)"""
    import numpy as np
    if not S.needs(HERO, 765): return
    for o in [o for o in c.all_objects if o.name.startswith('CLOTH_') and 'tail' in o.name and not o.data.shape_keys]:
        n = len(o.data.vertices); a = np.empty(n * 3, np.float32); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); z = a[:, 2]; w = np.clip((.98 - z) / .85, 0, 1); w = (w * w * (3 - 2 * w))[:, None]; ph = 5.2 * a[:, 1] + 6.0 * z + 2.2 * a[:, 0]; ph2 = 11. * a[:, 1] - 9. * z + 1.3; D = np.array([.052, .030, .010]); D2 = np.array([.013, .016, .004]); o.shape_key_add(name='Basis')
        for nm, q, q2 in (('ws', np.sin(ph), np.sin(ph2)), ('wc', np.cos(ph), np.cos(ph2))): o.shape_key_add(name=nm).data.foreach_set('co', (a + w * (q[:, None] * D + q2[:, None] * D2)).astype(np.float32).ravel())
        for kb in o.data.shape_keys.key_blocks[1:]: kb.slider_min = -1.5
        g = lambda f: .75 + .25 * math.sin(f * .06)
        bake_key(S, o.data, 'ws', lambda f: g(f) * math.cos(f * .135)); bake_key(S, o.data, 'wc', lambda f: -g(f) * math.sin(f * .135))
_s = {}
def SOLVED(f):
    if f not in _s: _s[f] = C.solve(f)
    return _s[f]
def S_fc(o):
    import shot; return shot.fcurves(o)
def build(S):
    if not S.needs(HERO, 864): return far(S)
    c = S.append('publish/SAM_A_CATCH.blend', 'SAM_A_CATCH'); rig = SM.rig_of(c); fr = frames(S); rig.matrix_world = SM.place_matrix(C.CATCH)
    if S.needs(740, 864): crystals(S, c)
    rig_keys(S, c, rig, fr)
    hand = [o for o in c.all_objects if o.name.startswith('CATCH_hand')]; KF = [float(x) for x in c.get('HANDS_KF', [])] or [float(x) for x in KF_()]
    hand_keys(S, hand, KF, fr)
    eyes(S, [o for o in c.all_objects if '_eye.' in o.name], rig, fr)
    lidkeys(S, c); wind(S, c)
    fm = bpy.data.materials.get('CATCH_film'); tn = fm and fm.node_tree.nodes.get('TEAR')
    if tn and S.needs(833, 864):
        for f in S.span(): tn.outputs[0].default_value = C.tear(f); tn.outputs[0].keyframe_insert('default_value', frame=f)
    S.info['A'] = c
    if S.needs(433, HERO - 1): far(S, c)
def crystals(S, c):
    """a few real grown snow crystals (WORLD) on the iron round the eye and on the knuckles; the published pose is the one at f776"""
    try:
        import frost; bpy.context.view_layer.update(); O = lambda k: [o for o in c.all_objects if o.name.startswith(k)]
        for q in (frost.crystals(S, O('MASK_A_shell'), n=14, size=(.0008, .0024), near=(79.888, 0., 1.60), r=.085, seed=4, name='CATCH_crystals_mask'), frost.crystals(S, O('CATCH_hand_tekko') + O('CATCH_hand_glove'), n=12, size=(.0010, .0026), near=(79.70, 0., 1.60), r=.10, seed=7, name='CATCH_crystals_hand')):
            if q and q.name not in c.objects: c.objects.link(q)
    except Exception as e: S.warn(f'CATCH crystals: {e!r}')
def KF_():
    import json; return json.load(open(P('core', 'catch_hand.json')))['KF']
def far(S, hero=None):
    """f433-654: A waits, one light mesh; he only breathes. The full A takes over at 655 (15 m away, 140 px high)"""
    c = S.append('publish/SAM_A_FAR.blend', 'SAM_A_FAR'); o = c.all_objects[0]; import path as PT
    for f in S.span(2): t = PT.tw(f); o.rotation_euler = (.0016 * math.sin(t * 1.9 + .6), .0011 * math.sin(t * 1.3), 0); o.keyframe_insert('rotation_euler', frame=f)
    S.show(c, 433, HERO - 1)
    if hero is None: S.info['A'] = c
    else:
        S.show(hero, HERO, 864)
        if o.name not in hero.objects: hero.objects.link(o)      # LOOK's lamps for A shine on the far version too
