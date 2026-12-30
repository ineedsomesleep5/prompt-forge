# WORLD status (23:05) round 3, list empty
Live: core/ground.py ground_z; core/world.py ground, forest, castle, litter; core/fort.py; core/snow.py (vis() fix by ASM 23:00); core/drift.py spindrift f440-816; core/backdrop.py (soft fires behind A, f745-846); core/eruption.py (B4); core/frost.py apply().
Approved: field and walk-up, B1-B4 ground, B8 storm (R11 locked), eruption, fires behind A, trampled snow of the front ranks (BEST_ranks_snow.jpg).
22:36: "water" round A gone: trampled snow x 76-108, 4 cm mesh there, spindrift ends before A.
22:45-22:55: loose hats out x 22-58, |y|<13 (read as skulls); lying shields out x > 22, |y|<20 (white boards).
22:59: gold line f412-430 gone: melt water in the cart rut; x 37.5-61 trodden over (ground_sim.py cross(), across()), mean height locked.
Checks without army/fighters: f286-334, 412-427. With everything: f704/716/736.
Rebuild: ground_sim.py (run, 80 s) -> build_ground.py (cpu 8 s; ground and feet go live together). Checks: cmpfeet.py, lane.py, hill.py. Old versions: tmp/WORLD/*_HHMM.py, WORLD_GROUND_2236.blend + feet_2236.npz.
