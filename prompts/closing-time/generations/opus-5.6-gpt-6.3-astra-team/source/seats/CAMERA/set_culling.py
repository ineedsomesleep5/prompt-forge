from pathlib import Path
import json
cfg=Path(__file__).resolve().parents[2]/'master/sections.json'
d=json.loads(cfg.read_text(encoding='utf-8-sig'))
# Keep all precomputed lighting in every scene, even where geometry is absent.
# Different masks account for direct views down the concourse in B/F and reflections at E.
table=["TABLE_hero_","TABLE_lint","TABLE_cup","TABLE_coffee","TABLE_bubbles","TABLE_drip","TABLE_steam","TABLE_mist"]
tiny=["DECAY_cardboard_box","DECAY_plastic_broom","DECAY_round_spectacles","DECAY_ladder_section","DECAY_trashbag"]
far=["DECAY_litter_COURT","DECAY_green_COURT","DECAY_tree_leaves","DECAY_webs_COURT","DECAY_wheelchair","CUP_dusty"]
close=["DECAY_litter_CONC","DECAY_webs_CONC","DECAY_props_CONC"]
shop=["SHOPS.CONC.RECORD","SHOPS.CONC.TV","SHOPS.CONC.FASHION","SHOPS.CONC.ARCADE","SHOPS.CONC.BACK"]
food=["FOOD","DECAY.FOOD","DECAY.WEST"]
for k,c in d.items():
    c['omit']={
       'A':food+shop+['SCREENS','DECAY.CONC','DECAY.ESC','RIDE','SMALL'],
       'B':food+['SCREENS'],
       'C':food+['CLOCK','DECAY.COURT'],
       'D':food+['CLOCK','DECAY.COURT'],
       'E':food,
       'F':food,
       'G':['CLOCK','DECAY.WEST','DECAY.COURT','DECAY.CONC','DECAY.ESC','SCREENS','SHOPS.CONC','SMALL','RIDE'],
       'H':['CLOCK','DECAY.WEST','DECAY.COURT','DECAY.CONC','DECAY.ESC','SCREENS','SHOPS.CONC','SMALL','RIDE']}[k]
    c['omit_prefix']={
       'A':table+tiny+far,
       'B':table+['SHOPS_FASHION_mann_','DECAY_round_spectacles','DECAY_plastic_broom'],
       'C':table,
       'D':table,
       'E':table+tiny+far+close+['SHOPS_FASHION_mann_'],
       'F':table+tiny+far+close+['SHOPS_FASHION_mann_'],
       'G':[], 'H':[]}[k]
cfg.write_text(json.dumps(d,indent=2)+'\n',encoding='utf8')
