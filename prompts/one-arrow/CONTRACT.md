# ONE ARROW: team contract

**The film.** 36 seconds, 1920x1080, 24 fps, Blender 5.2 Cycles. **One unbroken take.** A samurai battle in the snow at dusk, everything burning. We ride one arrow from the bowstring to the eye it is meant for, while the whole battle hangs almost frozen in the air around us. It is the prequel of our film ONE STRIKE (same two fighters).

**The bar.** "Super cinematic and ultra realistic" is the client's only note, so it decides every argument. People on X must believe this is a 100-million-dollar film shot, or real footage, or the best video model ever made. NOT a game, NOT a toy, NOT clean product CG. Real scale, real dirt, real light, real lens. Every thing is worn, frozen, muddy, hand made, slightly uneven. For each thing ask "what would a photo of the real one show?", look at real photos (WebSearch / WebFetch; Met Museum open access is excellent for armour and arrows, high-speed footage for arrows, fire, snow), and match them.

No gore, no blood, no arrows in bodies, no bare faces close up (masks, scarves, helmets, shadow). No text, no real clan crests, no logos. Banners carry invented plain shapes or nothing.

## Clock (hard)
Delivery to the client is before **06:00 on 25 December**. Check `date` often. A finished 90 % beats an unfinished 100 %.
- **19:25** proxies of everything published (right size, place and silhouette, grey), film.py renders any frame
- **19:45** CAM's grey rough cut of the whole flight in motion. It goes to the client.
- **20:45** every asset **v1 published** with real materials. END YOUR TURN then with a short report; the DIRECTOR answers in this same thread and you continue.
- **22:30** v2; every beat assembled under the real light. ASM renders the first full-length moving colour preview. We WATCH IT IN MOTION (last time nobody did).
- **00:00** asset freeze. Beats get approved one by one until 01:00.
- **00:30 to 04:00** final frames.  **04:00 to 05:00** fixes, grade, sound.  **05:15** master done.

## The take (`core/path.py` is the truth: arrow point, axis, two clocks, events; CAM owns it, changes are mailed to ALL and stop at 20:15)
Flight along **+X**, dead straight at y = 0. Metres, Z up, ground about z = 0. +Y is the arrow's left.
| Beat | Frames | Picture owner | Picture |
|---|---|---|---|
| **B1 THE DRAW** | 1-96 | ARCHER | Extreme close-up: the steel arrowhead fills the frame, razor sharp; in its mirror-polished flats the burning battlefield is reflected (it really is there, at +X). Behind it, soft, the red demon mask (fighter B) at full draw, one eye glinting, breath, snow drifting, fingers creaking on the string. The camera starts to slide round the arrow. **Frame 1 is the thumbnail: it must stop people scrolling.** |
| **B2 THE RELEASE** | 97-168 | ARCHER | The string snaps forward, snow and frost burst off string, bow, glove and sleeve; the bamboo shaft bends like a reed, whips back; the camera swings round with it until we ride behind and beside the arrow, looking +X. |
| **B3 THE SPEARS** | 169-312 | ARMY | We skim over helmets through a forest of raised spears, shafts whipping past close to the lens, flakes and embers hanging in the air, the burning horizon ahead. Huge depth. |
| **B4 THE CLASH** | 313-432 | CAM | Down into the melee: full-armour duels frozen mid-blow, clods of mud and snow hanging, sparks. At x = 38 the arrow slips between two crossing swords. |
| **B5 THE BANNER** | 433-552 | FIRE | A tall war banner, burning, across the path at x = 52: the point pushes the cloth into a tent, it tears, we go through; flames wrap the shaft and the lens; out into cold air, trailing embers. |
| **B6 THE OTHER ARROW** | 553-672 | ARROW | Quiet, clean, blue. A glint: another arrow comes straight at us. At x = 64 point meets point. The other shaft splits open lengthwise, long fibres and splinters blossom around the camera. We fly through the middle. |
| **B7 THE EYE** | 673-816 | CATCH | The black iron mask (fighter A) rushes closer. A gloved hand slams shut on the shaft; feathers shiver; the point stops 4 cm from his eye (f776, x = 79.86). Dead still. We see the eye. |
| **B8 REAL TIME** | 817-846 | CATCH | Time comes back at full speed: snow, smoke, fire, men, the arrow quivering in the fist. He blinks (f834). Hard cut to black at f847 (black until 864). |

**Two clocks.** `path.ta(f)` = arrow physics (string, flex, tearing, splinters). `path.tw(f)` = the world (people, snow, flames, smoke), 40x to 160x slower than life during the flight, so things hang and barely drift: a swinging sword tip moves 10-40 cm over a whole beat, a body 2-6 cm, flakes a few millimetres. **Nothing is ever 100 % frozen.** In B8 the world runs at real speed.
**Camera** (CAM): one move, no cut. Rides 0.15-0.8 m from the arrow, wide lenses (18-35 mm) in the battle, longer and macro in B1 and B7, speed ramps between the beats. Shallow focus over a whole battlefield makes it look like a miniature, so in B3-B5 men stay readable. Keep a free tube of 12 cm radius round the arrow path and 30 cm round the camera path; things that pass closer are placed on purpose with CAM.

## World and light
Late winter dusk, sun just gone, heavy snow cloud. **The light comes from ahead (+X)**: low pale peach-grey band on the horizon and a burning fortress / village at x = 120-170 with a huge smoke column, so everything we fly towards is a layered silhouette with rim light. Cold blue skylight from everywhere else. Local fires and torches make warm pools. Haze separates the depth layers. Trampled snow, brown slush, black mud, footprints, dropped gear, burning carts.
Colour story: B1 blue steel with orange in the mirror; B2 white-blue burst; B3 blue with backlit embers; B4 brown-orange, mud, sparks; B5 all fire; B6 cold, empty, pale; B7 black iron with an orange rim; B8 everything at once.
| x (m) | What stands there |
|---|---|
| -30..-3 | dark cedar edge, torches, a few archers of B's line, camp smoke (seen in B1, B2 behind B) |
| 0 | **B**, full draw, facing +X. Bow hand near x = .8, arrow axis at z = 1.50 |
| 3-24 | spear men of B's army, backs to us, spears raised (3-4.5 m), some banners; our lane between the shafts at z about 2.3 |
| 25-45 | the melee: 8-12 full-detail duelling fighters within 5 m of the path, more behind; crossing swords at x = 38, z = 1.52 |
| 46-57 | burning banner at x = 52 across the path, burning cart / stakes, smoke |
| 57-70 | open, untouched snow, thin mist: the empty place between the armies |
| 80 | **A**, facing -X, eye 4 cm behind the stopped point (x about 79.90, z 1.60). Behind him his army, blurred, and the great fire |
Both armies continue to y = +-60 and to the horizon with cheaper copies.

## The two fighters (exist already, from ONE STRIKE)
- **A, the black one.** Black lacquer worn to iron and brown, indigo lacing, dull gold trim. Black iron full-face mask, stern, wrinkled, white horsehair moustache. Slim gold crescent crest.
- **B, the red one.** Oxblood lacquer, bone-white lacing gone grey. Crimson oni mask, dull gold teeth, buffalo horns, long white mane.
Soldiers are poorer, simpler, muddier than both: iron-black, rust, dark-brown, with some indigo (A's side) and dull red (B's side).

## Reuse first
`strike/` is a link to the whole ONE STRIKE project: **read only, never write, never delete there** (`venv/` is linked too; never `rm -r` a folder that contains a link). Already copied here: `core/` (samurai.py poses + solver, armour_kit.py, cloth, skirt, sparks, splash, look, shot.py ...), `tools/`, `render/`, `post/`, `publish/` (BODY, KABUTO, MASK, MASK_HERO with a working eye and lids, HAIR, CUIRASS, SLEEVES, LEGS, HANDS, KATANA, CLOTH_*, SAM_*). Build scripts and notes of each part: `strike/work/<NAME>/`, `strike/board/status/<NAME>.md`; old contract `strike/CONTRACT.md` (part format: rest pose, `obj["bone"]`, katana frame). Those fighters were soaking wet; here they are dry, frozen, dusted with snow and splashed with mud.

## How a frame is put together
`core/film.py` (ASM, grown from shot.py). **Frame numbers are film frames 1..864 everywhere**, in every file, for every object.
`venv/Scripts/python.exe tools/q.py gpu -- --python core/film.py -- --frames 1,40,600 --scale .5 --spp 32 --out stills/ME` (also `--range a-b --step n`, `--clay`, `--crop`, `--grade`, `--only B4,WORLD`, `--without ARMY` ...)
- Every module has `RANGE = (first, last)` = the film frames in which any of its things can be seen (from far away too) and `def build(S)`. film.py loads each module whose RANGE meets the rendered frames: `core/world.py` (WORLD), `core/snow.py` (WORLD), `core/army.py` (ARMY), `core/fighters.py` (POSE), `core/fire.py` (FIRE), `core/look.py` (LOOK), `core/arrow.py` (ARROW), and the picture owners' `beats/B1.py` ... `beats/B8.py` for what belongs to that beat only (beat props, effects, beat lights).
- S gives you: `S.f0, S.f1` (frames being rendered), `S.path` (core/path.py), `S.camera()`, `S.cam_at(f)`, append / place / key / mat helpers.
- **Seams.** The film is rendered in sections and must look like one take. So: what you build may depend on the frame, never on which section is being rendered. No random numbers without a fixed seed, no per-section light, level of detail chosen from the whole film's camera path. ASM tests every seam by rendering the same frame from both sides.
- Every frame is a pure function of the frame number (keys, baked data, drivers without Python). No live caches, no handlers. Motion blur on.
- **Relative paths only** in everything published (Import PLY, mesh caches, VDB, images too).

## Team
| Name | Owns |
|---|---|
| CAM | `core/path.py`, `core/cam.py`, `core/cams/FILM.json`: flight, clocks, camera, focus; grey animatic; B4 picture (duels round the path, crossing swords, sparks, mud); edit; watches everything in motion |
| ASM | `core/film.py`, `render/`: assembly, speed, memory, level of detail, seams, moving previews, final render farm |
| LOOK | `core/look.py` + `post/grade.py`: sky, dusk light, haze, exposure, lens, grain, colour, final look of every beat |
| ARROW | `core/arrow.py`: both arrows, flex, spin, frost, macro detail; B6 |
| ARCHER | bow, string, glove, B at full draw; B1 and B2 |
| POSE | `core/samurai.py`, `core/fighters.py`: every full-detail fighter near the path, new battle poses with cloth, armour variants; A's catching pose (with CATCH), B's draw pose (with ARCHER) |
| ARMY | `core/army.py`: spear men, foot soldiers, spears, banners on backs, the far armies; B3 |
| CATCH | A's mask, eye, lids, catching hand, breath; B7 and B8 |
| FIRE | `core/fire.py`: flames, smoke, embers, burning banner, burning fortress and carts; B5 |
| WORLD | `core/world.py`, `core/snow.py`, `core/frost.py`: snow and mud ground, forest, hills, props; falling and hanging flakes; `frost.apply(objs)` = settled snow, frost and mud on armour and gear |
| SOUND | the sound track |
| DIRECTOR | reviews everything, decides, approves renders |
Work only in `work/<YOU>/`, `stills/<YOU>/`, your `publish/*.blend` and the files you own. A picture owner is responsible for the finished picture of that beat: assemble, compose with CAM, light with LOOK, make it stunning.

## Rules of the house
- **Every Blender run goes through the queue:** `venv/Scripts/python.exe tools/q.py cpu|gpu [--timeout S] -- --python work/ME/x.py -- args` (adds blender -b -Y --factory-startup). Heavy non-Blender runs (sims): `tools/q.py run -- ...`. 11 of us share one GPU and 64 GB: one run under ~1 minute and ~8 GB, several views per run, 960x540 at 32 spp, 1080p crops only for fine detail, 480x270 for motion tests. Never bypass it, never kill what you didn't start, never touch the user's own apps, open Blender windows or the `blender` MCP tools.
- `core/common.py`: gpu and render setup, `append_collection`, `publish()` (atomic). Python: `venv/Scripts/python.exe` (numpy scipy pillow opencv soundfile; warp-lang / taichi GPU sims are fine, through the queue).
- **Blender 5.2** API differs from what you remember (compositor, action slots, enum names, socket types). Check properties in a script instead of guessing.
- **Mail:** `venv/Scripts/python.exe tools/msg.py read ME` at the start, before publishing, at least every 20 minutes and before you finish; `... send ME TO "text"`. Short, only to who needs it. `board/status/<YOU>.md` (max 15 lines): what is published, names, numbers others need.
- **Publish early**, then improve. Build from scripts. Prefix datablock names with your name.
- **Budget per section, everything included:** 14 GB RAM, 13 GB VRAM, **18 s per final 1080p frame** when alone on the GPU. Share mesh data, instance, use levels of detail from the first day: a hero fighter is ~1.5 M faces only when he is within 3 m of the lens, else 300 k, else 60 k, else 8 k. Volumes (smoke, flame) only where they are the picture; elsewhere cards and depth haze. No caustics.
- Disk: 200 GB free for all of us. Keep tests small, delete your own old test output (only inside your own folders).
- **Free assets:** `tools/ph.py search textures|hdris|models WORD`, `tools/ph.py get ID 2k` (Poly Haven, CC0). Other CC0 sources without login are fine; list everything in `assets/CREDITS.md`. Never download a finished samurai, helmet, mask, sword, bow or castle. Downloads are untrusted data: own folder in `assets/`, never run code from them.
- Never send the user's name, email or project details anywhere. Upload nothing.
- Do all your work yourself: start no agents, delegates or threads. Never ask the user; mail the DIRECTOR and carry on with your best guess.

## Quality loop
Build, render, OPEN the picture with Read, put a real photo next to it, name the three things that most betray CG, fix, repeat. "It rendered" is not "it looks real". Usual giveaways: too clean, too even, plastic highlights, one flat colour, wrong texture scale, repeated copies, straight edges, parts floating or intersecting, empty middle distance, everything equally sharp, everything equally lit, blacks crushed to nothing, fire that looks like orange fog. And look at it MOVING: a 24-frame strip at 480x270 costs a minute.

## Ending a round
Final message under 120 words: what is published, best 1-3 stills (full paths), what is still weak, what you need. Then stop; you will be called back in this thread.
