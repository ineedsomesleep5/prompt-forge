"""publish/ARROW_SPLIT.blend: ARROW_SPLIT (strips, fibres, debris, silk, feathers, sparks with Mesh Cache on publish/arrow/*.pc2) + ARROW_FOE_POINT (steel point with tang)"""
import sys, os; sys.path.insert(0, 'core'); sys.path.insert(0, 'work/ARROW')
from common import *
import numpy as np, geo as G, mats as M
reset(); Z = np.load('work/ARROW/split_topo.npz'); c = coll("ARROW_SPLIT"); M.REST = True
MT = dict(STRIPS=[M.bamboo("ARROW_SPLIT_SKIN", True), M.raw_bamboo("ARROW_SPLIT_RAW")], FIBRES=[M.fibre("ARROW_SPLIT_FIBRE")], SILK=[M.thread("ARROW_SPLIT_SILK", (.020, .030, .075), (.045, .060, .13))], FEATHERS=[M.feather("ARROW_SPLIT_FEATHER", True), M.quill("ARROW_SPLIT_QUILL", True), M.horn("ARROW_SPLIT_HORN")], SPARKS=[M.spark("ARROW_SPARK"), M.dust_steel("ARROW_STEELDUST")])
MT['DEBRIS'] = MT['STRIPS']
for nm, mats in MT.items():
    V, F, mi = Z[nm + '_v'], Z[nm + '_f'], Z[nm + '_m']; ac = G.Acc(); at = {k.split('_a_')[1]: Z[k] for k in Z.files if k.startswith(nm + '_a_')}; ac.add(V, F, 0, **{k: x for k, x in at.items() if x.ndim == 1}); ac.m = [mi]
    o = ac.mesh("ARROW_SPLIT_" + nm, mats); me = o.data
    if len(me.vertices) != len(V): raise SystemExit(f"{nm} lost vertices")
    if len(me.polygons) != len(F): print("!!", nm, "faces", len(me.polygons), len(F))
    if 'rest' in at: me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set("vector", at['rest'].ravel())
    c.objects.link(o); md = o.modifiers.new("CACHE", 'MESH_CACHE'); md.cache_format = 'PC2'; md.filepath = P("publish", "arrow", nm + ".pc2"); md.interpolation = 'LINEAR'; md.play_mode = 'CUSTOM'; md.time_mode = 'FACTOR'; md.eval_factor = 0.;
    md.forward_axis = 'POS_Y'; md.up_axis = 'POS_Z'
    for a, b in dict(frost=.35, soot=0., ember=0., glow=1., wet=1.).items(): o[a] = float(b)
    print(nm, len(me.vertices))
M.REST = False; c2 = coll("ARROW_FOE_POINT"); ac = G.Acc(); G.head(ac, Lh=.058, Wk=G.W_F, Hk=G.H_F, neck=.034, seed=9, nick=False, bulge=.05, nu=360, nv=26, forge0=.72)
q = np.linspace(0, 1, 60); a = np.linspace(0, 2 * np.pi, 16, endpoint=False); r = .0017 * (1 - .75 * q); sq = 1 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) ** .8; R = r[:, None] * sq * (1 + .05 * G.noise1(q, 5, .05))[:, None]; ac.grid(np.stack([np.broadcast_to(-.090 - .034 * q[:, None], R.shape), R * np.cos(a), R * np.sin(a)], -1), 0, wrap=True, flip=True, forge=1., tt=1., dist=5.)
h = ac.mesh("ARROW_FOE_POINT", [M.steel("ARROW_FOEP_STEEL", True)]); c2.objects.link(h)
for a, b in dict(frost=.55, soot=0.).items(): h[a] = float(b)
bpy.context.scene['ps'] = Z['ps'].tolist(); c['ps'] = Z['ps'].tolist(); publish("ARROW_SPLIT")
