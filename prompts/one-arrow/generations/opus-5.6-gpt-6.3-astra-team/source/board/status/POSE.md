# POSE — round 2 (23:06) LIVE and final, mailed ASM + DIRECTOR
Live in publish/: F_<21 men>.blend, F_FAR_0..3.blend. Code: core/fighters.py, core/battle.py, core/fighters.json, core/battle_tuned.json. Fallback of round 1: work/POSE/r1/ + work/POSE/*_r1.*
- Own clock: fighters.own(name, world seconds), 3 x world clock, centred on the moment the lens passes each man. Men move 3-20 cm (blades up to 43 cm) while they are near; v1: 1-2 cm. Standing feet: 0.0 cm.
- Cloth simulated on the moving body; plates, skirt panels, tassels, chin cords have their own swinging bones (work/POSE/life.py).
- Clash: edges meet at f334, second bite f367, contact (38,0,1.43); both men drive in; blades bend and shiver (shape keys).
- New poses: charge1 (blade torn up over the helmet), stagger1 (reeling, arms flung, head follows the arrow), kneel1 (blade up, palm on its back).
- charge1 -> (45.4,3.1) heading 272 (blade broad to the lens, clear of the red helmet at f364), run1 -> (39.6,2.2).
- Slim necks, face cloths with real folds and breath rime; mail and dents on kick1 kneel1 crawl1 parry1 fallen1.
- Dark under-coat (wear.py fill) closes the armholes of all 21 men; crest of cross2 is a low dark iron plate. Checked from 4 sides (work/POSE/v/a1 a2 a3.jpg).
- After any pose change: dress.py -- arm NAME, sims.sh NAME, all.sh NAME, far.sh LANE (man index % 4).
Graded check f346 364 397 -> stills/POSE/f7; preview v2 frames graded in stills/POSE/f6 (g_0XXX.png).
