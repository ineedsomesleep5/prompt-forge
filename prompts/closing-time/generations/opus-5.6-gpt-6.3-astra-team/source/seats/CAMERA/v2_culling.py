"""Matched handles A/B and C/D, plus proximity detail for v2."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[2]
doc=json.loads((root/'master/v1c/sections.json').read_text(encoding='utf-8-sig'))
for k,v in doc.items():
    if k in 'AB':
        # Both ends of the 4.0s strike see the moon pool behind the dial.
        # The pillar, cabinet silhouette and shop fitout all contribute at f97.
        v['omit']=['FOOD','DECAY.FOOD','DECAY.WEST','SMALL.FOOD']
        v['omit_prefix']=[p for p in doc['B']['omit_prefix'] if not p.startswith('SHOPS_FASHION_mann_')]
    if k in 'CD':
        v['omit'].append('SMALL.FOOD')
    if k=='C':
        v['omit'].remove('DECAY.COURT')
        v['omit_prefix']+=['DECAY_tree_','DECAY_ivy_','DECAY_cardboard_box_','DECAY_fountain_water','CUP_dusty','DECAY_DRIP_01']
        v['court_min_x']=5.8
    if k in 'EF':
        v['omit'].append('SMALL.FOOD')
        keep=('DECAY_litter_CONC','DECAY_webs_CONC','DECAY_props_CONC','DECAY_ladder_section','DECAY_trashbag','DECAY_plastic_broom')
        v['omit_prefix']=[p for p in v['omit_prefix'] if p not in keep]
    if k in 'GH':
        # The fan lives under SMALL. Keep both collections through the food court.
        v['omit']=[w for w in v['omit'] if w not in {'SMALL','SMALL.CONC','SMALL.FOOD'}]
    if k=='G':
        # On the way to the food court we still see the arcade below the guardrail,
        # and other storefronts reflected in the glass. Keep the running games.
        v['omit']=[w for w in v['omit'] if w not in {'SHOPS.CONC','SCREENS','RIDE'}]
        v['omit'].extend(['SHOPS.CONC.RECORD','SHOPS.CONC.TV'])
        v['omit_prefix']+=['SHOPS_FASHION_mann_','TABLE_lint','TABLE_bubbles']
(root/'master/sections.json').write_text(json.dumps(doc,indent=2)+'\n',encoding='utf8')
