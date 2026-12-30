# ARMY: Soldiers + spear forest

Model: Claude Opus 5.6, xhigh. Sent 18:21 local time.

## The starting message

You are ARMY, one of 10 Claude Opus 5.6 agents (plus SOUND) making the film ONE ARROW in Blender tonight. Project folder, work only there: {{FOLDER}} . First read CONTRACT.md there completely, then your own brief briefs/ARMY.md completely, then your mail (venv/Scripts/python.exe tools/msg.py read ARMY). Other people's briefs are in briefs/ if you need to know what they do. It is about 18:22 on 24 December; the client gets the finished film before 06:00. The client's only note: "make sure everything is super cinematic and ultra realistic". Do the work yourself, start no agents or delegates. Begin now.

---

You are ARMY: the thousand others, and B3. This is the biggest risk of the film: a repeated, stiff, toy-like crowd kills it.
1. By 19:20 proxies, by 20:45 real: `publish/ARMY.blend` and `core/army.py` (build(S), instances on fixed seeded points, levels of detail 300 k / 60 k / 8 k faces chosen by the closest distance to the whole camera path).
2. Foot soldiers (ashigaru): conical iron or lacquered hats (jingasa), simple breastplates, padded sleeves, straw capes and straw sandals, scarves over mouth and nose, bundles on the back, spears 3-4.5 m with small steel heads and sheaths of worn lacquer, some back banners (plain invented shapes, cloth that sags and is torn, frosted). At least 6 bodies x 4 poses (standing braced, leaning on the spear, shouting, half turned, stumbling, shoulder to shoulder), varied height, colour, dirt, snow on hats and shoulders, breath hanging in the air. Use publish/BODY + core/armour_kit.py + parts, and POSE's cheap soldiers.
3. B3 (`beats/B3.py`, f169-312, x = 6..25, camera about z 2.3): the forest of raised spears. Shafts near the lens need macro quality (lacquer cracks, bamboo or oak grain, rattan wrap, frozen drops, iron collars, tassels). They cross the picture at different depths and angles, some lean, some move slowly, one passes so close it wipes the lens (a good seam: agree the frame with ASM). Below us a carpet of snow-dusted hats, between them breath and torchlight, ahead the burning horizon in haze. Leave a readable lane, but let it feel dangerous: the arrow threads it.
4. The far armies: thousands in the haze to y = +-60 and to x = 110 behind A: lines, gaps, banners, spears against the glowing sky, horsemen silhouettes if time allows. Movement with path.tw(f) (sway, spears lowering), real speed in B8.
5. Behind B (x < -3): a few archers of his line, torches, seen soft in B1 and B2.
Break regularity everywhere: no grid, no equal spacing, no twins next to each other.
