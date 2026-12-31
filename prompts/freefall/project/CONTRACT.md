# FREEFALL: shared rules (everyone follows these exactly)

FOLDER = `C:\Users\rdp\demos\freefall\2026-12-31-opus-5.6-gpt-6.3-astra-team`. Read BRIEF.md and DEADLINE.txt first. Check `date` often. Late counts as failed.

## World
- 1 unit = 1 m. X right, Z up. **Stage floor is z = 0.** The auditorium is on the +Y side, the back of the stage and the red curtain on the -Y side. The hero camera stands on the stage at about (-2, -8.5, 1.3) looking toward +Y, so the golden balconies are behind the burst.
- Stage boards from y = -14 to a curved front edge at about y = 5, x -9 to 9, boards run along Y. Beyond it a dark orchestra pit, then red seats at z = -1.2. Horseshoe of five tiers centred on (0, 6), inner radius 12, tiers at z = 1, 4, 7, 10, 13. Painted dome, top at z = 21, centre (0, 0). Proscenium and curtain at y = -10 (the camera never goes behind it). Ghost light at (3.6, -3.2, 0), bulb at z = 1.5.
- **Chandelier frame:** origin at the lowest point of the finial ball, +Z up. Hanging it sits at world (0, 0, 12). It falls straight down to (0, 0, 0).
  Finial ball radius 0.11 at z 0 to 0.22 | bowl of strands z 0.25 to 1.1, radius 0.15 to 1.2 | big ring A radius 2.1 at z 1.35, 24 lamps, prism curtain below it to z 0.95 | ring B radius 1.5 at z 2.2, 16 lamps | ring C radius 0.95 at z 3.0, 12 lamps | crown D radius 0.5 at z 3.8, 8 lamps | tent of strands from z 4.3 to ring A | brass stem radius 0.045 from z 0.25 to 4.5 | shackle at z 4.6 | steel cable radius 0.012 from there to the dome | cloth-covered power cable beside it, slack, about 9 m spare.
- **Fly lane:** the camera needs a free tunnel, radius 0.16, down through the chandelier. O1 writes it as `layout\lane.json` (points in the chandelier frame) by 07:45. O3 keeps metal out of it. Strands and crystals may hang into it, O2 lets them drift aside so nothing cuts the lens (near clip 4 mm).
- **Hero crystal:** kind `hero_drop`, a teardrop 62 mm long with a small chip. It hangs right in front of the lens at frame 1 and stops in front of the lens at the end (camera about 0.04 m above the boards, near (0.6, -7.6)). Same mesh.

## Time
Film frame = round(s*24)+1. `common\freefall_common.py`: `phys(frame)` gives physical seconds (snap 0, hit T_HIT = 1.564), `rate(frame)`, `drop(t)`, `fall_z(frame)`. Works with fractional frames. **Nobody writes their own time map.**
Strands part at frames 63, 74, 85 | SNAP 97 | fast breath 229-257 | out past the ball about 341 | reveal 385 | power cable tears 418 | HIT 447 | lamps die from the bottom up 452-520 | time stands still 540-608 | time lets go 612-625 | hero crystal enters 650, stops 685.

## The table of pieces (single source of truth)
Everything that moves is one row, metal too.
- `layout\pieces.npz` (O3): `kind` int, `pos` (N,3) and `quat` (N,4, wxyz) in the chandelier frame, `scale` (N), `strand` (int, -1 = none), `idx` (place in the strand, 0 = top), `tier`, `lamp` (lamp number or -1). Aim for 20,000 to 35,000 rows including beads.
- `layout\kinds.json` (O3): per kind: name, object name in `seats\o3\parts.blend`, mass in kg, half size, material class (`crystal`, `brass`, `lamp_glass`, `lamp_glow`, `steel`).
- `seats\o2\motion.py` (O2): `state(t)` returns world `pos`, `quat`, `scale` (0 = hidden) for every row at any physical time t, by interpolating a cache on disk; `shards(t)` the same for broken pieces, with their own kinds. `lamp_level(t)` brightness per lamp.
- `seats\o2\build.py` puts the rows into the scene as instances, one fast instancer per kind, updated per frame **and per subframe so that motion blur is right**. Any frame must render alone and out of order with the same result.
- Rows and kinds may be refined after 07:48, but tell O2 and O1 each time. Frozen at 08:50.

## Files
- `common\freefall_common.py`: only the orchestrator edits it. It holds the one picture look: render **linear half-float EXR**, judge every still through `tonemap` or `save_look_png`.
- Everyone works in `seats\<seat>\` and hands over one `build.py` with `build(scene, collection)`, runnable in a fresh Blender. **Only O1 edits `seats\o1\master.py`**, which calls everybody's build().
- Collections: `CAM`, `CHANDELIER`, `HOUSE`, `LIGHTS`, `AIR`. Prefix names with your seat.
- Materials for crystal, brass, lamps: A2 makes them in `seats\a2\materials.py` as `get(name)`; O3 assigns them by class. House materials are A1's own.

## Rendering
- Blender: `C:\Users\rdp\AppData\Local\Programs\Blender\blender-5.2.1-windows-x64\blender.exe`, always `-b --factory-startup`. Never open a window, never use the Blender MCP server.
- Every render goes through the queue: `node C:\demos\_gpu\turn.mjs --name freefall-<seat> -- <command>`. One job at a time for all of us, 15 minute cap. (A PAUSED status line is stale, jobs still run.) CPU work such as the physics or ffmpeg needs no turn. Never touch other projects' jobs.
- **The GPU is the bottleneck.** Tests 960x540 or smaller, a few seconds, one waiting job per seat, several stills per Blender run.
- Final: Cycles, OptiX, denoised, fixed seed, 1920x1080, motion blur, **5 s per frame on average, 7 s at most, everything included**, under 14 GB. A2 finds the settings that keep small glass from flickering within that budget: prove it on 12 neighbouring frames, not on stills.
- **Never render more than 40 frames in one Blender run.** Long runs went bad without an error on an earlier film. A3 checks for black areas and jumps between neighbours while rendering.

## Earlier films you may read and copy from (don't change them)
- `C:\Users\rdp\demos\tenant\2026-12-31-opus-5.6-gpt-6.3-astra-team`: `seats\o1\master.py`, `camera.py`, `chain.py` (short runs), `seats\o2\build.py` (animated data with correct motion blur), `seats\a3\` (render, finish, sound, encode, checks).
- `C:\Users\rdp\demos\neon\2026-12-31-opus-5.6-gpt-6.3-astra-team`: glass and rain, same layout.

## People
O1, O2, O3 are Claude Opus 5.6. A1, A2, A3 are GPT-6.3 Astra. The orchestrator reviews everything. **Do not start agents of your own.** Work only inside FOLDER. Free CC0 or CC BY downloads only, into `downloads\<seat>\`, with source and licence in `downloads\<seat>\CREDITS.txt`. Poly Haven is fine. No AI-generated media, no paid services.
You can message another seat only through files: leave a short note in `seats\<their seat>\INBOX.md` and check your own INBOX.md between steps.
Look at your own renders with your image viewer and be harsh. When you report, say plainly what is weak and what you did not check.
