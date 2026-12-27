# Chess War: the orchestrator's prompt

This is everything the orchestrating agent wrote before the build started: one contract, one set of common rules, one role per agent and one launch message per agent. Eight agents then worked from it in one shared folder: a director, six world builders and a sound designer.

Placeholders: `{{FOLDER}}` is an empty project folder, `{{BLENDER}}` the Blender 5.2 program, `{{FFMPEG}}` and `{{FFPROBE}}` the ffmpeg programs. `{{GPU_QUEUE}}` is a script that lets several agents share one graphics card in turns, with its rules in a README next to it. `{{EARLIER_FILM_1}}`, `{{EARLIER_FILM_2}}` and `{{EARLIER_FILM_3}}` are the folders of three earlier films, used as a head start for tools, sky, snow and trees. The first one is [Raindrop Worlds](../raindrop-worlds/), and its scripts are in this repo.

- [Part 1: the contract](#part-1-the-contract) (`DESIGN.md`)
- [Part 2: common rules](#part-2-common-rules) (`team/briefs/COMMON.md`)
- [Part 3: the roles](#part-3-the-roles) (`team/briefs/ROLES.md`)
- [Part 4: the launch messages](#part-4-the-launch-messages)

The list of moves with every position is the script [`game.py`](generations/opus-5.6-gpt-6.3-astra-team/source/shared/game.py). It was also ready before the start, as `shared/game.py`.

---

# Part 1: the contract

## CHESS WAR: team contract

One minute. One unbroken camera move that never cuts. It starts on a chessboard where **every square is a living land** and the pieces stand on it like skyscrapers. A pawn moves one square, we dive into that square, and the move becomes a colossal battle. Every battle ends with us falling through one square into the next land. At the end the king falls, everything heals, and the last frame flows into the first.

**Impossible things, filmed by a real camera.** The scale is insane. The stone, glass, gold, snow, sand and light are completely real.

### Format
1080x1350 (4:5), 30 fps, frames 1–1800, 60.000 s, Cycles, AgX, sound from Astra. No words, letters, numbers, logos or watermark. **No people and no human faces:** the armies are chess pieces. Our own design: don't recreate a shot, set or character from any film or game.

### THE EVERY-SECOND RULES (they outrank everything except the machine rules)
1. **Something new and impossible happens at least every 1.5–2 seconds.** No second may only "travel".
2. **One clear idea at a time**, readable on a phone within half a second. Big simple shapes and a strong silhouette first, insane detail inside them. Busy mush is a failure.
3. **The 60-tile test.** One frame per second in a grid, each tile 216 px wide. Every tile must work alone as a poster that stops a thumb.
4. **Chess must be readable all the time.** In every tile a stranger sees "chess": a piece silhouette, a checkerboard, or both. This is what holds the film together.
5. **Every capture explodes in a different way** (table below). Never repeat a trick.
6. **Weight.** These things are as heavy as mountains. Slow start, terrible acceleration, a hit that moves the ground, dust, debris, after-shake. Nothing floats or slides like plastic.
7. **Rhythm:** rush, hang for 0.3–0.6 s so the eye understands, rush again. The camera never stops. Speed ramps are smooth.
8. **Detail at every scale.** Nothing close to the lens may be flat, plastic, repeated or low-poly.

### The two armies (owner of the materials: board, `shared\army.py`)
- **WHITE = Carrara marble with veins of real gold.** Polished, translucent at thin edges. **Inside: liquid gold and golden light.** When it cracks, gold shines out of the cracks.
- **BLACK = obsidian,** glassy volcanic stone with razor-sharp conchoidal breaks. **Inside: molten ember.** When it cracks, lava light glows, then lava runs out.
- So a stranger always knows who is who, even in a tiny tile: white with gold against black with fire.
- **One set for the whole film.** Each builder makes the hero model of their own piece for everybody (`shared\pieces\<piece>.py`): pawn, knight, rook, bishop, queen; board makes the king. A classic, instantly readable tournament silhouette (the Staunton type, which is public domain), but carved like a masterpiece: crisp turned profiles, worn edges, chisel marks near the base, small chips, inlaid gold (white) or ember lines (black).

### The game is real
Paul Morphy's "Opera Game", Paris 1858 (public domain). Chess fans will check it, so **every square, colour and direction must be right.** a1 is a dark square; the queen stands on her own colour. White plays from the camera's side at the start.
1.e4 e5 2.Nf3 d6 3.d4 Bg4 4.dxe5 Bxf3 5.Qxf3 dxe5 6.Bc4 Nf6 7.Qb3 Qe7 8.Nc3 c6 9.Bg5 b5 10.Nxb5 cxb5 11.Bxb5+ Nbd7 12.O-O-O Rd8 13.Rxd7 Rxd7 14.Rd1 Qe6 15.Bxd7+ Nxd7 16.Qb8+ Nxb8 17.Rd8#
Final position (FEN): `1n1Rkb1r/p4ppp/4q3/4p1B1/4P3/8/PPP2PPP/2K5`

| world | frames | seconds | the move | how the capture explodes | land and palette |
|---|---|---|---|---|---|
| 0 board | 1–150 | 0.0–5.0 | 1.e4 e5 | (no capture: the slam) | 64 lands at golden hour, every colour, a strict light/dark checkerboard |
| 1 pawn | 151–420 | 5.0–14.0 | 4.dxe5, pawn takes pawn | **shatters** like black glass with fire inside; the shards hang | endless golden wheat and red poppies under a violet-black storm |
| 2 knight | 421–690 | 14.0–23.0 | 10.Nxb5, knight takes pawn | **stamped** through the ice; the lake breaks into chess squares | ice peaks at pink dawn, white, blue |
| 3 rook | 691–930 | 23.0–31.0 | 13.Rxd7, rook takes knight | **brick by brick**: a whole castle hangs in the air as an exploded view | burning desert at noon, amber sand, turquoise sky |
| 4 bishop | 931–1200 | 31.0–40.0 | 15.Bxd7+, bishop takes rook | **one clean diagonal cut**; the top slides off, lava pours out | cathedral forest of coloured glass, emerald, violet, ruby |
| 5 queen | 1201–1500 | 40.0–50.0 | 16.Qb8+!! Nxb8, she sacrifices herself | **bursts into liquid gold**, the biggest explosion of the film | midnight blue above the clouds, stars, gold |
| 6 king | 1501–1800 | 50.0–60.0 | 17.Rd8 mate | **falls in total silence**, then the shock flips the whole board | the board at night, scarred and burning, then sunrise |

#### Beats (seconds). Every line must land. Improve a beat if you have something stronger; never weaken or drop one.
**0 board: "1.e4"** (builder: board)
- 0.0 **The thumbnail.** Low hero angle across a board of 64 thick slabs, each cut like cake out of a different living land: a sea pouring over its edge, a smoking volcano, snow peaks, a jungle, a desert, a storm cloud with lightning, a wheat field, a glacier, a night city of tiny lights. Light squares are bright lands, dark squares are dark lands, so the checkerboard reads at 216 px. Marble and obsidian pieces tower over it like skyscrapers, with sunlight between them. The camera is already moving.
- 0.6 The e2 pawn stirs. Earth and roots tear off its foot as it lifts. It is as big as a cathedral.
- 1.2 It flies two squares over the lands. Its shadow races over forests and sea; we ride beside it.
- 2.4 **SLAM on e4.** A shock ring runs through all 64 lands: the sea jumps over its edge, forests bow, snow slides off the peaks, every piece hops.
- 3.2 The answer: the black pawn slams down on e5, face to face, sparks and ember dust between them.
- 4.0 We dive at the e5 square, down through its storm clouds.

**1 pawn: ten thousand against ten thousand** (builder: pawn)
- 5.0 We burst out low over golden wheat. Marble pawns as tall as houses stand in perfect ranks to the horizon. Opposite them, just as many of obsidian with ember lines. The giant pieces of the board stand behind them in the haze like mountains.
- 6.3 **The ranks move.** Every pawn hops one square at the same instant: BOOM. The wheat is stamped flat into a checkerboard. Boom. Boom. Closer each time.
- 8.0 The charge. We race down the closing gap between two walls of stone, wheat and poppies whipping past the lens.
- 9.3 Contact along the whole line. Time slows to a crawl.
- 9.6 **The hero capture, on the diagonal as in chess:** our marble pawn comes down on the shoulder of a black one. It shatters like black glass with fire inside. We thread through the hanging shards, and each one mirrors the battle.
- 11.8 Time snaps back. The shock wave combs the wheat to the horizon, and black pawns burst one after another down the whole line like a string of firecrackers.
- 13.0 The square of field under us tips open like a trapdoor. Snow light from below.

**2 knight: the horse comes alive** (builder: knight)
- 14.0 White. Ice peaks above a sea of pink clouds. On the highest peak stands the marble knight.
- 14.8 Cracks of gold run through the stone, and out of the piece **a living horse of marble** breaks free, rears, and tosses its mane of stone.
- 16.0 It leaps from peak to peak in an L: two forward, one to the side, exactly as a knight moves. Peaks shatter under its hooves.
- 17.3 The whole mountainside breaks loose, and **the avalanche turns into a hundred white horses of snow.** We are in the middle of the herd.
- 19.6 The cliff. The herd jumps right over the lens, in slow motion, hooves and powder against the pink sun.
- 20.8 The marble horse comes down on an obsidian pawn on a frozen lake. It is **stamped** through the ice. The ice breaks into a perfect checkerboard of black and white squares, and the squares rear up in a ring.
- 22.2 One square of ice tilts towards us. Behind it, burning sun.

**3 rook: the fortress that moves** (builder: rook)
- 23.0 Noon heat. The horizon is moving: a marble rook as big as a mountain ploughs through the dunes in a dead straight line, with a bow wave of sand a hundred metres high.
- 24.5 We fly in through its gate and up through its inside. Thousands of blocks, stairs and bridges shift and build it taller while it drives.
- 26.2 An obsidian horse, just as big, rears up in its way.
- 27.0 **BANG.** The horse bursts into black glass and embers. The fortress comes apart **brick by brick and hangs in the air**, every one of its thousands of blocks in order, like an exploded drawing. We fly through the middle of it.
- 29.0 It snaps back together with a ripple, like magnets.
- 29.7 The heat fuses the sand. A ring of liquid glass races outward and turns the desert into a mirror.
- 30.4 The glass under us is one perfect square, and there is a forest of colour below it.

**4 bishop: the diagonal** (builder: bishop)
- 31.0 A cathedral that is a forest: trunks, branches and leaves of stained glass a hundred metres high, with coloured light raining onto a polished checkerboard floor.
- 32.6 Every light goes out. One blade of white light is left: it comes out of the slit in the head of the marble bishop, a tower gliding on the diagonal.
- 34.0 The blade sweeps. **Everything on the diagonal is cut**, clean as a razor, and slides apart along glowing edges.
- 35.4 The obsidian rook, a black fortress, blocks the way. The blade passes through it. For half a second nothing happens.
- 36.1 The top half begins to slide down the cut, unbelievably slowly, and **lava pours from it like a waterfall**, lighting the glass forest red.
- 38.0 It hits the floor. The floor of the whole land shatters, and the coloured shards rise like a flock of birds.
- 39.2 One square shard turns in front of us. Stars are in it.

**5 queen: the sacrifice** (builder: queen)
- 40.0 Midnight above an ocean of clouds. The marble queen stands as tall as a mountain, in a gown of liquid gold that flows out into the clouds.
- 41.5 **Eight roads of light** shoot from her feet in the eight directions a queen can move. On each stands a black giant, and they burst one after another on the beat.
- 44.0 The answer: a thousand obsidian pieces rise out of the clouds in a ring around her. Her light goes down. Silence.
- 45.4 She does not move away. Her crown opens like a flower, and light runs through every crack in the marble. A black horse leaps at her.
- 46.3 **The biggest explosion of the film.** She bursts into liquid gold, and time almost stops: crowns, sheets and strings of gold as wide as the sky. We fly through them.
- 48.2 The gold turns into a turning galaxy, and its wave gilds the black army piece by piece.
- 49.3 Gold rain falls, and we fall with it. Far below, one square of light in the dark.

**6 king: mate and rebirth** (builder: board)
- 50.0 We drop out of the night over the board. The 64 lands are scarred, smoking, burning. Few pieces are left, exactly the final position. The black king is the tallest thing in the world.
- 51.2 **The white rook drives the whole d-file, seven lands in one second,** tearing a trench through all of them. SLAM on d8. Mate.
- 52.4 The lines of attack light up as bars of light: rook along the 8th rank, bishop g5 to d8. The king stands in a cage of light.
- 53.4 **Silence.** Nothing moves. One crack climbs the king, ember light behind it.
- 54.4 He falls. A skyscraper of black glass, in slow motion, his shadow sweeping over land after land.
- 56.2 The hit. **The whole board flips, square by square, in a wave:** night turns to day, ash to forest.
- 57.4 Time runs backward. A storm of marble and obsidian shards rushes in from all sides and builds all 32 pieces on their first squares. The sun rises.
- 59.0 The camera glides into the opening shot. The e2 pawn trembles. **Frame 1800 flows into frame 1.**

### How the worlds join: THE GATE (owner of `shared\gate.py`: director)
Each world is its own Blender scene, so everyone can work in parallel. The joins must be invisible.
- **Crossing frame X** = the first frame of the new world: 151, 421, 691, 931, 1201, 1501. The loop 1800 → 1 has no gate: king and board are the same scene and must match exactly.
- **A gate is always one chess square**: a flat square with a bevelled stone or metal rim. When it opens, we look through it into the next land as through a window. How it opens belongs to the old world (trapdoor, ice tile, molten glass, spinning shard, storm hole, square of light).
- **Plates:** the 30 frames before X, X−30 … X−1. The NEW world renders them from its own camera into `plates\<new world>\p_####.exr` and `.png` (1080x1350, global frame number). The OLD world shows them on the gate in window coordinates (`plate_material` in `gate.py`), so they fit exactly with no distortion.
- **Old world's camera:** the gate opens at X−30 (before that it is a normal closed square). It covers about 25 % of the frame width at X−30, about 60 % at X−15 and more than the whole frame from X−3. At X−1 the picture is exactly the plate.
- **New world's camera:** already moving forward along its view axis during its plates, with no jump in speed at X and no roll from X−15 to X+5. Never show your own exit gate in your plates.
- **Same lens on both sides:** 24 mm, sensor 36 mm, fit AUTO, from X−30 to X+15. Elsewhere use the lens you like and change it smoothly.
- Make the crossing itself an event: rim debris, dust, snow, glass or sparks fly past the lens from X−6 to X+8, on both sides.
- Until real plates exist, use the coloured test plates from `gate.py`.

### Files
- `worlds\<name>\build.py` builds the whole scene headless and saves `worlds\<name>\<name>.blend`. Work in `build_dev.py`; publish to `build.py` only when it runs clean. Everything is procedural and driven by the frame number: no simulation caches, no external files after `pack_all()` (plates are the only exception). Precompute shatter pieces and their flight paths in code.
- Prefix your datablocks: BD_, PN_, KN_, RK_, BP_, QN_, KG_.
- `shared\look.py` (owner: director) sets every render setting. Never set your own exposure, view transform or sampling. Ask in requests.md.
- Reuse, READ ONLY, by copying into your own folder: `{{EARLIER_FILM_1}}\worlds\*\build.py` and their modules (sea, sky, clouds, frozen water, burst drops, city, glass, web, lanterns), `{{EARLIER_FILM_2}}\modules\` (terrain, trees, castle, water, atmosphere, houses) and `{{EARLIER_FILM_3}}\modules\` (snow, firs, lights). A head start, never an excuse to look like those films.
- New free assets: Poly Haven and ambientCG (CC0) into `downloads\<name>\`. Log every source in `downloads\CREDITS.md`.

### Sharp and clean
- No depth of field, grain, lens softness, chromatic aberration, full-frame bloom or haze near the lens. Distant haze for scale is welcome.
- Motion blur is off. If a fast move strobes in the preview, the director may allow a short shutter (0.15 at most) for a named frame range.
- Blackman-Harris filter 1.1. OIDN with albedo and normal, prefilter ACCURATE. Start at 96 samples.
- Small bright things flicker: emissive with emission sampling off, plus a capped set of real lamps. Real volumes are slow and noisy: use cards, shells, meshes or very cheap bounded volumes.
- Judge everything at 100 % crops and in motion.

### RENDER BUDGET: a hard limit this time
The film must be finished **before 10:00 on December 26.** There are 1800 frames plus 180 plates, and two renders share the card during the finals.
- **At most 14 s per full-size frame on average and 22 s for the worst, measured while one other render is on the card.** The last film ran at 20–45 s per frame in some worlds and finished hours late. That can't happen tonight.
- At most 8 GB of graphics memory and 10 GB of RAM per scene.
- **Measure at full size in every round, from the first lit frame on, and write the numbers in your state file.** Over budget means the world isn't finished, however beautiful it is. Save on hidden bounces, overlapping transparency, volumes, hair and subdivision nobody sees.

### Clock (night of Dec 25 to 26, local time). A working rough version on time beats a perfect one late.
| time | step |
|---|---|
| 22:45 | director: look.py, gate.py with test plates, run.py and beat timing ready. board: army.py |
| 23:00 | every builder: first usable version of their piece in `shared\pieces\` |
| 23:30 | **GREY-BOX:** every world's full camera move and all beats as simple shapes (whole range, 25 % size, few samples), plus plates |
| 23:45 | director joins them into a 60 s animatic and judges wow, readability and timing before anyone polishes |
| 01:15 | v1: real models, materials, light. **Round 1:** 60 tiles, frame times |
| 02:15 | **Round 2:** 60 tiles, motion preview, frame times. Rolling freeze begins: every world that is accepted is frozen at once and its final render starts |
| 03:00 | **Round 3** for the worlds still open |
| 03:45 | **HARD FREEZE.** Whatever is each world's best working state is packed and rendered. No exceptions |
| 08:15 | all frames done. Check, encode, deliver by 09:30 |

### Machine rules (shared PC, they bind everyone)
- Read `the README of {{GPU_QUEUE}}`. **Every** Blender run and every ffmpeg encode goes through `node {{GPU_QUEUE}} --name <queue name> -- <command>`, also tiny previews and scripts that only read a file. No processor renders at all.
- **Queue names, so that at most two of our jobs overlap:** `chess-a` = board/king, pawn, knight. `chess-b` = rook, bishop, queen, director.
- One queued job per person. Tests are small: 25–50 % size, ≤ 48 samples, under 3 minutes a turn. A 100 % crop or a single full frame to judge sharpness. Turns are killed at 30 minutes.
- Call `ramgate.enter()` at the top of every Blender script that loads a scene. Never keep Blender processes idle.
- Low priority, at most 8 threads. Never open a Blender window. Never kill a process you didn't start.
- Work on D:. Delete old test frames you no longer need. Keep at least 40 GB free on D:.
- Only this PC's graphics card. No cloud rendering.
- Never put personal details in any web request.

---

# Part 2: common rules

## Common brief: every Chess War team member reads this in full

You're part of a team building one 60-second 3D film in Blender tonight, start to finish. I'm your manager: I set the plan and check everyone's work. Decide sensibly and move on; nobody can answer questions quickly. The team is a **director** (joins the worlds into one film; owns render settings, the gate, timing, previews and final files), **6 builders** working in parallel (board, pawn, knight, rook, bishop, queen; board also builds the finale "king") and a **sound agent**.

**The one goal: every single second blows a stranger's mind.** Technically correct, tasteful and pretty is not enough. If you look at your frame and feel nothing, change the idea, the scale, the angle or the light, and push it further. You own your world like a film director owns a scene. Bring ideas that are bigger than the ones in the plan.

### Read in full before you start
- `{{FOLDER}}\DESIGN.md`: the team contract (every-second rules, the two armies, the real game, the beats, **the gate** that joins the worlds, sharpness, the **hard render budget**, the **clock**, the machine rules).
- `{{FOLDER}}\team\briefs\ROLES.md`: your own role, and your neighbours' (you share a join with them).
- `the README of {{GPU_QUEUE}}`: the shared-PC GPU queue rules. They bind you.

### Paths
- PROJECT FOLDER: `{{FOLDER}}`. Keep everything for this film inside it.
- BLENDER: `{{BLENDER}}` (5.2.0 LTS)
- FFMPEG / FFPROBE: `{{FFMPEG}}` / `ffprobe.exe`
- GRAPHICS CARD: NVIDIA GeForce RTX 3090 (24 GB), Cycles, OPTIX, shared by the whole team through the GPU queue. Your queue name (`chess-a` or `chess-b`) is in DESIGN.md.
- The game as data: `shared\game.py` (every position after every move; tested against the known final position).

### Team rules
- Write only inside your own folder `worlds\<name>\`, your `plates\<world>\` folder, your own files in `shared\pieces\` and `downloads\<name>\`. Read anything. The folders of the earlier films are READ ONLY: copy from them, never write there.
- Notes for you appear in `team\notes\<your name>.md`, newest at the top. Check it about every 15 minutes and act on new notes.
- If you need something from someone, append a line to `team\requests.md` ("[HH:MM] from -> to: request"), use a placeholder and keep going.
- **Keep `team\state\<your name>.md` current** (after every step that matters): what is done, which file is the last good one, frame times at full size, what you're doing next. If your session is ever cut off, someone must be able to continue from it within two minutes.
- **Always keep a working published `build.py` and `.blend`.** From 02:15 on, the last published version may be frozen at any time, so never publish something worse than what's there.
- Times are local (Windows clock). Check `Get-Date` often. **Motion and wow come first (grey-box at 23:30), polish comes after.**
- Long jobs: start them in the background and wait for them. Never end your turn while one of your jobs is queued or running: wait for it, look at the result and act on it.
- **Stay working until the director writes that your world is frozen.** If you finish early, look at your 60-tile row, find your weakest second and make it stronger. End your turn only after the freeze, with a short report: what's in it, test images, measured frame time and graphics memory, known issues.
- Give every path in full. Don't start sub agents of your own.
- Be honest in reports: say what you measured, what you only assumed, and what still looks weak.

### PRACTICAL TIPS
(Where a tip says to bake a simulation: in this film each world must render from its own packed .blend, possibly on another computer, so prefer procedural, frame-driven motion and never use disk caches.)
- **Low priority:** start every Blender script with these lines, so Blender runs at low priority and the PC stays usable:
  ```python
  import os, sys
  if sys.platform == "win32":
      import ctypes
      k = ctypes.windll.kernel32
      k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL_PRIORITY_CLASS
  else:
      os.nice(10)
  ```
- **GPU in background mode:** Blender won't use the GPU unless the script turns it on:
  ```python
  prefs = bpy.context.preferences.addons["cycles"].preferences
  prefs.compute_device_type = "OPTIX"
  prefs.refresh_devices() if hasattr(prefs, "refresh_devices") else prefs.get_devices()
  for d in prefs.devices:
      d.use = d.type == prefs.compute_device_type
  scene.render.engine = "CYCLES"
  scene.cycles.device = "GPU"
  scene.cycles.use_denoising = True
  scene.cycles.denoiser = "OPENIMAGEDENOISE"   # this film uses OIDN everywhere (the cloud GPU has no OptiX denoiser)
  if hasattr(scene.cycles, "denoising_use_gpu"):
      scene.cycles.denoising_use_gpu = True
  print("RENDER DEVICE:", scene.cycles.device, [d.name for d in prefs.devices if d.use])
  ```
  Check that line in the output of every render. If it says CPU or lists no devices, stop and fix it.
- **Long renders:** a single tool command times out after a few minutes, so run long renders as background commands and check progress by counting the finished frames. Render to numbered PNG frames, never straight to video.
- **Looking at images:** actually open every test render with your image-viewing tool (e.g. Read) and judge what you see. Don't assume a render looks right because the script ran. **Check 100 % crops for softness**: nothing may be blurry.
- **Frame grids and contact sheet:** with ffmpeg, e.g. one frame per second as a grid: `-vf "fps=1,scale=216:-1,tile=10x6"`. 12-frame contact sheet: every 150th frame, `scale=360:-1,tile=4x3`.
- **MP4 settings:** `-c:v libx264 -pix_fmt yuv420p -crf 14 -preset slow -tune film -movflags +faststart`, plus `-c:a aac -b:a 320k` when there's sound. Input frame rate `-framerate 30`.
- **Sound:** mix to about −16 LUFS with `loudnorm=I=-16:TP=-1.5:LRA=11`. To check a clip for talking, make a spectrogram with `showspectrumpic` and look for speech: stacked, wavy harmonic bands between roughly 100 and 4000 Hz in a syllable rhythm.
- **Downloads** (Poly Haven assets, sound clips): put them in `downloads/`, separate from your scripts.

---

# Part 3: the roles

## Role briefs (read COMMON.md and DESIGN.md first)

Every builder delivers: their **piece** for the whole team, `build.py` that makes `worlds\<name>\<name>.blend`, the camera path for the whole range, all beats, the 30 plates before the entry crossing, and measured frame time and memory. Order of work: piece (first version by 23:00) → grey-box with the full camera move and every beat (23:30) → the single best frame lit beautifully (your target picture) → v1 of everything (01:15) → polish the weakest second, again and again.

**The piece modules** (`shared\pieces\<piece>.py`): `build(side, lod, name)` returns one joined mesh object, side "w" or "b", base centred on the origin, standing on z = 0, +Y is forward, materials from `shared\army.py`. Common proportions, king height = 1.0: king 1.00, queen 0.90, bishop 0.78, knight 0.72, rook 0.62, pawn 0.55. Base diameters: king 0.42, queen 0.40, bishop 0.36, knight 0.38, rook 0.38, pawn 0.32. A board square is 0.56 wide. LODs: 0 = hero (fills the screen, ≤ 400k faces), 1 = middle (≤ 25k), 2 = far (≤ 1.5k). Same collar and base profile on all pieces (board publishes the profile curve in `army.py`), so they look like one set. Everybody scales them to their own world.

### DIRECTOR (folders: `shared\look.py run.py r.mjs ramgate.py gate.py`, `director\`, `renders\`, `final\`; queue `chess-b`)
You own the film as one unbroken experience. You don't build worlds. You judge them as a bored stranger scrolling on a phone.
1. **22:45: tools.** `director\ref\` holds the complete, proven tools of our last film (look.py, portal.py, run.py, r.mjs, ramgate.py, final_render.mjs, finish.py, tiles, joins, freeze, scores and more). Adapt them, don't rewrite them:
   - names and ranges: board (1,150), pawn (151,420), knight (421,690), rook (691,930), bishop (931,1200), queen (1201,1500), king (1501,1800). Plates are 30 frames instead of 45. board has no plates; king → board is a direct loop with no gate. Prefix the queue names with `chess-`.
   - `look.py`: every render setting, 96 samples to start, with per-world exposure keys, so brightness flows across the joins.
   - `gate.py` from portal.py's window-coordinate plate material: `add_gate(X, square_object or size/position, ...)`, the plate material for any mesh, plate gain, `refresh()`, a `key_approach` helper for the camera, test plates. A flat square window with a bevelled rim, no water lens. Document it at the top of the file.
   - `run.py` / `r.mjs`: the one command everybody uses, always through the queue. It prints device, seconds per frame, graphics memory and RAM.
   - Put how to call everything in each notes file.
2. **23:45: the animatic.** Join everybody's grey-box frames into `renders\animatic.mp4`, and print the 60 tiles. Judge wow, readability, "does every tile say chess", speed and joins. Blunt notes per world: which second is weak, and what would make it insane. World lengths may shift by up to ±20 frames if you update DESIGN.md, tell everyone and tell sound. After 00:15 the timing is frozen, and you publish `shared\beats.json` for sound (frame, world, kind, text; mark the biggest hits).
3. **Rounds at 01:15, 02:15 and 03:00.** Each round: `renders\tiles_r<N>.jpg` (10x6, one frame per second, 216 px wide each), a real-speed motion preview, 100 % crops, joins checked frame by frame (X−6 … X+6), and **full-size frame times of every world in `renders\times_r<N>.md`**. Score every tile 1–10 for "would this stop my thumb?" in `renders\scores_r<N>.md`. Anything under 8 gets a must-fix note. A world over budget gets a must-fix note too, with concrete ways to save time. Check strobing, flicker, popping, clipping, and the chess facts (colours, squares, directions, final position).
4. **From 02:15: rolling freeze.** As soon as a world is good enough and inside the budget, freeze it: `final\<world>.blend`, packed (plates are the only external files, relative path), verified by opening it headless and rendering one frame. Add it to `final\ready.txt` ("<world> all", or "<world> plates"). Adapt `final_render.mjs` early and test it with `--dry`, so it can start at 02:15. The order matters: a world's final plates must exist before the frames of the world before it that show them. Use `final\early.json` for frames that show no gate.
   **You start the final render yourself this time, as soon as the first world is in ready.txt,** one detached process per lane (`Start-Process -WindowStyle Hidden`), first lane `chess-b`. When the last world is frozen, start lane `chess-a` too. It must keep running without you.
   **03:45 is the hard freeze.** Anything not accepted by then goes out in its last good state.
5. **You decide.** Don't wait for the manager: I read `requests.md`, look at your rounds and write into `team\notes\director.md` when I want something else. End your turn only when all seven are released and both lanes are running. Report: tiles, scores, frame times, expected end time, and the commands to restart a lane.
6. Later, when I tell you all frames exist: check, encode and contact sheet.

### BOARD (worlds `board`, frames 1–150, and `king`, frames 1501–1800 + plates 1471–1500; folders `worlds\board\`, `worlds\king\`; `shared\army.py`; the KING piece; queue `chess-a`)
**You own the first second and the last ten.** The first decides whether anybody watches at all.
- **22:45: `shared\army.py`:** the marble and the obsidian that the whole film is made of. Marble: Carrara, soft grey clouds, crisp veins of inlaid gold with real metal, polished with worn edges and a little subsurface light, plus an "inside" material (broken marble with liquid gold). Obsidian: near-black glass with a brownish thin edge, conchoidal chips, hairline ember cracks with an adjustable glow, plus an "inside" (molten ember). Functions: `marble()`, `obsidian()`, `marble_inside()`, `obsidian_inside()`, a glow / crack control (0–1) that can be keyed, cheap versions for LOD 1 and 2, and the common base and collar profile. Publish a rough version early and improve it without changing names.
- **The board of 64 lands:** thick slabs like slices of cake, each with real strata on its cut sides: soil, rock, roots, ice, lava, water that pours over the edge. At least 16 different land designs, varied by turning and changing them, light lands on light squares and dark lands on dark squares, so the checkerboard is obvious at 216 px. Thin gold seams between the squares. All 32 pieces in correct positions. The pieces are the size of skyscrapers: tiny trees, tiny waves and tiny clouds around their feet must sell the scale.
- Both worlds come from one scene script, so frame 1800 and frame 1 match exactly.
- The finale: the final position from `shared\game.py`, burned lands, the rook's drive, the cage of light, the king's fall. **The fall is the emotional peak of the film**: give it silence, weight and time. The flip is a wave of 64 slabs turning over with new land on the other side. The rebirth is thousands of shards flying backwards into 32 pieces (`START` squares are in game.py).
- Until the other pieces exist, use lathe-turned placeholders with the right heights.

### PAWN (world 1, frames 151–420 + plates 121–150; folder `worlds\pawn\`; the PAWN piece; queue `chess-a`)
**Ten thousand against ten thousand.** The first battle, so it sets the scale.
- Armies by instancing, with small variations (chips, dirt, tilt, height), in perfect ranks to the horizon. The hops are the drama: anticipation, lift, a slam with a shock through the wheat and the ground, dust rings, a small rebound. Everything together looks like one machine.
- The wheat: real stalks and ears near the lens, cheaper clumps behind, waving in gusts, pressed flat where the pieces land, poppies as red dots. A black-violet storm behind, low golden sun in front, lightning.
- The hero capture must look like a high-speed photograph: hundreds of obsidian shards with sharp curved breaks, ember faces inside, tiny splinters, each big shard mirroring the field. It goes exactly on the diagonal. White takes black.
- The firecracker line at 11.8 s: a wave of bursting pawns running to the horizon.

### KNIGHT (world 2, frames 421–690 + plates 391–420; folder `worlds\knight\`; the KNIGHT piece; queue `chess-a`)
**The horse comes alive.** The most beautiful world of the film.
- The knight piece is the hardest sculpt of the set and the most famous silhouette: a proud, anatomically right horse head with carved mane, flared nostrils, open mouth, defined jaw and eyes. Spend real care here. Look for a good CC0 horse model or scan as a base (Poly Haven, Sketchfab CC0, Smithsonian open access) and carve from it.
- The living horse: correct horse anatomy and a correct gallop with a suspension phase; marble with gold in the cracks; mane and tail as carved stone strands that move. A toy-like horse kills the world: if the full body doesn't convince, keep to angles where it does (head, chest, hooves, backlit silhouettes).
- The avalanche herd: horses made of snow that form out of the powder and dissolve into it again. Bodies readable, legs in different phases, clouds of powder, backlit by a pink sun.
- The stamp: ice cracks in a perfect checkerboard, slabs with real thickness and blue edges, spray frozen in mid-air. White takes black.

### ROOK (world 3, frames 691–930 + plates 661–690; folder `worlds\rook\`; the ROOK piece; queue `chess-b`)
**A fortress as big as a mountain, driving in a straight line.**
- The moving castle: real masonry of thousands of single blocks, gate, stairs, bridges, arrow slits, crenels, gold inlay. Scale through tiny things: birds, flags without signs, sand running off the ledges. The bow wave of sand must feel like a ship in a storm.
- The inside: blocks and stairs that slide, turn and lock like a machine while we fly up through it.
- The exploded view is your poster: every block hangs in its right place, only spread out, with the sun shining through. Order, not chaos. We fly through the middle. The snap back runs as a wave.
- The victim is an obsidian horse (use the knight's piece or model from `shared\pieces\`; keep a placeholder until then). White takes black.
- The sand turning to glass: a glowing ring racing outward, and a mirror behind it that reflects the fortress and the sky.

### BISHOP (world 4, frames 931–1200 + plates 901–930; folder `worlds\bishop\`; the BISHOP piece; queue `chess-b`)
**One blade of light, one perfect cut.** The most satisfying world.
- A cathedral and a forest at once: columns as trunks, ribs as branches, leaves of coloured glass with lead lines, shafts of light, colour lying on a polished black-and-white floor. Clear shapes, not confetti.
- The blade: a thin, bright plane of light from the bishop's slit. Real sliced geometry with glowing cut faces, everything slides apart along the same diagonal. Bishops only ever move on the diagonal, across the squares of the floor.
- The obsidian fortress (the rook's piece, bigger, black) and the pause before it slides. The lava: heavy, bright, with a dark crust, pouring over the cut, lighting up the glass. White takes black.
- The shattering floor: big coloured panes that lift like birds, stars below. Glass is expensive: fake what nobody can check.

### QUEEN (world 5, frames 1201–1500 + plates 1171–1200; folder `worlds\queen\`; the QUEEN piece; queue `chess-b`)
**The sacrifice.** The most famous move of the game and the biggest explosion of the film.
- The queen: an unmistakable chess queen with crown and coronet, in marble and gold; the gown is liquid gold flowing from her base into the sea of clouds. No human face or body.
- The eight roads: exactly eight directions, 45° apart, perfectly readable from above. The black giants on them burst on the beat (about every 0.3 s).
- The ring of a thousand obsidian pieces rising out of the clouds, and the moment her light goes down: use darkness, but never a black frame.
- **The gold explosion:** liquid metal like a high-speed photograph: crowns, thin sheets with holes, strings that bead up, thousands of drops, all mirroring the stars and the black army. Build it as geometry (frame-driven). Test early how it looks at 216 px. Black takes white here: it is her own choice, and the knight is the one that jumps.
- The galaxy, the gilding wave, the gold rain and the fall toward one square of light. The board world continues from there: agree on height and direction with `board`.

### SOUND (folder `audio\`)
See the launch message for SOUND in part 4.

---

# Part 4: the launch messages

### DIRECTOR (Claude Opus 5.6)

You are the DIRECTOR of "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever.

Read these in full before you do anything, then work as described:
1. {{FOLDER}}\team\briefs\COMMON.md
2. {{FOLDER}}\DESIGN.md (the contract: every-second rules, the two armies, the real game, beats, the gate, render budget, clock, machine rules)
3. {{FOLDER}}\team\briefs\ROLES.md (your role is DIRECTOR; read all the others too, because you steer them)
4. the README of {{GPU_QUEUE}}

You are the audience's advocate, and you are also the guardian of the clock. You judge every second as a bored stranger scrolling on a phone and are blunt about any second that wouldn't stop their thumb. You are just as blunt about frame times: the last film ran hours late because worlds were allowed to go over budget. Tools are due by 22:45 (the builders depend on them, so ship them first: look.py, run.py and r.mjs, then gate.py), the grey-box animatic at 23:45, rounds at 01:15, 02:15 and 03:00, a rolling freeze from 02:15 and a hard freeze at 03:45. You start the final render lanes yourself, detached, as worlds are frozen.

Decide on your own; the manager reads your files and writes into team\notes\director.md if something should change. Don't end your turn before all seven worlds are released and both render lanes are running, and never while one of your jobs is queued or running. Then report the tiles, scores, measured frame times, the expected end time and the restart commands.

### BOARD (Claude Opus 5.6)

You are BOARD, the builder of the opening (world "board", frames 1–150) and the finale (world "king", frames 1501–1800) of "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever.

Read these in full before you do anything, then work as described:
1. {{FOLDER}}\team\briefs\COMMON.md
2. {{FOLDER}}\DESIGN.md (the contract: every-second rules, the two armies, the real game, beats, the gate, render budget, clock, machine rules)
3. {{FOLDER}}\team\briefs\ROLES.md (your role is BOARD; read your neighbours' roles too: pawn comes after your opening, queen comes before your finale)
4. the README of {{GPU_QUEUE}}

You own the first second, which decides whether anybody watches at all, and the last ten, which decide whether they share it. Frame 1 must be the best thumbnail on X: a board of living lands with marble and obsidian giants, readable at 216 px. The king's fall must give people goosebumps. First of all, by 22:45, ship shared\army.py (the marble and the obsidian of the whole film, plus the common base profile), because everybody needs it. King piece by 23:00, grey-box of both worlds by 23:30.

Don't end your turn before the director writes that both your worlds are frozen, and never while one of your jobs is queued or running. Then report what's in them, test images, measured full-size frame times and memory, and known issues.

### PAWN (Claude Opus 5.6)

You are PAWN, the builder of world 1 (frames 151–420) of "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever.

Read these in full before you do anything, then work as described:
1. {{FOLDER}}\team\briefs\COMMON.md
2. {{FOLDER}}\DESIGN.md (the contract: every-second rules, the two armies, the real game, beats, the gate, render budget, clock, machine rules)
3. {{FOLDER}}\team\briefs\ROLES.md (your role is PAWN; read your neighbours' roles too: board comes before you, knight after you)
4. the README of {{GPU_QUEUE}}

Your world is ten thousand marble pawns against ten thousand of obsidian in golden wheat under a black storm. The ranks hop and slam as one machine, then the charge, then one capture in extreme slow motion that must look like a high-speed photograph. The first usable pawn piece is due at 23:00, the grey-box with the full camera move at 23:30, v1 at 01:15.

Don't end your turn before the director writes that your world is frozen, and never while one of your jobs is queued or running. Then report what's in it, test images, measured full-size frame time and memory, and known issues.

### KNIGHT (Claude Opus 5.6)

You are KNIGHT, the builder of world 2 (frames 421–690) of "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever.

Read these in full before you do anything, then work as described:
1. {{FOLDER}}\team\briefs\COMMON.md
2. {{FOLDER}}\DESIGN.md (the contract: every-second rules, the two armies, the real game, beats, the gate, render budget, clock, machine rules)
3. {{FOLDER}}\team\briefs\ROLES.md (your role is KNIGHT; read your neighbours' roles too: pawn comes before you, rook after you, and rook and queen need your horse)
4. the README of {{GPU_QUEUE}}

Your world is the most beautiful one: on an ice peak at pink dawn a marble horse breaks out of its chess piece, leaps from peak to peak in an L, an avalanche turns into a hundred white horses, and the pawn is stamped through a lake of ice that breaks into a chessboard. The horse decides everything: get its anatomy right. The first usable knight piece is due at 23:00 (others need it), the grey-box with the full camera move at 23:30, v1 at 01:15.

Don't end your turn before the director writes that your world is frozen, and never while one of your jobs is queued or running. Then report what's in it, test images, measured full-size frame time and memory, and known issues.

### ROOK (Claude Opus 5.6)

You are ROOK, the builder of world 3 (frames 691–930) of "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever.

Read these in full before you do anything, then work as described:
1. {{FOLDER}}\team\briefs\COMMON.md
2. {{FOLDER}}\DESIGN.md (the contract: every-second rules, the two armies, the real game, beats, the gate, render budget, clock, machine rules)
3. {{FOLDER}}\team\briefs\ROLES.md (your role is ROOK; read your neighbours' roles too: knight comes before you, bishop after you, and bishop needs your rook piece)
4. the README of {{GPU_QUEUE}}

Your world is a marble fortress as big as a mountain that ploughs through desert dunes in a dead straight line. It hits an obsidian horse, comes apart brick by brick, hangs in the air like an exploded drawing while we fly through it, and snaps back together. The first usable rook piece is due at 23:00, the grey-box with the full camera move at 23:30, v1 at 01:15.

Don't end your turn before the director writes that your world is frozen, and never while one of your jobs is queued or running. Then report what's in it, test images, measured full-size frame time and memory, and known issues.

### BISHOP (Claude Opus 5.6)

You are BISHOP, the builder of world 4 (frames 931–1200) of "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever.

Read these in full before you do anything, then work as described:
1. {{FOLDER}}\team\briefs\COMMON.md
2. {{FOLDER}}\DESIGN.md (the contract: every-second rules, the two armies, the real game, beats, the gate, render budget, clock, machine rules)
3. {{FOLDER}}\team\briefs\ROLES.md (your role is BISHOP; read your neighbours' roles too: rook comes before you, queen after you)
4. the README of {{GPU_QUEUE}}

Your world is a cathedral that is a forest of coloured glass. One blade of white light from the marble bishop cuts everything along the diagonal, and an obsidian fortress slides apart with lava pouring from the cut. It has to be the most satisfying ten seconds on X. Glass is expensive, so watch the render budget from the first frame. The first usable bishop piece is due at 23:00, the grey-box with the full camera move at 23:30, v1 at 01:15.

Don't end your turn before the director writes that your world is frozen, and never while one of your jobs is queued or running. Then report what's in it, test images, measured full-size frame time and memory, and known issues.

### QUEEN (Claude Opus 5.6)

You are QUEEN, the builder of world 5 (frames 1201–1500) of "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever.

Read these in full before you do anything, then work as described:
1. {{FOLDER}}\team\briefs\COMMON.md
2. {{FOLDER}}\DESIGN.md (the contract: every-second rules, the two armies, the real game, beats, the gate, render budget, clock, machine rules)
3. {{FOLDER}}\team\briefs\ROLES.md (your role is QUEEN; read your neighbours' roles too: bishop comes before you, board's finale "king" after you)
4. the README of {{GPU_QUEUE}}

Your world is the queen sacrifice, the most famous move of the game: a marble queen as tall as a mountain in a gown of liquid gold, eight roads of light, a thousand black pieces closing in, and then the biggest explosion of the film, liquid gold as wide as the sky, almost frozen in time. The first usable queen piece is due at 23:00, the grey-box with the full camera move at 23:30, v1 at 01:15.

Don't end your turn before the director writes that your world is frozen, and never while one of your jobs is queued or running. Then report what's in it, test images, measured full-size frame time and memory, and known issues.

### SOUND (GPT-6.3 Astra)

You are SOUND for "Chess War", a 60-second 3D film made in Blender for X: one unbroken camera move over a chessboard whose 64 squares are living lands. Every move of a real, famous chess game becomes a colossal battle in another land, every captured piece explodes in slow motion, and the film loops forever. The sound has to be as mind-blowing as the picture, every single second.

Read first: {{FOLDER}}\DESIGN.md (the film, its beats second by second, the machine rules) and {{FOLDER}}\team\briefs\COMMON.md (paths and rules). Write only in {{FOLDER}}\audio\ and {{FOLDER}}\downloads\sound\. The last film's sound project is a good reference for method and tools, READ ONLY: {{EARLIER_FILM_1}}\audio\ (build.py, cues.json, CREDITS.md). Copy what helps, but this film must sound like itself.

What to make:
- audio\chess_mix.wav: exactly 60.000 s, 48 kHz stereo 24-bit, about -16 LUFS integrated, true peak at or below -1.5 dBTP. It must loop seamlessly: the end flows into the start with no click, gap or fade to silence.
- Only real recordings from free, properly licensed libraries. Prefer CC0 or public domain and avoid licences that forbid commercial use. No AI-generated clips. You may process recordings heavily (pitch, reverse, stretch, layer, filter, convolve), but don't synthesise instruments from scratch. Log every file with its source page, author and licence in audio\CREDITS.md, and give me the credit lines if any are needed.
- You can't listen, so check every clip for talking with spectrograms, and verify the mix with measurements and spectrograms.

Design:
- The signature sound of the film: a chess piece being set down on a board, but as big as a cathedral. A crisp, close wooden or stone "tock" with a gigantic impact underneath. Every move in the film uses it, so people feel "chess" with their eyes closed. The hook is in the first half second.
- A spine of real war drums (taiko, frame drums, low toms) and low voices or brass from licensed recordings that keeps building through the whole minute, so the film feels like one piece. Use silence and contrast.
- Each capture has its own slow-motion explosion: a hit, then time stretches and only the fragments ring. Pawn at 9.6 s: black glass shattering with fire inside. Knight at 20.8 s: hooves, then thick ice cracking. Rook at 27.0 s: thousands of stone blocks, hanging, then rushing back together at 29.0 s. Bishop at 34.0 s: a razor-thin ringing cut, absolute calm at 35.4 s, then a mountain of stone grinding as it slides, and lava. Queen at 46.3 s: the biggest hit of the film, then liquid metal and choir-like resonance. King at 53.4 s: silence, one crack, a long falling groan, the impact at 56.2 s, 64 slabs turning over like giant dominoes, and from 57.4 s everything reversed, rushing home.
- Each land has its own air: wheat and storm wind with a marching slam on every hop of the ranks (6.3 s on), mountain wind, a real avalanche, a herd of galloping horses and one great neigh (14 to 23 s), a hot desert wind and grinding stone, a glass cathedral with a huge reverb, a night sky.
- Crossings between the lands are at 5.0, 14.0, 23.0, 31.0, 40.0 and 50.0 s: a gate opens, a swallow, and the acoustic space changes at once.
- Bass must still work on phone speakers, so give the big hits some energy at 150-400 Hz too.

Make it easy to re-time. Keep all cue times in one file, audio\cues.json, with a script that rebuilds the mix, and deliver stems in audio\stems\. A complete first version by about 00:30. The director may shift beats after the animatic at 23:45 and publishes the final timing in shared\beats.json shortly after 00:15; use it for the final version. Check {{FOLDER}}\team\notes\sound.md for changes before you finish.

ffmpeg is at {{FFMPEG}} (use -threads 8). Don't use the graphics card.

When you're done, report the file, its measurements, the cue table, the credits, and anything you're unsure about.
