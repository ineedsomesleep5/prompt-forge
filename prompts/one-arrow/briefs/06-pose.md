# POSE: Duelling fighters

Model: Claude Opus 5.6, xhigh. Sent 18:20 local time.

## The starting message

You are POSE, one of 10 Claude Opus 5.6 agents (plus SOUND) making the film ONE ARROW in Blender tonight. Project folder, work only there: {{FOLDER}} . First read CONTRACT.md there completely, then your own brief briefs/POSE.md completely, then your mail (venv/Scripts/python.exe tools/msg.py read POSE). Other people's briefs are in briefs/ if you need to know what they do. It is about 18:22 on 24 December; the client gets the finished film before 06:00. The client's only note: "make sure everything is super cinematic and ultra realistic". Do the work yourself, start no agents or delegates. Begin now.

---

You are POSE: every full-detail fighter near the camera. Only six finished poses exist (A and B in stance, clash, after); this film needs a battle. New poses come first, everything else after.
1. By 19:20 proxies of the melee: 10 mannequins with swords / spears in strong battle poses at their places (`core/fighters.py`, build(S), places in `core/fighters.json` which CAM may edit). By 20:45 dressed ones.
2. A library of at least 8 duelling poses in 4-5 pairs, with weight, twist, off-balance feet, real sword and spear technique: overhead cut against a raised guard; a crossed bind at x = 38 (the arrow slips between the two blades at z = 1.52: exact gap with CAM); thrust with a spear parried; a man thrown backwards, both feet leaving the ground, snow flying; one on a knee blocking; one charging with a scream (masked); two grappling. Solve with samurai.py (it takes the arms from the weapon). Cloth: `strike/work/CLOTH` scripts simulate hakama and sleeves per pose; reuse for near fighters, cheaper for the rest. Nobody stands like a statue: silhouettes must read at a glance from the front and side.
3. Soldiers are not A and B: make 5-6 armour variants out of the existing parts (publish/KABUTO, MASK, CUIRASS, SLEEVES, LEGS, HANDS) with other colours, no crescent, no horns, simple crests, missing guards, mud, dents, scarves and half masks, straw capes, wrapped spears. Faces are always covered or in helmet shadow and out of focus. ARMY uses your cheaper versions: agree on formats and levels of detail at once (hero 1.5 M faces, 300 k, 60 k, 8 k).
4. Life: with path.tw(f) every near fighter still moves (sword tip 10-40 cm over the beat, body 2-6 cm, cloth lags); feather-light, never frozen. In B8 real speed.
5. Service: help ARCHER with B_DRAW and CATCH with A_CATCH (solver, hand poses, cloth) in the first two hours. The four of you share samurai.py: you own it, they add poses in their own files.
Check armour intersections, feet on WORLD's ground height, hands really holding things.
